# SPDX-License-Identifier: Apache-2.0
"""Check an Idemcore ``r6-draft`` receipt against its format v2 log.

DRAFT: the r6 receipt spec is not frozen. Every r6-specific rule is in ``R6_DRAFT`` below, so a late
spec change (a field name, an optional field, the version string) is a one-place edit.

An r6-draft receipt commits to the answer's format v2 log through ``log_format`` (``idemcore-log/v2``)
and ``log_chain`` (that log's ``CHAIN``). This module checks, with the standard library only:

1. the receipt's fields (r6-draft schema);
2. the log (the usual format v2 checks, ``CHAIN`` recomputed);
3. ``log_chain`` equals the log's ``CHAIN``, and the log covers ``prompt_tokens + output_tokens``
   positions;
4. optionally the Ed25519 signature, when a public key (JWK) is given. This needs the
   ``cryptography`` package (``pip install 'idemcore-verify[receipt]'``). If a key is given
   and the package is missing, the check fails (it is never reported as passed). Without a
   key the signature is reported as not checked, never as passed.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional

from .core import V2_TAG, check_log, parse_log

R6_DRAFT: Dict[str, Any] = {
    "version": "r6-draft",
    "log_format": V2_TAG,
    "commit_field": "log_chain",
    "required": {
        "receipt_version": str, "receipt_id": str, "issued_at": str, "tenant_id": str, "model_id": str,
        "weights_hash": str, "engine_version": str, "engine_build": str, "privacy": str, "prompt_hash": str,
        "params_hash": str, "variant": int, "decoding": str, "prompt_tokens": int, "output_tokens": int,
        "output_token_hash": str, "log_format": str, "log_chain": str, "log_ref": str, "key_id": str, "signature": str,
    },
    "optional": {"finish_reason": str, "request_id": str, "output_text_hash": str},
    "optional_lists": ("attachments",),
    "hash_fields": ("weights_hash", "prompt_hash", "params_hash", "output_token_hash", "log_chain"),
    "signing_domain": b"idemcore-receipt/r1\n",
}
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ISSUED = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,6})?Z$")


@dataclass
class ReceiptCheck:
    ok: bool
    receipt_version: Optional[str]
    errors: List[str] = field(default_factory=list)
    positions: Optional[int] = None
    log_chain: Optional[str] = None
    chain_recomputed: Optional[str] = None
    signature: str = "not checked"  # "ok", "failed", or "not checked" (no key / no cryptography package)


def check_receipt_format(r: Any) -> List[str]:
    if not isinstance(r, dict):
        return ["receipt is not a JSON object"]
    if r.get("receipt_version") != R6_DRAFT["version"]:
        return [f"receipt_version {r.get('receipt_version')!r} is not {R6_DRAFT['version']} "
                "(this command checks receipts that commit to a format v2 log)"]
    req, opt = R6_DRAFT["required"], R6_DRAFT["optional"]
    errs: List[str] = []
    for k, t in req.items():
        if k not in r:
            errs.append(f"missing field {k}")
        elif not isinstance(r[k], t) or isinstance(r[k], bool):
            errs.append(f"field {k} must be {t.__name__}")
    for k in r:
        if k not in req and k not in opt and k not in R6_DRAFT["optional_lists"]:
            errs.append(f"unknown field {k}")
    for k in R6_DRAFT["optional_lists"]:
        if k in r and (not isinstance(r[k], list) or not r[k]):
            errs.append(f"field {k} must be a non-empty list")
    for k, t in opt.items():
        if k in r and not isinstance(r[k], t):
            errs.append(f"field {k} must be {t.__name__}")
    if errs:
        return errs
    for k in R6_DRAFT["hash_fields"]:
        if not _HEX64.match(r[k]):
            errs.append(f"{k} must be 64 lowercase hex")
    if r["log_format"] != R6_DRAFT["log_format"]:
        errs.append(f"log_format must be {R6_DRAFT['log_format']}")
    if r["privacy"] not in ("hash_only", "full"):
        errs.append("privacy must be hash_only or full")
    if r["prompt_tokens"] < 1 or r["output_tokens"] < 0:
        errs.append("token counts out of range")
    if not _ISSUED.match(r["issued_at"]):
        errs.append("issued_at must be RFC 3339 UTC (Z)")
    return errs


def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def _b64u(s: str) -> bytes:
    if not isinstance(s, str) or not re.match(r"^[A-Za-z0-9_-]*$", s):
        raise ValueError("not base64url")
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


# Printed when a key was supplied but the optional cryptography extra is not installed.
CRYPTO_REQUIRED = ("cryptography is required to check a signature when a key is given; "
                   "install it with: pip install 'idemcore-verify[receipt]'")


def _signature(r: Mapping[str, Any], jwk: Optional[Mapping[str, Any]]) -> str:
    if jwk is None:
        return "not checked"
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        return "unavailable"
    raw = _b64u(jwk.get("x", ""))
    kid = "ed25519:" + hashlib.sha256(raw).hexdigest()[:16]
    if kid != r.get("key_id"):
        return "failed"
    payload = R6_DRAFT["signing_domain"] + _canonical({k: v for k, v in r.items() if k != "signature"})
    try:
        Ed25519PublicKey.from_public_bytes(raw).verify(_b64u(r["signature"]), payload)
        return "ok"
    except (InvalidSignature, ValueError):
        return "failed"


def check_receipt(receipt: Any, log_text: str, jwk: Optional[Mapping[str, Any]] = None) -> ReceiptCheck:
    errs = check_receipt_format(receipt)
    ver = receipt.get("receipt_version") if isinstance(receipt, dict) else None
    if errs:
        return ReceiptCheck(False, ver, errs)
    lg = check_log(parse_log("log", log_text.split("\n")))
    errs = list(lg.errors)
    claimed = receipt[R6_DRAFT["commit_field"]]
    if lg.ok and lg.chain_recomputed != claimed:
        errs.append(f"{R6_DRAFT['commit_field']} mismatch: receipt {claimed}, log {lg.chain_recomputed}")
    want = receipt["prompt_tokens"] + receipt["output_tokens"]
    if lg.ok and lg.n_positions != want:
        errs.append(f"log covers {lg.n_positions} positions, receipt says {want}")
    sig = _signature(receipt, jwk)
    if sig == "failed":
        errs.append("signature does not verify with the given key")
    elif sig == "unavailable":
        errs.append(CRYPTO_REQUIRED)
        sig = "not checked"
    return ReceiptCheck(not errs, ver, errs, lg.n_positions, claimed, lg.chain_recomputed, sig)


def load_receipt_and_log(receipt_path: str, log_path: Optional[str]):
    """Accept a receipt JSON file plus a log file, or one JSON file with both (the API's
    ``GET /v1/receipts/{id}/log`` response, or a public share ``GET /v1/public/receipts/{share_id}``)."""
    with open(receipt_path, encoding="utf-8") as f:
        doc = json.load(f)
    receipt = doc.get("receipt", doc) if isinstance(doc, dict) else doc
    if log_path:
        with open(log_path, encoding="utf-8") as f:
            return receipt, f.read()
    if isinstance(doc, dict) and isinstance(doc.get("log_text"), str):
        if doc.get("log_format") not in (None, V2_TAG):
            raise ValueError(f"log_format is {doc.get('log_format')!r}, not {V2_TAG}")
        return receipt, doc["log_text"]
    raise ValueError("no log given: pass a log file, or a JSON file that has log_text")
