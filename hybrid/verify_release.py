"""Check an offline wheel directory or a regenerated standard run against release hashes."""

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def check_files(directory, pattern, expected):
    found = {path.name for path in directory.glob(pattern) if path.is_file()}
    if found != set(expected):
        raise ValueError(f"{directory}: missing {sorted(set(expected) - found)}, "
                         f"unexpected {sorted(found - set(expected))}")
    for name, digest in expected.items():
        with (directory / name).open("rb") as stream:
            actual = hashlib.file_digest(stream, "sha256").hexdigest()
        if actual != digest:
            raise ValueError(f"SHA-256 mismatch for {directory / name}")
    print(f"Verified {len(expected)} files in {directory}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wheels", type=Path)
    parser.add_argument("--standard-results", type=Path)
    args = parser.parse_args()
    if args.wheels is None and args.standard_results is None:
        parser.error("supply --wheels or --standard-results")
    if args.wheels is not None:
        manifest = json.loads((HERE / "wheelhouse_sha256.json").read_text(encoding="utf-8"))
        check_files(args.wheels, "*.whl", manifest["sha256"])
    if args.standard_results is not None:
        audit = json.loads((HERE / "runs/standard/audit.json").read_text(encoding="utf-8"))
        settings = json.loads((args.standard_results / "configuration.json").read_text(encoding="utf-8"))
        if settings["profile"] != "standard":
            parser.error("the release reference hashes are for the standard profile")
        check_files(args.standard_results, "*.csv", audit["scientific_csv_sha256"])


if __name__ == "__main__":
    main()

