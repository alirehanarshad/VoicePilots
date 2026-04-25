"""
OS Agent API Gateway — FastAPI wrapper for Open Interpreter.

Mirrors the Browser Agent's api_gateway.py architecture:
- POST /execute  → Run an OS-level task via Open Interpreter
- GET  /health   → Health check

Runs on port 8200 (Browser Agent runs on 8100).
"""

import asyncio
import logging
import os
import sys
import threading
from typing import Any, Dict, Optional

from fastapi import FastAPI
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add the os_agent directory to the path so interpreter can be imported
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from interpreter import OpenInterpreter

# Initialize FastAPI
app = FastAPI(
    title="OS Agent API Gateway",
    description="API interface for the OS Agent (Open Interpreter) — handles file operations, system commands, and code execution.",
    version="1.0.0",
)

# Standardize logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("os_agent_gateway")


class TaskRequest(BaseModel):
    task: str
    auto_run: bool = True
    max_turns: int = 10


class TaskResponse(BaseModel):
    success: bool
    output: Optional[str] = None
    code_output: Optional[str] = None
    errors: list = []
    task: str = ""


def _create_interpreter() -> OpenInterpreter:
    """
    Create a fresh OpenInterpreter instance configured for API usage.
    Uses Groq LLaMA model from environment.
    """
    interp = OpenInterpreter()

    # LLM Configuration — use Groq via LiteLLM
    groq_key = os.getenv("GROQ_API_KEY", "")
    model = os.getenv("MODEL", "llama-3.3-70b-versatile")

    interp.llm.model = f"groq/{model}"
    interp.llm.api_key = groq_key
    interp.llm.temperature = 0.0
    interp.llm.context_window = 8000
    interp.llm.max_tokens = 2000

    # Safety settings
    interp.auto_run = True  # Controlled by ActionHandler safety layer upstream
    interp.loop = True
    interp.max_output = 3000
    interp.conversation_history = False  # Stateless per request
    interp.disable_telemetry = True

    # Custom system message for API mode
    interp.custom_instructions = (
        "You are an OS automation agent. Execute the user's task efficiently. "
        "Use Python, shell commands, or PowerShell as appropriate for Windows. "
        "Be concise in your responses. When the task is complete, say exactly 'The task is done.' "
        "If you need information from the user, say exactly 'Please provide more information.'"
    )

    return interp


def _run_interpreter_sync(task: str, auto_run: bool = True, max_turns: int = 10) -> dict:
    """
    Run Open Interpreter synchronously in a thread.
    Returns a structured result dict.
    """
    interp = _create_interpreter()
    interp.auto_run = auto_run

    all_messages = []
    all_code_outputs = []
    errors = []

    try:
        # Chat returns the new messages generated
        result_messages = interp.chat(message=task, display=False, stream=False)

        if result_messages is None:
            result_messages = []

        for msg in result_messages:
            role = msg.get("role", "")
            msg_type = msg.get("type", "")
            content = msg.get("content", "")

            if role == "assistant" and msg_type == "message":
                all_messages.append(str(content))
            elif role == "computer" and msg_type == "console":
                fmt = msg.get("format", "")
                if fmt == "output" and content:
                    all_code_outputs.append(str(content))

        # Clean up
        interp.reset()

        combined_output = "\n".join(all_messages) if all_messages else "Task completed."
        combined_code_output = "\n".join(all_code_outputs) if all_code_outputs else None

        return {
            "success": True,
            "output": combined_output,
            "code_output": combined_code_output,
            "errors": errors,
            "task": task,
        }

    except Exception as e:
        logger.error(f"❌ Interpreter execution error: {e}")
        errors.append(str(e))

        try:
            interp.reset()
        except Exception:
            pass

        return {
            "success": False,
            "output": None,
            "code_output": None,
            "errors": errors,
            "task": task,
        }


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "os-agent"}


@app.post("/execute")
async def execute_task(request: TaskRequest):
    """
    Execute an OS-level task via Open Interpreter.
    Runs in a thread pool to avoid blocking the event loop.
    """
    logger.info(f"🚀 Received OS task: {request.task}")

    loop = asyncio.get_event_loop()

    try:
        # Run the blocking interpreter in a thread
        result = await loop.run_in_executor(
            None,
            _run_interpreter_sync,
            request.task,
            request.auto_run,
            request.max_turns,
        )

        if result["success"]:
            logger.info(f"✅ OS task completed: {request.task[:50]}...")
        else:
            logger.warning(f"⚠️ OS task failed: {result['errors']}")

        return result

    except Exception as e:
        logger.error(f"❌ Critical error in OS agent: {e}")
        return {
            "success": False,
            "output": None,
            "code_output": None,
            "errors": [str(e)],
            "task": request.task,
        }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8200)
