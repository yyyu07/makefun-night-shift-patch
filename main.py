#!/usr/bin/env python3
"""Copy the Night Shift Operator mission patch to the output locations.

Validates that entry.png (next to this file) is a PNG whose IHDR declares
exactly 1024x1024, then copies it to /output/entry.png and
/output/image.png. Each destination is attempted independently; the
script fails only if no destination could be written.
"""

import shutil
import struct
import sys
from pathlib import Path

EXPECTED_SIZE = (1024, 1024)
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
DESTINATIONS = (Path("/output/entry.png"), Path("/output/image.png"))


def validate_png(path: Path) -> tuple[int, int]:
    """Return (width, height) from the PNG IHDR, raising ValueError if bad."""
    with path.open("rb") as fh:
        header = fh.read(24)
    if len(header) < 24 or header[:8] != PNG_SIGNATURE:
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(
            f"{path} is {width}x{height}, expected "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return width, height


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    if not source.is_file():
        print(f"error: missing {source}", file=sys.stderr)
        return 1
    try:
        width, height = validate_png(source)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"validated {source.name}: PNG {width}x{height}")

    written = 0
    for dest in DESTINATIONS:
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            if dest.resolve() != source:
                shutil.copyfile(source, dest)
        except OSError as exc:
            print(f"warning: could not write {dest}: {exc}", file=sys.stderr)
            continue
        print(f"wrote {dest}")
        written += 1

    if written == 0:
        print("error: no output destination could be written", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
