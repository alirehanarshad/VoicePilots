"""
Custom uvicorn launcher that forces ProactorEventLoop on Windows BEFORE
uvicorn creates the event loop — solving the StatReload subprocess issue.

This script MUST be used instead of `python -m uvicorn` on Windows.
"""
import asyncio
import platform
import sys
import os

# CRITICAL: Set BEFORE importing uvicorn, so it picks up the policy
if platform.system() == "Windows":
    try:
        from asyncio import WindowsProactorEventLoopPolicy  # type: ignore[attr-defined]
        asyncio.set_event_loop_policy(WindowsProactorEventLoopPolicy())
        print("[Launcher] ProactorEventLoop policy set successfully.")
    except ImportError:
        print("[Launcher] WARNING: Could not set ProactorEventLoop.")

import uvicorn  # type: ignore[import-not-found]

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
    )
