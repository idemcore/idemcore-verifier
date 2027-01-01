"""Tests for Layer-4 ZK-PoE v2/v3 and Layer-5 ZK-Agent TrustedPolicy inspection and standalone WASM verification."""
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
V3_DIR = WASM_DIR / "vectors-v3"

STOCK_WEIGHT_ROOT = "6c47aac05e1e83d9413fd78b99eeb136f664bd47e868832177d83e76a693edd8"
V3_ZERO_LEAK_ROOT = "c28644a21fae9755032f6504d9ffe707bd8faa3e7781970c030861dbf6c622e8"
DENSE_WEIGHT_ROOT = "376ff26e1c732c8ce294ecfb157a885941cb60ac6bb95367d60d082bd7633978"


class TestZkPoeV3AndAgent(unittest.TestCase):
    def test_version_is_3_0_0(self):
        self.assertEqual(__version__, "3.0.0")

    def test_wasm_binary_digest(self):
        self.assertEqual(sha256_file(WASM_BIN), "b2626746e564dee54c74d6035a4e5000ca56452a0c065be577184e6ef4215a17")

    def test_parse_trusted_policy_synthetic(self):
        root_bytes = bytes.fromhex(STOCK_WEIGHT_ROOT)

        # IDEMPOL1 101-bit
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

        # IDEMPOL1 128-bit
        pol128 = bytearray(96)
        pol128[0:8] = b"IDEMPOL1"
        pol128[8:40] = root_bytes
        struct.pack_into("<II", pol128, 72, 68, 26)
        parsed128 = parse_trusted_policy(bytes(pol128))
        self.assertEqual(parsed128["soundness_profile"], "V3Soundness128Bit")
        self.assertEqual(parsed128["min_queries"], 68)

        # IDZKV2P1
        pol2 = bytearray(162)
        pol2[0:8] = b"IDZKV2P1"
        pol2[8:40] = root_bytes
        struct.pack_into("<II", pol2, 120, 50, 26)
        parsed2 = parse_trusted_policy(bytes(pol2))
        self.assertEqual(parsed2["magic"], "IDZKV2P1")
        self.assertTrue(parsed2["private_moe_routing"])
        self.assertTrue(parsed2["paged_kv_merkle"])

        # IDEMV3PL Zero-Leak
        pol3 = bytearray(96)
        pol3[0:8] = b"IDEMV3PL"
        struct.pack_into("<I", pol3, 8, 3)
        pol3[12:44] = bytes.fromhex(V3_ZERO_LEAK_ROOT)
        struct.pack_into("<II", pol3, 88, 50, 26)
        parsed3 = parse_trusted_policy(bytes(pol3))
        self.assertEqual(parsed3["magic"], "IDEMV3PL")
        self.assertEqual(parsed3["model_weight_root"], V3_ZERO_LEAK_ROOT)
        self.assertTrue(parsed3["zero_leak_private_moe"])

        # ZAGP v1
        pol_ag = bytearray(64)
        pol_ag[0:4] = b"ZAGP"
        struct.pack_into("<I", pol_ag, 4, 1)
        parsed_ag = parse_trusted_policy(bytes(pol_ag))
        self.assertEqual(parsed_ag["magic"], "ZAGP")
        self.assertEqual(parsed_ag["version"], 1)
        self.assertEqual(parsed_ag["layer"], "Layer5-ZK-Agent")

        with self.assertRaises(ValueError):
            parse_trusted_policy(b"BADMAGIC" + b"\x00" * 100)

    @unittest.skipUnless(
        (V3_DIR / "v3_single_128bit_qwen3_stock_policy.bin").is_file()
        and (V3_DIR / "v3_zero_leak_48l_qwen3_stock_policy.bin").is_file()
        and (V3_DIR / "banking_policy.zagp").is_file(),
        "v3 release policy files not present in checkout",
    )
    def test_parse_v3_and_agent_policies(self):
        p128 = parse_trusted_policy((V3_DIR / "v3_single_128bit_qwen3_stock_policy.bin").read_bytes())
        self.assertEqual(p128["soundness_profile"], "V3Soundness128Bit")
        self.assertEqual(p128["min_queries"], 68)
        self.assertEqual(p128["min_pow_bits"], 26)

        pzl = parse_trusted_policy((V3_DIR / "v3_zero_leak_48l_qwen3_stock_policy.bin").read_bytes())
        self.assertEqual(pzl["magic"], "IDEMV3PL")
        self.assertEqual(pzl["model_weight_root"], V3_ZERO_LEAK_ROOT)

        pdense = parse_trusted_policy((V3_DIR / "v3_dense_qwen3_17b_single_policy.bin").read_bytes())
        self.assertEqual(pdense["model_weight_root"], DENSE_WEIGHT_ROOT)

        pag = parse_trusted_policy((V3_DIR / "banking_policy.zagp").read_bytes())
        self.assertEqual(pag["magic"], "ZAGP")
        self.assertEqual(pag["version"], 1)

    @unittest.skipUnless(
        shutil.which("node") is not None
        and (V1_DIR / "single_qwen3_stock_bundle.bin").is_file()
        and (V2_DIR / "v2_single_qwen3_stock_bundle.bin").is_file()
        and (V2_DIR / "v2_private_exec_bundle.bin").is_file()
        and (V3_DIR / "v3_dense_qwen3_17b_single_bundle.bin").is_file()
        and (V3_DIR / "banking_4step.zagt").is_file(),
        "node or release asset bundles not present locally",
    )
    def test_wasm_verifies_v1_v2_v3_and_zk_agent_vectors(self):
        r_v1 = verify_zk_poe_wasm(
            "single",
            str(V1_DIR / "single_qwen3_stock_bundle.bin"),
            str(V1_DIR / "single_qwen3_stock_policy.bin"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_v1["ok"])
        self.assertEqual(r_v1["wasm"]["tamper_n12_model_root_rc"], -2)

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

        r_dense = verify_zk_poe_wasm(
            "single",
            str(V3_DIR / "v3_dense_qwen3_17b_single_bundle.bin"),
            str(V3_DIR / "v3_dense_qwen3_17b_single_policy.bin"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_dense["ok"])
        self.assertEqual(r_dense["policy"]["model_weight_root"], DENSE_WEIGHT_ROOT)

        r_agent = verify_zk_poe_wasm(
            "zk-agent",
            str(V3_DIR / "banking_4step.zagt"),
            str(V3_DIR / "banking_policy.zagp"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_agent["ok"])
        self.assertEqual(r_agent["policy"]["magic"], "ZAGP")


if __name__ == "__main__":
    unittest.main()
