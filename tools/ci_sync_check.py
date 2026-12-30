#!/usr/bin/env python3
"""ModLab CI sync checks (stdlib only).

Fails (exit 1) when: exact install filename missing, Standard/Support
versions differ or are unparseable, CHANGELOG lacks the current version,
or a present SHA256SUMS-<version>.txt disagrees with the files on disk.
"""
import hashlib, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION_RE = re.compile(r"""(?m)^\s+VERSION\s*=\s*["'](\d+\.\d+\.\d+)["']""")
errors = []

def version_of(path):
    if not path.is_file():
        errors.append(f"missing exact install file: {path}")
        return None
    m = VERSION_RE.search(path.read_text(encoding="utf-8", errors="replace"))
    if not m:
        errors.append(f"version constant not found in {path}")
        return None
    return m.group(1)

std = version_of(ROOT / "zz_modlab.rpy")
sup = version_of(ROOT / "support-edition" / "zz_modlab.rpy")
if std and sup and std != sup:
    errors.append(f"edition version mismatch: Standard {std} != Support {sup}")

version = std or sup
changelog = ROOT / "CHANGELOG.md"
if version:
    if not changelog.is_file():
        errors.append("CHANGELOG.md missing")
    elif version not in changelog.read_text(encoding="utf-8", errors="replace"):
        errors.append(f"CHANGELOG.md has no entry for {version}")
    sums = ROOT / f"SHA256SUMS-{version}.txt"
    if sums.is_file():
        for line in sums.read_text().splitlines():
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split()
            if len(parts) != 2:
                continue
            digest, name = parts[0].lower(), parts[1].lstrip("*")
            f = ROOT / name
            if not f.is_file():
                errors.append(f"SHA256SUMS lists missing file: {name}")
            elif hashlib.sha256(f.read_bytes()).hexdigest() != digest:
                errors.append(f"hash mismatch: {name}")

if errors:
    print("SYNC CHECK FAILED:")
    [print(" -", e) for e in errors]
    sys.exit(1)
print(f"sync OK: version {version}, both editions, changelog, hashes")
