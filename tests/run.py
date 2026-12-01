#!/usr/bin/env python3
"""Runs the property tests and prints two numbers a score keeper can read."""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CMD = [
    "uvx",
    "--with-requirements",
    str(HERE / "requirements.txt"),
    "pytest",
    str(HERE),
    "-q",
    "--no-header",
    "-p",
    "no:cacheprovider",
]


def count(word, text):
    hit = re.search(rf"(\d+) {word}", text)
    return int(hit.group(1)) if hit else 0


def main():
    run = subprocess.run(CMD, capture_output=True, text=True, cwd=HERE.parent, check=False)
    text = run.stdout + run.stderr
    failed, passed = count("failed", text) + count("error", text), count("passed", text)
    for line in text.splitlines():
        if line.startswith("FAILED"):
            print(line)

    print(f"prop ran: {failed + passed}")
    print(f"prop failed: {failed if failed + passed else 999}")
    return 1 if failed or not passed else 0


if __name__ == "__main__":
    sys.exit(main())
