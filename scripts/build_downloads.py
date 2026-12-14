"""Check the published .skill files or rebuild the declared downloads from local source."""
import argparse
import os
from pathlib import Path
import sys
import tempfile

from validate import DOWNLOADS, ROOT, archive_bytes, source_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="check every archive without writing (default)")
    mode.add_argument("--write", action="store_true", help="replace outdated managed downloads only")
    args = parser.parse_args()
    try:
        files = list(source_files())
        builds = {ROOT / path: archive_bytes(package, files) for path, package in DOWNLOADS.items()}
        changed = [p for p, data in builds.items() if not p.is_file() or p.read_bytes() != data]
        if changed and not args.write:
            print("Missing or stale downloads:", ", ".join(p.name for p in changed), file=sys.stderr)
            return 1
        if args.write:
            for path in changed:
                path.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=path.parent) as directory:
                    candidate = Path(directory) / path.name
                    candidate.write_bytes(builds[path])
                    os.replace(candidate, path)
        print(f"Checked {len(builds)} downloads. Updated {len(changed)}.")
        return 0
    except (OSError, ValueError) as exc:
        print(f"Build failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
