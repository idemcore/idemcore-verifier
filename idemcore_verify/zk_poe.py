"""Offline inspection and WASM verification helpers for Idemcore-ZK-PoE (Layer 4).

Pure Python standard library. Supports caller-pinned TrustedPolicy envelopes:
  - IDEMPOL1 (v1 / v2 single & batched 48-layer stock proofs)
  - IDZKV2P1 (v2 unified Private MoE Routing + Active-Only + Paged KV proofs)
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


def sha256_file(path: str | os.PathLike[str]) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_trusted_policy(data: bytes) -> Dict[str, Any]:
    """Parse a binary IDEMPOL1 or IDZKV2P1 caller-pinned TrustedPolicy."""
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
            "soundness_profile": "V2Soundness100Bit" if (min_queries >= 50 and min_pow_bits >= 26) else "V1Soundness63Bit",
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
            "soundness_profile": "V2Soundness100Bit" if (min_queries >= 50 and min_pow_bits >= 26) else "V1Soundness63Bit",
            "private_moe_routing": True,
            "paged_kv_merkle": True,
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
    """Verify a ZK-PoE bundle against a caller-pinned TrustedPolicy using the standalone WASM verifier via Node.js."""
    if mode not in ("single", "batched", "v2-exec"):
        raise ValueError(f"unsupported mode: {mode!r} (expected single, batched, or v2-exec)")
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
