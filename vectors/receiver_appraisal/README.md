# Receiver-Reliance Appraisal Vectors (Vendored, Attributed)

## Attribution & Limits
- **Vector author:** Xinghua Zhao (SynomosAI, Author of LGD — Lifecycle Governance Doctrine), ORCID [`0009-0001-0512-1237`](https://orcid.org/0009-0001-0512-1237).
- **Provenance:** Vendored byte-for-byte unchanged from `receiver-verdict-pack-don.zip` (outer SHA-256 `aa3ad267a0e48ebf9114ac5c4ce210268982546d1a5f93633ab02be75a4b89c5`, inner `receiver-verdict-pin-pack-v0.2.0.zip` SHA-256 `aa216b05e6caa75e7dac83ddf10845a1ecde3e8afbc98db8778ec075bb48c365`).
- **Limits:** Declared synthetic states; adoption zero. Issuer verification (`idemcore-verify receipt`) commits to what ran; receiver appraisal (`idemcore-verify appraise`) stays strictly outside the issuer's signature (`signed_by_issuer: false`).
- **Baseline preservation:** `idemcore-verifier` v1.0 commit `2cf910fa86b733fa2304fcdb2fc5c27847a0463c` remains untouched and pinned for Zenodo (`10.5281/zenodo.25773216`).

## Explicit `C05 / V07 / V21` Split (Adopted 2026-12-30)
The vendored v0.2 JSON files are kept verbatim and verified against `SHA256SUMS.txt`. They are **never** silently rewritten.

On 2026-12-30, both authors agreed on the following boundary (to be encoded with separate `signature_state` and `key_provenance` fields in pack v2 and implemented in `idemcore-verifier v1.1.0`):
- **Verified cryptographic failure under a provided, trusted key** (`signature_state="invalid"`, `key_provenance="trusted_provided"`, or `integrity="fail"`) -> **`REFUSE`**.
- **Missing key, missing `cryptography` dependency, or unproven denial on an intact record** (`key_provenance` in `{"missing_key", "crypto_unavailable", "unproven_denial"}`) -> **`NOT_EVALUABLE`**.

Accordingly, when running `idemcore_verify.appraisal` against the verbatim v0.2 packs:
- `don-vectors.json`: **19/20 match verbatim**, and **1/20 (`C05`)** is recorded as the explicitly adjudicated `REFUSE` vs pack-v0.2 `NOT EVALUABLE` split.
- `pin-pack-v0.2/vectors.json`: **26/28 match verbatim**, and **2/28 (`V07`, `V21`)** are recorded as the same explicitly adjudicated `REFUSE` vs pack-v0.2 `NOT EVALUABLE` split.
- `run_appraisal_vectors.py` additionally verifies the explicit v1.1 split variants (`C05a`/`C05b`, `V07a`/`V07b`, `V21a`/`V21b`), distinct authorised successor hash (`P03_successor`), and `ESCALATE` reviewer/deadline rules (missing reviewer/deadline -> `NOT_EVALUABLE`, expired deadline -> `REFUSE`, never silent escalation or auto-allow).

## Running & Double-Run Determinism
```bash
python3 vectors/receiver_appraisal/run_appraisal_vectors.py > /tmp/run1.txt
python3 vectors/receiver_appraisal/run_appraisal_vectors.py > /tmp/run2.txt
sha256sum /tmp/run1.txt /tmp/run2.txt
```
