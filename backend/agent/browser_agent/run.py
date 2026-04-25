import win_fix  # type: ignore[import-not-found]
import asyncio
import sys
import os
import platform
from pathlib import Path

# Force UTF-8 encoding for stdout/stderr to fix Windows encoding issues
try:
    if hasattr(sys.stdout, 'reconfigure'):
        # pyrefly: ignore  # missing-attribute
        sys.stdout.reconfigure(encoding='utf-8')  # type: ignore[union-attr]
except Exception:
    pass

# Add the directory containing the local 'browser_use' to sys.path
local_agent_dir = str(Path(__file__).parent.resolve())
if local_agent_dir not in sys.path:
    sys.path.insert(0, local_agent_dir)

# pyrefly: ignore  # missing-module-attribute
from dotenv import load_dotenv  # type: ignore[import-not-found]
from browser_use import Agent, Browser  # type: ignore[import-not-found]
from browser_use.llm.groq.model_router import GroqModelRouter  # type: ignore[import-not-found]

load_dotenv()

print("--- AGENT STARTING (Optimized Groq Config) ---")

# Tries llama-3.3-70b-versatile first. If rate limited, falls back to llama-3.1-8b-instant.
llm = GroqModelRouter()

# Create a browser config that blocks cross-origin iframes (like ads) from crashing the DOM tree
browser = Browser(
    cross_origin_iframes=False
)

async def main():
	try:
		while True:
			# Use sys.argv for the first task if provided, otherwise prompt
			if len(sys.argv) > 1:
				# pyrefly: ignore  # no-matching-overload, bad-argument-type
				task = ' '.join(sys.argv[1:])  # type: ignore[index]
				# Clear sys.argv so next iteration uses input()
				sys.argv = [sys.argv[0]]
			else:
				task = input('\n[Task] Enter your task (or Ctrl+C to exit): ')

			if not task.strip():
				continue

			print(f'\n🚀 Running: {task}\n')
			
			# Aggressive token-saving optimizations for Groq
			agent = Agent(
				task=task,
				llm=llm,
				browser=browser,
				flash_mode=True,
				use_vision=False,
				max_failures=10,
				max_actions_per_step=2,
				llm_timeout=90,
				step_timeout=120,
				# Ultra-Lean DOM & Token Optimizations for Groq
				include_attributes=['type', 'value', 'placeholder', 'aria-label', 'role'],
				max_clickable_elements_length=1500,
				max_history_items=2,
			)
			await agent.run()
			
			print('\n✅ Task completed. Waiting for next instruction...')
	except KeyboardInterrupt:
		print('\n\n👋 Agent exiting gracefully. See you soon!')
	finally:
		# Ensure browser is closed on exit
		if browser:
			await browser.stop()


if __name__ == '__main__':
	try:
		asyncio.run(main())
	except KeyboardInterrupt:
		pass
