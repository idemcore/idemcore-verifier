"""Tests for Layer-4 ZK-PoE v2 TrustedPolicy inspection and standalone WASM verification."""
import pathlib
import shutil
import pytest

from idemcore_verify import __version__
from idemcore_verify.zk_poe import parse_trusted_policy, sha256_file, verify_zk_poe_wasm

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
WASM_DIR = REPO_ROOT / "zk-poe-wasm-v2"
WASM_BIN = WASM_DIR / "idemcore_zk_poe_m5_wasm.wasm"
V1_DIR = WASM_DIR / "vectors"
V2_DIR = WASM_DIR / "vectors-v2"

STOCK_WEIGHT_ROOT = "6c47aac05e1e83d9413fd78b99eeb136f664bd47e868832177d83e76a693edd8"


def test_version_is_2_1_0():
    assert __version__ == "2.1.0"


def test_parse_v2_policies():
    s_pol = parse_trusted_policy((V2_DIR / "v2_single_qwen3_stock_policy.bin").read_bytes())
    assert s_pol["magic"] == "IDEMPOL1"
    assert s_pol["model_weight_root"] == STOCK_WEIGHT_ROOT
    assert s_pol["min_queries"] == 50
    assert s_pol["min_pow_bits"] == 26
    assert s_pol["soundness_profile"] == "V2Soundness100Bit"

    b_pol = parse_trusted_policy((V2_DIR / "v2_batched_qwen3_stock_policy.bin").read_bytes())
    assert b_pol["magic"] == "IDEMPOL1"
    assert b_pol["model_weight_root"] == STOCK_WEIGHT_ROOT
    assert b_pol["min_queries"] == 50
    assert b_pol["min_pow_bits"] == 26

    p_pol = parse_trusted_policy((V2_DIR / "v2_private_exec_policy.bin").read_bytes())
    assert p_pol["magic"] == "IDZKV2P1"
    assert p_pol["min_queries"] == 50
    assert p_pol["min_pow_bits"] == 26
    assert p_pol["private_moe_routing"] is True
    assert p_pol["paged_kv_merkle"] is True


def test_v2_bundle_digests():
    assert sha256_file(WASM_BIN) == "69204e3b8fa900902fe5f020c5faddc56f001113c57b4570c121bf78ce1aadfc"
    assert sha256_file(V2_DIR / "v2_single_qwen3_stock_bundle.bin") == (
        "2b41e294b5264cd08eab3bed7b17e1c31b16a38fa207000b0877e37771c29b10"
    )
    assert sha256_file(V2_DIR / "v2_private_exec_bundle.bin") == (
        "adca18836896ca94811f0681439f5f6ebd17a06cccd07c30d39413e88fcf79cb"
    )


@pytest.mark.skipif(shutil.which("node") is None, reason="node runtime not installed")
def test_wasm_verifies_v1_and_v2_vectors():
    r_v1 = verify_zk_poe_wasm(
        "single",
        str(V1_DIR / "single_qwen3_stock_bundle.bin"),
        str(V1_DIR / "single_qwen3_stock_policy.bin"),
        str(WASM_BIN),
        runs=1,
    )
    assert r_v1["ok"] is True
    assert r_v1["wasm"]["tamper_n12_model_root_rc"] == -2
    assert r_v1["wasm"]["tamper_n12_min_queries_rc"] == -2

    r_v2s = verify_zk_poe_wasm(
        "single",
        str(V2_DIR / "v2_single_qwen3_stock_bundle.bin"),
        str(V2_DIR / "v2_single_qwen3_stock_policy.bin"),
        str(WASM_BIN),
        runs=1,
    )
    assert r_v2s["ok"] is True
    assert r_v2s["policy"]["soundness_profile"] == "V2Soundness100Bit"

    r_v2p = verify_zk_poe_wasm(
        "v2-exec",
        str(V2_DIR / "v2_private_exec_bundle.bin"),
        str(V2_DIR / "v2_private_exec_policy.bin"),
        str(WASM_BIN),
        runs=1,
    )
    assert r_v2p["ok"] is True
    assert r_v2p["policy"]["magic"] == "IDZKV2P1"
