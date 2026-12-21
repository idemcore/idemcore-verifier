# SPDX-License-Identifier: Apache-2.0
"""Strict Ed25519 acceptance checks for the receipt signature check.

The strict acceptance rules and most vectors in tests/vectors/ed25519_strict_vectors.json come from
B.T (@taheri-h), prokura-network/prokura-verify (fixtures/ed25519-strict-vectors.json and
docs/nachweis-format.md section 3.5, Apache-2.0). Synthetic data only."""
import base64, copy, json, os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.ed25519_strict import L, P, SMALL_ORDER_Y, point_problem, strict_problem
from idemcore_verify import receipt_r6 as R6
from idemcore_verify.keys import decode_b64url

VD = os.path.join(HERE, "vectors")
try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False


def load(name):
    with open(os.path.join(VD, name), encoding="utf-8") as fh:
        return json.load(fh)


def library_accepts(pub, sig, msg):
    try:
        Ed25519PublicKey.from_public_bytes(pub).verify(sig, msg)
        return True
    except Exception:
        return False


class StrictVectors(unittest.TestCase):
    doc = load("ed25519_strict_vectors.json")

    def test_constants_match_rfc_8032(self):
        self.assertEqual(int(self.doc["p"], 16), P)
        self.assertEqual(int(self.doc["L"], 16), L)

    def test_attribution(self):
        self.assertIn("prokura-network/prokura-verify", self.doc["attribution"])
        self.assertIn("taheri-h", self.doc["attribution"])
        self.assertEqual(self.doc["license"], "Apache-2.0")

    def test_all_eight_small_order_points_are_rejected(self):
        pts = self.doc["smallOrderPoints"]
        self.assertEqual(len(pts), 8)
        self.assertEqual({p["order"] for p in pts}, {1, 2, 4, 8})
        for p in pts:
            with self.subTest(p=p["id"]):
                self.assertEqual(point_problem(bytes.fromhex(p["publicKey"])), "small-order point")

    def test_every_vector_gets_its_expected_result(self):
        ids = set()
        for v in self.doc["vectors"]:
            ids.add(v["id"])
            pub, sig, msg = (bytes.fromhex(v[k]) for k in ("publicKey", "signature", "message"))
            why = strict_problem(pub, sig)
            with self.subTest(v=v["id"]):
                if v["expect"] == "accept":
                    self.assertIsNone(why)
                else:
                    self.assertIsNotNone(why)
                if HAVE_CRYPTO and why is None:
                    self.assertEqual(library_accepts(pub, sig, msg), v["expect"] == "accept")
        self.assertEqual(len(ids), len(self.doc["vectors"]))
        self.assertGreaterEqual(len(ids), 18)

    @unittest.skipUnless(HAVE_CRYPTO, "needs cryptography")
    def test_recorded_library_behaviour_without_strict_checks(self):
        for v in self.doc["vectors"]:
            pub, sig, msg = (bytes.fromhex(v[k]) for k in ("publicKey", "signature", "message"))
            with self.subTest(v=v["id"]):
                got = "accept" if library_accepts(pub, sig, msg) else "reject"
                self.assertEqual(got, v["library_without_strict_checks"])

    def test_the_library_gap_is_covered(self):
        # vectors that the bare library accepts although the strict rules reject them
        gap = [v["id"] for v in self.doc["vectors"]
               if v["expect"] == "reject" and v["library_without_strict_checks"] == "accept"]
        self.assertGreaterEqual(len(gap), 7)


