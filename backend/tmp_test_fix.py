
import asyncio
import os
import sys
from unittest.mock import AsyncMock, patch

# Add backend to path
sys.path.append(r"c:\Users\ALI REHAN ARSHAD\Desktop\backend")

async def test_search():
    user_message = "Hello, go to Amazon and search for the cheapest 16 GB RAM from Samsung."
    
    print(f"Testing message: {user_message}")
    
    # Mock the LLM to avoid API key issues
    mock_llm = AsyncMock()
    mock_llm.classify_intent.return_return_value = "action"
    mock_llm.parse_action.return_value = {
        "action_type": "playwright_search_amazon",
        "action_description": "Search Amazon for cheapest 16 GB RAM Samsung",
        "arguments": {"query": "16 GB RAM Samsung"},
        "requires_approval": True
    }
    mock_llm.filter_action.return_value = {
        "safety_status": "SAFE",
        "reasoning": "Standard browser search on Amazon is safe."
    }

    # We need to patch the llm and task_classifier in brain.service and brain.actions
    # But it's easier to just patch where they are used.
    
    with patch('brain.service.llm', mock_llm), \
         patch('brain.actions.llm', mock_llm), \
         patch('brain.mcp_client.mcp_client.execute', AsyncMock(return_value="SUCCESS")):
        
        from brain.service import intent_router
        from brain.guardrails import TASKS_DIR

        # Check current tasks
        before_tasks = set(os.listdir(TASKS_DIR))
        
        # Process through router
        result = await intent_router.process(user_message)
        
        print("\nResult:")
        print(f"Intent: {result.get('intent')}")
        print(f"Output Type: {result.get('output_type')}")
        print(f"Task File: {result.get('task_file')}")
        
        # Check tasks again
        after_tasks = set(os.listdir(TASKS_DIR))
        new_tasks = after_tasks - before_tasks
        
        if new_tasks:
            print(f"\nFAILURE: New task files created: {new_tasks}")
        else:
            print("\nSUCCESS: No new task files created.")
            
        if result.get('output_type') == 'response':
            print("SUCCESS: Output classified as 'response' (direct execution).")
        else:
            print(f"FAILURE: Output classified as '{result.get('output_type')}'.")

if __name__ == "__main__":
    asyncio.run(test_search())
