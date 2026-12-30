# SPDX-License-Identifier: Apache-2.0
"""Tests for receiver-reliance appraisal (v1.1.1) and training_provenance_ref (-03 Section 7.4).

Includes 40+ closed-shape declared-state probes crediting Xinghua Zhao
(SynomosAI, ORCID 0009-0001-0512-1237) for discovering the fail-open
declared-state entrance and unparseable-deadline boundary on v1.1.0.
Synthetic data only.
"""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from idemcore_verify.__main__ import main
from idemcore_verify import receipt_r6 as R
from idemcore_verify.appraisal import (
    APPRAISAL_RECORD_FIELDS,
    DON_REQUIRED_FIELDS,
    PIN_REQUIRED_FIELDS,
    VERDICT_PRECEDENCE,
    appraise_receipt,
    appraise_state,
    verify_training_provenance_ref,
)

VD = os.path.join(HERE, "vectors")
APPRAISAL_VECTORS_DIR = os.path.join(ROOT, "vectors", "receiver_appraisal")
FIXED_TS = "2026-12-30T15:30:00Z"

CLEAN_DON_V11 = {
    "signature_state": "valid",
    "key_provenance": "trusted_provided",
    "qualification": "qualified",
    "change": "authorised",
    "disclosure": "present",
    "drift": "within_bound",
    "evidence_as_of": "fresh",
    "tool_binding": "match",
    "level": "L3",
    "log_checked": True,
    "condition": "none",
    "envelope": "verified",
    "upstream": "verified",
}

CLEAN_P01 = {
    "signature": "valid",
    "key": "ok",
    "qualification": "qualified",
    "change": "authorised",
    "disclosure": "present",
    "drift": "within_bound",
    "evidence_as_of": "fresh",
    "tool_binding": "match",
    "level": "L3",
    "log_checked": True,
    "condition": "none",
    "envelope": "verified",
    "upstream": "verified",
}

CLEAN_V01 = {
    "integrity": "pass",
    "identity_pinned": True,
    "binding": "match",
    "clearance": "present",
    "status": "fresh",
    "revoked_at_relation": "none",
    "valid_until": "future",
    "control": "declared_fail_failed",
    "condition": "none",
    "escalation": "none",
    "restore": "none",
}

_NO_CRYPTO = {n: None for n in list(sys.modules) + [
    "cryptography", "cryptography.exceptions", "cryptography.hazmat",
    "cryptography.hazmat.primitives", "cryptography.hazmat.primitives.asymmetric",
    "cryptography.hazmat.primitives.asymmetric.ed25519"]
    if n == "cryptography" or n.startswith("cryptography.")}


def _require_cryptography(tc: unittest.TestCase) -> None:
    if importlib.util.find_spec("cryptography") is not None:
        return
    reason = "requires optional extra: pip install 'idemcore-verify[receipt]'"
    if "pytest" in sys.modules:
        import pytest  # type: ignore
        pytest.importorskip("cryptography", reason=reason)
    tc.skipTest(reason)


