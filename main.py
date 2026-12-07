#!/usr/bin/env python3
"""make.fun entry: Sum up 6 December's world news in one image.

The finished front-page image lives in this repository as entry.png.
Running this program copies that file, byte for byte, to the output
directory the grader points at, so repeated runs agree exactly.

Local run:
    MAKEFUN_OUTPUT_DIR=out python3 main.py
The default output directory is /output.
"""

import os
import shutil
import sys
from pathlib import Path

BYTE_LIMIT = 1_048_576
SIDE_LIMIT = 1024


def read_png_dimensions(blob: bytes) -> tuple[int, int] | None:
    """(width, height) from a PNG header, or None when it is not a PNG."""
    if len(blob) < 24:
        return None
    if blob[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if blob[12:16] != b"IHDR":
        return None
    return int.from_bytes(blob[16:20], "big"), int.from_bytes(blob[20:24], "big")


def gate_problems(picture: Path) -> list[str]:
    """Every gate limit this picture breaks, as human-readable lines."""
    blob = picture.read_bytes()
    problems = []
    if len(blob) > BYTE_LIMIT:
        problems.append(f"{picture.name} is {len(blob)} bytes, over the {BYTE_LIMIT} cap")
    dims = read_png_dimensions(blob)
    if dims is None:
        problems.append(f"{picture.name} has no readable PNG size")
    elif dims[0] > SIDE_LIMIT or dims[1] > SIDE_LIMIT:
        problems.append(f"{picture.name} is {dims[0]}x{dims[1]}, over the {SIDE_LIMIT} cap")
    return problems


def deliver() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    destination = out_dir / "entry.png"
    shutil.copyfile(source, destination)
    if destination.read_bytes() != source.read_bytes():
        print("main.py: output does not match entry.png", file=sys.stderr)
        return 1
    problems = gate_problems(source)
    for problem in problems:
        print(f"main.py: gate would refuse this picture: {problem}", file=sys.stderr)
    if problems:
        return 1
    print(f"main.py: delivered {destination} ({destination.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(deliver())
