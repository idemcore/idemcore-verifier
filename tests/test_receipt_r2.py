# SPDX-License-Identifier: Apache-2.0
"""Tests for strict raw-JSON r2 receipt verification, RFC 8785 UTF-16 key ordering, and L1/L2 reporting."""
import base64
import hashlib
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from idemcore_verify.core import EMPTY_DIGEST, format_v2_log, step_digest
from idemcore_verify.disclosure import tagged_hash
from idemcore_verify.keys import key_id_of
from idemcore_verify.receipt_r2 import (
    CHECK_CODES,
    canonical_json,
    loads_strict_json,
    signing_preimage,
    verify_receipt,
    verify_receipt_json,
)

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False

VECTORS_PATH = os.path.join(HERE, "vectors", "receipt_canonical_vectors.json")


class ReceiptR2CanonicalVectors(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(VECTORS_PATH, encoding="utf-8") as f:
            cls.pack = json.load(f)

    def test_pack_has_all_eight_rows(self):
        ids = [v["id"] for v in self.pack["vectors"]]
        self.assertEqual(
            ids,
            [
                "valid-receipt-nfc",
                "reject-receipt-duplicate-key",
                "reject-receipt-exponent-form",
                "reject-receipt-payee-nfd",
                "accept-receipt-unicode-escape",
                "valid-receipt-non-bmp-utf16-order",
                "reject-receipt-unpaired-surrogate",
                "reject-receipt-nested-int-range",
            ],
        )

    def test_non_bmp_utf16_order_differs_from_code_point_order(self):
        obj = {chr(0xE000): 1, chr(0x10000): 2}
        u16_bytes = canonical_json(obj)
        cp_bytes = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        self.assertNotEqual(u16_bytes, cp_bytes)
        self.assertEqual(
            hashlib.sha256(u16_bytes).hexdigest(),
            "9d4cdc71dda603c42f9b21d88d0c2ffc31a76cd1bd461d7359406cf169845f1e",
        )
        self.assertEqual(
            hashlib.sha256(cp_bytes).hexdigest(),
            "8706b5798a29d65739b3d1bbb1d009f87d005c71c8130c5353c4990c15ddfec8",
        )

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_all_eight_shared_vectors(self):
        jwk = self.pack["jwk"]
        for v in self.pack["vectors"]:
            with self.subTest(vector=v["id"]):
                res = verify_receipt_json(
                    v["receipt_json"],
                    jwk=jwk,
                    prompt_json=v.get("prompt_json"),
                    params_json=v.get("params_json"),
                    expected_canonical_sha256=v.get("expected_signing_preimage_sha256"),
                )
                d = res.as_dict()
                if v["expected"] == "accept":
                    self.assertTrue(res.ok, f"{v['id']} failed: {res.errors}")
                    self.assertEqual(res.level_reached, v["expected_level_reached"])
                    self.assertEqual(res.checks_not_performed, v["expected_checks_not_performed"])
                    self.assertEqual(d["level_reached"], "L1")
                    self.assertIn("hash_log_verification", d["checks_not_performed"])
                    self.assertIsNone(d["levels"]["L2"]["ok"])
                    self.assertFalse(d["levels"]["L2"]["performed"])
                    if "expected_signing_preimage_sha256" in v:
                        self.assertEqual(res.canonical_preimage_sha256, v["expected_signing_preimage_sha256"])
                    if "expected_prompt_canonical_sha256" in v:
                        self.assertEqual(res.prompt_canonical_sha256, v["expected_prompt_canonical_sha256"])
                    if "expected_params_canonical_sha256" in v:
                        self.assertEqual(res.params_canonical_sha256, v["expected_params_canonical_sha256"])
                else:
                    self.assertFalse(res.ok, f"{v['id']} unexpectedly passed")
                    self.assertIsNone(res.level_reached)
                    code = v["expected_check_code"]
                    self.assertIn(code, CHECK_CODES)
                    self.assertIn(code, res.check_codes)

    def test_raw_json_boundary_rejections(self):
        base = self.pack["vectors"][0]["receipt_json"]
        jwk = self.pack["jwk"]

        # Escaped duplicate key: "prompt_tokens" and "\u0070rompt_tokens"
        esc_dup = base.replace('"prompt_tokens":150', '"prompt_tokens":150,"\u0070rompt_tokens":151', 1)
        r1 = verify_receipt_json(esc_dup, jwk=jwk)
        self.assertFalse(r1.ok)
        self.assertIn("E_RECEIPT_DUPLICATE_KEY", r1.check_codes)

        # Fractional float: 150.0
        frac = base.replace('"prompt_tokens":150', '"prompt_tokens":150.0', 1)
        r2 = verify_receipt_json(frac, jwk=jwk)
        self.assertFalse(r2.ok)
        self.assertIn("E_RECEIPT_NON_CANONICAL_NUMBER", r2.check_codes)

        # NaN
        nan_json = base.replace('"prompt_tokens":150', '"prompt_tokens":NaN', 1)
        r3 = verify_receipt_json(nan_json, jwk=jwk)
        self.assertFalse(r3.ok)
        self.assertIn("E_RECEIPT_INVALID_JSON", r3.check_codes)

        # Commitment duplicate key & exponent form rejected before canonicalization
        dup_prompt = '{"tool":"pay","arguments":{"amount_minor":150,"amount_minor":151,"currency":"USD","payee":"Caf\u00e9"}}'
        r4 = verify_receipt_json(base, jwk=jwk, prompt_json=dup_prompt)
        self.assertFalse(r4.ok)
        self.assertIn("E_RECEIPT_DUPLICATE_KEY", r4.check_codes)

        exp_prompt = '{"tool":"pay","arguments":{"amount_minor":1.5e2,"currency":"USD","payee":"Caf\u00e9"}}'
        r5 = verify_receipt_json(base, jwk=jwk, prompt_json=exp_prompt)
        self.assertFalse(r5.ok)
        self.assertIn("E_RECEIPT_EXPONENT_NUMBER", r5.check_codes)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_l1_vs_l2_reporting_with_attached_hash_log(self):
        seed = hashlib.sha256(b"idemcore-l2-test-key-v5.0.2").digest()
        sk = Ed25519PrivateKey.from_private_bytes(seed)
        pk = sk.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)
        b64u = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode("ascii")
        kid = key_id_of(pk)
        jwk = {"kty": "OKP", "crv": "Ed25519", "x": b64u(pk), "kid": kid}

        rows = [(0, j, step_digest(f"pos-{j}".encode()), EMPTY_DIGEST) for j in range(4)]
        log_text = format_v2_log(rows)
        chain_hex = [ln.split()[1] for ln in log_text.splitlines() if ln.startswith("CHAIN ")][0]

        r = {
            "receipt_version": "r2",
            "receipt_id": "rcpt_000000000000000000000202",
            "issued_at": "2027-01-02T00:00:00Z",
            "tenant_id": "00000000-0000-4000-8000-000000000000",
            "model_id": "example-model",
            "weights_hash": "a" * 64,
            "engine_build": "b" * 64,
            "engine_version": "example-engine-1",
            "privacy": "full",
            "prompt_hash": tagged_hash("prompt", b"", canonical_json({"msg": "hi"})),
            "params_hash": tagged_hash("params", b"", canonical_json({"temperature": 0})),
            "decoding": "greedy",
            "variant": 0,
            "prompt_tokens": 2,
            "output_tokens": 2,
            "output_token_hash": "c" * 64,
            "chain_digest": chain_hex,
            "chain_check": "0123456789abcdef",
            "log_ref": "idemcore://logs/rcpt_000000000000000000000202",
            "key_id": kid,
        }
        r["signature"] = b64u(sk.sign(signing_preimage(r)))
        r_text = canonical_json(r).decode("utf-8")

        # Without log -> L1
        res_l1 = verify_receipt_json(r_text, jwk=jwk)
        self.assertTrue(res_l1.ok)
        self.assertEqual(res_l1.level_reached, "L1")
        self.assertEqual(res_l1.checks_not_performed, ["hash_log_verification"])

        # With log -> L2
        res_l2 = verify_receipt_json(r_text, jwk=jwk, log_text=log_text)
        self.assertTrue(res_l2.ok)
        self.assertEqual(res_l2.level_reached, "L2")
        self.assertEqual(res_l2.checks_not_performed, [])
        self.assertEqual(res_l2.positions, 4)


