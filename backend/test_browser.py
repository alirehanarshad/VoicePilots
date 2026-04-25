import asyncio
import os
import sys

# Add the project root to sys.path
sys.path.append(os.getcwd())

from brain.mcp.tools.browser import BrowserTool, playwright_navigate, playwright_google_search, playwright_search_youtube
from brain.mcp_client import mcp_client

async def test_browser_tools():
    print("\n--- Testing BrowserTool Directly ---")
    
    print("\nTesting playwright_navigate to example.com...")
    result = await playwright_navigate("https://example.com")
    print(f"Result: {result}")

    print("\nTesting playwright_google_search for 'playwright'...")
    result = await playwright_google_search("playwright")
    print(f"Result: {result}")

    print("\nTesting playwright_search_youtube for 'MrBeast'...")
    # This now searches AND clicks/plays
    result = await playwright_search_youtube("MrBeast")
    print(f"Result: {result}")

    print("\n--- Testing via MCPClient ---")
    print("Executing playwright_google_search via MCPClient...")
    result = await mcp_client.execute("playwright_google_search", {"query": "python"})
    print(f"Result: {result}")

    print("\nVerification Complete.")

if __name__ == "__main__":
    asyncio.run(test_browser_tools())
