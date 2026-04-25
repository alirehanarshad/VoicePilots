"""
Action Handler — orchestrates user-requested actions.

From the architecture diagram:
    Action → Decision → MCP (future) → Task Performed
    Action → Needs Approval? → User Approval API → Yes/No

Currently returns descriptive responses about actions.
MCP tool execution will be wired in when you build that module.
"""


class ActionHandler:
    """
    Handles action requests parsed by the LLM.
    
    This is the bridge between the Brain and the MCP executor.
    For now, it returns status messages. When MCP is ready,
    actual tool calls will be routed through here.
    """

    def __init__(self):
        from brain.mcp_client import mcp_client
        self.mcp = mcp_client

    async def handle(self, action_data: dict, session_id: str = "default") -> dict:
        """
        Process a parsed action with safety filtering and then route it.
        """
        from brain.service import llm, agent_router # Local import to avoid circular dependency
        
        action_type = action_data.get("action_type", "unknown")
        description = action_data.get("action_description", "")
        
        # ─── STEP 1: KEYWORD-BASED GUARDRAIL ─── 
        high_risk_keywords = ["delete", "remove", "wipe", "format", "reset", "buy", "purchase", "install", "exec", "shutdown", "kill", "terminate"]
        is_high_risk = any(kw in description.lower() for kw in high_risk_keywords)
        
        # Browser safety override: navigation and searches on public engines are generally safe
        if action_type in ["playwright_navigate", "playwright_google_search", "playwright_search_amazon", "playwright_search_youtube", "google_search", "amazon_search", "search_youtube"]:
            is_high_risk = False
        
        # ─── STEP 2: LLM-BASED ACTION FILTER (Llama-3 70B) ───
        print(f"  [Actions] Running LLM Action Filter for: \"{description}\"")
        safety_eval = await llm.filter_action(action_data)
        safety_status = safety_eval.get("safety_status", "DANGEROUS")
        reasoning = safety_eval.get("reasoning", "Unknown safety status")
        
        print(f"  [Actions] Safety Status: {safety_status} — Reason: {reasoning}")
        
        # Force approval if it's high risk OR the LLM says it's dangerous, UNLESS already approved
        needs_approval = action_data.get("requires_approval", True)
        if (safety_status == "DANGEROUS" or is_high_risk) and needs_approval:
            return {
                "status": "pending_approval",
                "message": f"{reasoning} Authorization required.",
                "action_type": action_type,
                "is_risky": True,
                "safety_reason": reasoning
            }

        # ─── STEP 3: ROUTE AND EXECUTE ───
        print(f"  [Actions] Routing action to AgentRouter: {action_type}")
        return await agent_router.route(action_data, session_id=session_id)

