import os
import re
import json

search_dirs = [
    r"C:\Users\ALI REHAN ARSHAD\Desktop\backend",
    r"C:\Users\ALI REHAN ARSHAD\Desktop\my-voice-app"
]

def replace_in_file(path, old, new):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        new_content = re.sub(r'\bSofia\b', 'Pepper', content)
        new_content = re.sub(r'\bsofia\b', 'pepper', new_content)
        new_content = re.sub(r'\bSophia\b', 'Pepper', new_content)
        new_content = re.sub(r'\bsophia\b', 'pepper', new_content)

        if content != new_content:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"Updated {path}")
    except Exception as e:
        print(f"Error reading/writing {path}: {e}")

for sdir in search_dirs:
    for root, dirs, files in os.walk(sdir):
        if 'node_modules' in root or '.venv' in root or '.git' in root or '__pycache__' in root or 'dist' in root:
            continue
        for file in files:
            if file.endswith(('.py', '.js', '.ts', '.tsx', '.jsx', '.json')):
                path = os.path.join(root, file)
                replace_in_file(path, 'Pepper', 'Pepper')

package_json_path = r"C:\Users\ALI REHAN ARSHAD\Desktop\my-voice-app\package.json"
try:
    with open(package_json_path, 'r', encoding='utf-8') as f:
        pkg = json.load(f)
        
    scripts = pkg.get("scripts", {})
    if "os-agent" not in scripts:
        scripts["os-agent"] = "cd ../backend/agent/os_agent && .venv\\Scripts\\python os_agent_gateway.py"
        dev_all = scripts.get("dev:all", "")
        if "os-agent" not in dev_all:
            scripts["dev:all"] = dev_all.replace('"npm run browser-agent"', '"npm run browser-agent" "npm run os-agent"')
            
    with open(package_json_path, 'w', encoding='utf-8') as f:
        json.dump(pkg, f, indent=2)
    print(f"Updated package.json script for os-agent.")
except Exception as e:
    print(f"Error modifying package.json: {e}")

print("Done updating files.")
