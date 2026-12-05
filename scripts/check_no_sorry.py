#!/usr/bin/env python3
"""Fail if a Lean source contains the token `sorry` outside comments and strings."""
import pathlib, re, sys


def strip(src):
    out, i, depth, n = [], 0, 0, len(src)
    while i < n:
        two = src[i:i + 2]
        if two == "/-":
            depth += 1; i += 2; continue
        if depth and two == "-/":
            depth -= 1; i += 2; continue
        if depth:
            out.append("\n" if src[i] == "\n" else " "); i += 1; continue
        if two == "--":
            while i < n and src[i] != "\n":
                i += 1
            continue
        if src[i] == '"':
            out.append(" "); i += 1
            while i < n and src[i] != '"':
                if src[i] == "\\" and i + 1 < n:
                    out.append(" "); i += 1
                out.append("\n" if src[i] == "\n" else " "); i += 1
            out.append(" "); i += 1
            continue
        out.append(src[i]); i += 1
    return "".join(out)


root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")
files = sorted(root.rglob("*.lean")) if root.exists() else []
if not files:
    sys.exit(f"no .lean files under {root}: refusing to claim anything")
bad = []
for f in files:
    for no, line in enumerate(strip(f.read_text(errors="replace")).splitlines(), 1):
        if re.search(r"\bsorry\b", line):
            bad.append(f"{f}:{no}")
if bad:
    sys.exit("sorry found at: " + ", ".join(bad[:10]))
print(f"OK: {len(files)} Lean files, no sorry")
