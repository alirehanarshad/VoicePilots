import sys
import os
import litellm
import traceback
from interpreter import interpreter

# 1. Provide the key explicitly
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "your_groq_api_key_here")

# 2. Fix compatibility
litellm.drop_params = True
original_litellm_completion = litellm.completion

def patched_completion(*args, **kwargs):
    print("\n[PATCH] Intercepting completion call...")
    if "messages" in kwargs:
        for m in kwargs["messages"]:
            if isinstance(m, dict) and "type" in m:
                # print(f"[PATCH] Stripping type from role: {m['role']}")
                del m["type"]
    return original_litellm_completion(*args, **kwargs)

# Patch the module directly
litellm.completion = patched_completion

interpreter.llm.model = "groq/llama-3.3-70b-versatile"
interpreter.llm.supports_functions = False
interpreter.auto_run = True

def test_diag():
    print("Starting diagnostic chat with explicit API key...")
    try:
        # Use a very short command
        interpreter.chat("Say 'Hello World' and stop.", display=True)
        print("\nChat finished successfully.")
        print("Final message list size:", len(interpreter.messages))
    except Exception as e:
        print("\nDIAGNOSTIC CRASH:")
        traceback.print_exc()

if __name__ == "__main__":
    test_diag()
