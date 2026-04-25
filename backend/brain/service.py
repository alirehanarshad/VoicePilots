import win_fix
from brain.llm import LLMHandler
from brain.memory import MemoryHandler
from brain.actions import ActionHandler
from brain.router import IntentRouter
from brain.agent_router import AgentRouter
from brain.persistent_memory import persistent_memory
from brain.task_classifier import TaskActionClassifier

# Centralized singleton instances to avoid redundant initialization
llm = LLMHandler()
memory = MemoryHandler()
actions = ActionHandler()
from brain.mcp_client import mcp_client

from brain.browser_client import BrowserAgentClient
browser_manager = BrowserAgentClient()

from brain.os_agent_client import OsAgentClient
os_agent_manager = OsAgentClient()

agent_router = AgentRouter(
    browser_service=browser_manager,
    os_agent_service=os_agent_manager,
    mcp_client=mcp_client,
)

intent_router = IntentRouter(llm=llm, memory=memory, actions=actions)
pm = persistent_memory
task_classifier = TaskActionClassifier()
