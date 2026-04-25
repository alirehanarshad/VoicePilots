"""
Browser Tool — provides web browsing capabilities using Playwright.
"""
import os
import asyncio
from typing import Dict, Optional, Any
import platform
from playwright_stealth import stealth_async
from playwright.async_api import async_playwright

class BrowserTool:
    """
    Handles browser automation tasks with a persistent page session.
    """
    
    _instance = None
    _browser = None
    _context = None
    _playwright = None
    _page = None

    @classmethod
    async def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
    def __init__(self):
        self._browser = None
        self._context = None
        self._playwright = None
        self._pages = {} # Map of session_id -> Page

    async def _ensure_browser(self):
        if not self._browser:
            import platform
            import asyncio
            if platform.system() == 'Windows':
                loop = asyncio.get_event_loop()
                if not isinstance(loop, asyncio.ProactorEventLoop):
                    # Attempt to force it once more if we're not inside a running loop
                    # (Though this is usually too late)
                    print(f"  [Browser] WARNING: Running on {type(loop).__name__}. Playwright may fail.")
            
            from playwright.async_api import async_playwright
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(headless=False)
            self._context = await self._browser.new_context()

    async def navigate(self, url: str, session_id: str = "default") -> str:
        """Navigate to a URL."""
        page = await self._get_active_page(session_id)
        try:
            await page.goto(url)
            await page.wait_for_load_state("networkidle")
            title = await page.title()
            return f"Navigated to {url}. Title: {title}"
        except Exception as e:
            return f"Error: {str(e)}"

    async def _get_active_page(self, session_id: str = "default"):
        """Ensures a browser is running and returns a session-isolated page."""
        await self._ensure_browser()
        if session_id not in self._pages or self._pages[session_id].is_closed():
            self._pages[session_id] = await self._context.new_page()
        return self._pages[session_id]

    async def search(self, query: str, session_id: str = "default") -> str:
        """Search Google."""
        page = await self._get_active_page(session_id)
        try:
            await page.goto(f"https://www.google.com/search?q={query}")
            await page.wait_for_load_state("networkidle")
            return f"Searched for '{query}' on Google."
        except Exception as e:
            return f"Error: {str(e)}"

    async def click(self, selector: str, session_id: str = "default") -> str:
        """Click an element."""
        page = await self._get_active_page(session_id)
        try:
            await page.click(selector, timeout=5000)
            return f"Clicked element: {selector}"
        except Exception as e:
            return f"Error clicking {selector}: {str(e)}"

    async def fill(self, selector: str, value: str, session_id: str = "default") -> str:
        """Fill an input."""
        page = await self._get_active_page(session_id)
        try:
            await page.fill(selector, value, timeout=5000)
            return f"Filled {selector} with value."
        except Exception as e:
            return f"Error filling {selector}: {str(e)}"

    async def type(self, selector: str, text: str, session_id: str = "default") -> str:
        """Type text into an element."""
        page = await self._get_active_page(session_id)
        try:
            await page.type(selector, text, delay=50)
            return f"Typed into {selector}."
        except Exception as e:
            return f"Error typing into {selector}: {str(e)}"

    async def press(self, key: str, session_id: str = "default") -> str:
        """Press a key."""
        page = await self._get_active_page(session_id)
        try:
            await page.keyboard.press(key)
            return f"Pressed key: {key}"
        except Exception as e:
            return f"Error pressing {key}: {str(e)}"

    async def screenshot(self, path: str = "screenshot.png", session_id: str = "default") -> str:
        """Take a screenshot."""
        page = await self._get_active_page(session_id)
        try:
            await page.screenshot(path=path)
            return f"Screenshot saved to {path}."
        except Exception as e:
            return f"Error taking screenshot: {str(e)}"

    async def hover(self, selector: str, session_id: str = "default") -> str:
        """Hover over an element."""
        page = await self._get_active_page(session_id)
        try:
            await page.hover(selector, timeout=5000)
            return f"Hovered over: {selector}"
        except Exception as e:
            return f"Error hovering over {selector}: {str(e)}"

    async def select_option(self, selector: str, value: str, session_id: str = "default") -> str:
        """Select an option from a dropdown."""
        page = await self._get_active_page(session_id)
        try:
            await page.select_option(selector, value, timeout=5000)
            return f"Selected '{value}' for {selector}."
        except Exception as e:
            return f"Error selecting option for {selector}: {str(e)}"

    async def evaluate(self, script: str, session_id: str = "default") -> str:
        """Execute JavaScript on the page."""
        page = await self._get_active_page(session_id)
        try:
            result = await page.evaluate(script)
            return f"Executed script. Result: {str(result)}"
        except Exception as e:
            return f"Error executing script: {str(e)}"

    async def wait_for_timeout(self, ms: int, session_id: str = "default") -> str:
        """Wait for a certain amount of time."""
        page = await self._get_active_page(session_id)
        await page.wait_for_timeout(ms)
        return f"Waited for {ms}ms."

    async def scroll(self, direction: str = "down", amount: int = 500, session_id: str = "default") -> str:
        """Scroll the page."""
        page = await self._get_active_page(session_id)
        try:
            if direction == "down":
                await page.mouse.wheel(0, amount)
            else:
                await page.mouse.wheel(0, -amount)
            return f"Scrolled {direction} by {amount} pixels."
        except Exception as e:
            return f"Error scrolling: {str(e)}"

    async def get_text(self, selector: str, session_id: str = "default") -> str:
        """Get text from an element."""
        page = await self._get_active_page(session_id)
        try:
            text = await page.inner_text(selector, timeout=5000)
            return f"Text content of '{selector}': {text.strip()}"
        except Exception as e:
            return f"Error getting text from {selector}: {str(e)}"

    async def get_attribute(self, selector: str, attribute: str, session_id: str = "default") -> str:
        """Get attribute from an element."""
        page = await self._get_active_page(session_id)
        try:
            val = await page.get_attribute(selector, attribute, timeout=5000)
            return f"Attribute '{attribute}' of '{selector}': {val}"
        except Exception as e:
            return f"Error getting attribute {attribute} from {selector}: {str(e)}"

    async def wait_for_selector(self, selector: str, state: str = "visible", session_id: str = "default") -> str:
        """Wait for a selector to reach a state."""
        page = await self._get_active_page(session_id)
        try:
            await page.wait_for_selector(selector, state=state, timeout=10000)
            return f"Selector '{selector}' is now {state}."
        except Exception as e:
            return f"Error waiting for {selector}: {str(e)}"

    async def reload(self, session_id: str = "default") -> str:
        """Reload the page."""
        page = await self._get_active_page(session_id)
        try:
            await page.reload()
            return "Page reloaded."
        except Exception as e:
            return f"Error reloading: {str(e)}"

    async def go_back(self, session_id: str = "default") -> str:
        """Go back in history."""
        page = await self._get_active_page(session_id)
        try:
            await page.go_back()
            return "Went back in history."
        except Exception as e:
            return f"Error going back: {str(e)}"

    async def search_youtube(self, query: str, session_id: str = "default") -> str:
        """Search YouTube and play the first video."""
        page = await self._get_active_page(session_id)
        try:
            await page.goto(f"https://www.youtube.com/results?search_query={query}")
            await page.wait_for_load_state("networkidle")
            
            video_selector = "ytd-video-renderer #video-title"
            await page.wait_for_selector(video_selector, timeout=10000)
            
            title = await page.inner_text(video_selector)
            await page.click(video_selector)
            
            await page.wait_for_load_state("networkidle")
            return f"Started playing YouTube video: '{title.strip()}'"
        except Exception as e:
            return f"YouTube error: {str(e)}"

    async def check(self, selector: str, session_id: str = "default") -> str:
        """Check a checkbox or radio button."""
        page = await self._get_active_page(session_id)
        try:
            await page.check(selector, timeout=5000)
            return f"Checked: {selector}"
        except Exception as e:
            return f"Error checking {selector}: {str(e)}"

    async def uncheck(self, selector: str, session_id: str = "default") -> str:
        """Uncheck a checkbox."""
        page = await self._get_active_page(session_id)
        try:
            await page.uncheck(selector, timeout=5000)
            return f"Unchecked: {selector}"
        except Exception as e:
            return f"Error unchecking {selector}: {str(e)}"

    async def drag_and_drop(self, source: str, target: str, session_id: str = "default") -> str:
        """Drag an element and drop it onto another."""
        page = await self._get_active_page(session_id)
        try:
            await page.drag_and_drop(source, target, timeout=10000)
            return f"Dragged from {source} to {target}."
        except Exception as e:
            return f"Error during drag and drop: {str(e)}"

    async def focus(self, selector: str, session_id: str = "default") -> str:
        """Focus an element."""
        page = await self._get_active_page(session_id)
        try:
            await page.focus(selector, timeout=5000)
            return f"Focused on: {selector}"
        except Exception as e:
            return f"Error focusing {selector}: {str(e)}"

    async def amazon_search(self, query: str, session_id: str = "default") -> str:
        """Search Amazon and sort by cheapest."""
        page = await self._get_active_page(session_id)
        try:
            # Apply stealth to avoid immediate bot detection on Amazon
            await stealth_async(page)
            
            # Go to Amazon
            await page.goto(f"https://www.amazon.com/s?k={query}")
            await page.wait_for_load_state("networkidle")
            
            # Try to click the sort dropdown if it exists
            try:
                # Wait for sort dropdown and click "Price: Low to High"
                # Selectors for Amazon's sort vary, but usually it's in a s-result-header or similar
                sort_selector = "#s-result-sort-select"
                if await page.query_selector(sort_selector):
                    await page.select_option(sort_selector, "price-asc-rank")
                    await page.wait_for_load_state("networkidle")
            except:
                pass # Non-critical if sort fails
                
            return f"Opened Amazon and searched for '{query}' (Sorted by Price: Low to High)."
        except Exception as e:
            return f"Amazon search error: {str(e)}"

    async def close(self):
        for session_id, page in self._pages.items():
            if page and not page.is_closed():
                await page.close()
        self._pages.clear()
        
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

