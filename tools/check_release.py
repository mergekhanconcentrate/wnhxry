#!/usr/bin/env python3
# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
"""Check the Skill source tree and optional release ZIP using the standard library."""

from __future__ import annotations

import hashlib
import re
import sys
import zipfile
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "global-financial-data"
EXPECTED = {
    "LICENSE",
    "SKILL.md",
    "VERSION",
    "agents/openai.yaml",
    "references/a-stock-data-integration.md",
    "references/browser-audit.md",
    "references/architecture.md",
    "references/information-sources.md",
    "references/methodology.md",
    "references/open-source-adapters.md",
    "references/provider-manifest.json",
    "references/source-catalog.md",
    "references/source-governance.md",
    "references/security-market-data.md",
    "references/corporate-events-and-options.md",
    "references/free-and-authorized-access.md",
    "scripts/check_provider_manifest.py",
    "scripts/healthcheck_providers.py",
    "scripts/resolve_provider_route.py",
    "scripts/audit_source_catalog.py",
    "scripts/validate_snapshot.py",
}
FORBIDDEN = (
    re.compile(r"[A-Za-z]:\\Users\\"),
    re.compile(r"/home/[^/]+/"),
    re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
)


def fail(message: str) -> None:
    raise SystemExit(f"release check failed: {message}")


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    if not SKILL.is_dir():
        fail(f"missing Skill directory: {SKILL}")

    files = {
        path.relative_to(SKILL).as_posix(): path
        for path in SKILL.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts and path.suffix != ".pyc"
    }
    if set(files) != EXPECTED:
        fail(f"runtime file set differs: missing={sorted(EXPECTED - set(files))}, extra={sorted(set(files) - EXPECTED)}")

    for relative, path in files.items():
        data = path.read_bytes()
        if data.startswith(b"\xef\xbb\xbf"):
            fail(f"UTF-8 BOM is not allowed in runtime file: {relative}")
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError as exc:
            fail(f"not valid UTF-8: {relative}: {exc}")
        if "\r\n" in text:
            fail(f"CRLF line endings found: {relative}")
        for pattern in FORBIDDEN:
            if pattern.search(text):
                fail(f"forbidden local path or secret marker in {relative}")

    skill_text = files["SKILL.md"].read_text(encoding="utf-8")
    if not skill_text.startswith("---\n") or "\nname: global-financial-data\n" not in skill_text:
        fail("SKILL.md frontmatter name or delimiter is invalid")
    if "\ndescription:" not in skill_text.split("---", 2)[1]:
        fail("SKILL.md frontmatter description is missing")

    version = files["VERSION"].read_text(encoding="utf-8").strip()
    if not re.fullmatch(r"v\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", version):
        fail("VERSION must be a v-prefixed semantic version")
    readme_path = REPO / "README.md"
    changelog_path = REPO / "CHANGELOG.md"
    if not readme_path.is_file() or not changelog_path.is_file():
        fail("README.md and CHANGELOG.md must exist at the repository root")
    readme = readme_path.read_text(encoding="utf-8")
    if f"Current version: {version}" not in readme:
        fail("README version differs from the runtime VERSION")
    changelog = changelog_path.read_text(encoding="utf-8")
    if f"## {version}" not in changelog:
        fail("CHANGELOG is missing the runtime VERSION entry")
    root_license = REPO / "LICENSE"
    if not root_license.is_file() or digest(root_license.read_bytes()) != digest(files["LICENSE"].read_bytes()):
        fail("repository and runtime LICENSE files must be byte-identical")

    ZIP = REPO / "dist" / f"{SKILL.name}-{version}.zip"

    metadata = files["agents/openai.yaml"].read_text(encoding="utf-8")
    if "interface:" not in metadata or "$global-financial-data" not in metadata:
        fail("agents/openai.yaml interface metadata is incomplete")

    if ZIP.exists():
        with zipfile.ZipFile(ZIP) as archive:
            names = archive.namelist()
            expected_names = {
                (PurePosixPath(SKILL.name) / PurePosixPath(relative)).as_posix()
                for relative in EXPECTED
            }
            if set(names) != expected_names:
                fail("ZIP entry set differs from the runtime source tree")
            if any("\\" in name or name.startswith("/") or ".." in PurePosixPath(name).parts for name in names):
                fail("ZIP contains a non-portable or unsafe entry path")
            for name in names:
                relative = PurePosixPath(name).relative_to(SKILL.name).as_posix()
                if digest(archive.read(name)) != digest(files[relative].read_bytes()):
                    fail(f"ZIP hash mismatch: {name}")

    print(f"release check passed: {len(files)} runtime files" + (", ZIP verified" if ZIP.exists() else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
