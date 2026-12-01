"""Verify an extracted practice kit against its file manifest. Requires Python 3.10+."""
import argparse
import csv
import hashlib
from pathlib import Path


def verify(folder):
    folder = folder.resolve()
    failures = []
    count = 0
    with (folder / "FILES.csv").open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            relative = Path(row["file"])
            if relative.is_absolute() or ".." in relative.parts:
                raise ValueError("Unexpected path in file manifest")
            path = (folder / relative).resolve()
            if not path.is_relative_to(folder) or not path.is_file():
                failures.append(str(relative))
                continue
            digest = hashlib.sha256()
            with path.open("rb") as source:
                for block in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(block)
            if path.stat().st_size != int(row["bytes"]) or digest.hexdigest() != row["sha256"]:
                failures.append(str(relative))
            count += 1
    if not count:
        raise ValueError("The kit manifest did not contain any files")
    if failures:
        raise SystemExit("Missing or changed files:\n" + "\n".join(failures))
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media_kit", type=Path)
    args = parser.parse_args()
    print(f"Verified {verify(args.media_kit)} files.")
