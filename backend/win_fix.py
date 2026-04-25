import platform
import asyncio
import sys

def apply_windows_fix():
    """
    Nuclear monkeypatch for Windows to force ProactorEventLoop.
    This must be imported as the absolute first line in entry points.
    """
    if platform.system() != 'Windows':
        return

    try:
        from asyncio import WindowsProactorEventLoopPolicy
        
        # 1. Force Policy
        if not isinstance(asyncio.get_event_loop_policy(), WindowsProactorEventLoopPolicy):
            asyncio.set_event_loop_policy(WindowsProactorEventLoopPolicy())

        # 2. Monkeypatch asyncio.get_event_loop to return a Proactor loop
        _original_get_event_loop = asyncio.get_event_loop
        
        def _proactor_get_event_loop():
            try:
                loop = _original_get_event_loop()
                if not isinstance(loop, asyncio.ProactorEventLoop) and not loop.is_running():
                    loop.close()
                    loop = asyncio.ProactorEventLoop()
                    asyncio.set_event_loop(loop)
                return loop
            except RuntimeError:
                # If no loop exists, create a Proactor one
                loop = asyncio.ProactorEventLoop()
                asyncio.set_event_loop(loop)
                return loop

        asyncio.get_event_loop = _proactor_get_event_loop

        # 3. Monkeypatch new_event_loop
        def _proactor_new_event_loop():
            return asyncio.ProactorEventLoop()
            
        asyncio.new_event_loop = _proactor_new_event_loop

        # 4. Force encoding for stdout
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
            
    except Exception as e:
        print(f"  [win_fix] Failed to apply monkeypatch: {e}")

# Self-execute on import
apply_windows_fix()
