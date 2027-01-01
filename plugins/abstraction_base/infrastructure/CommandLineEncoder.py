from sys import stdout, stderr

def configure_console_encoding() -> None:
    """Reconfigure stdout/stderr to UTF-8, so printing non-ASCII card names
    doesn't crash with UnicodeEncodeError on narrow console codepages (e.g.
    Windows cp1252). Call once at CLI startup, not at import time, so this
    module doesn't rewrite an embedding process's stdout/stderr as a side effect."""
    for stream in (stdout, stderr):
        if hasattr(stream, 'reconfigure'):
            try:
                stream.reconfigure(encoding='utf-8', errors='backslashreplace')
            except Exception:
                pass