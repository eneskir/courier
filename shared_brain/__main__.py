import sys

from .cli import main

if sys.stdin is not None:
    sys.stdin.reconfigure(encoding="utf-8", errors="strict")
for stream in (sys.stdout, sys.stderr):
    if stream is not None:
        stream.reconfigure(encoding="utf-8", errors="backslashreplace")
sys.exit(main())