class ReceiptR2BoundaryV503(unittest.TestCase):
    """v5.0.3: unpaired UTF-16 surrogates and the nested whole-number bound inside prompt_json / params_json."""

    @classmethod
    def setUpClass(cls):
        with open(VECTORS_PATH, encoding="utf-8") as f:
            cls.pack = json.load(f)
        cls.jwk = cls.pack["jwk"]
        cls.base = cls.pack["vectors"][0]["receipt_json"]
        cls.prompt = cls.pack["vectors"][0]["prompt_json"]

    def check(self, receipt_text, **kw):
        return verify_receipt_json(receipt_text, jwk=self.jwk, **kw)

    def assert_rejected(self, res, code):
        self.assertFalse(res.ok, res.errors)
        self.assertIsNone(res.level_reached)
        self.assertIn(code, res.check_codes)
        self.assertIn(code, CHECK_CODES)

    def test_unpaired_surrogate_in_receipt_string_field(self):
        for esc in ("\\ud800", "\\udfff", "\\uD83D", "\\udc00"):
            text = self.base.replace('"model_id":"example-model"', '"model_id":"bad' + esc + 'name"', 1)
            with self.subTest(esc=esc):
                self.assertNotEqual(text, self.base)
                self.assert_rejected(self.check(text, prompt_json=self.prompt), "E_RECEIPT_UNPAIRED_SURROGATE")

    def test_unpaired_surrogate_in_optional_receipt_field(self):
        text = self.base.replace('"finish_reason":"stop"', '"finish_reason":"stop","request_id":"r\\ud801"', 1)
        self.assert_rejected(self.check(text), "E_RECEIPT_UNPAIRED_SURROGATE")

    def test_unpaired_surrogate_inside_prompt_and_params(self):
        cases = [
            {"prompt_json": '{"arguments":{"payee":"\\ud800"}}'},
            {"prompt_json": '{"\\udc00":1}'},
            {"prompt_json": '{"a":[{"b":["ok","x\\udbff"]}]}'},
            {"params_json": '{"n":"\\ud800"}'},
            {"params_json": '{"\\udfff":0}'},
            {"params_json": '{"k":["\\udc00\\ud800"]}'},
        ]
        for kw in cases:
            with self.subTest(kw=kw):
                self.assert_rejected(self.check(self.base, **kw), "E_RECEIPT_UNPAIRED_SURROGATE")

    def test_unpaired_high_followed_by_non_low_escape(self):
        text = '{"a":"\\ud800\\u0041"}'
        self.assert_rejected(self.check(self.base, params_json=text), "E_RECEIPT_UNPAIRED_SURROGATE")

    def test_valid_surrogate_pairs_still_accepted(self):
        v = self.pack["vectors"][5]
        res = self.check(v["receipt_json"], params_json=v["params_json"])
        self.assertTrue(res.ok, res.errors)
        # supplementary-plane emoji written as a surrogate pair escape, in a value and in a key
        pair_value = '{"emoji":"\\ud83d\\ude00"}'
        pair_key = '{"\\ud83d\\ude00":1}'
        for pj in (pair_value, pair_key):
            obj = loads_strict_json(pj)
            receipt = json.loads(v["receipt_json"])
            from idemcore_verify.disclosure import tagged_hash
            receipt["params_hash"] = tagged_hash("params", b"", canonical_json(obj))
            # signature no longer matches the modified receipt; only assert the surrogate rule does not fire
            res = verify_receipt(receipt, jwk=self.jwk, params_obj=obj)
            with self.subTest(pj=pj):
                self.assertNotIn("E_RECEIPT_UNPAIRED_SURROGATE", res.check_codes)
                self.assertTrue(res.ok or res.check_codes == ["E_RECEIPT_SIGNATURE_INVALID"], res.errors)

    def test_literal_surrogate_in_python_str_input_does_not_raise(self):
        res = self.check(self.base, params_json='{"a":"' + chr(0xD800) + '"}')
        self.assert_rejected(res, "E_RECEIPT_UNPAIRED_SURROGATE")
        receipt = json.loads(self.base)
        receipt["model_id"] = "bad" + chr(0xDFFF)
        res = verify_receipt(receipt, jwk=self.jwk)
        self.assert_rejected(res, "E_RECEIPT_UNPAIRED_SURROGATE")

    def test_nested_whole_number_boundaries(self):
        accepted = [9007199254740991, -9007199254740991, 0, -1]
        rejected = [9007199254740992, -9007199254740992, 2**64, -(2**64), 2**53, 10**30]
        for n in accepted:
            for where in ("prompt_json", "params_json"):
                with self.subTest(n=n, where=where):
                    res = self.check(self.base, **{where: '{"n": %d}' % n})
                    self.assertNotIn("E_RECEIPT_INT_RANGE", res.check_codes)
        for n in rejected:
            for where in ("prompt_json", "params_json"):
                with self.subTest(n=n, where=where):
                    res = self.check(self.base, **{where: '{"outer":[{"n": %d}]}' % n})
                    self.assert_rejected(res, "E_RECEIPT_INT_RANGE")

    def test_nested_whole_number_in_list_and_deep_object(self):
        res = self.check(self.base, params_json='[1, [2, [18446744073709551616]]]')
        self.assert_rejected(res, "E_RECEIPT_INT_RANGE")
        res = self.check(self.base, prompt_json='{"a":{"b":{"c":-9007199254740992}}}')
        self.assert_rejected(res, "E_RECEIPT_INT_RANGE")

    def test_booleans_are_not_range_checked_as_whole_numbers(self):
        res = self.check(self.base, params_json='{"flag": true, "other": false}')
        self.assertNotIn("E_RECEIPT_INT_RANGE", res.check_codes)

    def test_top_level_whole_number_code_unchanged(self):
        text = self.base.replace('"prompt_tokens":150', '"prompt_tokens":9007199254740992', 1)
        res = self.check(text)
        self.assertFalse(res.ok)
        self.assertIn("E_RECEIPT_FIELD_TYPE", res.check_codes)

    def test_dict_api_nested_whole_number_range(self):
        receipt = json.loads(self.base)
        res = verify_receipt(receipt, jwk=self.jwk, params_obj={"n": 2**64})
        self.assert_rejected(res, "E_RECEIPT_INT_RANGE")
        res = verify_receipt(receipt, jwk=self.jwk, prompt_obj={"n": True, "m": [9007199254740991]})
        self.assertNotIn("E_RECEIPT_INT_RANGE", res.check_codes)


if __name__ == "__main__":
    unittest.main()
