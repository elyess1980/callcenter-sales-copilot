import sys


def run_code(code: str):
    if sys.platform == "win32":
        raise RuntimeError("sandbox unavailable on Windows")
    return "not implemented"