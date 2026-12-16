# SPDX-License-Identifier: Apache-2.0
"""Check an Idemcore ``r6-draft`` receipt against its format v2 log. EXPERIMENTAL.

DRAFT: the r6 receipt spec is not frozen and r6-draft is outside the 1.0 line. The module stays in the
package but is OFF by default: every check function needs ``experimental=True`` (library) and the command
needs ``--experimental-r6``; without it they stop with ``ExperimentalDisabled`` (exit status 2). Every
r6-specific rule is in ``R6_DRAFT`` below, so a late spec change (a field name, an optional field, the
version string) is a one-place edit.

An r6-draft receipt commits to the answer's format v2 log through ``log_format`` (``idemcore-log/v2``)
and ``log_chain`` (that log's ``CHAIN``). This module checks, with the standard library only:

1. the receipt's fields (r6-draft schema), including the immediate rules of the 0.5 line: numbers in the
   safe range (F-03), lowercase hex (F-02), a real calendar date and time (F-07), the key_id and signature
   formats, and the attachments items;
2. the log (the usual format v2 checks, ``CHAIN`` recomputed);
3. ``log_chain`` equals the log's ``CHAIN``, and the log covers ``prompt_tokens + output_tokens``
   positions;
4. optionally the Ed25519 signature, when a public key (JWK) is given. This needs the
   ``cryptography`` package (``pip install 'idemcore-verify[receipt]'``). If a key is given
   and the package is missing, the check fails (it is never reported as passed). Without a
   key the signature is reported as not checked, never as passed.

Transition profile (0.5 line): a few stricter rules (T-1 .. T-7) are accepted with a warning, listed in the
result under ``warnings``, and rejected from 1.0.0. See CHANGELOG.md.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Tuple

from .core import MAX_SAFE, V2_TAG, check_log, parse_log_text, transition_warning
from .keys import check_key, decode_b64url, key_id_of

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
    "optional_hash_fields": ("output_text_hash",),
    "int_fields": ("variant", "prompt_tokens", "output_tokens"),
    "nonempty_fields": ("receipt_id", "model_id", "engine_build", "engine_version"),   # empty: T-4
    "signing_domain": b"idemcore-receipt/r1\n",
}
_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_ISSUED = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(\.\d{1,6})?Z", re.ASCII)
_KEY_ID = re.compile(r"^ed25519:[0-9a-f]{16}$")
_SIGNATURE = re.compile(r"^[A-Za-z0-9_-]{86}$")

EXPERIMENTAL_MESSAGE = ("r6-draft receipts are experimental and outside the 1.0 line; "
                        "pass experimental=True (library) or --experimental-r6 (command) to check one")


class ExperimentalDisabled(RuntimeError):
    """The r6-draft module is off by default."""


def _require(experimental: bool) -> None:
    if not experimental:
        raise ExperimentalDisabled(EXPERIMENTAL_MESSAGE)


@dataclass
class ReceiptCheck:
    ok: bool
    receipt_version: Optional[str]
    errors: List[str] = field(default_factory=list)
    positions: Optional[int] = None
    log_chain: Optional[str] = None
    chain_recomputed: Optional[str] = None
    signature: str = "not checked"  # "ok", "failed", or "not checked" (no key / no cryptography package)
    warnings: List[str] = field(default_factory=list)


def _calendar_ok(m: "re.Match[str]") -> bool:
    y, mo, d, h, mi, s = (int(m.group(i)) for i in range(1, 7))
    if not (1 <= y and 1 <= mo <= 12 and h <= 23 and mi <= 59 and s <= 60):  # year 0001..9999 (0000 is rejected)
        return False
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[mo - 1]
    return 1 <= d <= days


def parse_receipt_json(text: str) -> Tuple[Any, List[str]]:
    """Parse JSON text. A duplicate object key or an integer written with a fraction part or exponent (20.0,
    2e1) is accepted with the warning T-3 (the last duplicate wins; the number is read as a whole number).
    NaN and the infinities are errors."""
    warns: List[str] = []

    def pairs(items):
        d: Dict[str, Any] = {}
        for k, v in items:
            if k in d:
                warns.append(transition_warning("T-3", f"duplicate key {k!r}"))
            d[k] = v
        return d

    def pfloat(s: str):
        f = float(s)
        if f == f and f not in (float("inf"), float("-inf")) and f == int(f):
            warns.append(transition_warning("T-3", f"number written with a fraction part or exponent ({s})"))
            return int(f)
        return f

    def pconst(s: str):
        raise ValueError(f"{s} is not valid JSON")

    return json.loads(text, object_pairs_hook=pairs, parse_float=pfloat, parse_constant=pconst), warns


def check_receipt_format(r: Any, *, experimental: bool = False, warnings: Optional[List[str]] = None) -> List[str]:
    """Errors of a parsed receipt. Transition warnings are appended to ``warnings`` when a list is given."""
    _require(experimental)
    warns = warnings if warnings is not None else []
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
    for k in R6_DRAFT["hash_fields"] + tuple(k for k in R6_DRAFT["optional_hash_fields"] if k in r):
        if not _HEX64.fullmatch(r[k]):
            errs.append(f"{k} must be 64 lowercase hex")
    for k in R6_DRAFT["int_fields"]:
        if r[k] > MAX_SAFE:
            errs.append(f"{k} is above 2^53-1")
    if r["log_format"] != R6_DRAFT["log_format"]:
        errs.append(f"log_format must be {R6_DRAFT['log_format']}")
    if r["privacy"] not in ("hash_only", "full"):
        errs.append("privacy must be hash_only or full")
    if r["prompt_tokens"] < 1 or r["output_tokens"] < 0:
        errs.append("token counts out of range")
    m = _ISSUED.fullmatch(r["issued_at"])
    if not m:
        errs.append("issued_at must be RFC 3339 UTC (Z)")
    elif not _calendar_ok(m):
        errs.append("issued_at is not a real calendar date and time")
    if not _KEY_ID.fullmatch(r["key_id"]):
        errs.append("key_id must be ed25519: followed by 16 lowercase hex digits")
    if not _SIGNATURE.fullmatch(r["signature"]):
        errs.append("signature must be 86 base64url characters")
    elif not decode_b64url(r["signature"])[1]:
        warns.append(transition_warning("T-6", "signature is not canonical base64url"))
    for k in R6_DRAFT["nonempty_fields"]:
        if r[k] == "":
            warns.append(transition_warning("T-4", f"{k} is empty"))
    if r["variant"] < 0:
        warns.append(transition_warning("T-5", "variant is negative"))
    for i, a in enumerate(r.get("attachments", [])):
        if (not isinstance(a, dict) or set(a) != {"name", "sha256"} or not isinstance(a["name"], str)
                or not isinstance(a["sha256"], str) or not _HEX64.fullmatch(a["sha256"])):
            errs.append(f"attachments[{i}] must be an object with name (string) and sha256 (64 lowercase hex)")
    return errs


def _canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


# Printed when a key was supplied but the optional cryptography extra is not installed.
CRYPTO_REQUIRED = ("cryptography is required to check a signature when a key is given; "
                   "install it with: pip install 'idemcore-verify[receipt]'")


def _signature(r: Mapping[str, Any], raw: Optional[bytes]) -> str:
    if raw is None:
        return "not checked"
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        return "unavailable"
    if key_id_of(raw) != r.get("key_id"):
        return "failed"
    payload = R6_DRAFT["signing_domain"] + _canonical({k: v for k, v in r.items() if k != "signature"})
    sig, _ = decode_b64url(r["signature"])
    try:
        if sig is None:
            return "failed"
        Ed25519PublicKey.from_public_bytes(raw).verify(sig, payload)
        return "ok"
    except (InvalidSignature, ValueError):
        return "failed"


def check_receipt(receipt: Any, log_text: str, jwk: Optional[Mapping[str, Any]] = None, *,
                  experimental: bool = False, extra_warnings: Optional[List[str]] = None) -> ReceiptCheck:
    """Check a parsed receipt against its log text (and, with a JWK, its signature)."""
    _require(experimental)
    warns: List[str] = list(extra_warnings or [])
    errs = check_receipt_format(receipt, experimental=True, warnings=warns)
    ver = receipt.get("receipt_version") if isinstance(receipt, dict) else None
    if errs:
        return ReceiptCheck(False, ver, errs, warnings=warns)
    lg = check_log(parse_log_text(log_text))
    errs = list(lg.errors)
    warns += lg.warnings
    claimed = receipt[R6_DRAFT["commit_field"]]
    if lg.ok and lg.chain_recomputed != claimed:
        errs.append(f"{R6_DRAFT['commit_field']} mismatch: receipt {claimed}, log {lg.chain_recomputed}")
    want = receipt["prompt_tokens"] + receipt["output_tokens"]
    if lg.ok and lg.n_positions != want:
        errs.append(f"log covers {lg.n_positions} positions, receipt says {want}")
    raw = None
    if jwk is not None:
        kerrs, kwarns, raw = check_key(jwk)
        errs += kerrs
        warns += kwarns
    sig = _signature(receipt, raw)
    if sig == "failed":
        errs.append("signature does not verify with the given key")
    elif sig == "unavailable":
        errs.append(CRYPTO_REQUIRED)
        sig = "not checked"
    return ReceiptCheck(not errs, ver, errs, lg.n_positions, claimed, lg.chain_recomputed, sig, warns)


def check_receipt_text(receipt_text: str, log_text: str, jwk: Optional[Mapping[str, Any]] = None, *,
                       experimental: bool = False) -> ReceiptCheck:
    """Like check_receipt, from the receipt's JSON text (so duplicate keys and number literals are seen: T-3)."""
    _require(experimental)
    try:
        receipt, warns = parse_receipt_json(receipt_text)
    except ValueError as e:
        return ReceiptCheck(False, None, [f"receipt is not valid JSON: {e}"])
    return check_receipt(receipt, log_text, jwk, experimental=True, extra_warnings=warns)


def load_receipt_document(receipt_path: str, log_path: Optional[str]) -> Tuple[Any, str, List[str]]:
    """Accept a receipt JSON file plus a log file, or one JSON file with both (the API's
    ``GET /v1/receipts/{id}/log`` response, or a public share ``GET /v1/public/receipts/{share_id}``).
    Returns (receipt, log text, T-3 warnings found while reading the JSON)."""
    with open(receipt_path, encoding="utf-8") as f:
        doc, warns = parse_receipt_json(f.read())
    receipt = doc.get("receipt", doc) if isinstance(doc, dict) else doc
    if log_path:
        with open(log_path, encoding="utf-8") as f:
            return receipt, f.read(), warns
    if isinstance(doc, dict) and isinstance(doc.get("log_text"), str):
        if doc.get("log_format") not in (None, V2_TAG):
            raise ValueError(f"log_format is {doc.get('log_format')!r}, not {V2_TAG}")
        return receipt, doc["log_text"], warns
    raise ValueError("no log given: pass a log file, or a JSON file that has log_text")


def load_receipt_and_log(receipt_path: str, log_path: Optional[str]):
    """As load_receipt_document, without the warnings."""
    receipt, log_text, _ = load_receipt_document(receipt_path, log_path)
    return receipt, log_text
