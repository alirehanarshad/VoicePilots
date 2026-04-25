import asyncio
import platform
import sys

if platform.system() == 'Windows':
    # Enforce ProactorEventLoop for subprocesses and pipes on Windows
    # This is required for browser-use and playwright to function correctly
    if sys.version_info >= (3, 7):
        _policy_cls = getattr(asyncio, 'WindowsProactorEventLoopPolicy', None)
        if _policy_cls is not None:
            asyncio.set_event_loop_policy(_policy_cls())
