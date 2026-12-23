# SPDX-License-Identifier: Apache-2.0
"""Signed refusal binding: a signed refusal is accepted only for the request it refused.

The replay case (same signature, changed payment amount under the same mandate, expected reject) and the
binding of mandate_version, request_digest and refusal_reason_code were suggested by Eshaan Jain
(@eshaanjain26) in https://github.com/ossf/ai-ml-security/issues/66. Synthetic data only."""
import base64, hashlib, json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify import signed_refusal as S

VD = os.path.join(HERE, "vectors")
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False


def load(name):
    with open(os.path.join(VD, name), encoding="utf-8") as fh:
        return json.load(fh)


def b64u(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


class SignedRefusalVectors(unittest.TestCase):
    doc = load("signed_refusal_vectors.json")

    def vec(self, vid):
        return next(v for v in self.doc["vectors"] if v["id"] == vid)

    def check(self, v):
        return S.check_signed_refusal(v["refusal"], v["request"], v.get("public_key", self.doc["public_key"]),
                                      expected_reason_code=v.get("expected_reason_code"))

    def test_domain_prefix(self):
        self.assertEqual(S.SIGNING_DOMAIN, b"idemcore-refusal/r1\n")
        self.assertEqual(S.SIGNING_DOMAIN.hex(), self.doc["signing_domain_prefix_hex"])
        self.assertNotEqual(S.SIGNING_DOMAIN, b"idemcore-receipt/r1\n")

    def test_canonical_request_and_preimage(self):
        v = self.vec("valid-signed-refusal")
        self.assertEqual(S.canonical(v["request"]).hex(), self.doc["canonical_request_hex"])
        self.assertEqual(hashlib.sha256(S.canonical(v["request"])).hexdigest(), self.doc["request_digest"])
        self.assertEqual(v["refusal"]["request_digest"], self.doc["request_digest"])
        self.assertEqual(S.signing_preimage(v["refusal"]).hex(), self.doc["signing_preimage_hex"])
        body = S.canonical({k: x for k, x in v["refusal"].items() if k != "signature"})
        for f in S.BOUND_FIELDS:
            self.assertIn(json.dumps(f).encode(), body)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_every_vector_gets_its_expected_result(self):
        ids = set()
        for v in self.doc["vectors"]:
            ids.add(v["id"])
            res = self.check(v)
            with self.subTest(v=v["id"]):
                self.assertEqual(res.ok, v["expect"] == "accept", res.as_dict())
                self.assertEqual(res.check_codes, v["expected_check_codes"], res.as_dict())
        for want in ("valid-signed-refusal", "replay-same-signature-changed-amount",
                     "replay-refusal-changed-mandate-version", "replay-same-signature-changed-reason-code",
                     "unbound-refusal-missing-request-digest", "strict-ed25519-small-order-identity-key"):
            self.assertIn(want, ids)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_replay_keeps_the_same_signature_which_still_verifies(self):
        good = self.vec("valid-signed-refusal")
        for vid in ("replay-same-signature-changed-amount", "replay-request-changed-mandate-version"):
            v = self.vec(vid)
            with self.subTest(v=vid):
                self.assertEqual(v["refusal"], good["refusal"])
                self.assertNotEqual(v["request"], good["request"])
                self.assertEqual(v["request"]["mandate_id"], good["request"]["mandate_id"])
                res = self.check(v)
                self.assertFalse(res.ok)
                self.assertEqual(res.signature, "ok")   # the signature is genuine; the binding rejects it
        amount = self.vec("replay-same-signature-changed-amount")
        self.assertNotEqual(amount["request"]["amount_minor"], good["request"]["amount_minor"])
        self.assertEqual(amount["request"]["mandate_version"], good["request"]["mandate_version"])

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_field_level_binding_same_amount_changed_payee_or_currency(self):
        # Same amount, different payee (or currency): suggested by Eshaan Jain (@eshaanjain26) in
        # https://github.com/ossf/ai-ml-security/issues/66#issuecomment-7980057631
        good = self.vec("valid-signed-refusal")
        for vid, changed in (("replay-same-signature-same-amount-changed-payee", "payee"),
                             ("replay-same-signature-same-amount-changed-currency", "currency")):
            v = self.vec(vid)
            with self.subTest(v=vid):
                self.assertEqual(v["expect"], "reject")
                self.assertEqual(v["refusal"], good["refusal"])
                self.assertEqual(v["request"]["amount_minor"], good["request"]["amount_minor"])
                self.assertEqual(v["request"]["mandate_id"], good["request"]["mandate_id"])
                self.assertEqual(v["request"]["mandate_version"], good["request"]["mandate_version"])
                diff = {k for k in set(v["request"]) | set(good["request"])
                        if v["request"].get(k) != good["request"].get(k)}
                self.assertEqual(diff, {changed})
                self.assertNotEqual(hashlib.sha256(S.canonical(v["request"])).hexdigest(),
                                    v["refusal"]["request_digest"])
                res = self.check(v)
                self.assertFalse(res.ok)
                self.assertEqual(res.signature, "ok")   # the signature is genuine; the binding rejects it
                self.assertEqual(res.check_codes, ["E_REFUSAL_REQUEST_MISMATCH"])

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_unbound_refusal_signature_is_valid_but_rejected(self):
        v = self.vec("unbound-refusal-missing-request-digest")
        self.assertNotIn("request_digest", v["refusal"])
        pub = b64u(self.doc["public_key"]["x"])
        Ed25519PublicKey.from_public_bytes(pub).verify(b64u(v["refusal"]["signature"]), S.signing_preimage(v["refusal"]))
        res = self.check(v)
        self.assertFalse(res.ok)
        self.assertEqual(res.check_codes, ["E_REFUSAL_UNBOUND"])

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_small_order_identity_key_accepted_by_bare_library(self):
        v = self.vec("strict-ed25519-small-order-identity-key")
        pub = b64u(v["public_key"]["x"])
        Ed25519PublicKey.from_public_bytes(pub).verify(b64u(v["refusal"]["signature"]), S.signing_preimage(v["refusal"]))
        self.assertFalse(self.check(v).ok)

    def test_no_key_fails_closed(self):
        v = self.vec("valid-signed-refusal")
        res = S.check_signed_refusal(v["refusal"], v["request"], None)
        self.assertFalse(res.ok)
        self.assertEqual(res.check_codes, ["E_REFUSAL_SIGNATURE_NOT_CHECKED"])

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_request_key_order_does_not_matter(self):
        v = self.vec("valid-signed-refusal")
        reordered = dict(reversed(list(v["request"].items())))
        self.assertTrue(S.check_signed_refusal(v["refusal"], reordered, self.doc["public_key"]).ok)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_other_request_fields_are_bound_too(self):
        v = self.vec("valid-signed-refusal")
        for k, val in (("currency", "EUR"), ("payee", "other-payee")):
            req = dict(v["request"], **{k: val})
            with self.subTest(k=k):
                res = S.check_signed_refusal(v["refusal"], req, self.doc["public_key"])
                self.assertFalse(res.ok)
                self.assertEqual(res.check_codes, ["E_REFUSAL_REQUEST_MISMATCH"])

    def test_malformed_inputs_rejected(self):
        v = self.vec("valid-signed-refusal")
        key = self.doc["public_key"]
        cases = [
            ([], v["request"], "E_REFUSAL_NOT_OBJECT"),
            (v["refusal"], [], "E_REFUSAL_NOT_OBJECT"),
            (dict(v["refusal"], refusal_version="r6-draft"), v["request"], "E_REFUSAL_VERSION"),
            (dict(v["refusal"], extra=1), v["request"], "E_REFUSAL_UNKNOWN_FIELD"),
            (dict(v["refusal"], mandate_version=True), v["request"], "E_REFUSAL_FIELD_TYPE"),
            (dict(v["refusal"], request_digest=v["refusal"]["request_digest"].upper()), v["request"], "E_REFUSAL_FIELD_TYPE"),
            (dict(v["refusal"], refusal_reason_code="amount exceeds"), v["request"], "E_REFUSAL_FIELD_TYPE"),
            ({k: x for k, x in v["refusal"].items() if k != "mandate_version"}, v["request"], "E_REFUSAL_MISSING_FIELD"),
            (v["refusal"], {k: x for k, x in v["request"].items() if k != "mandate_version"}, "E_REFUSAL_REQUEST_FORMAT"),
        ]
        for ref, req, code in cases:
            with self.subTest(code=code):
                res = S.check_signed_refusal(ref, req, key)
                self.assertFalse(res.ok)
                self.assertIn(code, res.check_codes)


if __name__ == "__main__":
    unittest.main()
