import httpx
import logging

logger = logging.getLogger(__name__)
BROWSER_AGENT_URL = "http://localhost:8100"


class BrowserAgentClient:
    async def execute_task(self, task: str) -> dict:
        try:
            async with httpx.AsyncClient(timeout=300.0) as client:
                resp = await client.post(f"{BROWSER_AGENT_URL}/execute", json={"task": task})
                resp.raise_for_status()
                return resp.json()
        except Exception as e:
            logger.error(f"Browser agent HTTP error: {e}")
            return {"success": False, "errors": [str(e)], "extracted_content": None}
