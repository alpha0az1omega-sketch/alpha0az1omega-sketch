#!/usr/bin/env python3
"""Recompute every hash of ATTESTATIONS.jsonl and check the chain links."""
import hashlib, json, sys

prev = "0" * 64
n = 0
for line in open(sys.argv[1] if len(sys.argv) > 1 else "ATTESTATIONS.jsonl"):
    if not line.strip():
        continue
    e = json.loads(line)
    body = {k: v for k, v in e.items() if k != "hash"}
    h = hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if e["prev"] != prev or e["hash"] != h:
        sys.exit(f"CHAIN BROKEN at entry {n}")
    prev = e["hash"]
    n += 1
print(f"OK: {n} entries, head {prev[:16]}")
