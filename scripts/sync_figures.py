#!/usr/bin/env python3
"""Copy the figures listed in figures.txt from the project into figs/generated/.

The project root defaults to the folder that contains this repository. A file
PROVENANCE.txt records the project commit and the checksum of every figure.
Nothing is copied if a listed figure is missing.
"""

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

PAPER = Path(__file__).resolve().parents[1]


def read_list(path: Path) -> list[tuple[str, str]]:
    entries = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("#", 1)[0].split()
        if not parts:
            continue
        if len(parts) > 2:
            raise SystemExit(f"{path}: too many fields: {line!r}")
        entries.append((parts[0], parts[1] if len(parts) == 2 else Path(parts[0]).name))
    names = [name for _, name in entries]
    repeated = sorted({n for n in names if names.count(n) > 1})
    if repeated:
        raise SystemExit(f"{path}: repeated figure names: {', '.join(repeated)}")
    return entries


def git(project: Path, *args: str) -> str:
    res = subprocess.run(
        ["git", "-C", str(project), *args], capture_output=True, text=True
    )
    return res.stdout.strip() if res.returncode == 0 else "unknown"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--project", type=Path, default=PAPER.parent)
    ap.add_argument("--list", type=Path, default=PAPER / "scripts" / "figures.txt")
    ap.add_argument("--out", type=Path, default=PAPER / "figs" / "generated")
    args = ap.parse_args()

    entries = read_list(args.list)
    if not entries:
        print(f"No figures listed in {args.list}")
        return 0
    missing = [src for src, _ in entries if not (args.project / src).is_file()]
    if missing:
        print("Missing figures:", *missing, sep="\n  ", file=sys.stderr)
        return 1

    args.out.mkdir(parents=True, exist_ok=True)
    dirty = "" if not git(args.project, "status", "--porcelain") else " (uncommitted changes)"
    lines = [f"commit {git(args.project, 'describe', '--always', '--tags')}{dirty}"]
    for src, name in entries:
        shutil.copyfile(args.project / src, args.out / name)
        digest = hashlib.sha256((args.out / name).read_bytes()).hexdigest()
        lines.append(f"{digest}  {name}  {src}")
    (args.out / "PROVENANCE.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Copied {len(entries)} figures into {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
