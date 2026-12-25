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
        key = v.get("public_key", self.doc["public_key"])
        if "request_json" in v:   # raw-token vectors: the presented request is stored as JSON text
            return S.check_signed_refusal_json(json.dumps(v["refusal"]), v["request_json"], key,
                                               expected_reason_code=v.get("expected_reason_code"))
        return S.check_signed_refusal(v["refusal"], v["request"], key,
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


    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_raw_token_vectors(self):
        # Raw-token rows (duplicate keys, exponent form): suggested by Eshaan Jain (@eshaanjain26) in
        # https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8018170839
        path = os.path.join(VD, "signed_refusal_vectors.json")
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
        cases = {
            "replay-duplicate-key-amount": "E_REFUSAL_DUPLICATE_KEY",
            "replay-exponent-form-amount": "E_REFUSAL_NON_INTEGER_NUMBER",
        }
        for vid, code in cases.items():
            v = self.vec(vid)
            with self.subTest(v=vid):
                self.assertEqual(v["expect"], "reject")
                self.assertNotIn("request", v)          # stored as raw JSON text, not as a parsed object
                self.assertIsInstance(v["request_json"], str)
                self.assertEqual(v["public_key"]["kid"], "ed25519:7340d75c7491a058")
                # the refusal is genuinely signed for its own refused request, which is accepted
                base = S.check_signed_refusal(v["refusal"], v["refused_request"], v["public_key"])
                self.assertTrue(base.ok, base.as_dict())
                self.assertEqual(base.signature, "ok")
                self.assertEqual(v["refused_request"]["amount_minor"], 150)
                base_text = S.check_signed_refusal_json(json.dumps(v["refusal"]), json.dumps(v["refused_request"]),
                                                        v["public_key"])
                self.assertTrue(base_text.ok, base_text.as_dict())
                # same refusal and signature as replay-integral-float-amount
                self.assertEqual(v["refusal"], self.vec("replay-integral-float-amount")["refusal"])
                res = self.check(v)
                self.assertFalse(res.ok, res.as_dict())
                self.assertEqual(res.check_codes, [code], res.as_dict())
                self.assertEqual(res.check_codes, v["expected_check_codes"])

        d = self.vec("replay-duplicate-key-amount")
        text = d["request_json"]
        self.assertEqual(text.count('"amount_minor"'), 2)
        self.assertLess(text.index('"amount_minor": 150,'), text.index('"amount_minor": 151,'))
        # the committed file keeps both occurrences as written (not re-dumped through a parser)
        self.assertIn('\\"amount_minor\\": 150,\\n  \\"amount_minor\\": 151,', raw)
        # a last-wins parser keeps 151, a first-wins parser keeps 150: neither is picked, the text is rejected
        self.assertEqual(json.loads(text)["amount_minor"], 151)
        first = json.loads(text, object_pairs_hook=lambda kv: dict(reversed(kv)))["amount_minor"]
        self.assertEqual(first, 150)
        res = self.check(d)
        self.assertTrue(any("request$.amount_minor" in e for e in res.errors), res.errors)
        # the parsed dict API cannot see the duplicate any more (documented limitation)
        self.assertEqual(S.check_signed_refusal(d["refusal"], json.loads(text), d["public_key"]).check_codes,
                         ["E_REFUSAL_REQUEST_MISMATCH"])

        e = self.vec("replay-exponent-form-amount")
        self.assertIn('"amount_minor": 1.5e2,', e["request_json"])
        self.assertIn('\\"amount_minor\\": 1.5e2,', raw)
        parsed = json.loads(e["request_json"])
        self.assertIs(type(parsed["amount_minor"]), float)
        self.assertEqual(parsed["amount_minor"], 150.0)
        # 1.5e2 is rejected exactly like the integral float 150.0, through the dict API as well
        via_dict = S.check_signed_refusal(e["refusal"], parsed, e["public_key"])
        self.assertEqual(via_dict.check_codes, ["E_REFUSAL_NON_INTEGER_NUMBER"])
        f = self.vec("replay-integral-float-amount")
        self.assertEqual(via_dict.check_codes, self.check(f).check_codes)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_raw_json_duplicate_keys_rejected_everywhere(self):
        v = self.vec("replay-integral-float-amount")
        key = v["public_key"]
        ref_text = json.dumps(v["refusal"])
        req_text = json.dumps(v["refused_request"])
        self.assertTrue(S.check_signed_refusal_json(ref_text, req_text, key).ok)
        self.assertTrue(S.check_signed_refusal_json(ref_text.encode("utf-8"), req_text.encode("utf-8"), key).ok)

        def with_dup(obj, key_name, first, second):
            body = json.dumps(obj)[1:-1]
            one = json.dumps(key_name) + ": " + json.dumps(obj[key_name])
            assert one in body
            return "{" + body.replace(one, json.dumps(key_name) + ": " + first + ", " + json.dumps(key_name) + ": " + second, 1) + "}"

        # duplicate key in the refusal itself (mandate_version 3 twice)
        dup_ref = with_dup(v["refusal"], "mandate_version", "3", "3")
        res = S.check_signed_refusal_json(dup_ref, req_text, key)
        self.assertFalse(res.ok)
        self.assertEqual(res.check_codes, ["E_REFUSAL_DUPLICATE_KEY"])
        self.assertTrue(any("refusal$.mandate_version" in e for e in res.errors), res.errors)

        # duplicate key nested in an object inside an array of the request
        nested = dict(v["refused_request"], meta={"items": [{"note": "a"}]})
        nested_text = json.dumps(nested).replace('{"note": "a"}', '{"note": "a", "note": "b"}')
        self.assertIn('"note": "a", "note": "b"', nested_text)
        res = S.check_signed_refusal_json(ref_text, nested_text, key)
        self.assertFalse(res.ok)
        self.assertEqual(res.check_codes, ["E_REFUSAL_DUPLICATE_KEY"])
        self.assertTrue(any("request$.meta.items[0].note" in e for e in res.errors), res.errors)

        # duplicate written with an escape is the same key
        esc = req_text.replace('"currency": "USD"', '"currency": "USD", "currency": "USD"')
        self.assertEqual(S.check_signed_refusal_json(ref_text, esc, key).check_codes, ["E_REFUSAL_DUPLICATE_KEY"])
        esc2 = req_text.replace('"currency": "USD"', '"currency": "USD", "curr\\u0065ncy": "USD"')
        self.assertEqual(S.check_signed_refusal_json(ref_text, esc2, key).check_codes, ["E_REFUSAL_DUPLICATE_KEY"])

        # duplicates in both documents are both reported
        res = S.check_signed_refusal_json(dup_ref, self.vec("replay-duplicate-key-amount")["request_json"], key)
        self.assertEqual(res.check_codes, ["E_REFUSAL_DUPLICATE_KEY", "E_REFUSAL_DUPLICATE_KEY"])

        # three occurrences are reported once
        three = req_text.replace('"amount_minor": 150', '"amount_minor": 150, "amount_minor": 151, "amount_minor": 152')
        res = S.check_signed_refusal_json(ref_text, three, key)
        self.assertEqual(res.check_codes, ["E_REFUSAL_DUPLICATE_KEY"])

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_raw_json_number_tokens_and_invalid_json(self):
        v = self.vec("replay-integral-float-amount")
        key = v["public_key"]
        ref_text = json.dumps(v["refusal"])
        req_text = json.dumps(v["refused_request"])
        for tok in ("150.0", "1.5e2", "1.5E2", "15e1", "2e1", "1.50e2", "150e0"):
            t = req_text.replace('"amount_minor": 150', '"amount_minor": ' + tok)
            self.assertNotEqual(t, req_text)
            with self.subTest(tok=tok):
                res = S.check_signed_refusal_json(ref_text, t, key)
                self.assertFalse(res.ok)
                self.assertEqual(res.check_codes, ["E_REFUSAL_NON_INTEGER_NUMBER"])
                res2 = S.check_signed_refusal(v["refusal"], json.loads(t), key)
                self.assertEqual(res2.check_codes, ["E_REFUSAL_NON_INTEGER_NUMBER"])
        # exponent in the refusal itself
        t = ref_text.replace('"mandate_version": 3', '"mandate_version": 3e0')
        self.assertEqual(S.check_signed_refusal_json(t, req_text, key).check_codes, ["E_REFUSAL_NON_INTEGER_NUMBER"])
        # plain integers, including a negative one and a large exponent-free one, are not floats
        self.assertIs(type(S.loads_strict_json('{"a": -150, "b": 1}')["a"]), int)

        for bad in ("NaN", "Infinity", "-Infinity", '{"amount_minor": NaN}', "{", "", "[1,]"):
            with self.subTest(bad=bad):
                res = S.check_signed_refusal_json(ref_text, bad, key)
                self.assertFalse(res.ok)
                self.assertEqual(res.check_codes, ["E_REFUSAL_INVALID_JSON"])
                res = S.check_signed_refusal_json(bad, req_text, key)
                self.assertEqual(res.check_codes, ["E_REFUSAL_INVALID_JSON"])
        res = S.check_signed_refusal_json(ref_text, req_text.replace("150", "Infinity"), key)
        self.assertEqual(res.check_codes, ["E_REFUSAL_INVALID_JSON"])
        # a valid JSON document that is not an object is still E_REFUSAL_NOT_OBJECT
        self.assertEqual(S.check_signed_refusal_json(ref_text, "[]", key).check_codes, ["E_REFUSAL_NOT_OBJECT"])
        # invalid UTF-8 bytes
        self.assertEqual(S.check_signed_refusal_json(ref_text, b"\xff", key).check_codes, ["E_REFUSAL_INVALID_JSON"])
        for code in ("E_REFUSAL_INVALID_JSON", "E_REFUSAL_DUPLICATE_KEY"):
            self.assertIn(code, S.CHECK_CODES)

        # expected_reason_code is passed through
        ok = S.check_signed_refusal_json(ref_text, req_text, key, expected_reason_code="AMOUNT_EXCEEDS_LIMIT")
        self.assertTrue(ok.ok, ok.as_dict())
        bad = S.check_signed_refusal_json(ref_text, req_text, key, expected_reason_code="OTHER_REASON")
        self.assertEqual(bad.check_codes, ["E_REFUSAL_REASON_MISMATCH"])
        # no key fails closed, as for the dict API
        self.assertEqual(S.check_signed_refusal_json(ref_text, req_text, None).check_codes,
                         ["E_REFUSAL_SIGNATURE_NOT_CHECKED"])


    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_unicode_escape_vectors(self):
        # Escape form of the same code point: raised by Eshaan Jain (@eshaanjain26) in
        # https://github.com/ossf/ai-ml-security/issues/66#issuecomment-8052183891
        path = os.path.join(VD, "signed_refusal_vectors.json")
        with open(path, "rb") as fh:
            rawb = fh.read()
        nfd = self.vec("replay-payee-unicode-nfd")

        # Boundary 1: the payee written with the JSON escape \u00e9 is the same string and is accepted
        a = self.vec("accept-payee-unicode-escape")
        self.assertEqual(a["expect"], "accept")
        self.assertNotIn("request", a)              # stored as raw JSON text, not as a parsed object
        self.assertIsInstance(a["request_json"], str)
        self.assertEqual(a["refusal"], nfd["refusal"])
        self.assertEqual(a["refused_request"], nfd["refused_request"])
        self.assertEqual(a["public_key"]["kid"], "ed25519:7340d75c7491a058")
        base = S.check_signed_refusal(a["refusal"], a["refused_request"], a["public_key"])
        self.assertTrue(base.ok, base.as_dict())
        text = a["request_json"]
        self.assertIn('"payee": "Caf\\u00e9"', text)          # the escape, as six characters
        self.assertNotIn("Caf\u00e9", text)                  # not the literal character
        # the committed file keeps the escape inside request_json (doubled backslash in the file bytes)
        block = rawb[rawb.index(b'"id": "accept-payee-unicode-escape"'):rawb.index(b'"id": "replay-duplicate-key-unicode-escape"')]
        self.assertIn(b'\\"payee\\": \\"Caf\\\\u00e9\\"', block)
        decoded = S.loads_strict_json(text)
        self.assertEqual([ord(c) for c in decoded["payee"]], [0x43, 0x61, 0x66, 0xE9])
        self.assertEqual(decoded, a["refused_request"])
        self.assertEqual(S.canonical(decoded), S.canonical(a["refused_request"]))
        # unlike NFC vs NFD, which are different code point sequences
        self.assertNotEqual(nfd["request"]["payee"], nfd["refused_request"]["payee"])
        res = self.check(a)                                   # raw-text entry point
        self.assertTrue(res.ok, res.as_dict())
        self.assertEqual(res.check_codes, [])
        self.assertEqual(res.signature, "ok")
        via_dict = S.check_signed_refusal(a["refusal"], decoded, a["public_key"])
        self.assertTrue(via_dict.ok, via_dict.as_dict())
        # the same request written with the literal character U+00E9 is accepted as well
        literal = text.replace('"Caf\\u00e9"', '"Caf\u00e9"')
        self.assertNotEqual(literal, text)
        self.assertIn("Caf\u00e9", literal)
        self.assertEqual(S.loads_strict_json(literal), decoded)
        lit = S.check_signed_refusal_json(json.dumps(a["refusal"]), literal.encode("utf-8"), a["public_key"])
        self.assertTrue(lit.ok, lit.as_dict())
        # the NFD spelling stays rejected, escape or not: the escape form is not a normalisation
        nfd_text = text.replace('"Caf\\u00e9"', '"Cafe\\u0301"')
        self.assertEqual(S.check_signed_refusal_json(json.dumps(a["refusal"]), nfd_text, a["public_key"]).check_codes,
                         ["E_REFUSAL_REQUEST_MISMATCH"])

        # Boundary 2: a duplicate key whose second copy is written with a \u escape is the same key
        b = self.vec("replay-duplicate-key-unicode-escape")
        self.assertEqual(b["expect"], "reject")
        self.assertNotIn("request", b)
        self.assertEqual(b["refusal"], nfd["refusal"])
        self.assertEqual(b["refused_request"], nfd["refused_request"])
        dtext = b["request_json"]
        self.assertIn('"payee": "Caf\\u00e9"', dtext)
        self.assertIn('"pay\\u0065e": "Caf\\u00e9"', dtext)
        self.assertEqual(json.loads('"pay\\u0065e"'), "payee")
        block = rawb[rawb.index(b'"id": "replay-duplicate-key-unicode-escape"'):]
        self.assertIn(b'\\"pay\\\\u0065e\\": \\"Caf\\\\u00e9\\"', block)
        res = self.check(b)
        self.assertFalse(res.ok, res.as_dict())
        self.assertEqual(res.check_codes, ["E_REFUSAL_DUPLICATE_KEY"])
        self.assertEqual(res.check_codes, b["expected_check_codes"])
        self.assertTrue(any("request$.payee" in e for e in res.errors), res.errors)
        with self.assertRaises(S.DuplicateKeyError) as cm:
            S.loads_strict_json(dtext)
        self.assertEqual(cm.exception.paths, ["$.payee"])
        # both values are equal, so a parser that keeps either occurrence yields the refused request,
        # and the parsed dict API accepts it (documented limitation of the dict API)
        self.assertEqual(json.loads(dtext), b["refused_request"])
        first = json.loads(dtext, object_pairs_hook=lambda kv: dict(reversed(kv)))
        self.assertEqual(first, b["refused_request"])
        self.assertTrue(S.check_signed_refusal(b["refusal"], json.loads(dtext), b["public_key"]).ok)
        # the same duplicate with the escape on the first copy is rejected too
        swapped = dtext.replace('"payee": "Caf\\u00e9",\n  "pay\\u0065e"', '"pay\\u0065e": "Caf\\u00e9",\n  "payee"')
        self.assertNotEqual(swapped, dtext)
        self.assertEqual(S.check_signed_refusal_json(json.dumps(b["refusal"]), swapped, b["public_key"]).check_codes,
                         ["E_REFUSAL_DUPLICATE_KEY"])


if __name__ == "__main__":
    unittest.main()
