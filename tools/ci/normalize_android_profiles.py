#!/usr/bin/env python3
"""Normalize checked-in Android baseline profile files before Gradle/R8 consumes them."""

from pathlib import Path

PROFILE_ROOT = Path("app/src")
BOM = b"\xef\xbb\xbf"


def main() -> None:
    profile_files = sorted(
        path
        for path in PROFILE_ROOT.rglob("*.txt")
        if "baselineProfiles" in path.parts
    )
    if not profile_files:
        raise SystemExit("No Android baseline profile .txt files were found under app/src.")

    normalized = 0
    for path in profile_files:
        data = path.read_bytes()
        if data.startswith(BOM):
            data = data[len(BOM):]
            path.write_bytes(data)
            normalized += 1

        if BOM in data:
            raise SystemExit(f"Unexpected embedded UTF-8 BOM in {path}")
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as error:
            raise SystemExit(f"Baseline profile is not valid UTF-8: {path}: {error}") from error
        if not data.strip():
            raise SystemExit(f"Baseline profile is empty: {path}")

    print(
        f"Validated {len(profile_files)} Android baseline profile file(s); "
        f"removed leading BOM from {normalized}."
    )


if __name__ == "__main__":
    main()
