# SPDX-License-Identifier: Apache-2.0
"""Signed refusal binding: a signed refusal is accepted only for the request it refused.

The replay case (same signature, changed payment amount under the same mandate, expected reject) and the
binding of mandate_version, request_digest and refusal_reason_code were suggested by Eshaan Jain
(@eshaanjain26) in https://github.com/ossf/ai-ml-security/issues/66. Synthetic data only."""
import base64, copy, hashlib, json, os, sys, unicodedata, unittest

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


    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_canonicalisation_vectors(self):
        # Canonicalisation: suggested by Eshaan Jain (@eshaanjain26) in
        # https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8003751576, with the pre-hash rules
        # stated by B.T (@taheri-h) in https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8005149369
        path = os.path.join(VD, "signed_refusal_vectors.json")
        cases = {
            "replay-integral-float-amount": ("amount_minor", "E_REFUSAL_NON_INTEGER_NUMBER"),
            "replay-string-amount-format": ("amount", "E_REFUSAL_REQUEST_MISMATCH"),
            "replay-payee-unicode-nfd": ("payee", "E_REFUSAL_REQUEST_MISMATCH"),
        }
        keys = set()
        for vid, (changed, code) in cases.items():
            v = self.vec(vid)
            with self.subTest(v=vid):
                self.assertEqual(v["expect"], "reject")
                keys.add(v["public_key"]["kid"])
                # the refusal is genuinely signed for its own refused request
                base = S.check_signed_refusal(v["refusal"], v["refused_request"], v["public_key"])
                self.assertTrue(base.ok, base.as_dict())
                self.assertEqual(base.signature, "ok")
                self.assertEqual(base.request_digest, v["refusal"]["request_digest"])
                # the replay differs from the refused request in exactly one field
                diff = {k for k in set(v["request"]) | set(v["refused_request"])
                        if type(v["request"].get(k)) is not type(v["refused_request"].get(k))
                        or v["request"].get(k) != v["refused_request"].get(k)}
                self.assertEqual(diff, {changed})
                res = self.check(v)
                self.assertFalse(res.ok)
                self.assertEqual(res.check_codes, [code])
                # swapping the replay back to the refused request is accepted again
                back = S.check_signed_refusal(v["refusal"], copy.deepcopy(v["refused_request"]), v["public_key"])
                self.assertTrue(back.ok, back.as_dict())
        self.assertEqual(len(keys), 1)
        self.assertNotEqual(keys, {self.doc["public_key"]["kid"]})

        f = self.vec("replay-integral-float-amount")
        self.assertIs(type(f["refused_request"]["amount_minor"]), int)
        self.assertEqual(f["refused_request"]["amount_minor"], 150)
        self.assertIs(type(f["request"]["amount_minor"]), float)
        self.assertEqual(f["request"]["amount_minor"], 150.0)
        self.assertEqual(int(f["request"]["amount_minor"]), f["refused_request"]["amount_minor"])
        # raw JSON token: the replay writes 150.0, the refused request writes 150
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
        block = raw[raw.index('"id": "replay-integral-float-amount"'):raw.index('"id": "replay-string-amount-format"')]
        self.assertIn('"amount_minor": 150.0', block)
        self.assertIn(chr(34) + "amount_minor" + chr(34) + ": 150,", block)

        s = self.vec("replay-string-amount-format")
        self.assertEqual(s["refused_request"]["amount"], "150.00")
        self.assertEqual(s["request"]["amount"], "150.0")
        self.assertEqual(float(s["request"]["amount"]), float(s["refused_request"]["amount"]))
        self.assertNotEqual(S.canonical(s["request"]), S.canonical(s["refused_request"]))
        self.assertEqual(self.check(s).signature, "ok")

        u = self.vec("replay-payee-unicode-nfd")
        nfc, nfd = u["refused_request"]["payee"], u["request"]["payee"]
        self.assertEqual([ord(c) for c in nfc], [0x43, 0x61, 0x66, 0xE9])
        self.assertEqual([ord(c) for c in nfd], [0x43, 0x61, 0x66, 0x65, 0x0301])
        self.assertNotEqual(nfc, nfd)
        self.assertEqual(unicodedata.normalize("NFC", nfd), nfc)
        self.assertEqual(unicodedata.normalize("NFD", nfc), nfd)
        self.assertNotEqual(nfc.encode("utf-8"), nfd.encode("utf-8"))
        self.assertEqual(self.check(u).signature, "ok")
        # the committed file keeps the JSON escape sequences, so tools cannot silently normalise them
        with open(path, "rb") as fh:
            rawb = fh.read()
        self.assertIn(b'"payee": "Caf\\u00e9"', rawb)
        self.assertIn(b'"payee": "Cafe\\u0301"', rawb)
        self.assertNotIn(nfc.encode("utf-8"), rawb)


if __name__ == "__main__":
    unittest.main()
