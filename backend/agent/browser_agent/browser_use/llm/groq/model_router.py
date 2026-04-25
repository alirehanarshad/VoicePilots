"""
Groq-only fallback router.

Strategy:
  1. Try primary Groq model (e.g., llama-3.3-70b-versatile)
  2. If it rate-limits, fall back to faster/cheaper Groq models (e.g., llama-3.1-8b-instant)
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field
from typing import Any, TypeVar, overload

from pydantic import BaseModel

from browser_use.llm.base import BaseChatModel, ChatInvokeCompletion
from browser_use.llm.exceptions import ModelProviderError, ModelRateLimitError
from browser_use.llm.groq.chat import ChatGroq
from browser_use.llm.messages import BaseMessage, SystemMessage, UserMessage

T = TypeVar('T', bound=BaseModel)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Token-budget constants for Groq cloud models
# ---------------------------------------------------------------------------
_GROQ_TOKEN_BUDGET: dict[str, int] = {
	'llama-3.3-70b-versatile': 6_000,
	'llama-3.1-8b-instant': 6_000,
}
_CHARS_PER_TOKEN: float = 1.3
_RATE_LIMIT_COOLDOWN: float = 30.0


def _content_length(messages: list[BaseMessage]) -> int:
	return sum(len(str(getattr(m, 'content', '') or '')) for m in messages)


def _get_content_str(m: BaseMessage) -> str:
	content = getattr(m, 'content', None)
	if content is None:
		return ''
	if isinstance(content, str):
		return content
	if isinstance(content, list):
		return '\n'.join(getattr(p, 'text', '') for p in content)
	return str(content)


def _truncate_messages(messages: list[BaseMessage], model: str) -> list[BaseMessage]:
	budget = _GROQ_TOKEN_BUDGET.get(model)
	if budget is None:
		return messages

	max_chars = int(budget * _CHARS_PER_TOKEN)
	total = _content_length(messages)
	if total <= max_chars:
		return messages

	result = list(messages)
	overshoot = total - max_chars + 300

	candidates = sorted(
		((i, len(_get_content_str(m))) for i, m in enumerate(result) if isinstance(m, (UserMessage, SystemMessage))),
		key=lambda x: x[1],
		reverse=True,
	)

	for idx, clen in candidates:
		if overshoot <= 0:
			break
		can_cut = max(0, clen - 500)
		cut = min(can_cut, overshoot)
		if cut <= 0:
			continue

		target_len = clen - cut
		m = result[idx]
		trimmed = _get_content_str(m)[:target_len] + '\n... [truncated]'

		if isinstance(m, UserMessage):
			result[idx] = UserMessage(content=trimmed, name=m.name)
		elif isinstance(m, SystemMessage):
			result[idx] = SystemMessage(content=trimmed)

		logger.debug(f'✂️  Truncated {type(m).__name__}[{idx}] {clen}→{target_len} chars for {model}')
		overshoot -= cut

	return result


@dataclass
class GroqModelRouter(BaseChatModel):
	
	groq_models: list[str] = field(default_factory=lambda: [
		'llama-3.1-8b-instant',
		'llama-3.3-70b-versatile',
	])
	
	model: str = field(init=False, default='groq-fallback-router')

	api_key: str | None = None
	temperature: float | None = None
	cooldown: float = _RATE_LIMIT_COOLDOWN

	def __post_init__(self) -> None:
		assert len(self.groq_models) >= 1, 'Need at least one Groq model'

		self._groq_clients: dict[str, ChatGroq] = {
			m: ChatGroq(model=m, api_key=self.api_key, temperature=self.temperature)
			for m in self.groq_models
		}

		self._limited_until: dict[str, float] = {}

	@property
	def provider(self) -> str:
		return 'groq-fallback-router'

	@property
	def name(self) -> str:
		return 'groq-fallback-router'

	def _is_on_cooldown(self, model: str) -> bool:
		return time.monotonic() < self._limited_until.get(model, 0.0)

	def _mark_limited(self, model: str) -> None:
		self._limited_until[model] = time.monotonic() + self.cooldown

	@overload
	async def ainvoke(
		self, messages: list[BaseMessage], output_format: None = None, **kwargs: Any
	) -> ChatInvokeCompletion[str]: ...

	@overload
	async def ainvoke(
		self, messages: list[BaseMessage], output_format: type[T], **kwargs: Any
	) -> ChatInvokeCompletion[T]: ...

	async def ainvoke(
		self, messages: list[BaseMessage], output_format: type[T] | None = None, **kwargs: Any
	) -> ChatInvokeCompletion[T] | ChatInvokeCompletion[str]:

		import random

		max_attempts = 5
		for attempt in range(max_attempts):
			available = [m for m in self.groq_models if not self._is_on_cooldown(m)]
			on_cooldown = [m for m in self.groq_models if self._is_on_cooldown(m)]
			groq_order = available + on_cooldown

			# If everything is on cooldown or we've failed some attempts, wait with backoff
			if not available or attempt > 0:
				# Use attempt-based exponential backoff: 5, 10, 20, 30...
				wait_time = (5 * (2**attempt))
				wait_time = min(wait_time, 60.0) # Cap at 60s
				# Add jitter
				wait_time += random.uniform(0, 3.0)
				
				logger.warning(f'⏳ Attempt {attempt+1}/{max_attempts}: Models on cooldown. Waiting {wait_time:.1f}s...')
				await asyncio.sleep(wait_time)

			for model_name in groq_order:
				client = self._groq_clients[model_name]
				truncated = _truncate_messages(messages, model_name)

				logger.debug(f'🔀 Trying Groq: {model_name}')

				try:
					result = await client.ainvoke(truncated, output_format, **kwargs)
					return result

				except (ModelRateLimitError, ModelProviderError) as e:
					err_str = str(e).lower()
					is_rate_limit = (
						'rate_limit' in err_str
						or 'too large' in err_str
						or getattr(e, 'status_code', 0) in (413, 429)
					)
					if is_rate_limit:
						logger.warning(f'⚠️  {model_name} rate-limited → cooldown')
						self._mark_limited(model_name)
					else:
						logger.warning(f'⚠️  {model_name} error: {e}')
					continue

				except Exception as e:
					logger.warning(f'⚠️  {model_name} unexpected error: {e}')
					continue

		logger.error('❌ All Groq models failed or rate-limited after retries')
		raise ModelProviderError(
			message='All Groq models rate-limited and failed.',
			model=self.model,
		)
