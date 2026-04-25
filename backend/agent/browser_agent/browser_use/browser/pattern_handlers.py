"""Common pattern auto-handlers for ads, cookie banners, and login walls.

These run before each step to auto-dismiss known UI annoyances so the agent
doesn't waste steps on them.
"""

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
	from browser_use.browser.session import BrowserSession

logger = logging.getLogger(__name__)

# CSS selectors for common patterns, grouped by category
YOUTUBE_AD_SELECTORS = [
	'.ytp-ad-skip-button',
	'.ytp-ad-skip-button-modern',
	'button.ytp-skip-ad-button',
	'button[class*="skip"]',
	'.ytp-ad-overlay-close-button',
]

COOKIE_BANNER_SELECTORS = [
	'#onetrust-accept-btn-handler',
	'.cookie-accept',
	'[data-testid="cookie-accept"]',
	'button[id*="cookie-accept"]',
	'button[id*="accept-cookies"]',
	'button[class*="cookie-accept"]',
	'button[class*="accept-cookie"]',
	'#CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll',
	'.cc-accept',
	'.cc-btn.cc-dismiss',
	'[data-cookiebanner="accept_button"]',
	'button[aria-label="Accept cookies"]',
	'button[aria-label="Accept all cookies"]',
	'button[aria-label="Accept all"]',
]

LOGIN_WALL_SELECTORS = [
	# YouTube sign-in dismissal
	'button[aria-label="No thanks"]',
	'button[aria-label="Dismiss"]',
	'tp-yt-paper-dialog #dismiss-button',
	'.style-scope.ytd-popup-container #dismiss-button',
	# Generic dismissal
	'button[aria-label="Close"]',
	'button[aria-label="Skip"]',
]


class CommonPatternHandler:
	"""Detects and auto-handles common UI patterns like ads, cookie banners, etc."""

	def __init__(self, browser_session: 'BrowserSession'):
		self.browser_session = browser_session

	async def detect_and_handle(self) -> list[str]:
		"""Run all pattern handlers. Returns list of descriptions of actions taken."""
		handled: list[str] = []

		try:
			result = await self._handle_selectors(YOUTUBE_AD_SELECTORS, 'YouTube ad skip button')
			if result:
				handled.append(result)
		except Exception as e:
			logger.debug(f'Pattern handler (YouTube ads) error: {e}')

		try:
			result = await self._handle_selectors(COOKIE_BANNER_SELECTORS, 'cookie banner')
			if result:
				handled.append(result)
		except Exception as e:
			logger.debug(f'Pattern handler (cookie banners) error: {e}')

		try:
			result = await self._handle_selectors(LOGIN_WALL_SELECTORS, 'login/popup wall')
			if result:
				handled.append(result)
		except Exception as e:
			logger.debug(f'Pattern handler (login walls) error: {e}')

		return handled

	async def _handle_selectors(self, selectors: list[str], description: str) -> str | None:
		"""Try to click the first matching selector. Returns description if handled."""
		if not self.browser_session.is_cdp_connected:
			return None

		# Build a JS snippet that tries each selector and clicks the first visible one
		selectors_js = ', '.join(f'"{s}"' for s in selectors)
		js = f"""
		(() => {{
			const selectors = [{selectors_js}];
			for (const sel of selectors) {{
				const el = document.querySelector(sel);
				if (el && el.offsetParent !== null) {{
					el.click();
					return sel;
				}}
			}}
			return null;
		}})()
		"""

		try:
			session_id = self.browser_session.agent_focus_session_id
			if not session_id:
				return None

			result = await self.browser_session._cdp_client_root.send.Runtime.evaluate(
				params={
					'expression': js,
					'returnByValue': True,
				},
				session_id=session_id,
			)

			# Check if a selector was matched and clicked
			if result and hasattr(result, 'result') and result.result:
				value = getattr(result.result, 'value', None)
				if value:
					msg = f'Auto-handled {description} (clicked: {value})'
					logger.info(f'🤖 {msg}')
					return msg
		except Exception as e:
			logger.debug(f'Pattern handler JS execution error for {description}: {e}')

		return None
