# SPDX-License-Identifier: Apache-2.0
"""Tests for v5.1.0 Post-Quantum Hybrid receipt conformance pack (NIST FIPS 204/205)."""
import base64
import json
import pathlib
import unittest

from idemcore_verify import __version__

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK_PATH = REPO_ROOT / "tests" / "vectors" / "pq_conformance_pack.json"

EXPECTED_PROFILES = {
    "ed25519+ml-dsa-65": {"pk_bytes": 32 + 1952, "sig_bytes": 64 + 3309},
    "ml-dsa-65": {"pk_bytes": 1952, "sig_bytes": 3309},
    "slh-dsa-sha2-128s": {"pk_bytes": 32, "sig_bytes": 7856},
}

CANONICAL_PROFILE_LABEL = "ai-inference-receipt-canonical-v0.1"


def _b64u_len(s: str) -> int:
    pad = "=" * ((4 - len(s) % 4) % 4)
    return len(base64.urlsafe_b64decode(s + pad))


class TestPqConformanceV51(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = json.loads(PACK_PATH.read_text(encoding="utf-8"))

    def test_version_and_pack_header(self):
        self.assertEqual(__version__, "5.1.0")
        self.assertEqual(self.pack["pack_version"], "idemcore-pq-conformance/v1")
        self.assertEqual(CANONICAL_PROFILE_LABEL, "ai-inference-receipt-canonical-v0.1")

    def test_positive_vectors_cover_all_three_pq_profiles(self):
        pos = self.pack["positive_vectors"]
        self.assertEqual(len(pos), 3)
        seen = set()
        for vec in pos:
            alg = vec["required_alg"]
            self.assertIn(alg, EXPECTED_PROFILES)
            seen.add(alg)
            self.assertEqual(vec["signature"]["alg"], alg)
            self.assertEqual(vec["public_key"]["alg"], alg)
            self.assertTrue(vec["canonical_payload_utf8"])
            # Validate canonical JSON payload parses cleanly
            payload = json.loads(vec["canonical_payload_utf8"])
            self.assertIsInstance(payload, dict)
            # Check exact public key and signature byte lengths
            pk_obj = vec["public_key"]
            sig_obj = vec["signature"]
            if alg == "ed25519+ml-dsa-65":
                pk_len = _b64u_len(pk_obj["ed25519_pk_b64u"]) + _b64u_len(pk_obj["pq_pk_b64u"])
                sig_len = _b64u_len(sig_obj["ed25519_sig_b64u"]) + _b64u_len(sig_obj["pq_sig_b64u"])
            elif alg == "ml-dsa-65":
                pk_len = _b64u_len(pk_obj["pq_pk_b64u"])
                sig_len = _b64u_len(sig_obj["pq_sig_b64u"])
            else:
                pk_len = _b64u_len(pk_obj["pq_pk_b64u"])
                sig_len = _b64u_len(sig_obj["pq_sig_b64u"])
            self.assertEqual(pk_len, EXPECTED_PROFILES[alg]["pk_bytes"])
            self.assertEqual(sig_len, EXPECTED_PROFILES[alg]["sig_bytes"])
        self.assertEqual(seen, set(EXPECTED_PROFILES.keys()))

    def test_negative_vectors_14_cases_well_formed(self):
        neg = self.pack["negative_vectors"]
        self.assertEqual(len(neg), 14)
        ids = set()
        for vec in neg:
            self.assertTrue(vec["id"])
            self.assertNotIn(vec["id"], ids)
            ids.add(vec["id"])
            self.assertTrue(vec["expected_err"])
            self.assertIsInstance(vec["expected_code"], int)
            self.assertGreater(vec["expected_code"], 0)
            self.assertIn("bundle", vec)
            self.assertIsInstance(vec["bundle"], dict)

    def test_native_benchmark_metadata_exact_sizes(self):
        benches = self.pack["native_benchmarks"]
        self.assertEqual(len(benches), 3)
        for row in benches:
            prof = row["profile"]
            self.assertIn(prof, EXPECTED_PROFILES)
            self.assertEqual(row["pk_bytes"], EXPECTED_PROFILES[prof]["pk_bytes"])
            self.assertEqual(row["sig_bytes"], EXPECTED_PROFILES[prof]["sig_bytes"])


if __name__ == "__main__":
    unittest.main()
