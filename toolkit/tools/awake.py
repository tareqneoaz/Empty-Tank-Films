"""Run a command while keeping Windows from idle-sleeping (like a video player does), then let go.

    python tools/awake.py <command ...>

Uses SetThreadExecutionState for this process only: no power settings change, and the request ends with the
process. A long render that the machine sleeps through dies with a broken pipe (LAST DAY, 2026-11-16).
"""
import ctypes
import subprocess
import sys

ES_CONTINUOUS, ES_SYSTEM_REQUIRED = 0x80000000, 0x00000001

if __name__ == "__main__":
    ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS | ES_SYSTEM_REQUIRED)
    import os
    import shutil
    cmd = sys.argv[1:]
    cmd[0] = shutil.which(cmd[0]) or os.path.abspath(cmd[0])   # Windows will not resolve a relative program path
    try:
        sys.exit(subprocess.call(cmd))
    finally:
        ctypes.windll.kernel32.SetThreadExecutionState(ES_CONTINUOUS)
