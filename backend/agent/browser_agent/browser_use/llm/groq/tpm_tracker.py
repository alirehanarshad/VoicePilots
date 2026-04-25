import logging
import time
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

# Groq free-tier TPM approximations
DEFAULT_TPM_LIMITS: dict[str, int] = {
	'llama-3.1-8b-instant': 6_000,
	'llama-3.3-70b-versatile': 12_000,
}

BACKOFF_THRESHOLD = 0.80  # route away at 80% capacity
THROTTLE_DURATION = 60.0  # seconds to mark a model as throttled after rate limit


@dataclass
class _UsageRecord:
	tokens: int
	timestamp: float


@dataclass
class TPMTracker:
	"""Sliding-window (60s) per-model token counter with preemptive backoff."""

	tpm_limits: dict[str, int] = field(default_factory=lambda: dict(DEFAULT_TPM_LIMITS))
	_window: float = 60.0
	_records: dict[str, list[_UsageRecord]] = field(default_factory=dict)
	_throttled_until: dict[str, float] = field(default_factory=dict)

	def _prune(self, model: str) -> None:
		cutoff = time.monotonic() - self._window
		records = self._records.get(model, [])
		self._records[model] = [r for r in records if r.timestamp > cutoff]

	def current_usage(self, model: str) -> int:
		self._prune(model)
		return sum(r.tokens for r in self._records.get(model, []))

	def can_afford(self, model: str, estimated_tokens: int) -> bool:
		"""Check if model has headroom (under backoff threshold)."""
		if self.is_throttled(model):
			return False
		limit = self.tpm_limits.get(model, 100_000)
		return (self.current_usage(model) + estimated_tokens) < limit * BACKOFF_THRESHOLD

	def record_usage(self, model: str, tokens: int) -> None:
		self._records.setdefault(model, []).append(_UsageRecord(tokens=tokens, timestamp=time.monotonic()))
		usage = self.current_usage(model)
		limit = self.tpm_limits.get(model, 100_000)
		logger.debug(f'TPM [{model}]: {usage}/{limit} tokens in window')

	def mark_throttled(self, model: str, duration: float = THROTTLE_DURATION) -> None:
		self._throttled_until[model] = time.monotonic() + duration
		logger.warning(f'TPM [{model}]: throttled for {duration:.0f}s')

	def is_throttled(self, model: str) -> bool:
		until = self._throttled_until.get(model, 0.0)
		return time.monotonic() < until
