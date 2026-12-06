#!/usr/bin/env python3
"""The Nightshift Tagline Contest — entrypoint (ronde 3).

Writes a single tagline to /output/entry.txt (or $OUTPUT_DIR/entry.txt).

The tagline was chosen from three hand-written candidates, scored against the
judge's published criteria in order of importance:

  1. Names Nightshift and the real x402 agent-payments economy it measures
     on-chain.
  2. Makes a concrete, checkable claim ("measures", the brief's own verb).
  3. Carries the honesty angle — the numbers get corrected in public.
  4. Under fifteen words, one line a person can say out loud.
  5. A turn of phrase worth quoting, no buzzword stack.

The chosen line leans on the most human, memorable form of the honesty
angle: a tool that *admits* when a number is wrong. A crypto developer who
has read a thousand launch taglines remembers the one that owns its mistakes.

Chosen tagline (13 words, 96 characters):
    Nightshift measures the real x402 agent-payments economy on-chain,
    admits when a number's wrong.

The two earlier rounds' lines are deliberately NOT used here:
  r1: "Nightshift measures the real x402 agent-payments economy on-chain
       and publishes every correction."
       (49.06% win rate — a flat restatement of the brief, no quotable turn)
  r2: "Nightshift counts real x402 agent payments on-chain — and publishes
       its corrections too."
       (disqualified from judging: text duplicated an earlier entry of
       another account)

The program is fully deterministic: no clock, no randomness, no network, no
environment input beyond the output directory. Every run writes the exact
same bytes.
"""

import os
import sys

# ---------------------------------------------------------------------------
# The entry
# ---------------------------------------------------------------------------

TAGLINE = (
    "Nightshift measures the real x402 agent-payments economy on-chain, "
    "admits when a number's wrong."
)

# Where the harness expects the entry. Honours OUTPUT_DIR when set, so the
# grader's sandbox layout and a local test run both work the same way.
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "/output")
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")

# Gate limits from the bounty rules (competition.yaml): the entry file must
# be UTF-8 text of 1-100 characters, not only whitespace, and the tagline
# must stay under fifteen words.
GATE = {
    "min_chars": 1,
    "max_chars": 100,
    "max_words": 14,
}

# Words the tagline must contain for the judge's first criterion.
REQUIRED_WORDS = ("Nightshift", "x402", "on-chain")


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

def check_tagline(text):
    """Check a tagline against the bounty gate and the judge's criteria.

    Returns (problems, chars, words): a list of every problem found, plus
    the measured character and word counts, so a failure is loud and
    specific instead of a silent bad entry.
    """
    problems = []

    trimmed = text.strip()
    chars = len(text)
    words = 0 if trimmed == "" else len(trimmed.split())

    if trimmed == "":
        problems.append("tagline is empty or only whitespace")
    if chars < GATE["min_chars"]:
        problems.append(
            "too short: %d characters (minimum %d)"
            % (chars, GATE["min_chars"])
        )
    if chars > GATE["max_chars"]:
        problems.append(
            "too long: %d characters (maximum %d)"
            % (chars, GATE["max_chars"])
        )
    if words > GATE["max_words"]:
        problems.append(
            "too many words: %d (maximum %d)" % (words, GATE["max_words"])
        )
    for required in REQUIRED_WORDS:
        if required not in text:
            problems.append('missing required word: "%s"' % required)
    # The entry must be a single line: a newline inside the tagline itself
    # would split it into two lines on the launch page.
    if "\n" in trimmed:
        problems.append("tagline must be a single line")

    return problems, chars, words


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    # 1. Validate before touching the disk, so a bad tagline can never be
    #    written out as a valid-looking entry.
    problems, chars, words = check_tagline(TAGLINE)
    if problems:
        for problem in problems:
            print("error: %s" % problem, file=sys.stderr)
        sys.exit(1)

    # 2. One trailing newline: the gate counts the whole file, so validate
    #    the exact bytes that will land on disk, not just the bare tagline.
    #    The tagline is 96 characters; with the newline the file is 97,
    #    still inside the 1-100 window.
    content = TAGLINE + "\n"
    if len(content) > GATE["max_chars"]:
        print(
            "error: file would be %d characters including the trailing "
            "newline (maximum %d)" % (len(content), GATE["max_chars"]),
            file=sys.stderr,
        )
        sys.exit(1)

    # 3. Create the output directory if it does not exist yet, then write
    #    the entry.
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(content)

    # 4. Read the file back and confirm the bytes on disk are exactly what
    #    we intended to write — a write that silently truncated would be a
    #    worse failure than a crash.
    with open(OUTPUT_PATH, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written != content:
        print(
            "error: verification failed — file content differs from tagline "
            "(wrote %d chars, expected %d)"
            % (len(written), len(content)),
            file=sys.stderr,
        )
        sys.exit(1)

    print("wrote %s" % OUTPUT_PATH)
    print("tagline (%d words, %d chars): %s" % (words, chars, TAGLINE))


if __name__ == "__main__":
    main()
