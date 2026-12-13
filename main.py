#!/usr/bin/env python3
"""Write one Bitcoin price call for Friday, Dec 18 to /output/entry.txt."""

import os
from pathlib import Path

# One exact price, one concrete positioning reason: after the Dec 10 flush,
# shorts are crowded into the Dec 18 monthly options expiry, so a reclaim of
# the $48,200 stabilization high should trigger covering into Friday.
ENTRY = (
    "Bitcoin $49,850 on Friday, Dec 18: shorts crowded after Dec 10's flush "
    "face monthly options expiry, and covering through $48,200 forces more buying."
)


def write_entry(target_dir):
    target_dir.mkdir(parents=True, exist_ok=True)
    path = target_dir / "entry.txt"
    path.write_text(ENTRY + "\n", encoding="utf-8")
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    return path


def main():
    assert 1 <= len(ENTRY) <= 160
    try:
        write_entry(Path("/output"))
    except OSError:
        # Local runs may not be able to write /output; keep the same layout
        # under the working directory instead of crashing.
        write_entry(Path.cwd() / "output")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
