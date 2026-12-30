# SPDX-License-Identifier: Apache-2.0
"""Tests for receiver-reliance appraisal (v1.1.0) and training_provenance_ref (-03 Section 7.4).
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
    VERDICT_PRECEDENCE,
    appraise_receipt,
    appraise_state,
    verify_training_provenance_ref,
)

VD = os.path.join(HERE, "vectors")
APPRAISAL_VECTORS_DIR = os.path.join(ROOT, "vectors", "receiver_appraisal")
FIXED_TS = "2026-12-30T15:30:00Z"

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
        res = appraise_state(
            {"signature_state": "valid", "key_provenance": "trusted_provided",
             "qualification": "qualified", "change": "authorised", "disclosure": "present",
             "drift": "within_bound", "evidence_as_of": "fresh", "tool_binding": "match"},
            appraised_at=FIXED_TS,
        )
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
        # Compound fault: REFUSE + NOT_EVALUABLE + STALE + ESCALATE -> REFUSE wins, secondaries retained.
        res = appraise_state(
            {"signature_state": "valid", "key_provenance": "trusted_provided",
             "qualification": "retired", "change": "unauthorised", "disclosure": "missing",
             "drift": "beyond_bound", "reviewer": "board@example.org",
             "deadline": "2026-12-31T00:00:00Z", "evidence_as_of": "stale",
             "envelope": "verified", "upstream": "verified"},
            appraised_at=FIXED_TS,
        )
        self.assertEqual(res["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        self.assertIn("disclosure_missing", res["secondary_reason_codes"])
        self.assertIn("model_no_longer_qualified", res["secondary_reason_codes"])
        self.assertIn("drift_beyond_bound", res["secondary_reason_codes"])

    def test_c05_v07_v21_split(self):
        base = {
            "qualification": "qualified", "change": "authorised", "disclosure": "present",
            "drift": "within_bound", "evidence_as_of": "fresh", "tool_binding": "match",
        }
        # Verified invalid signature under trusted key -> REFUSE.
        r_refuse = appraise_state({**base, "signature_state": "invalid", "key_provenance": "trusted_provided"}, appraised_at=FIXED_TS)
        self.assertEqual(r_refuse["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        # Missing key / crypto unavailable / unproven denial on intact record -> NOT_EVALUABLE.
        for prov, sig in (("missing_key", "unchecked"), ("crypto_unavailable", "unchecked"), ("unproven_denial", "valid")):
            with self.subTest(key_provenance=prov):
                r_ne = appraise_state({**base, "signature_state": sig, "key_provenance": prov}, appraised_at=FIXED_TS)
                self.assertEqual(r_ne["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")

    def test_escalation_owner_deadline_and_timeout(self):
        base = {
            "signature_state": "valid", "key_provenance": "trusted_provided",
            "qualification": "qualified", "change": "authorised", "disclosure": "present",
            "drift": "beyond_bound", "evidence_as_of": "fresh", "tool_binding": "match",
        }
        # Named reviewer + future deadline -> ESCALATE.
        r_ok = appraise_state({**base, "reviewer": "qa@example.org", "deadline": "2026-12-31T00:00:00Z"}, appraised_at=FIXED_TS)
        self.assertEqual(r_ok["receiver_appraisal"]["receiver_verdict"], "ESCALATE")
        # Missing reviewer -> NOT_EVALUABLE (never silent escalation).
        r_no_rev = appraise_state({**base, "deadline": "2026-12-31T00:00:00Z"}, appraised_at=FIXED_TS)
        self.assertEqual(r_no_rev["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        # Missing deadline -> NOT_EVALUABLE.
        r_no_dl = appraise_state({**base, "reviewer": "qa@example.org"}, appraised_at=FIXED_TS)
        self.assertEqual(r_no_dl["receiver_appraisal"]["receiver_verdict"], "NOT_EVALUABLE")
        # Expired deadline -> fails closed (REFUSE, never ALLOW).
        r_exp = appraise_state({**base, "reviewer": "qa@example.org", "deadline": "2026-12-30T10:00:00Z"}, appraised_at=FIXED_TS)
        self.assertEqual(r_exp["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        self.assertEqual(r_exp["escalation"]["status"], "expired")

    def test_lifecycle_profiles_draft04_vs_draft03(self):
        retired = {
            "signature_state": "valid", "key_provenance": "trusted_provided",
            "qualification": "retired", "change": "authorised", "disclosure": "present",
            "drift": "within_bound", "evidence_as_of": "fresh", "tool_binding": "match",
        }
        r04 = appraise_state(retired, profile="draft-04-proposal", appraised_at=FIXED_TS)
        r03 = appraise_state(retired, profile="draft-03", appraised_at=FIXED_TS)
        self.assertEqual(r04["receiver_appraisal"]["receiver_verdict"], "STALE")
        self.assertEqual(r03["receiver_appraisal"]["receiver_verdict"], "REFUSE")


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
        # Match.
        bundle_ok = {"receipt_sha256": "c" * 64, "weights_hash": r["weights_hash"]}
        self.assertEqual(verify_training_provenance_ref(r, bundle_ok, required=True), (None, None))
        # Digest mismatch -> REFUSE.
        bundle_bad_digest = {"receipt_sha256": "d" * 64, "weights_hash": r["weights_hash"]}
        self.assertEqual(verify_training_provenance_ref(r, bundle_bad_digest, required=True)[0], "REFUSE")
        # Weights hash mismatch -> REFUSE.
        bundle_bad_weights = {"receipt_sha256": "c" * 64, "weights_hash": "0" * 64}
        self.assertEqual(verify_training_provenance_ref(r, bundle_bad_weights, required=True)[0], "REFUSE")
        # Required but unavailable -> NOT_EVALUABLE.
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
        # Clean signed receipt -> ALLOW.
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
        # Tampered signature -> REFUSE.
        bad_sig = appraise_receipt(
            os.path.join(VD, "r6_draft_negative_tampered_signature.json"),
            os.path.join(VD, "r6_draft.log"),
            key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
            policy=self.GOOD_POLICY,
            appraised_at=FIXED_TS,
        )
        self.assertEqual(bad_sig["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        self.assertIn("E_SIGNATURE_INVALID", bad_sig["issuer_verification"]["check_codes"])
        # Compromised/revoked trust file -> REFUSE.
        revoked = appraise_receipt(
            os.path.join(VD, "r6_draft_receipt.json"),
            os.path.join(VD, "r6_draft.log"),
            key_path=os.path.join(VD, "r6_draft_test_key.jwk.json"),
            trust_path=os.path.join(VD, "r6_draft_trust_compromised.json"),
            policy=self.GOOD_POLICY,
            appraised_at=FIXED_TS,
        )
        self.assertEqual(revoked["receiver_appraisal"]["receiver_verdict"], "REFUSE")
        # Retired model with valid signature -> STALE.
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
                json.dump({"signature_state": "valid", "key_provenance": "trusted_provided",
                           "qualification": "retired", "evidence_as_of": "fresh"}, fh)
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

        # Tamper test on a copy: mutating don-vectors.json fails checksum check.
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
