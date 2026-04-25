import os
import re
import json

search_dirs = [
    r"C:\Users\ALI REHAN ARSHAD\Desktop\backend",
    r"C:\Users\ALI REHAN ARSHAD\Desktop\my-voice-app"
]

results = []

for sdir in search_dirs:
    for root, dirs, files in os.walk(sdir):
        if 'node_modules' in root or '.venv' in root or '.git' in root or '__pycache__' in root:
            continue
        for file in files:
            if file.endswith('.py') or file.endswith('.json') or file.endswith('.js') or file.endswith('.ts') or file.endswith('.tsx') or file.endswith('.css') or file.endswith('.html'):
                try:
                    path = os.path.join(root, file)
                    with open(path, 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        for i, line in enumerate(lines):
                            if 'pepper' in line.lower() or 'os agent' in line.lower() or 'dev:all' in line.lower() or 'ffmpeg' in line.lower() or 'ffprobe' in line.lower() or '8200' in line:
                                results.append({"file": path, "line": i+1, "content": line.strip()})
                except Exception:
                    pass

with open("search_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)

print(f"Found {len(results)} matches.")
