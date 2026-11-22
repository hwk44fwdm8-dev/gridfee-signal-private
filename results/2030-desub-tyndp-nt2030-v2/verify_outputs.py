"""Verify compressed/split CSV payloads against their uncompressed manifest."""

import gzip
import hashlib
import io
import json
import sys
from contextlib import ExitStack
from pathlib import Path


def verify(directory):
    manifest = json.loads((directory / "OUTPUT-MANIFEST.json").read_text())
    if not manifest:
        raise ValueError("manifest has no CSV outputs")
    for name, expected in manifest.items():
        path = directory / name
        digest = hashlib.sha256()
        size = 0
        with ExitStack() as stack:
            if path.exists():
                source = stack.enter_context(path.open("rb"))
            elif path.with_suffix(path.suffix + ".gz").exists():
                source = stack.enter_context(gzip.open(path.with_suffix(path.suffix + ".gz"), "rb"))
            else:
                parts = path.with_name(path.name + ".gz.parts")
                payload = b"".join(p.read_bytes() for p in sorted(parts.glob("part*")))
                source = stack.enter_context(gzip.GzipFile(fileobj=io.BytesIO(payload)))
            while block := source.read(8_000_000):
                digest.update(block)
                size += len(block)
        assert size == expected["bytes"], name
        assert digest.hexdigest() == expected["sha256"], name
    largest = max(p.stat().st_size for p in directory.rglob("*") if p.is_file())
    assert largest < 100_000_000, largest
    print(f"OUTPUT ARCHIVE CHECK: PASS {len(manifest)} tables; largest stored file {largest} bytes")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
