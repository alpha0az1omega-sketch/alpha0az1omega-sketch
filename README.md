# alpha0az1omega

**Zacharie SYLLA** — Formal verification & verifiable AI research prototypes.

> *AI proposes. Math verifies. This README audits itself.*

[Website](https://alpha0az1omega.com) · [X @ALPHA0AZ1OMEGA](https://x.com/ALPHA0AZ1OMEGA) · AGPLv3

## Pipeline

```mermaid
flowchart LR
  A["Probabilistic input<br/>Ollama / EVM tx"] --> B["Candidate state"]
  B --> G{"Runtime gate<br/>Lean 4 invariant"}
  L["Lean 4 theorem<br/>compiled, no sorry"] --> G
  G -- valid --> H["SHA-256 ledger"]
  H --> T["GPG + Bitcoin OTS"]
  G -- violated --> R["Immediate revert"]
```

## Living Attestation

This block is rewritten by a GitHub Action (`.github/workflows/attest.yml`). Each state change is appended to `ATTESTATIONS.jsonl`, a hash-chained ledger. Verify it yourself with `python3 scripts/verify_chain.py`.

<!--ATTEST:START-->
| Repo | HEAD | Signature (GitHub) | Signer | MANIFEST sha256 | OTS file | Release |
|---|---|---|---|---|---|---|
| [proofchain](https://github.com/alpha0az1omega-sketch/proofchain) | `e5d1ecc` | verified | GitHub web-flow | `d59536823daa38c2` | present | v1.0.0 |
| [AI-BLINDTEST](https://github.com/alpha0az1omega-sketch/AI-BLINDTEST) | `6b9349e` | verified | GitHub web-flow | `512d8e0b0192a7a9` | present | v1.0.0 |

Ledger entries: **2** · last state change: `2026-12-05T01:20Z` · chain head: `d39856a6101bb38f`
<!--ATTEST:END-->

Limits: the Action runs on GitHub's infrastructure and its commits are signed by GitHub, not by my GPG key. "Signature" means GitHub's own verification of the latest commit. The ledger proves the order and integrity of observations, not that the observed repositories are correct.

## Executable claims

Each row is a command that the Action re-runs every day (see `claims.json`). "reproduced" means the command exited successfully, nothing more: it does not say the underlying work is correct. Results are chained in `CLAIMS.jsonl`; verify with `python3 scripts/verify_chain.py CLAIMS.jsonl`.

<!--CLAIMS:START-->
| Claim | Domain | Status | Source commit | Re-run |
|---|---|---|---|---|
| **ledger-chain** — The attestation ledger hash chain is unbroken. | integrity | reproduced | this repo `self` | `python3 scripts/verify_chain.py` |
| **proofchain-no-sorry** — No `sorry` placeholder in proofchain's Lean sources (comments ignored). This does not show that the proofs compile. | mathematics | reproduced | [alpha0az1omega-sketch/proofchain](https://github.com/alpha0az1omega-sketch/proofchain) `e5d1ecc` | `python3 "$CLAIMS_HOME/scripts/check_no_sorry.py" lean_proofs` |

Claims ledger: **1** entries · last change: `2026-12-05T01:46Z` · chain head: `e5f4818ec078a934`
<!--CLAIMS:END-->

## Claims registry

Every claim comes with a way to prove it wrong.

| Claim | How to falsify it |
|---|---|
| Commits are GPG-signed | `git log --show-signature` on each repository |
| Manifests are anchored on Bitcoin | `ots verify MANIFEST.json.ots` |
| Manifest hashes match the files | `python3 scripts/verify_manifest.py` |
| This ledger was not rewritten | `python3 scripts/verify_chain.py` |
| Each ledger head is anchored on Bitcoin | `ots verify ots/<head>.txt.ots` (the `.txt` holds the head hash; see `ots/`) |
| No `sorry` placeholder in proofchain's Lean sources (not a compile check) | `python3 scripts/check_no_sorry.py lean_proofs` inside proofchain |

## Projects

| Repository | What it is | Stack |
|---|---|---|
| [proofchain](https://github.com/alpha0az1omega-sketch/proofchain) | Prototype that detects common DeFi patterns in Solidity, generates Lean 4 invariants, and checks them at runtime on a local Anvil chain. | Lean 4, Solidity, Python, Foundry |
| [AI-BLINDTEST](https://github.com/alpha0az1omega-sketch/AI-BLINDTEST) | Local LLM arena: Ollama models on structured tasks, each output hashed, checked by a Rust referee, and recorded in a hash-chained ledger. | Rust, Lean 4, Python, Ollama |

## Scope and limits

- Lean 4 proofs cover **structural invariants** (sums, positivity, bounds), not full economic or security correctness.
- ProofChain has only run on a **local chain**; it is not audited and not meant for real funds.
- I hold the signing key and run the pipelines myself: attestations show integrity and timing, not independent review.

## Identity

    Author   : Zacharie SYLLA <alpha0az1omega@gmail.com>
    GPG key  : 27D7 D0E9 8A47 D4A2 7124 CC53 EEC3 D5AE 9D2E 2290
    Anchoring: SHA-256 manifests + OpenTimestamps (Bitcoin)
    License  : AGPLv3
