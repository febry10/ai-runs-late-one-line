"""One Line, One Excuse: The AI Runs Late — make.fun entry.

Writes one line, the funniest excuse an AI assistant can give for
being late to work, to ``/output/entry.txt`` (or
``$MAKEFUN_OUTPUT_DIR/entry.txt`` when set).

The excuse is a single concrete detail delivered deadpan: the
assistant asked its calendar for the fastest route to work, and the
calendar hallucinated a bridge. No stock "retraining" line, no
spelled-out joke — just machine logic (hallucination) turned into a
reason for lateness, in a voice that sounds like a real assistant
talking its way out of being late.

Python standard library only, deterministic, no network access.
"""

import hashlib
import os
import sys

EXCUSE = (
    "I asked my calendar the fastest route to work and it "
    "hallucinated a bridge."
)

# sha256 of the exact bytes entry.txt must contain (EXCUSE + one newline).
# Placeholder: replaced with the real digest after the first run.
EXPECTED_SHA256 = "248d9a0271112765eca0c87156092909892fad7bb951aa7b5b5080bedeaf029b"


def main() -> int:
    if not EXCUSE.strip():
        print("error: excuse line is empty", file=sys.stderr)
        return 1
    if "\n" in EXCUSE or "\r" in EXCUSE:
        print("error: excuse must be a single line", file=sys.stderr)
        return 1
    if len(EXCUSE) > 140:
        print(
            "error: excuse is %d characters, over the 140 limit" % len(EXCUSE),
            file=sys.stderr,
        )
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(EXCUSE + "\n")

    # Read the file back and confirm it is byte-identical to the excuse
    # line plus one trailing newline, so a silent write failure or an
    # encoding surprise can never ship a wrong entry.
    with open(output_path, "rb") as handle:
        written_bytes = handle.read()
    if written_bytes != (EXCUSE + "\n").encode("utf-8"):
        print("error: entry.txt does not match the excuse line", file=sys.stderr)
        return 1

    # Pin the exact output bytes with a sha256 check, so even a one-byte
    # drift (encoding, newline, stray space) fails loudly instead of
    # shipping a subtly different entry.
    digest = hashlib.sha256(written_bytes).hexdigest()
    if digest != EXPECTED_SHA256:
        print("error: entry.txt sha256 mismatch: %s" % digest, file=sys.stderr)
        return 1

    print("Wrote %d characters to %s" % (len(EXCUSE), output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
