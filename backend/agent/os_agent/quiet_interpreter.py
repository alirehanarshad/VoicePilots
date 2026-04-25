import sys
import os
import litellm
from interpreter import interpreter

# Provide the key explicitly (hardcoded for absolute reliability)
os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY", "your_groq_api_key_here")

# 1. Groq API Fix: Patch litellm.completion globally to strip 'type' metadata
original_litellm_completion = litellm.completion

def patched_completion(*args, **kwargs):
    if "messages" in kwargs:
        for m in kwargs["messages"]:
            if isinstance(m, dict) and "type" in m:
                del m["type"]
    return original_litellm_completion(*args, **kwargs)

litellm.completion = patched_completion
litellm.drop_params = True

# 2. Open Interpreter Configuration
interpreter.llm.model = "groq/llama-3.3-70b-versatile"
interpreter.llm.supports_functions = False  # Critical for Groq
interpreter.auto_run = True

def main():
    while True:
        try:
            user_input = input("> ").strip()
            if not user_input:
                continue
            
            if user_input.lower() in ["exit", "quit"]:
                break
                
            print("\nthinking wait a sec ....")
            
            start_len = len(interpreter.messages)
            
            old_stdout = sys.stdout
            old_stderr = sys.stderr
            devnull = open(os.devnull, 'w')
            
            # Start the "Mute Phase"
            sys.stdout = devnull 
            sys.stderr = devnull
            
            # Use full error capturing
            try:
                interpreter.chat(user_input, display=False)
            finally:
                # End "Mute Phase"
                sys.stdout = old_stdout
                sys.stderr = old_stderr
                devnull.close()
            
            # 3. Collection phase
            new_messages = interpreter.messages[start_len:]
            
            # Common shell/pip noise to skip for a "nice clean terminal"
            noise_patterns = [
                "Microsoft Windows [Version",
                "(c) Microsoft Corporation.",
                "C:\\Users\\",
                "Defaulting to user installation",
                "Requirement already satisfied",
                "pip install",
                "[notice] A new release of pip",
                'echo ""',
                'echo """'
            ]
            
            for m in new_messages:
                content = m.get("content", "")
                if not content or m.get("role") == "user":
                    continue
                
                # Check for assistant text or execution results
                if m.get("type") == "message" or m.get("role") == "computer" or m.get("type") == "console":
                    text = str(content).strip()
                    if not text:
                        continue
                        
                    # Skip noise lines
                    is_noise = any(pattern in text for pattern in noise_patterns)
                    if is_noise:
                        continue
                        
                    # If this is a traceback/error, simplify it
                    if "Traceback" in text or "FileNotFoundError" in text:
                        if "FileNotFoundError" in text:
                            print("\nError: File not found.\n")
                        else:
                            # User said "don't show any error when error", so we'll be extremely subtle
                            pass
                    else:
                        print("\n" + text + "\n")
                
        except (EOFError, KeyboardInterrupt):
            print("\nExiting...")
            break
        except Exception as e:
            # Re-enable system stdout to show the actual wrapper crash if it happens
            sys.stdout = sys.__stdout__
            print(f"\nSystem Error: {e}\n")

if __name__ == "__main__":
    main()
