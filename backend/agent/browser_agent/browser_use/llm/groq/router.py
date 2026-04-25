import json
import logging
from dataclasses import dataclass, field
from typing import Any, TypeVar, overload

from pydantic import BaseModel

from browser_use.llm.base import BaseChatModel, ChatInvokeCompletion
from browser_use.llm.groq.chat import ChatGroq
from browser_use.llm.messages import BaseMessage

T = TypeVar('T', bound=BaseModel)

logger = logging.getLogger(__name__)

# Simple actions that the executor model handles
EXECUTOR_ACTIONS = frozenset({
	'click_element',
	'input_text',
	'scroll_down',
	'scroll_up',
	'scroll_to_text',
	'go_to_url',
	'go_back',
	'switch_tab',
	'open_tab',
	'close_tab',
	'send_keys',
})

# Fields in output_format that indicate planning
PLANNER_FIELDS = frozenset({
	'plan_update',
	'next_goal',
	'evaluation',
	'current_state',
})


def _classify_request(output_format: type[BaseModel] | None, messages: list[BaseMessage]) -> str:
	"""Classify a request as 'executor', 'planner', or 'reasoner'."""
	if output_format is None:
		return 'reasoner'

	schema_fields = set(output_format.model_fields.keys())

	# Check for planner fields
	if schema_fields & PLANNER_FIELDS:
		# If there are also action fields, check message content for complexity signals
		total_content_len = sum(
			len(str(getattr(m, 'content', ''))) for m in messages
		)
		# Long contexts (big DOMs, error traces) → reasoner
		if total_content_len > 50000:
			return 'reasoner'
		return 'planner'

	# Check if schema has action field with simple actions
	if 'action' in schema_fields:
		return 'executor'

	return 'reasoner'


@dataclass
class ChatGroqRouter(BaseChatModel):
	"""
	Routes LLM calls to different Groq models based on task complexity.

	- planner: task planning, next-step decisions, page analysis
	- executor: simple browser actions (click, type, scroll)
	- reasoner: complex reasoning, summarization, fallback
	"""

	planner_model: str = 'gemma2-9b-it'
	executor_model: str = 'llama-3.1-8b-instant'
	reasoner_model: str = 'llama-3.3-70b-versatile'

	# Expose as the "model" field required by BaseChatModel
	model: str = field(init=False, default='groq-router')

	# Pass-through config
	api_key: str | None = None
	temperature: float | None = None

	def __post_init__(self) -> None:
		self._planner = ChatGroq(model=self.planner_model, api_key=self.api_key, temperature=self.temperature)
		self._executor = ChatGroq(model=self.executor_model, api_key=self.api_key, temperature=self.temperature)
		self._reasoner = ChatGroq(model=self.reasoner_model, api_key=self.api_key, temperature=self.temperature)
		self._models = {
			'planner': self._planner,
			'executor': self._executor,
			'reasoner': self._reasoner,
		}

	@property
	def provider(self) -> str:
		return 'groq-router'

	@property
	def name(self) -> str:
		return 'groq-router'

	@overload
	async def ainvoke(
		self, messages: list[BaseMessage], output_format: None = None, **kwargs: Any
	) -> ChatInvokeCompletion[str]: ...

	@overload
	async def ainvoke(self, messages: list[BaseMessage], output_format: type[T], **kwargs: Any) -> ChatInvokeCompletion[T]: ...

	async def ainvoke(
		self, messages: list[BaseMessage], output_format: type[T] | None = None, **kwargs: Any
	) -> ChatInvokeCompletion[T] | ChatInvokeCompletion[str]:
		role = _classify_request(output_format, messages)
		model = self._models[role]

		logger.info(f'🔀 Routing to {role} ({model.model})')

		try:
			return await model.ainvoke(messages, output_format, **kwargs)
		except Exception as e:
			if role != 'reasoner':
				logger.warning(f'{role} ({model.model}) failed: {e}; falling back to reasoner ({self._reasoner.model})')
				return await self._reasoner.ainvoke(messages, output_format, **kwargs)
			raise
