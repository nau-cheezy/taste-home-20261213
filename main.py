#!/usr/bin/env python3
"""Print the Taste of Home entry and copy it to the output folder.

The dish-and-trick line itself lives in entry.txt beside this file.
Keeping the wording in a plain text file means the submitted line can
be counted, diffed and hashed without opening any code, and a wording
change can never break the runner with a quoting mistake.

Behaviour, step by step:

1. Locate entry.txt relative to this script, not the caller's working
   directory, because the judging harness may start the process from
   anywhere on disk.
2. Read it as UTF-8 and drop only the trailing newline characters.
   Spaces are left alone so the byte count stays exactly as authored.
3. Refuse anything that is empty, spans more than one line, or runs
   past 140 characters. The brief sets no numeric cap; 140 is the
   limit this entry was written to, and failing loudly here beats
   handing the scorer a malformed artifact.
4. Write the line, plus one trailing newline, to entry.txt inside
   $MAKEFUN_OUTPUT_DIR (default /output), creating that folder when
   it does not exist yet, and echo the same line to stdout so the
   artifact and the run log can never disagree.
"""

import os
import sys
from pathlib import Path

# The self-imposed cap the entry was drafted against; see step 3 above.
LIMIT = 140


def load_entry(folder):
    """Return the single authored line stored in folder/entry.txt."""
    raw = (folder / "entry.txt").read_text(encoding="utf-8")
    return raw.rstrip("\r\n")


def check_entry(line):
    """Return an error message when the line breaks the entry rules."""
    if not line.strip():
        return "entry.txt holds no text"
    if "\n" in line or "\r" in line:
        return "entry.txt must hold exactly one line"
    if len(line) > LIMIT:
        return f"entry runs to {len(line)} characters, past {LIMIT}"
    return None


def emit(line):
    """Write the line to the output folder and mirror it on stdout."""
    target_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    os.chmod(target, 0o644)
    print(line)


def main():
    folder = Path(__file__).resolve().parent
    try:
        line = load_entry(folder)
    except OSError as exc:
        print(f"cannot read the entry file: {exc}", file=sys.stderr)
        return 1
    problem = check_entry(line)
    if problem is not None:
        print(f"bad entry: {problem}", file=sys.stderr)
        return 1
    try:
        emit(line)
    except OSError as exc:
        print(f"cannot write the output file: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
