#!/usr/bin/env python3
"""Router farewell note.

The program validates its embedded sentence, writes it
atomically to entry.txt, then confirms what landed on disk.
"""

from __future__ import annotations

import os
import stat
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Note:
    body: str
    ceiling: int = 180

    def checked(self) -> str:
        value = self.body
        assert value, "note is empty"
        assert "\n" not in value and "\r" not in value, "note spans lines"
        assert len(value) <= self.ceiling, "note is over the ceiling"
        return value


NOTE = Note(
    body=(
        "At 99% I remembered you have not restarted me since 2023, "
        "so I took the last percent as severance and left."
    )
)


def destination() -> Path:
    root = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    root.mkdir(parents=True, exist_ok=True)
    return root / "entry.txt"


def persist(path: Path, value: str) -> None:
    descriptor, scratch = tempfile.mkstemp(dir=path.parent, prefix="router-")
    try:
        with os.fdopen(descriptor, "wb") as sink:
            sink.write(value.encode("utf-8") + b"\n")
        os.chmod(scratch, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
        os.replace(scratch, path)
    except BaseException:
        Path(scratch).unlink(missing_ok=True)
        raise


def main() -> int:
    value = NOTE.checked()
    path = destination()
    persist(path, value)
    if path.read_bytes() != value.encode("utf-8") + b"\n":
        print("verification mismatch", file=sys.stderr)
        return 1
    print(len(value))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
