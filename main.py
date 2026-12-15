#!/usr/bin/env python3
"""Deny Everything: The Golden Retriever Sofa Cushion Contest.

program/v1 entry. Running this program writes one picture to
/output/entry.png: an editorial cartoon of a golden retriever sitting
proudly in the middle of a sofa cushion that has well and truly
exploded, white fluff everywhere, wearing the unshakeable calm of a
dog who is certain nothing happened.

The picture lives in entry.png next to this file instead of being
embedded as base64, so the program itself stays small and
human-readable. Every run copies the exact same bytes: deterministic
output, no network, no randomness, no external files.
"""

import hashlib
import os

SOURCE_NAME = "entry.png"
EXPECTED_SIZE = (1024, 1024)


def source_path() -> str:
    """Path of the picture shipped next to this file."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), SOURCE_NAME)


def read_image(path: str) -> bytes:
    """Read picture bytes from disk."""
    with open(path, "rb") as f:
        return f.read()


def check_png_1024(data: bytes) -> None:
    """Fail loudly unless the bytes are a 1024x1024 PNG (IHDR check)."""
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("source image is not a PNG with an IHDR chunk")
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"expected 1024x1024 PNG, got {width}x{height}")


def write_png(data: bytes, path: str) -> None:
    """Write PNG bytes to path with world-readable permissions."""
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


def sha256_hex(data: bytes) -> str:
    """SHA-256 of bytes, as lowercase hex."""
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    os.umask(0o022)
    os.makedirs("/output", exist_ok=True)
    src = source_path()
    data = read_image(src)
    check_png_1024(data)
    path = "/output/entry.png"
    write_png(data, path)
    written = read_image(path)
    if sha256_hex(written) != sha256_hex(data):
        raise ValueError("written file does not match source image (sha256 mismatch)")
    print(f"wrote {path} ({len(data)} bytes, 1024x1024 PNG, sha256 {sha256_hex(data)})")


if __name__ == "__main__":
    main()
