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
    def test_version_is_5_0_0(self):
        self.assertEqual(__version__, "5.0.0")

    def test_wasm_binary_digest(self):
        self.assertEqual(sha256_file(WASM_BIN), "6edae6294402c588b605bb4de83bcdc24111c1117198fc818236bd8f6e6a3006")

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


    def test_v4_all_new_peak_policy_envelopes(self):
        # Peak #6 Recursive IVC (IDEMZREP, 154 B)
        zrep = b"IDEMZREP" + bytes([1]) + bytes(145)
        r_zrep = parse_trusted_policy(zrep)
        self.assertEqual(r_zrep["magic"], "IDEMZREP")
        self.assertEqual(r_zrep["layer"], "Layer4-ZK-Recursive-O1")

        # Peak #7 ZK-PoT Training (IDEMZPOP, 248 B)
        zpop = b"IDEMZPOP" + struct.pack("<I", 1) + bytes([0x11] * 224) + struct.pack("<III", 4, 68, 26)
        r_zpop = parse_trusted_policy(zpop)
        self.assertEqual(r_zpop["magic"], "IDEMZPOP")
        self.assertEqual(r_zpop["soundness_profile"], "V3Soundness128Bit")
        self.assertEqual(r_zpop["num_steps"], 4)

        # Peak #7 v2 ZK-Compliance 28/28L (IDEMZUNP v2)
        zunp = b"IDEMZUNP" + struct.pack("<II", 2, 28) + bytes(100) + struct.pack("<II", 68, 26)
        r_zunp = parse_trusted_policy(zunp)
        self.assertEqual(r_zunp["magic"], "IDEMZUNP")
        self.assertEqual(r_zunp["version"], 2)
        self.assertEqual(r_zunp["num_layers"], 28)
        self.assertEqual(r_zunp["soundness_profile"], "V3Soundness128Bit")

        # Peak #8 v2 ZK-Multimodal 27/27 ViT + 48/48 MoE (ZMUP v3, 225 B)
        zmup = b"ZMUP" + struct.pack("<I", 3) + bytes(201) + struct.pack("<IIII", 50, 26, 16, 64)
        self.assertEqual(len(zmup), 225)
        r_zmup = parse_trusted_policy(zmup)
        self.assertEqual(r_zmup["magic"], "ZMUP")
        self.assertEqual(r_zmup["version"], 3)
        self.assertEqual(r_zmup["soundness_profile"], "V2Soundness100Bit")

        # Peak #10 v2 ZK-KV-Cache O(1) 310/310 tensors (IDEMZKVP v2, 103 B)
        zkvp = (
            b"IDEMZKVP" + bytes([2])
            + struct.pack("<IIIII", 128, 28, 2048, 1024, 151936)
            + bytes([10])
            + struct.pack("<HHH", 68, 26, 1280)
            + bytes([1])
            + bytes([0x22] * 32)
            + bytes([0x33] * 32)
            + struct.pack("<H", 16)
        )
        self.assertEqual(len(zkvp), 103)
        r_zkvp = parse_trusted_policy(zkvp)
        self.assertEqual(r_zkvp["magic"], "IDEMZKVP")
        self.assertEqual(r_zkvp["num_layers"], 28)
        self.assertEqual(r_zkvp["vocab_size"], 151936)
        self.assertEqual(r_zkvp["soundness_profile"], "V3Soundness128Bit")

        # Peak #11 v4 ZK-PrivateWeights Zero-Gap 310/310 tensors (ZPRP v4, 160 B)
        zprp = b"ZPRP" + struct.pack("<I", 4) + bytes([0x44] * 144) + struct.pack("<II", 68, 26)
        self.assertEqual(len(zprp), 160)
        r_zprp = parse_trusted_policy(zprp)
        self.assertEqual(r_zprp["magic"], "ZPRP")
        self.assertEqual(r_zprp["version"], 4)
        self.assertTrue(r_zprp["zero_weight_leak"])
        self.assertEqual(r_zprp["soundness_profile"], "V3Soundness128Bit")

        # Peak #12 ZK-Video+Control (ZMVP v1, 273 B)
        zmvp = b"ZMVP" + struct.pack("<I", 1) + bytes(128) + struct.pack("<I", 4) + bytes(117) + struct.pack("<IIII", 50, 26, 16, 64)
        self.assertEqual(len(zmvp), 273)
        r_zmvp = parse_trusted_policy(zmvp)
        self.assertEqual(r_zmvp["magic"], "ZMVP")
        self.assertEqual(r_zmvp["num_frames"], 4)
        self.assertEqual(r_zmvp["soundness_profile"], "V2Soundness100Bit")

    def test_v4_rejects_bad_policy_versions_and_lengths(self):
        with self.assertRaises(ValueError):
            parse_trusted_policy(b"ZPRP" + struct.pack("<I", 3) + bytes(152))
        with self.assertRaises(ValueError):
            parse_trusted_policy(b"IDEMZKVP" + bytes([2]) + bytes(50))
        with self.assertRaises(ValueError):
            parse_trusted_policy(b"ZMVP" + struct.pack("<I", 2) + bytes(270))

    @unittest.skipUnless(
        shutil.which("node")
        and WASM_BIN.is_file()
        and (REPO_ROOT / "zk-poe-wasm-v2" / "vectors-v4" / "ivc_n1024_128bit_zrec.bin").is_file()
        and (V3_DIR / "banking_4step.zagt").is_file(),
        "node or bundled v3/v4 vectors not present locally",
    )
    def test_v4_unified_wasm_verifies_bundled_zk_agent_and_zk_recursive(self):
        v4_dir = REPO_ROOT / "zk-poe-wasm-v2" / "vectors-v4"
        r_agent = verify_zk_poe_wasm(
            "zk-agent",
            str(V3_DIR / "banking_4step.zagt"),
            str(V3_DIR / "banking_policy.zagp"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_agent["ok"])
        self.assertNotEqual(r_agent["wasm"]["tamper_bundle_rc"], 1)
        self.assertNotEqual(r_agent["wasm"]["tamper_policy_rc"], 1)

        r_rec = verify_zk_poe_wasm(
            "zk-recursive",
            str(v4_dir / "ivc_n1024_128bit_zrec.bin"),
            str(v4_dir / "ivc_n1024_128bit_zrep.bin"),
            str(WASM_BIN),
            runs=1,
        )
        self.assertTrue(r_rec["ok"])
        self.assertEqual(r_rec["policy"]["magic"], "IDEMZREP")
        self.assertNotEqual(r_rec["wasm"]["tamper_bundle_rc"], 1)
        self.assertNotEqual(r_rec["wasm"]["tamper_policy_rc"], 1)



class TestZkPoeV5Policies(unittest.TestCase):
    V5_DIR = __import__("pathlib").Path(__file__).resolve().parent.parent / "zk-poe-wasm-v2" / "vectors-v5"

    def test_parse_v5_real_policy_fixtures(self):
        p_db1 = parse_trusted_policy((self.V5_DIR / "zdbp_v1_101bit.bin").read_bytes())
        self.assertEqual(p_db1["magic"], "ZDBP")
        self.assertEqual(p_db1["version"], 1)
        self.assertEqual(p_db1["min_queries"], 50)
        self.assertEqual(p_db1["min_pow_bits"], 26)
        self.assertTrue(p_db1["zero_weight_leak"])
        self.assertTrue(p_db1["zero_io_leak"])

        p_db2 = parse_trusted_policy((self.V5_DIR / "zdbp_v2_t512_128bit.bin").read_bytes())
        self.assertEqual(p_db2["magic"], "ZDBP")
        self.assertEqual(p_db2["version"], 2)
        self.assertEqual(p_db2["min_queries"], 68)
        self.assertEqual(p_db2["min_pow_bits"], 26)
        self.assertEqual(p_db2["soundness_profile"], "V3Soundness128Bit")

        p_rl = parse_trusted_policy((self.V5_DIR / "zrlp_v1_28l_128bit.bin").read_bytes())
        self.assertEqual(p_rl["magic"], "IDEMZRLP")
        self.assertEqual(p_rl["version"], 1)
        self.assertEqual(p_rl["num_layers"], 28)
        self.assertEqual(p_rl["group_size"], 4)
        self.assertEqual(p_rl["min_queries"], 68)
        self.assertEqual(p_rl["soundness_profile"], "V3Soundness128Bit")

    def test_parse_synthetic_zdsp_policy(self):
        import struct
        zdsp = b"ZDSP" + struct.pack("<I", 1) + (b"\x2f" * 32) + (b"\x00" * 72) + struct.pack("<II", 68, 26)
        self.assertEqual(len(zdsp), 120)
        p_dist = parse_trusted_policy(zdsp)
        self.assertEqual(p_dist["magic"], "ZDSP")
        self.assertEqual(p_dist["version"], 1)
        self.assertEqual(p_dist["min_queries"], 68)
        self.assertEqual(p_dist["min_pow_bits"], 26)
        self.assertEqual(p_dist["soundness_profile"], "V3Soundness128Bit")


if __name__ == "__main__":
    unittest.main()
