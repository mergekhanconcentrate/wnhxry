#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Build a portable ZIP from the Skill runtime files using the standard library."""

from __future__ import annotations

import sys
import zipfile
from pathlib import PurePosixPath

from check_release import EXPECTED, REPO, SKILL

VERSION = (SKILL / "VERSION").read_text(encoding="utf-8").strip()
ZIP = REPO / "dist" / f"{SKILL.name}-{VERSION}.zip"


def main() -> int:
    if not SKILL.is_dir():
        raise SystemExit(f"release build failed: missing Skill directory: {SKILL}")

    missing = sorted(relative for relative in EXPECTED if not (SKILL / relative).is_file())
    if missing:
        raise SystemExit(f"release build failed: missing runtime files: {missing}")

    ZIP.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(ZIP, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for relative in sorted(EXPECTED):
            entry = (PurePosixPath(SKILL.name) / PurePosixPath(relative)).as_posix()
            info = zipfile.ZipInfo(entry, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (SKILL / relative).read_bytes())

    print(f"release package built: {ZIP.relative_to(REPO)} ({len(EXPECTED)} runtime files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
