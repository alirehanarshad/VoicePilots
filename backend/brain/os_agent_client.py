"""
OS Agent HTTP Client — communicates with the OS Agent gateway (port 8200).

Mirrors the BrowserAgentClient pattern for architectural consistency.
"""

import httpx
import logging

logger = logging.getLogger(__name__)

OS_AGENT_URL = "http://localhost:8200"


class OsAgentClient:
    """
    HTTP client for the OS Agent (Open Interpreter) gateway.
    Sends tasks like file operations, system commands, and code execution.
    """

    async def execute_task(self, task: str, auto_run: bool = True) -> dict:
        """
        Execute a task on the OS Agent.
        
        Args:
            task: Natural language description of the OS task.
            auto_run: Whether to auto-approve code execution.
            
        Returns:
            dict with keys: success, output, code_output, errors
        """
        try:
            async with httpx.AsyncClient(timeout=600.0) as client:
                resp = await client.post(
                    f"{OS_AGENT_URL}/execute",
                    json={"task": task, "auto_run": auto_run},
                )
                resp.raise_for_status()
                return resp.json()
        except httpx.TimeoutException:
            logger.error(f"OS Agent timeout for task: {task[:50]}...")
            return {
                "success": False,
                "output": None,
                "code_output": None,
                "errors": ["OS Agent request timed out (600s limit)."],
            }
        except Exception as e:
            logger.error(f"OS Agent HTTP error: {e}")
            return {
                "success": False,
                "output": None,
                "code_output": None,
                "errors": [str(e)],
            }

    async def health_check(self) -> bool:
        """Check if the OS Agent gateway is running."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{OS_AGENT_URL}/health")
                return resp.status_code == 200
        except Exception:
            return False
