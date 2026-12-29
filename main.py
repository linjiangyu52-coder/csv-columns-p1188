#!/usr/bin/env python3
"""Count CSV fields per line by the brief's quote-toggle scanner.

The brief's scanner: a double-quote toggles the in-quotes flag,
except that a doubled double-quote inside quotes consumes both as
one literal quote and leaves the flag on; a comma while the flag is
off ends a field.  Toggling the flag twice returns it to where it
was, so a doubled quote has the same effect on the flag as two
separate toggles.  Therefore splitting a line at every double-quote
and counting commas only in the even-indexed pieces -- the pieces
outside quotes -- yields exactly the scanner's outside-quote comma
count, and the field count is that number plus one (an empty line
has one empty field).

Everything is done on raw bytes.  Lines end at LF and nowhere else,
so the input is split on b"\\n" alone: vertical tabs, form feeds,
U+0085, U+2028, U+2029, NULs and a byte-order mark stay inside
their line, inert.  Comma, double-quote and LF are ASCII bytes and
never appear inside a UTF-8 multi-byte sequence, so text in any
script, emoji included, cannot disturb the count.  A trailing LF
ends the last line and starts no further line, while a file ending
in two LFs keeps its final empty line.

Speed: bytes.count and bytes.split run in C, so a 12 MB file or
500,000 short lines finish in well under a second; there is no
per-character Python loop and no recursion.
"""
import os
import sys

QUOTE = b'"'
COMMA = b","


def count_fields(line: bytes) -> int:
    """Fields in one line: outside-quote commas plus one."""
    if QUOTE not in line:
        return line.count(COMMA) + 1
    pieces = line.split(QUOTE)
    outside = 0
    for index in range(0, len(pieces), 2):
        outside += pieces[index].count(COMMA)
    return outside + 1


def solve(data: bytes) -> bytes:
    """One decimal field count per input line, each ending in LF."""
    if not data:
        return b""
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        # The final LF terminates the last line; it is not a line.
        lines.pop()
    answers = []
    append = answers.append
    for line in lines:
        if QUOTE in line:
            pieces = line.split(QUOTE)
            outside = 0
            for index in range(0, len(pieces), 2):
                outside += pieces[index].count(COMMA)
            append(str(outside + 1))
        else:
            append(str(line.count(COMMA) + 1))
    return ("\n".join(answers) + "\n").encode("ascii")


def main() -> None:
    """Read the single /input/<id>.in, write /output/<id>.out.

    With no /input file present (local use), read standard input
    and write standard output instead.
    """
    names = []
    if os.path.isdir("/input"):
        names = sorted(n for n in os.listdir("/input") if n.endswith(".in"))
    if names:
        name = names[0]
        with open(os.path.join("/input", name), "rb") as handle:
            data = handle.read()
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "wb") as handle:
            handle.write(solve(data))
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
