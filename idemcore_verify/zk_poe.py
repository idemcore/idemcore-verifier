"""Offline inspection and WASM verification helpers for Idemcore Layer-4 ZK-PoE, Layer-5 ZK-Agent, and Layer-6 ZK-Multimodal / ZK-Video+Control proofs.

Pure Python standard library. Supports caller-pinned TrustedPolicy envelopes across all 12 peaks:
  - IDEMPOL1 (v1 / v2 / v3 single & batched stock proofs, 63.5-bit / 101-bit / 128-bit Johnson, MoE & Dense)
  - IDZKV2P1 (v2 unified Private MoE Routing + Active-Only + Paged KV proofs)
  - IDEMV3PL (v3 Zero-Leak 48L Private MoE Routing single & batched proofs, 0 public expert indices)
  - ZAGP v1  (Layer-5 Idemcore-ZK-Agent Enterprise Agent Policy for ZAGT v1 trajectory bundles)
  - IDEMZREP (Peak #6 Recursive IVC O(1) Policy for IDEMZREC bundles)
  - IDEMZPOP (Peak #7 ZK-PoT Training Policy for IDEMZPOT bundles)
  - IDEMZUNP (Peak #7 v1 & v2 ZK-Compliance 28/28-layer Policy for IDEMZUNC bundles)
  - ZMUP     (Peak #8 v1 / v2 / v3 ZK-Multimodal 27/27 ViT + 48/48 MoE Policy for ZMUL bundles)
  - IDEMZKVP (Peak #10 v2 ZK-KV-Cache O(1) 310/310-tensor Policy for IDEMZKV1 bundles)
  - ZPRP v4  (Peak #11 v4 ZK-PrivateWeights Zero-Gap 310/310-tensor Policy for ZPRW v4 receipts)
  - ZMVP v1  (Peak #12 ZK-Video+Control Policy for ZMVC v1 chains)
  - ZDBP v1  (Peak #13 ZK-DualBlind v1 310/310-tensor Policy for ZDBW v1 receipts)
  - ZDSP v1  (Peak #14 ZK-Distributed 3-GPU 687/687-tensor Policy for ZDIST v1 receipts)
  - IDEMZRLP (Peak #15 ZK-RL/GRPO 28/28-layer o_proj LoRA rank-32 Policy for ZRLG v1 receipts)
  - ZDBP v2  (Peak #16 ZK-DualBlind v2 Multi-Token Folding 310/310-tensor Policy for ZDBW v2 receipts)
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
    "zk-recursive",
    "zk-kvcache-o1",
    "zk-pot",
    "zk-compliance",
    "zk-compliance-28l",
    "zk-private-weights",
    "zk-multimodal",
    "zk-video-control",
    "zk-dual-blind",
    "zk-dual-blind-v2",
    "zk-distributed",
    "zk-rl-grpo",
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
    """Parse any supported Idemcore binary caller-pinned TrustedPolicy envelope."""
    if len(data) < 8:
        raise ValueError(f"policy too short ({len(data)} bytes)")
    magic8 = data[:8]
    magic4 = data[:4]

    if magic8 == b"IDEMPOL1":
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

    if magic8 == b"IDZKV2P1":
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

    if magic8 == b"IDEMV3PL":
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

    if magic4 == b"ZAGP":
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

    if magic8 == b"IDEMZREP":
        if len(data) < 154:
            raise ValueError(f"IDEMZREP policy too short ({len(data)} bytes)")
        version = data[8]
        return {
            "magic": "IDEMZREP",
            "version": version,
            "length": len(data),
            "policy_root": hashlib.sha256(data).hexdigest(),
            "layer": "Layer4-ZK-Recursive-O1",
            "soundness_profile": "ZREC-v1",
        }

    if magic8 == b"IDEMZKVP":
        if len(data) != 103:
            raise ValueError(f"IDEMZKVP v2 policy must be 103 bytes (got {len(data)})")
        version = data[8]
        if version != 2:
            raise ValueError(f"unsupported IDEMZKVP version: {version}")
        num_tokens, num_layers, hidden_size, kv_dim, vocab_size = struct.unpack_from("<IIIII", data, 9)
        min_queries, min_pow_bits = struct.unpack_from("<HH", data, 30)
        model_weight_root = data[37:69].hex()
        return {
            "magic": "IDEMZKVP",
            "version": version,
            "length": len(data),
            "num_tokens": num_tokens,
            "num_layers": num_layers,
            "hidden_size": hidden_size,
            "kv_dim": kv_dim,
            "vocab_size": vocab_size,
            "model_weight_root": model_weight_root,
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "layer": "Layer4-ZK-KVCache-O1",
        }

    if magic8 == b"IDEMZPOP":
        if len(data) < 248:
            raise ValueError(f"IDEMZPOP policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 8)[0]
        base_model_root = data[12:44].hex()
        num_steps, min_queries, min_pow_bits = struct.unpack_from("<III", data, 236)
        return {
            "magic": "IDEMZPOP",
            "version": version,
            "length": len(data),
            "model_weight_root": base_model_root,
            "num_steps": num_steps,
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "layer": "Layer2-ZK-PoT",
        }

    if magic8 == b"IDEMZUNP":
        if len(data) < 24:
            raise ValueError(f"IDEMZUNP policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 8)[0]
        if version not in (1, 2):
            raise ValueError(f"unsupported IDEMZUNP version: {version}")
        min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 8)
        out: Dict[str, Any] = {
            "magic": "IDEMZUNP",
            "version": version,
            "length": len(data),
            "policy_root": hashlib.sha256(data).hexdigest(),
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "layer": "Layer2-ZK-Compliance-28L" if version == 2 else "Layer2-ZK-Compliance",
        }
        if version == 2 and len(data) >= 81:
            out["num_layers"] = struct.unpack_from("<I", data, 12)[0]
            out["model_weight_root"] = data[49:81].hex()
        return out

    if magic4 == b"ZMUP":
        version = struct.unpack_from("<I", data, 4)[0]
        if version not in (1, 2, 3):
            raise ValueError(f"unsupported ZMUP version: {version}")
        out = {
            "magic": "ZMUP",
            "version": version,
            "length": len(data),
            "policy_root": hashlib.sha256(data).hexdigest(),
            "layer": "Layer6-ZK-Multimodal",
            "soundness_profile": f"ZMUL-v{version}",
        }
        if version == 3 and len(data) >= 225:
            min_queries, min_pow_bits = struct.unpack_from("<II", data, 209)
            out["min_queries"] = min_queries
            out["min_pow_bits"] = min_pow_bits
            out["soundness_profile"] = _soundness_profile(min_queries, min_pow_bits)
            out["vit27_weight_root"] = data[72:104].hex()
            out["moe48_weight_root"] = data[104:136].hex()
        return out

    if magic4 == b"ZPRP":
        if len(data) < 160:
            raise ValueError(f"ZPRP policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 4)[0]
        if version != 4:
            raise ValueError(f"unsupported ZPRP version: {version}")
        private_weight_root = data[8:40].hex()
        min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 8)
        return {
            "magic": "ZPRP",
            "version": version,
            "length": len(data),
            "model_weight_root": private_weight_root,
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "zero_weight_leak": True,
            "layer": "Layer4-ZK-PrivateWeights",
        }

    if magic4 == b"ZMVP":
        if len(data) < 273:
            raise ValueError(f"ZMVP policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 4)[0]
        if version != 1:
            raise ValueError(f"unsupported ZMVP version: {version}")
        min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 16)
        return {
            "magic": "ZMVP",
            "version": version,
            "length": len(data),
            "policy_root": hashlib.sha256(data).hexdigest(),
            "vit27_weight_root": data[72:104].hex(),
            "moe48_weight_root": data[104:136].hex(),
            "num_frames": struct.unpack_from("<I", data, 136)[0],
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "layer": "Layer6-ZK-Video-Control",
        }

    if magic4 == b"ZDBP":
        version = struct.unpack_from("<I", data, 4)[0]
        if version == 1:
            if len(data) < 176:
                raise ValueError(f"ZDBP v1 policy too short ({len(data)} bytes)")
            min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 8)
            return {
                "magic": "ZDBP",
                "version": 1,
                "length": len(data),
                "model_weight_root": data[8:40].hex(),
                "min_queries": min_queries,
                "min_pow_bits": min_pow_bits,
                "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
                "zero_weight_leak": True,
                "zero_io_leak": True,
                "layer": "Layer4-ZK-DualBlind-v1",
            }
        if version == 2:
            if len(data) < 212:
                raise ValueError(f"ZDBP v2 policy too short ({len(data)} bytes)")
            min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 8)
            return {
                "magic": "ZDBP",
                "version": 2,
                "length": len(data),
                "model_weight_root": data[8:40].hex(),
                "min_queries": min_queries,
                "min_pow_bits": min_pow_bits,
                "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
                "zero_weight_leak": True,
                "zero_io_leak": True,
                "layer": "Layer4-ZK-DualBlind-v2",
            }
        raise ValueError(f"unsupported ZDBP version: {version}")

    if magic4 == b"ZDSP":
        if len(data) < 120:
            raise ValueError(f"ZDSP policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 4)[0]
        if version != 1:
            raise ValueError(f"unsupported ZDSP version: {version}")
        min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 8)
        return {
            "magic": "ZDSP",
            "version": version,
            "length": len(data),
            "model_weight_root": data[8:40].hex(),
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "layer": "Layer4-ZK-Distributed",
        }

    if magic8 == b"IDEMZRLP":
        if len(data) < 228:
            raise ValueError(f"IDEMZRLP policy too short ({len(data)} bytes)")
        version = struct.unpack_from("<I", data, 8)[0]
        if version != 1:
            raise ValueError(f"unsupported IDEMZRLP version: {version}")
        num_layers, group_size = struct.unpack_from("<II", data, 12)
        min_queries, min_pow_bits = struct.unpack_from("<II", data, len(data) - 8)
        return {
            "magic": "IDEMZRLP",
            "version": version,
            "length": len(data),
            "num_layers": num_layers,
            "group_size": group_size,
            "model_weight_root": data[20:52].hex(),
            "min_queries": min_queries,
            "min_pow_bits": min_pow_bits,
            "soundness_profile": _soundness_profile(min_queries, min_pow_bits),
            "layer": "Layer2-ZK-RL-GRPO",
        }

    raise ValueError(f"unrecognized policy magic: {magic8!r}")


MODE_WASM_FILE = {
    "zk-dual-blind": "idemcore_zk_dual_blind_v2_wasm.wasm",
    "zk-dual-blind-v2": "idemcore_zk_dual_blind_v2_wasm.wasm",
    "zk-distributed": "idemcore_zk_distributed_wasm.wasm",
    "zk-rl-grpo": "idemcore_zk_rl_grpo_wasm.wasm",
}


def find_default_wasm(start_dir: Optional[str] = None, mode: Optional[str] = None) -> Optional[Path]:
    fname = MODE_WASM_FILE.get(mode or "", "idemcore_zk_poe_m5_wasm.wasm")
    candidates = []
    if start_dir:
        candidates.append(Path(start_dir) / fname)
    repo_root = Path(__file__).resolve().parent.parent
    candidates.append(repo_root / "zk-poe-wasm-v2" / fname)
    candidates.append(Path.cwd() / "zk-poe-wasm-v2" / fname)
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
    """Verify any Idemcore ZK proof bundle against a caller-pinned policy using the standalone WASM verifier via Node.js."""
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"unsupported mode: {mode!r} (expected one of {', '.join(SUPPORTED_MODES)})")
    pol_bytes = Path(policy_path).read_bytes()
    pol_info = parse_trusted_policy(pol_bytes)
    wasm = Path(wasm_path) if wasm_path else find_default_wasm(mode=mode)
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
