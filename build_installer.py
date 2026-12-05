"""Configure the reserved strings in a pinned comma installer binary."""

import argparse
import hashlib
import subprocess
import tempfile
from pathlib import Path

BASE_URL = "https://installer.comma.ai/BluePilotDev/bp-7.1"
BASE_SHA256 = "fe355bf9ff333748ca3a0a9deea5de32b9ab83dbd36a6c9f820ff0d5482bec8b"
SOURCE_REPO = b"https://github.com/BluePilotDev/openpilot.git?" + b" " * 59
SOURCE_BRANCH = b"bp-7.1?" + b" " * 66
TARGET_REPO = b"https://github.com/nguyendon/bluepilot.git"
TARGET_BRANCH = b"bp-christmas-preview"


def download_base(destination: Path) -> None:
    subprocess.run(
        [
            "curl",
            "-fLsS",
            "--max-time",
            "60",
            "-A",
            "AGNOSSetup-19.9",
            "-H",
            "X-openpilot-device-type: tizi",
            "-o",
            str(destination),
            BASE_URL,
        ],
        check=True,
    )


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
    parser.add_argument("output", type=Path)
    parser.add_argument("--base", type=Path, help="Use a previously downloaded base")
    args = parser.parse_args()
    if args.base is not None:
        data = build(args.base.read_bytes())
    else:
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory) / "base"
            download_base(base)
            data = build(base.read_bytes())
    args.output.write_bytes(data)
    args.output.chmod(0o755)
    print(f"{hashlib.sha256(data).hexdigest()}  {args.output.name}")


if __name__ == "__main__":
    main()
