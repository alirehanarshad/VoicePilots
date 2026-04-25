"""
Agent Router — Optimized 3-way routing between Browser Agent, OS Agent, and Local (MCP).

Routing Decision Matrix:
┌─────────────────────────┬──────────────────┐
│ Task Type               │ Routed To        │
├─────────────────────────┼──────────────────┤
│ Web search, browsing    │ Browser Agent    │
│ YouTube, Amazon         │ Browser Agent    │
│ Open apps, system cmds  │ OS Agent         │
│ File create/edit/delete │ OS Agent         │
│ Run code/scripts        │ OS Agent         │
│ Communication, schedule │ MCP (save/queue) │
│ Unknown / fallback      │ MCP (save/queue) │
└─────────────────────────┴──────────────────┘
"""
import logging

logger = logging.getLogger("agent_router")


class AgentRouter:
    """
    Routes actions to the appropriate execution engine:
    - Browser Agent: For tasks requiring web interaction.
    - OS Agent: For tasks requiring local OS / file / code interaction.
    - Local (MCP): For tasks that should be saved/queued for later.
    """

    # ── Action type mappings ──

    BROWSER_ACTION_TYPES = {
        "browser_task",
        "web_task",
        "playwright_navigate",
        "playwright_google_search",
        "playwright_search_amazon",
        "playwright_search_youtube",
        "google_search",
        "amazon_search",
        "search_youtube",
    }

    OS_AGENT_ACTION_TYPES = {
        "file_operation",
        "system_command",
        "system_control",
        "coding",
        "device_control",
    }

    # ── Keyword heuristics ──

    BROWSER_KEYWORDS = [
        "search on", "search for", "search google", "search amazon", "search youtube",
        "open website", "go to", "browse", "navigate to",
        "find on amazon", "find on google", "look up online",
        "play on youtube", "watch on youtube",
        "open youtube", "open google", "open amazon",
        "web search", "internet search",
        "google it", "look it up",
    ]

    OS_AGENT_KEYWORDS = [
        "open notepad", "open calculator", "open file", "open folder",
        "open app", "open application", "launch",
        "create a file", "create file", "make a file", "new file",
        "create a folder", "create folder", "make a folder", "new folder",
        "delete file", "delete folder", "remove file", "remove folder",
        "move file", "copy file", "rename file",
        "run python", "run script", "run code", "execute code", "execute script",
        "compile", "run command", "run cmd", "run powershell",
        "install", "pip install", "npm install",
        "shutdown", "restart", "log off",
        "take a screenshot", "screenshot",
        "list files", "show files", "show directory",
        "open terminal", "open cmd", "open powershell",
        "open vs code", "open vscode", "open chrome", "open firefox",
        "open excel", "open word", "open powerpoint",
        "write code", "write a script", "write python",
        "read file", "show file content", "cat file",
        "check disk", "check cpu", "check memory", "system info",
        "wifi", "bluetooth", "volume", "brightness",
    ]

    def __init__(self, browser_service, os_agent_service, mcp_client):
        self.browser_service = browser_service
        self.os_agent_service = os_agent_service
        self.mcp = mcp_client

    async def route(self, action_data: dict, session_id: str = "default") -> dict:
        """
        Routes the action based on type, category, keywords, and execution target.
        
        Priority: Grand Router's Execution_Target > Action Type > Keyword Heuristics > MCP fallback
        """
        action_type = action_data.get("action_type", "unknown")
        description = action_data.get("action_description", "")
        category = action_data.get("category") or action_data.get("Category", "")
        execution_target = action_data.get("execution_target") or action_data.get("Execution_Target", "")
        desc_lower = description.lower()

        # ── PRIORITY 1: Explicit execution target from Grand Router ──
        if execution_target:
            target = execution_target.lower().strip()
            if target == "browser":
                logger.info(f"  [AgentRouter] Grand Router → BROWSER: {description[:60]}")
                return await self._execute_browser(action_data, session_id)
            elif target == "os_agent":
                logger.info(f"  [AgentRouter] Grand Router → OS AGENT: {description[:60]}")
                return await self._execute_os_agent(action_data, session_id)
            elif target == "local":
                logger.info(f"  [AgentRouter] Grand Router → LOCAL (MCP): {description[:60]}")
                return await self._execute_mcp(action_data, session_id)

        # ── PRIORITY 2: Action type classification ──
        if action_type in self.BROWSER_ACTION_TYPES:
            logger.info(f"  [AgentRouter] Action type → BROWSER: {description[:60]}")
            return await self._execute_browser(action_data, session_id)

        if action_type in self.OS_AGENT_ACTION_TYPES:
            logger.info(f"  [AgentRouter] Action type → OS AGENT: {description[:60]}")
            return await self._execute_os_agent(action_data, session_id)

        # ── PRIORITY 3: Category from Grand Router ──
        if category:
            cat_lower = category.lower().strip()
            if cat_lower == "web_task":
                logger.info(f"  [AgentRouter] Category → BROWSER: {description[:60]}")
                return await self._execute_browser(action_data, session_id)
            elif cat_lower in ("system_control", "file_operation", "coding", "device_control"):
                logger.info(f"  [AgentRouter] Category → OS AGENT: {description[:60]}")
                return await self._execute_os_agent(action_data, session_id)

        # ── PRIORITY 4: Keyword heuristics ──
        if any(kw in desc_lower for kw in self.BROWSER_KEYWORDS):
            logger.info(f"  [AgentRouter] Keywords → BROWSER: {description[:60]}")
            return await self._execute_browser(action_data, session_id)

        if any(kw in desc_lower for kw in self.OS_AGENT_KEYWORDS):
            logger.info(f"  [AgentRouter] Keywords → OS AGENT: {description[:60]}")
            return await self._execute_os_agent(action_data, session_id)

        # ── FALLBACK: MCP (save/queue) ──
        logger.info(f"  [AgentRouter] Fallback → LOCAL (MCP): {description[:60]}")
        return await self._execute_mcp(action_data, session_id)

    # ── Execution engines ──────────────────────────────

    async def _execute_browser(self, action_data: dict, session_id: str) -> dict:
        """Execute task via the Browser Agent (port 8100)."""
        try:
            task = action_data.get("arguments", {}).get("task") or action_data.get("action_description")
            result = await self.browser_service.execute_task(task)

            return {
                "status": "completed" if result.get("success") else "failed",
                "message": result.get("extracted_content") or result.get("output") or ("Task completed" if result.get("success") else "Task failed"),
                "action_type": action_data.get("action_type"),
                "agent": "browser",
                "result": result,
            }
        except Exception as e:
            logger.error(f"  [AgentRouter] Browser Execution Error: {e}")
            return {
                "status": "failed",
                "message": f"Browser task failed: {str(e)}",
                "action_type": action_data.get("action_type"),
                "agent": "browser",
            }

    async def _execute_os_agent(self, action_data: dict, session_id: str) -> dict:
        """Execute task via the OS Agent (port 8200)."""
        try:
            task = action_data.get("arguments", {}).get("task") or action_data.get("action_description")
            result = await self.os_agent_service.execute_task(task)

            output_msg = result.get("output") or result.get("code_output") or ""
            success = result.get("success", False)

            return {
                "status": "completed" if success else "failed",
                "message": output_msg if output_msg else ("OS task completed" if success else "OS task failed"),
                "action_type": action_data.get("action_type"),
                "agent": "os_agent",
                "result": result,
            }
        except Exception as e:
            logger.error(f"  [AgentRouter] OS Agent Execution Error: {e}")
            return {
                "status": "failed",
                "message": f"OS task failed: {str(e)}",
                "action_type": action_data.get("action_type"),
                "agent": "os_agent",
            }

    async def _execute_mcp(self, action_data: dict, session_id: str) -> dict:
        """
        Routes the action to the Local Agent (MCP).
        Saves the task to brain/tasks/ rather than executing immediately.
        """
        action_type = action_data.get("action_type")
        description = action_data.get("action_description", "")

        logger.info(f"  [AgentRouter] Preparing to SAVE local task: {description[:60]}")

        return {
            "status": "pending_approval",
            "message": f"Local task '{action_type}' has been queued and saved.",
            "action_type": action_type,
            "action_description": description,
            "arguments": action_data.get("arguments", {}),
            "agent": "mcp",
        }
