"""Configure the reserved strings in a pinned comma installer binary."""

import argparse
import hashlib
from pathlib import Path

BASE_URL = "https://installer.comma.ai/BluePilotDev/bp-7.1"
BASE_SHA256 = "ac22030c83d5fad5a7d8216c45c7c444eea818745a9287ff56c6ffc8462c90cc"
SOURCE_REPO = b"https://github.com/BluePilotDev/openpilot.git?" + b" " * 59
SOURCE_BRANCH = b"bp-7.1?" + b" " * 66
TARGET_REPO = b"https://github.com/nguyendon/bluepilot.git"
TARGET_BRANCH = b"bp-christmas-preview"


def replace_slot(data: bytes, old: bytes, new: bytes) -> bytes:
    if len(new) + 1 > len(old) or b"?" in new or b"\0" in new:
        raise ValueError("Invalid replacement string")
    if data.count(old + b"\0") != 1:
        raise ValueError("Expected exactly one reserved string")
    replacement = (new + b"?").ljust(len(old), b" ")
    return data.replace(old + b"\0", replacement + b"\0", 1)


def build(data: bytes) -> bytes:
    if hashlib.sha256(data).hexdigest() != BASE_SHA256:
        raise ValueError("Installer changed; review the new base before packaging")
    if data[:6] != b"\x7fELF\x02\x01" or data[18:20] != b"\xb7\x00":
        raise ValueError("Expected a little-endian ELF64 AArch64 installer")
    result = replace_slot(data, SOURCE_REPO, TARGET_REPO)
    return replace_slot(result, SOURCE_BRANCH, TARGET_BRANCH)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = build(args.base.read_bytes())
    args.output.write_bytes(data)
    args.output.chmod(0o755)
    print(f"{hashlib.sha256(data).hexdigest()}  {args.output.name}")


if __name__ == "__main__":
    main()
