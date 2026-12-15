"""Compare two local files or check a SHA-256 digest, without printing file names."""

import argparse
import hashlib
import io
import json
import os
import re
import stat
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import BinaryIO

CHUNK = 1024 * 1024


@dataclass(frozen=True)
class Summary:
    size: int
    sha256: str


def summarize(stream: BinaryIO) -> Summary:
    digest = hashlib.sha256()
    size = 0
    while block := stream.read(CHUNK):
        digest.update(block)
        size += len(block)
    return Summary(size, digest.hexdigest())


def inspect_file(path: Path) -> Summary:
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError("Expected a regular file.")
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        result = summarize(stream)
        after = path.stat()
    if (
        not os.path.samestat(before, after)
        or result.size != before.st_size
        or before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
    ):
        raise ValueError("File changed during the check. Use a stable copy.")
    return result


def compare(left: Summary, right: Summary) -> dict:
    return {"match": left == right, "left": asdict(left), "right": asdict(right)}


def demo() -> dict:
    original = summarize(io.BytesIO(b"sample,value\nA,10\n"))
    copy = summarize(io.BytesIO(b"sample,value\nA,10\n"))
    revision = summarize(io.BytesIO(b"sample,value\nA,11\n"))
    return {"copy": compare(original, copy), "revision": compare(original, revision)}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("demo", help="Run two comparisons using invented rows in memory.")
    sub.add_parser("digest", help="Print file size and digest.").add_argument(
        "file", type=Path
    )
    pair = sub.add_parser("compare", help="Check whether size and SHA-256 agree.")
    pair.add_argument("left", type=Path)
    pair.add_argument("right", type=Path)
    verify = sub.add_parser("verify", help="Check against a trusted digest.")
    verify.add_argument("file", type=Path)
    verify.add_argument("expected")
    args = parser.parse_args(argv)
    try:
        if args.command == "demo":
            result = demo()
        elif args.command == "compare":
            result = compare(inspect_file(args.left), inspect_file(args.right))
        elif args.command == "digest":
            result = asdict(inspect_file(args.file))
        else:
            if not re.fullmatch("[0-9a-fA-F]{64}", args.expected):
                raise ValueError("Expected 64 hexadecimal characters.")
            actual = inspect_file(args.file)
            result = {"match": actual.sha256 == args.expected.lower(), **asdict(actual)}
    except OSError:
        print(
            "Cannot read input. Check that the file exists and is accessible.",
            file=sys.stderr,
        )
        return 2
    except ValueError as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 1 if result.get("match") is False else 0


if __name__ == "__main__":
    raise SystemExit(main())
