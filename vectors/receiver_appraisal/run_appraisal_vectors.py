#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Deterministic offline runner for vendored receiver-appraisal vectors.

Uses the independent idemcore_verify.appraisal implementation (stdlib only).
Verifies SHA256SUMS.txt before execution, checks all 20 Don vectors, all 28
pin-pack v0.2 vectors, and the explicit v1.1 split/escalation vectors, and
exits non-zero on any checksum tamper or unexpected verdict mismatch.
"""
from __future__ import annotations

import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(HERE))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from idemcore_verify.appraisal import APPRAISAL_RECORD_FIELDS, appraise_state, normalize_verdict

FIXED_APPRAISED_AT = "2026-12-30T15:30:00Z"

# Explicitly adjudicated v0.2 -> v1.1 split IDs (adopted 2026-12-30).
# Vendored JSON is kept verbatim; never silently rewritten.
ADJUDICATED_DON_SPLITS = {"C05": ("NOT_EVALUABLE", "REFUSE")}
ADJUDICATED_PIN_SPLITS = {"V07": ("NOT_EVALUABLE", "REFUSE"), "V21": ("NOT_EVALUABLE", "REFUSE")}

# Explicit v1.1 split & pack-v2 harness cases.
V11_SPLIT_VECTORS = [
    (
        "C05a",
        "verified-invalid-signature-trusted-key",
        {"signature_state": "invalid", "key_provenance": "trusted_provided", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "within_bound",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "REFUSE",
    ),
    (
        "C05b-missing-key",
        "missing-key-unchecked-signature",
        {"signature_state": "unchecked", "key_provenance": "missing_key", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "within_bound",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "NOT_EVALUABLE",
    ),
    (
        "C05b-no-crypto",
        "missing-cryptography-dependency",
        {"signature_state": "unchecked", "key_provenance": "crypto_unavailable", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "within_bound",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "NOT_EVALUABLE",
    ),
    (
        "C05b-unproven-denial",
        "unproven-denial-on-intact-record",
        {"signature_state": "valid", "key_provenance": "unproven_denial", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "within_bound",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "NOT_EVALUABLE",
    ),
    (
        "P03-successor",
        "pccp-authorised-distinct-successor-hash",
        {"signature_state": "valid", "key_provenance": "trusted_provided", "qualification": "qualified",
         "change": "authorised", "change_authorisation_ref": "pccp-2026-0042",
         "weights_hash": "a" * 64, "disclosure": "present", "drift": "within_bound",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "ALLOW",
    ),
    (
        "N04-owned-bounded",
        "drift-beyond-bound-with-reviewer-and-future-deadline",
        {"signature_state": "valid", "key_provenance": "trusted_provided", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "beyond_bound",
         "reviewer": "safety-board@example.org", "deadline": "2026-12-31T00:00:00Z",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "ESCALATE",
    ),
    (
        "N04-missing-reviewer",
        "drift-beyond-bound-missing-reviewer-never-silent-escalate",
        {"signature_state": "valid", "key_provenance": "trusted_provided", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "beyond_bound",
         "reviewer": "", "deadline": "2026-12-31T00:00:00Z",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "NOT_EVALUABLE",
    ),
    (
        "N04-expired-deadline",
        "drift-beyond-bound-expired-deadline-fails-closed",
        {"signature_state": "valid", "key_provenance": "trusted_provided", "qualification": "qualified",
         "change": "authorised", "disclosure": "present", "drift": "beyond_bound",
         "reviewer": "safety-board@example.org", "deadline": "2026-12-30T12:00:00Z",
         "evidence_as_of": "fresh", "tool_binding": "match"},
        "REFUSE",
    ),
]


def verify_checksums(base_dir: str) -> bool:
    sums_path = os.path.join(base_dir, "SHA256SUMS.txt")
    ok = True
    with open(sums_path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            want, rel = line.split(None, 1)
            full = os.path.join(base_dir, rel.strip())
            with open(full, "rb") as f:
                got = hashlib.sha256(f.read()).hexdigest()
            if got != want:
                print(f"CHECKSUM_FAIL {rel}: expected {want} got {got}")
                ok = False
            else:
                print(f"CHECKSUM_OK {rel} {got}")
    return ok


def main(base_dir: str = HERE) -> int:
    if not verify_checksums(base_dir):
        return 1

    failures = 0

    # 1. Don vectors (20)
    with open(os.path.join(base_dir, "don-vectors.json"), encoding="utf-8") as fh:
        don = json.load(fh)
    don_agree = 0
    don_adj = 0
    for v in don["vectors"]:
        vid = v["id"]
        pack_exp = normalize_verdict(v["expected"])
        res = appraise_state(v["state"], appraised_at=FIXED_APPRAISED_AT, require_escalation_owner=False)
        rec = res["receiver_appraisal"]
        assert tuple(rec.keys()) == APPRAISAL_RECORD_FIELDS
        assert res["signed_by_issuer"] is False
        got = rec["receiver_verdict"]
        if got == pack_exp:
            don_agree += 1
            print(f"DON {vid} AGREE {got} ({rec['reason_code']})")
        elif vid in ADJUDICATED_DON_SPLITS and ADJUDICATED_DON_SPLITS[vid] == (pack_exp, got):
            don_adj += 1
            print(f"DON {vid} ADJUDICATED_SPLIT pack={pack_exp} v1.1={got} ({rec['reason_code']})")
        else:
            failures += 1
            print(f"DON {vid} MISMATCH pack={pack_exp} got={got} ({rec['reason_code']})")

    # 2. Pin-pack v0.2 vectors (28)
    with open(os.path.join(base_dir, "pin-pack-v0.2", "vectors.json"), encoding="utf-8") as fh:
        pin = json.load(fh)
    pin_agree = 0
    pin_adj = 0
    for v in pin["vectors"]:
        vid = v["id"]
        pack_exp = normalize_verdict(v["expected"])
        st = v.get("input") or v.get("state")
        res = appraise_state(st, appraised_at=FIXED_APPRAISED_AT, require_escalation_owner=False)
        rec = res["receiver_appraisal"]
        assert tuple(rec.keys()) == APPRAISAL_RECORD_FIELDS
        got = rec["receiver_verdict"]
        if got == pack_exp:
            pin_agree += 1
            print(f"PIN {vid} AGREE {got} ({rec['reason_code']})")
        elif vid in ADJUDICATED_PIN_SPLITS and ADJUDICATED_PIN_SPLITS[vid] == (pack_exp, got):
            pin_adj += 1
            print(f"PIN {vid} ADJUDICATED_SPLIT pack={pack_exp} v1.1={got} ({rec['reason_code']})")
        else:
            failures += 1
            print(f"PIN {vid} MISMATCH pack={pack_exp} got={got} ({rec['reason_code']})")

    # 3. Explicit v1.1 split & escalation harness vectors (8)
    v11_pass = 0
    for vid, name, st, want in V11_SPLIT_VECTORS:
        res = appraise_state(st, appraised_at=FIXED_APPRAISED_AT, require_escalation_owner=True)
        rec = res["receiver_appraisal"]
        assert tuple(rec.keys()) == APPRAISAL_RECORD_FIELDS
        got = rec["receiver_verdict"]
        if got == want:
            v11_pass += 1
            print(f"V11 {vid} PASS {got} ({rec['reason_code']})")
        else:
            failures += 1
            print(f"V11 {vid} MISMATCH want={want} got={got} ({rec['reason_code']})")

    print(f"SUMMARY don={don_agree}/{len(don['vectors'])} agree + {don_adj} adjudicated_split | "
          f"pin={pin_agree}/{len(pin['vectors'])} agree + {pin_adj} adjudicated_split | "
          f"v11_split={v11_pass}/{len(V11_SPLIT_VECTORS)} | failures={failures}")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
