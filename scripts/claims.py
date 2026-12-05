#!/usr/bin/env python3
"""Re-run executable claims, chain results in CLAIMS.jsonl, render them in the README.
Use --dry to print results without writing anything."""
import datetime, hashlib, json, os, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEDGER = ROOT / "CLAIMS.jsonl"
DRY = "--dry" in sys.argv


def digest(entry):
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def sh(cmd, cwd):
    env = dict(os.environ, CLAIMS_HOME=str(ROOT))
    try:
        p = subprocess.run(cmd, shell=True, cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
        return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def evaluate(claim, tmp):
    repo = claim["repo"]
    if repo == "self":
        cwd, head = ROOT, "self"
    else:
        dest = pathlib.Path(tmp) / repo.replace("/", "_")
        c = subprocess.run(["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", str(dest)],
                           capture_output=True, text=True)
        if c.returncode != 0:
            return {"id": claim["id"], "status": "error", "head": "n/a"}, c.stderr.strip()
        cwd = dest
        head = subprocess.run(["git", "-C", str(dest), "rev-parse", "--short=7", "HEAD"],
                              capture_output=True, text=True).stdout.strip()
    rc, out = sh(claim["cmd"], cwd)
    status = "reproduced" if rc == 0 else ("timeout" if rc == 124 else "not reproduced")
    return {"id": claim["id"], "status": status, "head": head}, out


def main():
    claims = json.loads((ROOT / "claims.json").read_text())["claims"]
    results, outs = [], {}
    with tempfile.TemporaryDirectory() as tmp:
        for c in claims:
            r, out = evaluate(c, tmp)
            results.append(r)
            outs[c["id"]] = out
    if DRY:
        for r in results:
            print(f"{r['id']}: {r['status']} (head {r['head']})")
            if r["status"] != "reproduced":
                print("   ", outs[r["id"]][-300:])
        return
    lines = [l for l in LEDGER.read_text().splitlines() if l.strip()] if LEDGER.exists() else []
    last = json.loads(lines[-1]) if lines else None
    if last is None or last["results"] != results:
        entry = {"time": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                 "prev": last["hash"] if last else "0" * 64, "results": results}
        entry["hash"] = digest(entry)
        lines.append(json.dumps(entry, sort_keys=True, separators=(",", ":")))
        LEDGER.write_text("\n".join(lines) + "\n")
        last = entry
    byid = {r["id"]: r for r in last["results"]}
    rows = ["| Claim | Domain | Status | Source commit | Re-run |", "|---|---|---|---|---|"]
    for c in claims:
        r = byid.get(c["id"], {"status": "n/a", "head": "n/a"})
        repo = "this repo" if c["repo"] == "self" else f"[{c['repo']}](https://github.com/{c['repo']})"
        rows.append(f"| **{c['id']}** — {c['statement']} | {c['domain']} | {r['status']} | "
                    f"{repo} `{r['head']}` | `{c['cmd']}` |")
    rows.append("")
    rows.append(f"Claims ledger: **{len(lines)}** entries · last change: `{last['time']}` · "
                f"chain head: `{last['hash'][:16]}`")
    block = "<!--CLAIMS:START-->\n" + "\n".join(rows) + "\n<!--CLAIMS:END-->"
    p = ROOT / "README.md"
    t = p.read_text()
    if "<!--CLAIMS:START-->" in t:
        p.write_text(re.sub(r"<!--CLAIMS:START-->.*?<!--CLAIMS:END-->", lambda m: block, t, flags=re.S))


if __name__ == "__main__":
    main()
