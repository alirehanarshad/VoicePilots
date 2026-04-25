import win_fix  # type: ignore[import-not-found]
import asyncio
import logging
from typing import Any, Dict, List, Optional
# pyrefly: ignore  # missing-module-attribute
from fastapi import FastAPI, HTTPException  # type: ignore[import-not-found]
# pyrefly: ignore  # missing-module-attribute
from pydantic import BaseModel  # type: ignore[import-not-found]
# pyrefly: ignore  # missing-module-attribute
from dotenv import load_dotenv  # type: ignore[import-not-found]

import os
from browser_use import Agent, Browser  # type: ignore[import-not-found]
from browser_use.agent.views import AgentResult  # type: ignore[import-not-found]
from browser_use.llm.openai.chat import ChatOpenAI  # type: ignore[import-not-found]

# Load environment variables
load_dotenv()

MINIMAL_SYSTEM_PROMPT = """You are a browser automation agent. Respond ONLY with a valid JSON object.
ACTIONS: {"action_name": "navigate", "input": {"url": "..."}}, {"action_name": "click", "input": {"index": 123}}, {"action_name": "input", "input": {"index": 123, "text": "...", "clear": true}}, {"action_name": "done", "input": {}}
JSON FORMAT: {"current_state": {"thinking": "brief", "memory": "brief", "next_goal": "brief"}, "action": [{"action_name": "name", "input": {...}}]}
RULES:
1. No conversational filler. ONE ACTION per step.
2. Use 'clear': true to replace text.
3. If stuck, try a different element or navigate to URL.
4. STAY UNDER 8k TOKENS.
"""

# Initialize FastAPI
app = FastAPI(
    title="Browser Agent API Gateway",
    description="API interface for the specialized Browser Agent (Downstream Professional)",
    version="1.0.0"
)

# Standardize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api_gateway")

# Shared state
# Initialize SambaNova LLM for specialized browser tasks
llm = ChatOpenAI(
    model='Meta-Llama-3.1-8B-Instruct',
    api_key=os.getenv('SAMBANOVA_API_KEY'),
    base_url='https://api.sambanova.ai/v1'
)

class TaskRequest(BaseModel):
    task: str
    max_steps: int = 25
    api_mode: bool = True
    output_schema: Optional[Dict[str, Any]] = None

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "browser-agent"}

@app.post("/execute")
async def execute_task(request: TaskRequest):
    """
    Executes a specialized web task and returns a structured result.
@app.post("/run-task")
async def run_browser_task(request: TaskRequest):
    """
    Standardized Browser Agent Gateway.
    Fulfills the 'Pepper' persona for complex web navigation.
    """
    logger.info(f"🚀 Received task for Router architectural flow: {request.task}")

    browser = None
    try:
        # Strict instructions to avoid Pydantic validation errors (common with Llama)
        MINIMAL_SYSTEM_PROMPT = (
            "You are a web navigation agent. Output only valid JSON matching the provided schema. "
            "IMPORTANT: Do NOT include 'action_name' outside or inside the specific action models. "
            "Just output the specific action key (e.g. 'navigate', 'click')."
        )
        
        # Fresh browser per request — avoids stale CDP connections and tab close issues
        browser = Browser(
            headless=False,
            cross_origin_iframes=False,
            minimum_wait_page_load_time=0.3,
            wait_for_network_idle_page_load_time=0.5,
            wait_between_actions=0.2,
            keep_alive=False,
        )

        # Use native browser-use prompt for reliability with llama-3.1
        agent = Agent(
            task=request.task,
            llm=llm,
            browser=browser,
            flash_mode=True,
            use_vision=False,
            use_judge=False,
            # Aggressive pruning for SambaNova context window
            include_attributes=['type', 'placeholder', 'aria-label'],
            max_history_items=1,
            max_actions_per_step=1,
            max_failures=5,
            max_clickable_elements_length=2000,
            # DO NOT override system message, it breaks Pydantic models in browser-use
            extend_system_message=f"{MINIMAL_SYSTEM_PROMPT}\nUser Task: {request.task}.",
        )

        # Execute the task
        history = await agent.run(max_steps=request.max_steps)

        # Convert to standardized architectural result — handle None success
        result = history.to_api_result(request.task)
        result_dict = result.model_dump()
        if result_dict.get("success") is None:
            result_dict["success"] = False

        if result_dict["success"]:
            logger.info(f"✅ Task success: {result_dict.get('step_count', 0)} steps")
        else:
            logger.warning(f"⚠️ Task unsuccessful: {result_dict.get('errors', [])}")

        return result_dict

    except Exception as e:
        logger.error(f"❌ Critical error in architectural node: {str(e)}")
        return {
            "success": False,
            "extracted_content": None,
            "errors": [str(e)],
            "step_count": 0,
            "task": request.task,
        }
    finally:
        if browser:
            try:
                await browser.stop()
            except Exception:
                pass

if __name__ == "__main__":
    # pyrefly: ignore  # missing-module-attribute
    import uvicorn  # type: ignore[import-not-found]
    uvicorn.run(app, host="0.0.0.0", port=8100)
