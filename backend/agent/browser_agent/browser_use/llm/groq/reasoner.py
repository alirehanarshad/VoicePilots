import logging
from dataclasses import dataclass
from typing import Any, TypeVar, overload

from pydantic import BaseModel

from browser_use.llm.base import BaseChatModel, ChatInvokeCompletion
from browser_use.llm.groq.chat import ChatGroq
from browser_use.llm.messages import BaseMessage

T = TypeVar('T', bound=BaseModel)
logger = logging.getLogger(__name__)


@dataclass
class GroqReasoner:
	"""Thin wrapper around ChatGroq for complex reasoning — no prompt restriction (full capability)."""

	chat: ChatGroq

	@property
	def model(self) -> str:
		return self.chat.model

	@overload
	async def ainvoke(
		self, messages: list[BaseMessage], output_format: None = None, **kwargs: Any
	) -> ChatInvokeCompletion[str]: ...

	@overload
	async def ainvoke(self, messages: list[BaseMessage], output_format: type[T], **kwargs: Any) -> ChatInvokeCompletion[T]: ...

	async def ainvoke(
		self, messages: list[BaseMessage], output_format: type[T] | None = None, **kwargs: Any
	) -> ChatInvokeCompletion[T] | ChatInvokeCompletion[str]:
		return await self.chat.ainvoke(messages, output_format, **kwargs)