class StrictRules(unittest.TestCase):
    doc = load("ed25519_strict_vectors.json")
    valid = [v for v in doc["vectors"] if v["id"] == "valid"][0]

    def parts(self):
        return tuple(bytes.fromhex(self.valid[k]) for k in ("publicKey", "signature", "message"))

    def test_wrong_lengths_rejected(self):
        pub, sig, _ = self.parts()
        self.assertIsNotNone(strict_problem(pub[:-1], sig))
        self.assertIsNotNone(strict_problem(pub + b"\x00", sig))
        self.assertIsNotNone(strict_problem(pub, sig[:-1]))
        self.assertIsNotNone(strict_problem(pub, sig + b"\x00"))

    def test_s_boundaries(self):
        pub, sig, _ = self.parts()
        s = int.from_bytes(sig[32:], "little")
        for value, ok in ((L - 1, None), (L, False), (L + 1, False), (s + L, False)):
            alt = sig[:32] + value.to_bytes(32, "little")
            with self.subTest(S=value):
                if ok is None:
                    # S = L - 1 passes the S check; the equation itself decides
                    self.assertNotIn("non-canonical S", strict_problem(pub, alt) or "")
                else:
                    self.assertEqual(strict_problem(pub, alt), "non-canonical S (S >= L)")

    def test_non_canonical_y_in_R_rejected(self):
        pub, sig, _ = self.parts()
        for y in (P, P + 1, (1 << 255) - 1):
            r = y.to_bytes(32, "little")
            with self.subTest(y=y):
                self.assertIsNotNone(strict_problem(pub, r + sig[32:]))

    def test_not_on_curve_rejected(self):
        # find a y whose x^2 is not a square, i.e. not a curve point
        for y in range(2, 200):
            enc = y.to_bytes(32, "little")
            if point_problem(enc) == "non-canonical or invalid point encoding":
                break
        else:
            self.fail("no off-curve encoding found")
        pub, sig, _ = self.parts()
        self.assertIsNotNone(strict_problem(enc, sig))
        self.assertIsNotNone(strict_problem(pub, enc + sig[32:]))

    def test_small_order_R_with_valid_key_rejected(self):
        pub, sig, _ = self.parts()
        for p in self.doc["smallOrderPoints"]:
            with self.subTest(R=p["id"]):
                self.assertEqual(strict_problem(pub, bytes.fromhex(p["publicKey"]) + bytes(32)),
                                 "signature R: small-order point")


@unittest.skipUnless(HAVE_CRYPTO, "needs cryptography")
class ReceiptLevel(unittest.TestCase):
    NEGATIVES = [
        ("r6_draft_negative_strict_ed25519_s_plus_l.json", "r6_draft_test_key.jwk.json"),
        ("r6_draft_negative_strict_ed25519_small_order_identity_key.json",
         "r6_draft_strict_ed25519_small_order_identity_key_key.jwk.json"),
        ("r6_draft_negative_strict_ed25519_noncanonical_identity_key_sign1.json",
         "r6_draft_strict_ed25519_noncanonical_identity_key_sign1_key.jwk.json"),
        ("r6_draft_negative_strict_ed25519_noncanonical_key_y_plus_p.json",
         "r6_draft_strict_ed25519_noncanonical_key_y_plus_p_key.jwk.json"),
        ("r6_draft_negative_strict_ed25519_small_order_r.json", "r6_draft_test_key.jwk.json"),
    ]

    def test_valid_receipts_still_pass(self):
        with open(os.path.join(VD, "r6_draft.log"), encoding="utf-8") as fh:
            log = fh.read()
        for rf, kf in (("r6_draft_receipt.json", "r6_draft_test_key.jwk.json"),
                       ("r6_draft_receipt_optional.json", "r6_draft_optional_key.jwk.json")):
            with self.subTest(r=rf):
                res = R6.check_receipt(load(rf), log, load(kf), experimental=True)
                self.assertTrue(res.ok, res.errors)
                self.assertEqual(res.signature, "ok")

    def test_strict_negatives_fail_with_signature_invalid(self):
        with open(os.path.join(VD, "r6_draft.log"), encoding="utf-8") as fh:
            log = fh.read()
        for rf, kf in self.NEGATIVES:
            with self.subTest(r=rf):
                res = R6.check_receipt(load(rf), log, load(kf), experimental=True)
                self.assertFalse(res.ok)
                self.assertEqual(res.signature, "failed")
                self.assertEqual(res.check_codes, ["E_SIGNATURE_INVALID"])

    def test_three_receipt_negatives_pass_the_bare_library_check(self):
        with open(os.path.join(VD, "r6_draft.log"), encoding="utf-8") as fh:
            log = fh.read()
        accepted = []
        for rf, kf in self.NEGATIVES:
            r, j = load(rf), load(kf)
            pub = decode_b64url(j["x"])[0]
            sig = decode_b64url(r["signature"])[0]
            msg = R6.R6_DRAFT["signing_domain"] + R6._canonical({k: v for k, v in r.items() if k != "signature"})
            if library_accepts(pub, sig, msg):
                accepted.append(rf)
        self.assertEqual(len(accepted), 3, accepted)


if __name__ == "__main__":
    unittest.main()
