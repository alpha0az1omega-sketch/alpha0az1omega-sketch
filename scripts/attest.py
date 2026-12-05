#!/usr/bin/env python3
"""Audit the public repos, append to a hash-chained ledger, rewrite the README block."""
import base64, datetime, hashlib, json, os, pathlib, re, urllib.request

OWNER = "alpha0az1omega-sketch"
REPOS = ["proofchain", "AI-BLINDTEST"]
API = "https://api.github.com"
TOKEN = os.environ.get("GITHUB_TOKEN")


def get(path):
    req = urllib.request.Request(API + path, headers={
        "User-Agent": "attest", "Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", "Bearer " + TOKEN)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def check(repo):
    r = {"repo": repo, "head": "n/a", "sig": "n/a", "signer": "n/a",
         "manifest": "n/a", "ots": "n/a", "release": "n/a"}
    try:
        c = get(f"/repos/{OWNER}/{repo}/commits/HEAD")
        r["head"] = c["sha"][:7]
        v = c["commit"]["verification"]
        r["sig"] = "verified" if v["verified"] else "not verified (" + v["reason"] + ")"
        cm = c["commit"]["committer"]
        r["signer"] = "GitHub web-flow" if cm.get("email") == "noreply@github.com" else cm.get("name", "n/a")
    except Exception:
        pass
    try:
        m = get(f"/repos/{OWNER}/{repo}/contents/MANIFEST.json")
        r["manifest"] = hashlib.sha256(base64.b64decode(m["content"])).hexdigest()[:16]
    except Exception:
        pass
    try:
        get(f"/repos/{OWNER}/{repo}/contents/MANIFEST.json.ots")
        r["ots"] = "present"
    except Exception:
        r["ots"] = "absent"
    try:
        r["release"] = get(f"/repos/{OWNER}/{repo}/releases/latest")["tag_name"]
    except Exception:
        pass
    return r


def digest(entry):
    body = {k: v for k, v in entry.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def main():
    led = pathlib.Path("ATTESTATIONS.jsonl")
    lines = led.read_text().splitlines() if led.exists() else []
    lines = [l for l in lines if l.strip()]
    last = json.loads(lines[-1]) if lines else None
    res = [check(r) for r in REPOS]
    if last is None or last["results"] != res:
        entry = {"time": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
                 "prev": last["hash"] if last else "0" * 64, "results": res}
        entry["hash"] = digest(entry)
        lines.append(json.dumps(entry, sort_keys=True, separators=(",", ":")))
        led.write_text("\n".join(lines) + "\n")
        last = entry
    rows = ["| Repo | HEAD | Signature (GitHub) | Signer | MANIFEST sha256 | OTS file | Release |",
            "|---|---|---|---|---|---|---|"]
    for r in last["results"]:
        rows.append(f"| [{r['repo']}](https://github.com/{OWNER}/{r['repo']}) | `{r['head']}` | "
                    f"{r['sig']} | {r['signer']} | `{r['manifest']}` | {r['ots']} | {r['release']} |")
    rows.append("")
    rows.append(f"Ledger entries: **{len(lines)}** · last state change: `{last['time']}` · "
                f"chain head: `{last['hash'][:16]}`")
    block = "<!--ATTEST:START-->\n" + "\n".join(rows) + "\n<!--ATTEST:END-->"
    p = pathlib.Path("README.md")
    p.write_text(re.sub(r"<!--ATTEST:START-->.*?<!--ATTEST:END-->",
                        lambda m: block, p.read_text(), flags=re.S))


if __name__ == "__main__":
    main()
