"""Tests for Layer-4 ZK-PoE v2 TrustedPolicy inspection and standalone WASM verification."""
import pathlib
import shutil
import struct
import unittest

from idemcore_verify import __version__
from idemcore_verify.zk_poe import parse_trusted_policy, sha256_file, verify_zk_poe_wasm

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
WASM_DIR = REPO_ROOT / "zk-poe-wasm-v2"
WASM_BIN = WASM_DIR / "idemcore_zk_poe_m5_wasm.wasm"
V1_DIR = WASM_DIR / "vectors"
V2_DIR = WASM_DIR / "vectors-v2"

STOCK_WEIGHT_ROOT = "6c47aac05e1e83d9413fd78b99eeb136f664bd47e868832177d83e76a693edd8"


class TestZkPoeV2(unittest.TestCase):
    def test_version_is_2_1_0(self):
        self.assertEqual(__version__, "2.1.0")

    def test_wasm_binary_digest(self):
        self.assertEqual(
            sha256_file(WASM_BIN),
            "69204e3b8fa900902fe5f020c5faddc56f001113c57b4570c121bf78ce1aadfc",
        )

    def test_parse_trusted_policy_synthetic(self):
        root_bytes = bytes.fromhex(STOCK_WEIGHT_ROOT)
        pol1 = bytearray(112)
        pol1[0:8] = b"IDEMPOL1"
        pol1[8:40] = root_bytes
        struct.pack_into("<II", pol1, 72, 50, 26)
        parsed1 = parse_trusted_policy(bytes(pol1))
        self.assertEqual(parsed1["magic"], "IDEMPOL1")
        self.assertEqual(parsed1["model_weight_root"], STOCK_WEIGHT_ROOT)
        self.assertEqual(parsed1["min_queries"], 50)
        self.assertEqual(parsed1["min_pow_bits"], 26)
        self.assertEqual(parsed1["soundness_profile"], "V2Soundness100Bit")

        pol2 = bytearray(162)
        pol2[0:8] = b"IDZKV2P1"
        pol2[8:40] = root_bytes
        struct.pack_into("<II", pol2, 120, 50, 26)
        parsed2 = parse_trusted_policy(bytes(pol2))
        self.assertEqual(parsed2["magic"], "IDZKV2P1")
        self.assertEqual(parsed2["min_queries"], 50)
        self.assertEqual(parsed2["min_pow_bits"], 26)
        self.assertTrue(parsed2["private_moe_routing"])
        self.assertTrue(parsed2["paged_kv_merkle"])

        with self.assertRaises(ValueError):
            parse_trusted_policy(b"BADMAGIC" + b"\x00" * 100)

    @unittest.skipUnless(
        (V2_DIR / "v2_single_qwen3_stock_policy.bin").is_file(),
        "v2 release asset policy files not present in checkout",
    )
    def test_parse_v2_release_policies(self):
        s_pol = parse_trusted_policy((V2_DIR / "v2_single_qwen3_stock_policy.bin").read_bytes())
        self.assertEqual(s_pol["magic"], "IDEMPOL1")
        self.assertEqual(s_pol["model_weight_root"], STOCK_WEIGHT_ROOT)
        self.assertEqual(s_pol["min_queries"], 50)
        self.assertEqual(s_pol["min_pow_bits"], 26)

        p_pol = parse_trusted_policy((V2_DIR / "v2_private_exec_policy.bin").read_bytes())
        self.assertEqual(p_pol["magic"], "IDZKV2P1")
        self.assertEqual(p_pol["min_queries"], 50)
        self.assertEqual(p_pol["min_pow_bits"], 26)

    @unittest.skipUnless(
        shutil.which("node") is not None
        and (V1_DIR / "single_qwen3_stock_bundle.bin").is_file()
        and (V2_DIR / "v2_single_qwen3_stock_bundle.bin").is_file()
        and (V2_DIR / "v2_private_exec_bundle.bin").is_file(),
        "node or release asset bundles not present locally",
    )
    def test_wasm_verifies_v1_and_v2_vectors(self):
        r_v1 = verify_zk_poe_wasm(
            "single",
            str(V1_DIR / "single_qwen3_stock_bundle.bin"),
            str(V1_DIR / "single_qwen3_stock_policy.bin"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_v1["ok"])
        self.assertEqual(r_v1["wasm"]["tamper_n12_model_root_rc"], -2)
        self.assertEqual(r_v1["wasm"]["tamper_n12_min_queries_rc"], -2)

        r_v2s = verify_zk_poe_wasm(
            "single",
            str(V2_DIR / "v2_single_qwen3_stock_bundle.bin"),
            str(V2_DIR / "v2_single_qwen3_stock_policy.bin"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_v2s["ok"])
        self.assertEqual(r_v2s["policy"]["soundness_profile"], "V2Soundness100Bit")

        r_v2p = verify_zk_poe_wasm(
            "v2-exec",
            str(V2_DIR / "v2_private_exec_bundle.bin"),
            str(V2_DIR / "v2_private_exec_policy.bin"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_v2p["ok"])
        self.assertEqual(r_v2p["policy"]["magic"], "IDZKV2P1")


if __name__ == "__main__":
    unittest.main()
