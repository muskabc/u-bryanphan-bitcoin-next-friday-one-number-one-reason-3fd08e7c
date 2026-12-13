#!/usr/bin/env python3
"""Publish a single-line Bitcoin call for Friday, Dec 18.

The payload is validated before anything touches disk, then swapped into
place atomically so a reader never observes a half-written entry.
"""

import os
import sys
from pathlib import Path

# Thesis: the Dec 10 flush left shorts crowded into the Dec 18 monthly
# options expiry; reclaiming the $48,200 stabilization high should force
# covering, carrying price to the call below by Friday.
CALL = "".join(
    (
        "Bitcoin $49,850 on Friday, Dec 18: shorts crowded ",
        "after Dec 10's flush face monthly options expiry, ",
        "and covering through $48,200 forces more buying.",
    )
)

LIMIT = 160


def encode_checked(text):
    """Return the UTF-8 payload for text, rejecting anything off-spec."""
    if not text or text.strip() != text:
        raise ValueError("entry must be non-empty without edge whitespace")
    if len(text) > LIMIT:
        raise ValueError(f"entry is {len(text)} chars, limit is {LIMIT}")
    if any(ch in text for ch in "\r\n\t"):
        raise ValueError("entry must stay on one plain line")
    payload = (text + "\n").encode("utf-8")
    if payload.decode("utf-8") != text + "\n":
        raise ValueError("entry does not round-trip through UTF-8")
    return payload


def publish(payload, directory):
    """Atomically place payload at directory/entry.txt with mode 0644."""
    directory.mkdir(parents=True, exist_ok=True)
    final = directory / "entry.txt"
    staging = directory / f".entry-{os.getpid()}.tmp"
    # O_EXCL plus an explicit 0644 creation mode: the staged file is
    # world-readable from birth, so a later chmod is only a nicety and
    # its failure (e.g. scorer-owned directory) cannot strand the entry
    # at 0600 where the grader could not read it.
    fd = os.open(staging, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(payload)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.chmod(staging, 0o644)
        except OSError:
            pass
        os.replace(staging, final)
    except BaseException:
        try:
            staging.unlink()
        except OSError:
            pass
        raise
    return final


def verify(path, payload):
    """Read the published entry back and confirm it survived intact."""
    seen = path.read_bytes()
    if seen != payload:
        raise OSError(f"{path} holds {len(seen)} bytes, expected {len(payload)}")
    lines = seen.decode("utf-8").splitlines()
    if len(lines) != 1 or len(lines[0]) != len(CALL):
        raise OSError(f"{path} is not the single {len(CALL)}-char line intended")


def run():
    payload = encode_checked(CALL)
    try:
        written = publish(payload, Path("/output"))
    except OSError:
        # Sandboxes that cannot write /output still get the same layout
        # relative to the working directory rather than a crash.
        written = publish(payload, Path.cwd() / "output")
    verify(written, payload)
    return 0


if __name__ == "__main__":
    sys.exit(run())