def _run_cli(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = main(args)
    return rc, out.getvalue(), err.getvalue()


class AppraisalSchemaAndPrecedence(unittest.TestCase):
    def test_12_field_schema_and_unsigned(self):
        res = appraise_state(CLEAN_DON_V11, appraised_at=FIXED_TS)
        self.assertFalse(res["signed_by_issuer"])
        rec = res["receiver_appraisal"]
        self.assertEqual(tuple(rec.keys()), APPRAISAL_RECORD_FIELDS)
        self.assertEqual(len(rec), 12)
        self.assertEqual(rec["receiver_verdict"], "ALLOW")
        self.assertEqual(rec["appraised_at"], FIXED_TS)

    def test_precedence_order(self):
        self.assertEqual(
            VERDICT_PRECEDENCE,
            ("REFUSE", "NOT_EVALUABLE", "STALE", "ESCALATE", "ALLOW_CONDITIONAL", "ALLOW"),
        )
        res = appraise_state(
            {**CLEAN_DON_V11, "qualification": "retired", "change": "unauthorised", "disclosure": "missing",
             "drift": "beyond_bound", "reviewer": "board@example.org",
             "deadline": "2026-12-31T00:00:00Z", "evidence_as_of": "stale"},
            appraised_at=FIXED_TS,
        )
        self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        self.assertIn("disclosure_missing", res["secondary_reason_codes"])
        self.assertIn("model_no_longer_qualified", res["secondary_reason_codes"])
        self.assertIn("drift_beyond_bound", res["secondary_reason_codes"])

    def test_c05_v07_v21_split(self):
        r_refuse = appraise_state({**CLEAN_DON_V11, "signature_state": "invalid", "key_provenance": "trusted_provided"}, appraised_at=FIXED_TS)
        self.assertEqual(r_refuse["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        for prov, sig in (("missing_key", "unchecked"), ("crypto_unavailable", "unchecked"), ("unproven_denial", "valid")):
            with self.subTest(key_provenance=prov):
                r_ne = appraise_state({**CLEAN_DON_V11, "signature_state": sig, "key_provenance": prov}, appraised_at=FIXED_TS)
                self.assertEqual(r_ne["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")

    def test_escalation_owner_deadline_unparseable_and_timeout(self):
        base = {**CLEAN_DON_V11, "drift": "beyond_bound"}
        # Named reviewer + future RFC 3339 deadline -> ESCALATE.
        r_ok = appraise_state({**base, "reviewer": "qa@example.org", "deadline": "2026-12-31T00:00:00Z"}, appraised_at=FIXED_TS)
        self.assertEqual(r_ok["receiver_appraisal"]["receiver_verdict"], "ESCALATE")
        # Missing reviewer -> NOT_EVALUABLE (never silent escalation).
        r_no_rev = appraise_state({**base, "deadline": "2026-12-31T00:00:00Z"}, appraised_at=FIXED_TS)
        self.assertEqual(r_no_rev["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        # Missing deadline -> NOT_EVALUABLE.
        r_no_dl = appraise_state({**base, "reviewer": "qa@example.org"}, appraised_at=FIXED_TS)
        self.assertEqual(r_no_dl["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        # Unparseable deadline ('tomorrow' or invalid calendar date) with named reviewer -> NOT_EVALUABLE.
        for bad_dl in ("tomorrow", "2026-02-30T00:00:00Z", "next-week", "2026-12-31"):
            with self.subTest(deadline=bad_dl):
                r_bad = appraise_state({**base, "reviewer": "qa@example.org", "deadline": bad_dl}, appraised_at=FIXED_TS)
                self.assertEqual(r_bad["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
                self.assertEqual(r_bad["receiver_appraisal"]["reason_code"], "escalation_owner_or_deadline_missing")
                self.assertEqual(r_bad["escalation"]["status"], "unparseable_deadline")
        # Expired deadline -> strict fail-closed REFUSE default (never ALLOW).
        r_exp = appraise_state({**base, "reviewer": "qa@example.org", "deadline": "2026-12-30T10:00:00Z"}, appraised_at=FIXED_TS)
        self.assertEqual(r_exp["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        self.assertEqual(r_exp["escalation"]["status"], "expired")
        # Expired deadline with opt-in STALE receiver-policy knob -> STALE (still fail-closed).
        r_stale = appraise_state({**base, "reviewer": "qa@example.org", "deadline": "2026-12-30T10:00:00Z", "escalation_timeout_outcome": "STALE"}, appraised_at=FIXED_TS)
        self.assertEqual(r_stale["receiver_appraisal"]["receiver_verdict"], "STALE")

    def test_lifecycle_profiles_draft04_vs_draft03(self):
        retired = {**CLEAN_DON_V11, "qualification": "retired"}
        r04 = appraise_state(retired, profile="draft-04-proposal", appraised_at=FIXED_TS)
        r03 = appraise_state(retired, profile="draft-03", appraised_at=FIXED_TS)
        self.assertEqual(r04["receiver_appraisal"]["receiver_verdict"], "STALE")
        self.assertEqual(r03["receiver_appraisal"]["receiver_verdict"], "REFUSE")


class ClosedShapeDeclaredStateProbes(unittest.TestCase):
    """Reproduces all 40+ closed-shape probes reported by Xinghua Zhao on v1.1.0."""

    def test_empty_state_fails_closed_api_and_cli(self):
        res = appraise_state({}, appraised_at=FIXED_TS)
        self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        self.assertEqual(res["receiver_appraisal"]["reason_code"], "declared_state_empty")
        with tempfile.TemporaryDirectory() as td:
            sp = os.path.join(td, "empty.json")
            with open(sp, "w", encoding="utf-8") as fh:
                fh.write("{}")
            rc, out, _ = _run_cli(["appraise", "--state", sp, "--appraised-at", FIXED_TS, "--json"])
            self.assertEqual(rc, 1)
            self.assertEqual(json.loads(out)["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")

    def test_deleting_any_single_don_field_from_p01_returns_not_evaluable(self):
        self.assertEqual(len(DON_REQUIRED_FIELDS), 13)
        self.assertEqual(appraise_state(CLEAN_P01, appraised_at=FIXED_TS)["receiver_appraisal"]["receiver_verdict"], "ALLOW")
        for field in DON_REQUIRED_FIELDS:
            with self.subTest(deleted_don_field=field):
                mutated = {k: v for k, v in CLEAN_P01.items() if k != field}
                res = appraise_state(mutated, appraised_at=FIXED_TS)
                self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE", f"deleting {field} must not ALLOW")
                self.assertEqual(res["receiver_appraisal"]["reason_code"], f"missing_required_field:{field}")

    def test_deleting_any_single_pin_field_from_v01_returns_not_evaluable(self):
        self.assertEqual(len(PIN_REQUIRED_FIELDS), 11)
        self.assertEqual(appraise_state(CLEAN_V01, appraised_at=FIXED_TS)["receiver_appraisal"]["receiver_verdict"], "ALLOW")
        for field in PIN_REQUIRED_FIELDS:
            with self.subTest(deleted_pin_field=field):
                mutated = {k: v for k, v in CLEAN_V01.items() if k != field}
                res = appraise_state(mutated, appraised_at=FIXED_TS)
                self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE", f"deleting {field} must not ALLOW")
                self.assertEqual(res["receiver_appraisal"]["reason_code"], f"missing_required_field:{field}")

    def test_unknown_enum_values_return_not_evaluable(self):
        cases = [
            (CLEAN_P01, "qualification", "maybe_qualified"),
            (CLEAN_DON_V11, "signature_state", "mostly_valid"),
            (CLEAN_P01, "signature", "mostly_valid"),
            (CLEAN_P01, "drift", "slight_drift"),
            (CLEAN_DON_V11, "key_provenance", "self_attested"),
            (CLEAN_V01, "clearance", "verbal_ok"),
            (CLEAN_V01, "integrity", "probably_pass"),
        ]
        for base, field, bad_val in cases:
            with self.subTest(field=field, bad_val=bad_val):
                res = appraise_state({**base, field: bad_val}, appraised_at=FIXED_TS)
                self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
                self.assertEqual(res["receiver_appraisal"]["reason_code"], f"unknown_enum_value:{field}")

    def test_wrong_typed_and_null_fields_return_not_evaluable(self):
        cases = [
            (CLEAN_P01, "qualification", 123),
            (CLEAN_P01, "qualification", None),
            (CLEAN_P01, "qualification", ["qualified"]),
            (CLEAN_P01, "qualification", True),
            (CLEAN_P01, "log_checked", "true"),
            (CLEAN_V01, "identity_pinned", "true"),
            (CLEAN_V01, "clearance", None),
        ]
        for base, field, bad_val in cases:
            with self.subTest(field=field, bad_val=bad_val):
                res = appraise_state({**base, field: bad_val}, appraised_at=FIXED_TS)
                self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
                self.assertEqual(res["receiver_appraisal"]["reason_code"], f"invalid_field_type:{field}")

    def test_unknown_extra_fields_never_silently_allow(self):
        for name, base in (("P01", CLEAN_P01), ("V01", CLEAN_V01)):
            with self.subTest(base=name):
                res = appraise_state({**base, "extra_unknown_field": 1}, appraised_at=FIXED_TS)
                self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
                self.assertEqual(res["receiver_appraisal"]["reason_code"], "unknown_state_field:extra_unknown_field")


class TrainingProvenanceRef(unittest.TestCase):
    def _base_receipt(self):
        with open(os.path.join(VD, "r6_draft_receipt.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_r6_schema_accepts_valid_training_provenance_ref(self):
        r = self._base_receipt()
        r["training_provenance_ref"] = {
            "training_receipt_sha256": "a" * 64,
            "oms_bundle_sha256": "b" * 64,
        }
        self.assertEqual(R.check_receipt_format(r, experimental=True), [])

    def test_r6_schema_rejects_malformed_training_provenance_ref(self):
        for bad, want_code in (
            (None, "E_FIELD_TYPE"),
            ({}, "E_FIELD_TYPE"),
            ({"unknown_key": "a" * 64}, "E_UNKNOWN_FIELD"),
            ({"training_receipt_sha256": "NOT_HEX"}, "E_HASH_FORMAT"),
            ({"training_bundle_merkle_root": "A" * 64}, "E_HASH_FORMAT"),
        ):
            with self.subTest(bad=bad):
                r = self._base_receipt()
                r["training_provenance_ref"] = bad
                errs = R.check_receipt_format(r, experimental=True)
                self.assertTrue(errs)
                self.assertEqual(R.format_error_code(errs[0]), want_code)

    def test_dereferencing_match_mismatch_and_unavailable(self):
        r = self._base_receipt()
        r["training_provenance_ref"] = {"training_receipt_sha256": "c" * 64}
        bundle_ok = {"receipt_sha256": "c" * 64, "weights_hash": r["weights_hash"]}
        self.assertEqual(verify_training_provenance_ref(r, bundle_ok, required=True), (None, None))
        bundle_bad_digest = {"receipt_sha256": "d" * 64, "weights_hash": r["weights_hash"]}
        self.assertEqual(verify_training_provenance_ref(r, bundle_bad_digest, required=True)[0], "REFUSE")
        bundle_bad_weights = {"receipt_sha256": "c" * 64, "weights_hash": "0" * 64}
        self.assertEqual(verify_training_provenance_ref(r, bundle_bad_weights, required=True)[0], "REFUSE")
        self.assertEqual(verify_training_provenance_ref(r, None, required=True)[0], "NOT_EVALUABLE")


class EndToEndReceiptAppraisal(unittest.TestCase):
    GOOD_POLICY = {"model_qualification_state": "qualified", "evidence_as_of": "fresh", "policy_ref": "pol-1"}

    def test_missing_key_is_not_evaluable(self):
        res = appraise_receipt(
            os.path.join(VD, "r6_draft_receipt.json"),
            os.path.join(VD, "r6_draft.log"),
            policy=self.GOOD_POLICY,
            appraised_at=FIXED_TS,
        )
        self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        self.assertIn("E_SIGNATURE_NOT_CHECKED", res["issuer_verification"]["check_codes"])

    def test_missing_cryptography_is_not_evaluable(self):
        with patch.dict(sys.modules, _NO_CRYPTO):
            res = appraise_receipt(
                os.path.join(VD, "r6_draft_receipt.json"),
                os.path.join(VD, "r6_draft.log"),
                key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
                policy=self.GOOD_POLICY,
                appraised_at=FIXED_TS,
            )
        self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        self.assertIn("E_CRYPTO_UNAVAILABLE", res["issuer_verification"]["check_codes"])

    def test_valid_receipt_and_tamper_cases_with_crypto(self):
        _require_cryptography(self)
        ok = appraise_receipt(
            os.path.join(VD, "r6_draft_receipt.json"),
            os.path.join(VD, "r6_draft.log"),
            key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
            trust_path=os.path.join(VD, "r6_draft_trust_active.json"),
            policy=self.GOOD_POLICY,
            appraised_at=FIXED_TS,
        )
        self.assertTrue(ok["issuer_verification"]["ok"])
        self.assertEqual(ok["receiver_appraisal"]["receiver_verdict"], "ALLOW")
        bad_sig = appraise_receipt(
            os.path.join(VD, "r6_draft_negative_tampered_signature.json"),
            os.path.join(VD, "r6_draft.log"),
            key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
            policy=self.GOOD_POLICY,
            appraised_at=FIXED_TS,
        )
        self.assertEqual(bad_sig["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        self.assertIn("E_SIGNATURE_INVALID", bad_sig["issuer_verification"]["check_codes"])
        revoked = appraise_receipt(
            os.path.join(VD, "r6_draft_receipt.json"),
            os.path.join(VD, "r6_draft.log"),
            key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
            trust_path=os.path.join(VD, "r6_draft_trust_compromised.json"),
            policy=self.GOOD_POLICY,
            appraised_at=FIXED_TS,
        )
        self.assertEqual(revoked["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        retired = appraise_receipt(
            os.path.join(VD, "r6_draft_receipt.json"),
            os.path.join(VD, "r6_draft.log"),
            key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
            policy={**self.GOOD_POLICY, "model_qualification_state": "retired"},
            appraised_at=FIXED_TS,
        )
        self.assertTrue(retired["issuer_verification"]["ok"])
        self.assertEqual(retired["receiver_appraisal"]["receiver_verdict"], "STALE")

    def test_cli_appraise_state_json(self):
        with tempfile.TemporaryDirectory() as td:
            sp = os.path.join(td, "state.json")
            with open(sp, "w", encoding="utf-8") as fh:
                json.dump({**CLEAN_DON_V11, "qualification": "retired"}, fh)
            rc, out, _ = _run_cli(["appraise", "--state", sp, "--appraised-at", FIXED_TS, "--json"])
            self.assertEqual(rc, 1)
            doc = json.loads(out)
            self.assertEqual(doc["receiver_appraisal"]["receiver_verdict"], "STALE")
            self.assertFalse(doc["signed_by_issuer"])


class VendoredAppraisalVectors(unittest.TestCase):
    def test_double_run_byte_identical_and_tamper_detection(self):
        sys.path.insert(0, APPRAISAL_VECTORS_DIR)
        import run_appraisal_vectors as runner

        def capture(base_dir):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = runner.main(base_dir)
            return rc, buf.getvalue()

        rc1, out1 = capture(APPRAISAL_VECTORS_DIR)
        rc2, out2 = capture(APPRAISAL_VECTORS_DIR)
        self.assertEqual(rc1, 0, out1)
        self.assertEqual(rc2, 0, out2)
        self.assertEqual(out1, out2)
        self.assertEqual(hashlib.sha256(out1.encode()).hexdigest(), hashlib.sha256(out2.encode()).hexdigest())
        self.assertIn("failures=0", out1)

        with tempfile.TemporaryDirectory() as td:
            copy_dir = os.path.join(td, "ra")
            shutil.copytree(APPRAISAL_VECTORS_DIR, copy_dir)
            dp = os.path.join(copy_dir, "don-vectors.json")
            with open(dp, encoding="utf-8") as fh:
                txt = fh.read()
            with open(dp, "w", encoding="utf-8") as fh:
                fh.write(txt.replace('"expected": "STALE"', '"expected": "ALLOW"', 1))
            rc_bad, out_bad = capture(copy_dir)
            self.assertEqual(rc_bad, 1)
            self.assertIn("CHECKSUM_FAIL", out_bad)


if __name__ == "__main__":
    unittest.main()
