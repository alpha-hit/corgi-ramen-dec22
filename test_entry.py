#!/usr/bin/env python3
"""Checks: one 1024x1024 PNG, under 1 MiB, byte-identical across runs."""

import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent


def run_once(out_dir):
    env = dict(os.environ, MAKEFUN_OUTPUT_DIR=str(out_dir))
    subprocess.run([sys.executable, str(HERE / "main.py")], check=True,
                   env=env, capture_output=True, text=True)
    return (Path(out_dir) / "entry.png").read_bytes()


def main():
    with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
        first, second = run_once(a), run_once(b)
    assert first == second, "entry.png is not byte-identical across runs"
    assert len(first) < 1024 * 1024, f"entry.png is {len(first)} bytes, over 1 MiB"
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as fh:
        fh.write(first)
        name = fh.name
    with Image.open(name) as img:
        assert img.size == (1024, 1024), f"entry.png is {img.size}, not 1024x1024"
        assert img.format == "PNG"
    print(f"ok: 1024x1024 PNG, {len(first)} bytes, "
          f"sha256 {hashlib.sha256(first).hexdigest()}, byte-identical across runs")


if __name__ == "__main__":
    main()
