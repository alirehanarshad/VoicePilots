import os
import asyncio
import json
from task_classifier import TaskActionClassifier
from dotenv import load_dotenv

# Load env variables including the new GROQ_API_KEY
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

def main():
    try:
        classifier = TaskActionClassifier()
        test_statement = [
            "hi how are you could send at tonystak@gmail.om email to mr-stak about the pitch of voice pilot pitch",
            "Write a poem about space and then save it to my desktop as space_poem.txt"
        ]
        
        print(f"Testing statement: '{test_statement[0]}'\n")
        results = classifier.classify_statements(test_statement)
        print("--- CLASSIFICATION RESULT ---")
        print(json.dumps(results, indent=2))
    except Exception as e:
        print(f"Error during execution: {e}")

if __name__ == "__main__":
    main()
