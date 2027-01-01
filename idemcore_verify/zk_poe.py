"""Offline inspection and WASM verification helpers for Idemcore-ZK-PoE (Layer 4) and Idemcore-ZK-Agent (Layer 5).

Pure Python standard library. Supports caller-pinned TrustedPolicy envelopes:
  - IDEMPOL1 (v1 / v2 / v3 single & batched stock proofs, 63.5-bit / 101-bit / 128-bit Johnson, MoE & Dense)
  - IDZKV2P1 (v2 unified Private MoE Routing + Active-Only + Paged KV proofs)
  - IDEMV3PL (v3 Zero-Leak 48L Private MoE Routing single & batched proofs, 0 public expert indices)
  - ZAGP v1  (Layer-5 Idemcore-ZK-Agent Enterprise Agent Policy for ZAGT v1 trajectory bundles)
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import struct
import subprocess
from pathlib import Path
from typing import Any, Dict, Optional

SUPPORTED_MODES = (
    "single",
    "batched",
    "v2-exec",
    "v3-zero-leak",
    "v3-zero-leak-batched",
    "zk-agent",
)


def sha256_file(path: str | os.PathLike[str]) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _soundness_profile(min_queries: int, min_pow_bits: int) -> str:
    if min_queries >= 68 and min_pow_bits >= 26:
        return "V3Soundness128Bit"
    if min_queries >= 50 and min_pow_bits >= 26:
        return "V2Soundness100Bit"
    return "V1Soundness63Bit"


def parse_trusted_policy(data: bytes) -> Dict[str, Any]:
    """Parse a binary IDEMPOL1, IDZKV2P1, IDEMV3PL, or ZAGP v1 caller-pinned TrustedPolicy."""
    if len(data) < 8:
        raise ValueError(f"policy too short ({len(data)} bytes)")
    magic = data[:8]
    if magic == b"IDEMPOL1":
        if len(data) < 80:
            raise ValueError(f"IDEMPOL1 policy too short ({len(data)} bytes)")
        model_weight_root = data[8:40].hex()
        min_queries, min_pow_bits = struct.unpack_from("<II", data, 72)
        return {
            "magic": "IDEMPOL1",
            "length": len(data),
            "model_weight_root": model_weight_root,
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
        }
    if magic == b"IDZKV2P1":
        if len(data) < 128:
            raise ValueError(f"IDZKV2P1 policy too short ({len(data)} bytes)")
        model_weight_root = data[8:40].hex()
        min_queries, min_pow_bits = struct.unpack_from("<II", data, 120)
        return {
            "magic": "IDZKV2P1",
            "length": len(data),
            "model_weight_root": model_weight_root,
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "private_moe_routing": True,
            "paged_kv_merkle": True,
        }
    if magic == b"IDEMV3PL":
        if len(data) < 96:
            raise ValueError(f"IDEMV3PL policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 8)[0]
        v3_model_root = data[12:44].hex()
        min_queries, min_pow_bits = struct.unpack_from("<II", data, 88)
        return {
            "magic": "IDEMV3PL",
            "version": version,
            "length": len(data),
            "model_weight_root": v3_model_root,
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "zero_leak_private_moe": True,
        }
    if data[:4] == b"ZAGP":
        version = struct.unpack_from("<I", data, 4)[0]
        if version != 1:
            raise ValueError(f"unsupported ZAGP version: {version}")
        return {
            "magic": "ZAGP",
            "version": version,
            "length": len(data),
            "policy_root": hashlib.sha256(data).hexdigest(),
            "layer": "Layer5-ZK-Agent",
            "soundness_profile": "ZAGT-v1",
        }
    raise ValueError(f"unrecognized policy magic: {magic!r}")


def find_default_wasm(start_dir: Optional[str] = None) -> Optional[Path]:
    candidates = []
    if start_dir:
        candidates.append(Path(start_dir) / "idemcore_zk_poe_m5_wasm.wasm")
    repo_root = Path(__file__).resolve().parent.parent
    candidates.append(repo_root / "zk-poe-wasm-v2" / "idemcore_zk_poe_m5_wasm.wasm")
    candidates.append(Path.cwd() / "zk-poe-wasm-v2" / "idemcore_zk_poe_m5_wasm.wasm")
    for p in candidates:
        if p.is_file():
            return p
    return None


def verify_zk_poe_wasm(
    mode: str,
    bundle_path: str,
    policy_path: str,
    wasm_path: Optional[str] = None,
    runs: int = 1,
) -> Dict[str, Any]:
    """Verify a ZK-PoE or ZK-Agent bundle against a caller-pinned policy using the standalone WASM verifier via Node.js."""
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"unsupported mode: {mode!r} (expected one of {', '.join(SUPPORTED_MODES)})")
    pol_bytes = Path(policy_path).read_bytes()
    pol_info = parse_trusted_policy(pol_bytes)
    wasm = Path(wasm_path) if wasm_path else find_default_wasm()
    if wasm is None or not wasm.is_file():
        raise FileNotFoundError("standalone WASM verifier not found; pass --wasm PATH/TO/idemcore_zk_poe_m5_wasm.wasm")
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node runtime not found on PATH (required to execute standalone WASM verifier)")
    harness = wasm.parent / "verify_m55_wasm.mjs"
    if not harness.is_file():
        raise FileNotFoundError(f"WASM verification harness not found next to {wasm}")
    proc = subprocess.run(
        [node, str(harness), mode, str(bundle_path), str(policy_path), str(wasm), str(runs)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {
            "ok": False,
            "mode": mode,
            "returncode": proc.returncode,
            "stderr": proc.stderr.strip(),
            "policy": pol_info,
            "bundle_sha256": sha256_file(bundle_path),
            "policy_sha256": sha256_file(policy_path),
            "wasm_sha256": sha256_file(wasm),
        }
    wasm_out = json.loads(proc.stdout)
    return {
        "ok": wasm_out.get("positive_rc") == 1,
        "mode": mode,
        "policy": pol_info,
        "bundle_sha256": sha256_file(bundle_path),
        "policy_sha256": sha256_file(policy_path),
        "wasm_sha256": sha256_file(wasm),
        "wasm": wasm_out,
    }
