# SPDX-License-Identifier: Apache-2.0
"""Salt minimum length, receipt sets (duplicate receipt_id), key trust at issued_at, and the canonical
preimage vector. Synthetic data only."""
import base64, contextlib, hashlib, io, json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.__main__ import main
from idemcore_verify.disclosure import MIN_SALT_BYTES, check_disclosure
from idemcore_verify import receipt_r6 as R

import importlib.util

def _require_cryptography(tc: unittest.TestCase) -> None:
    if importlib.util.find_spec("cryptography") is not None:
        return
    reason = "requires optional extra: pip install 'idemcore-verify[receipt]'"
    if "pytest" in sys.modules:
        import pytest  # type: ignore
        pytest.importorskip("cryptography", reason=reason)
    tc.skipTest(reason)

VD = os.path.join(HERE, "vectors")


def run(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = main(args)
    return rc, out.getvalue()


def load(name):
    with open(os.path.join(VD, name), encoding="utf-8") as f:
        return json.load(f)


class SaltLength(unittest.TestCase):
    def test_minimum_is_16_bytes(self):
        self.assertEqual(MIN_SALT_BYTES, 16)
        receipt = load("r6_draft_disclosure_hash_only_receipt.json")
        disc = load("r6_draft_disclosure_hash_only.json")
        self.assertTrue(check_disclosure(receipt, disc)["ok"])
        for n, want_short in ((1, True), (15, True), (16, False), (32, False)):
            d = dict(disc)
            d["salt"] = base64.urlsafe_b64encode(bytes(range(n))).decode().rstrip("=")
            res = check_disclosure(receipt, d)
            with self.subTest(n=n):
                self.assertEqual("E_DISCLOSURE_SALT_TOO_SHORT" in res["check_codes"], want_short, res)


class CanonicalPreimage(unittest.TestCase):
    def test_preimage_matches_vector(self):
        v = load("r6_draft_canonical_preimage.json")
        receipt = load(v["receipt_file"])
        body = {k: x for k, x in receipt.items() if k != "signature"}
        canon = R._canonical(body)
        dom = R.R6_DRAFT["signing_domain"]
        self.assertEqual(dom.hex(), v["signing_domain_prefix_hex"])
        self.assertEqual(canon.hex(), v["canonical_receipt_hex"])
        self.assertEqual(hashlib.sha256(canon).hexdigest(), v["canonical_receipt_sha256"])
        self.assertEqual((dom + canon).hex(), v["signing_preimage_hex"])
        self.assertEqual(hashlib.sha256(dom + canon).hexdigest(), v["signing_preimage_sha256"])
        self.assertNotIn(b"null", canon)

    def test_absent_and_null_optional_field_differ(self):
        receipt = load("r6_draft_receipt.json")
        self.assertNotIn("request_id", receipt)
        nul = load("r6_draft_negative_null_optional_field.json")
        self.assertIsNone(nul["request_id"])
        errs = R.check_receipt_format(nul, experimental=True)
        self.assertEqual(errs, ["field request_id must be str"])


class KeyTrust(unittest.TestCase):
    def rcpt(self, trust, *extra):
        return run(["receipt", os.path.join(VD, "r6_draft_receipt.json"), os.path.join(VD, "r6_draft.log"),
                    "--key", os.path.join(VD, "r6_draft_test_key.jwk.json"), "--trust",
                    os.path.join(VD, trust), "--json", *extra])

    def test_three_claims_reported_separately(self):
        _require_cryptography(self)
        rc, out = self.rcpt("r6_draft_trust_active.json")
        res = json.loads(out)
        self.assertEqual(rc, 0, out)
        self.assertTrue(res["signature_verified"])
        self.assertEqual(res["trust"], {"key_id": "ed25519:688ac2a5d02d30a6", "key_trusted_for_issuer": True,
                                        "key_trusted_at_issued_at": True})

    def test_rotation_after_issued_at_still_trusted(self):
        _require_cryptography(self)
        rc, out = self.rcpt("r6_draft_trust_rotated_after_issued.json")
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["trust"]["revoked_at"], "2026-12-10T00:00:00Z")

    def test_compromised_before_issued_at_rejected_with_valid_signature(self):
        _require_cryptography(self)
        rc, out = self.rcpt("r6_draft_trust_compromised.json")
        res = json.loads(out)
        self.assertEqual(rc, 1, out)
        self.assertTrue(res["signature_verified"])
        self.assertEqual(res["check_codes"], ["E_KEY_REVOKED"])
        self.assertFalse(res["trust"]["key_trusted_at_issued_at"])

    def test_receipt_set_with_trust(self):
        rc, out = run(["receipt-set", os.path.join(VD, "r6_draft_set_positive.json"), "--key",
                       os.path.join(VD, "r6_draft_set_keys.jwks.json"), "--trust",
                       os.path.join(VD, "r6_draft_trust_compromised.json"), "--json"])
        self.assertEqual(rc, 1, out)
        self.assertIn("E_KEY_REVOKED", json.loads(out)["check_codes"])


class ReceiptSet(unittest.TestCase):
    def test_structural_only_is_unverified(self):
        rc, out = run(["receipt-set", os.path.join(VD, "r6_draft_set_positive.json"), "--structural-only", "--json"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["status"], "UNVERIFIED")

    def test_duplicate_is_detected_without_signatures(self):
        rc, out = run(["receipt-set", os.path.join(VD, "r6_draft_set_negative_duplicate_receipt_id.json"),
                       "--structural-only", "--json"])
        self.assertEqual(rc, 1, out)
        self.assertEqual(json.loads(out)["check_codes"], ["E_DUPLICATE_RECEIPT_ID"])


if __name__ == "__main__":
    unittest.main()
