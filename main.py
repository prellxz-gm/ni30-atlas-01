#!/usr/bin/env python3
"""Entry program for ni30-atlas-01 (variant C) — Global Intelligence Atlas.

Copies the pre-rendered entry image (entry.png, in this repository) to
/output/entry.png. Standard library only, no network, no writes outside
the output directory, deterministic: two runs produce byte-identical
output (a plain copy plus integrity checks).

The image itself was rendered during the build by scripts/render_entry.py
(Pillow, local build tooling only — this program never imports PIL).
"""

import hashlib
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / "entry.png"

    if not source.is_file():
        return fail(f"entry image not found: {source}")

    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        return fail(f"entry image is {len(data)} bytes, over the "
                    f"{MAX_BYTES} byte limit")
    if data[:8] != PNG_SIGNATURE:
        return fail("entry image is not a PNG (bad signature)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        return fail("entry image has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        return fail(f"entry image is {width}x{height}, expected 1024x1024")

    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)

    written = target.read_bytes()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        return fail("hash mismatch after copy; output is not identical")

    print(f"wrote {target} ({len(written)} bytes, "
          f"sha256 {hashlib.sha256(written).hexdigest()[:16]}...)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
