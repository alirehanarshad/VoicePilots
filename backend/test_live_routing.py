import asyncio
import os
import sys
from dotenv import load_dotenv

# Load env vars from backend root
load_dotenv()

# Add backend to path for imports
backend_dir = os.getcwd()
sys.path.append(backend_dir)

async def test_real_routing():
    print("--- LIVE REAl-WORLD ROUTING TEST ---")
    
    from brain.service import intent_router
    
    # Simulate the user asking for YouTube search
    user_task = "Pepper, go to YouTube and search for MrBeast"
    print(f"Testing Task: {user_task}")
    
    # Process through the real intent router
    result = await intent_router.process(
        user_message=user_task,
        session_id="test_session",
        pilot_name="Pepper"
    )
    
    print("\n--- TEST RESULT ---")
    print(f"Intent detected: {result.get('intent')}")
    print(f"Output Type: {result.get('output_type')}")
    print(f"Response: {result.get('response')}")
    
    if result.get('output_type') == 'response' and result.get('intent') == 'action':
        print("\nSUCCESS: Task was routed to Browser Agent and executed.")
    else:
        print("\nFAILURE: Task routing or execution failed.")

if __name__ == "__main__":
    asyncio.run(test_real_routing())