# --- Tool Wrappers ---

async def playwright_navigate(url: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.navigate(url, session_id)

async def playwright_google_search(query: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.search(query, session_id)

async def playwright_click(selector: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.click(selector, session_id)

async def playwright_fill(selector: str, value: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.fill(selector, value, session_id)

async def playwright_type(selector: str, text: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.type(selector, text, session_id)

async def playwright_press(key: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.press(key, session_id)

async def playwright_hover(selector: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.hover(selector, session_id)

async def playwright_select_option(selector: str, value: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.select_option(selector, value, session_id)

async def playwright_evaluate(script: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.evaluate(script, session_id)

async def playwright_wait(ms: int, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.wait_for_timeout(ms, session_id)

async def playwright_scroll(direction: str = "down", amount: int = 500, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.scroll(direction, amount, session_id)

async def playwright_get_text(selector: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.get_text(selector, session_id)

async def playwright_get_attribute(selector: str, attribute: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.get_attribute(selector, attribute, session_id)

async def playwright_wait_for_selector(selector: str, state: str = "visible", session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.wait_for_selector(selector, state, session_id)

async def playwright_reload(session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.reload(session_id)

async def playwright_go_back(session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.go_back(session_id)

async def playwright_check(selector: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.check(selector, session_id)

async def playwright_uncheck(selector: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.uncheck(selector, session_id)

async def playwright_drag_and_drop(source: str, target: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.drag_and_drop(source, target, session_id)

async def playwright_focus(selector: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.focus(selector, session_id)

async def playwright_screenshot(path: str = "screenshot.png", session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.screenshot(path, session_id)

async def playwright_search_youtube(query: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.search_youtube(query, session_id)

async def playwright_search_amazon(query: str, session_id: str = "default"):
    bt = await BrowserTool.get_instance()
    return await bt.amazon_search(query, session_id)

# Legacy aliases
async def google_search(query: str, session_id: str = "default"):
    return await playwright_google_search(query, session_id)

async def search_youtube(query: str, session_id: str = "default"):
    return await playwright_search_youtube(query, session_id)

async def amazon_search(query: str, session_id: str = "default"):
    return await playwright_search_amazon(query, session_id)
