import logging
from dataclasses import dataclass
from typing import Any, TypeVar, overload

from pydantic import BaseModel

from browser_use.llm.base import BaseChatModel, ChatInvokeCompletion
from browser_use.llm.groq.chat import ChatGroq
from browser_use.llm.messages import BaseMessage, SystemMessage

T = TypeVar('T', bound=BaseModel)
logger = logging.getLogger(__name__)

PLANNER_SYSTEM_PREFIX = 'You are a browser task planner. Be concise. Output only the next goal and plan updates.'


@dataclass
class GroqPlanner:
	"""Thin wrapper around ChatGroq for planning calls with a token-efficient prompt."""

	chat: ChatGroq

	@property
	def model(self) -> str:
		return self.chat.model

	def _inject_prefix(self, messages: list[BaseMessage]) -> list[BaseMessage]:
		if messages and isinstance(messages[0], SystemMessage):
			existing_content = messages[0]['content'] if 'content' in messages[0] else ''  # type: ignore[operator]
			# pyrefly: ignore  # unexpected-keyword
			patched = SystemMessage(content=PLANNER_SYSTEM_PREFIX + '\n\n' + str(existing_content or ''))
			return [patched, *messages[1:]]
		return [SystemMessage(content=PLANNER_SYSTEM_PREFIX), *messages]

	@overload
	async def ainvoke(
		self, messages: list[BaseMessage], output_format: None = None, **kwargs: Any
	) -> ChatInvokeCompletion[str]: ...

	@overload
	async def ainvoke(self, messages: list[BaseMessage], output_format: type[T], **kwargs: Any) -> ChatInvokeCompletion[T]: ...

	async def ainvoke(
		self, messages: list[BaseMessage], output_format: type[T] | None = None, **kwargs: Any
	) -> ChatInvokeCompletion[T] | ChatInvokeCompletion[str]:
		patched = self._inject_prefix(messages)
		return await self.chat.ainvoke(patched, output_format, **kwargs)
