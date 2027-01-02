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
from .ed25519_strict import strict_problem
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
    "optional": {"finish_reason": str, "request_id": str, "output_text_hash": str,
                 # multimodal (vision and OCR) receipts: optional SHA-256 commitments, each present or absent on its own
                 "input_commitment_sha256": str, "output_commitment_sha256": str, "output_tokens_sha256": str},
    "optional_lists": ("attachments",),
    "optional_objects": ("training_provenance_ref",),
    "training_provenance_ref_fields": ("training_receipt_sha256", "training_bundle_merkle_root", "oms_bundle_sha256"),
    "hash_fields": ("weights_hash", "prompt_hash", "params_hash", "output_token_hash", "log_chain"),
    "optional_hash_fields": ("output_text_hash", "input_commitment_sha256", "output_commitment_sha256",
                             "output_tokens_sha256"),
    # r6-draft attachment entries: name and sha256, plus the image metadata signed with vision and OCR receipts
    "attachment_meta": ("id", "bytes", "mime", "width", "height", "uploaded_at", "exif"),
    "attachment_mimes": ("image/jpeg", "image/png", "image/webp", "image/heic", "image/heif"),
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

# Maximum JSON nesting depth of a receipt document (the top-level value has depth 1; each object or
# array inside it adds one). A deeper document is rejected with E_JSON_DEPTH before any other check.
MAX_JSON_DEPTH = 32

# Stable check codes. Each error the receipt command reports carries exactly one code, so a negative
# test vector can name the check it must fail on (see tests/vectors/INDEX.md). Codes are added to the
# JSON output; exit statuses and the existing fields and messages are unchanged.
CHECK_CODES = {
    "E_INPUT_UNREADABLE": "an input file cannot be read, or is not UTF-8 text",
    "E_NO_LOG": "no log file was given and the JSON has no log_text",
    "E_JSON_INVALID": "the receipt file is not valid JSON (NaN and the infinities included)",
    "E_JSON_DEPTH": "the receipt JSON nests deeper than MAX_JSON_DEPTH",
    "E_SHARE_LOG_FORMAT": "a share / API JSON names a log_format other than idemcore-log/v2",
    "E_KEY_FILE_INVALID": "the --key file is not JSON or holds no key",
    "E_DISCLOSURE_UNREADABLE": "the --disclosure file is not JSON",
    "E_NON_INTEGER_NUMBER": "a JSON number that is not a whole number (a floating-point value)",
    "E_NOT_OBJECT": "the receipt is not a JSON object",
    "E_RECEIPT_VERSION": "receipt_version is not r6-draft",
    "E_MISSING_FIELD": "a required field is missing",
    "E_FIELD_TYPE": "a field has the wrong JSON type",
    "E_UNKNOWN_FIELD": "a field that the receipt schema does not define",
    "E_ATTACHMENTS_FORMAT": "attachments is not a non-empty list of {name, sha256} objects",
    "E_HASH_FORMAT": "a hash field is not 64 lowercase hex digits",
    "E_INTEGER_RANGE": "variant, prompt_tokens or output_tokens is above 2^53-1",
    "E_LOG_FORMAT": "log_format is not idemcore-log/v2",
    "E_PRIVACY": "privacy is not hash_only or full",
    "E_TOKEN_COUNTS": "prompt_tokens < 1 or output_tokens < 0",
    "E_ISSUED_AT_FORMAT": "issued_at is not RFC 3339 UTC (Z)",
    "E_ISSUED_AT_CALENDAR": "issued_at is not a real calendar date and time",
    "E_KEY_ID_FORMAT": "key_id is not ed25519: followed by 16 lowercase hex digits",
    "E_SIGNATURE_FORMAT": "signature is not 86 base64url characters",
    "E_LOG_INVALID": "the format v2 log fails its own checks",
    "E_LOG_CHAIN_MISMATCH": "log_chain differs from the log's recomputed CHAIN",
    "E_POSITION_COUNT": "the log covers a different number of positions than prompt_tokens + output_tokens",
    "E_KEY_INVALID": "the supplied public key fails its checks",
    "E_SIGNATURE_INVALID": "the Ed25519 signature does not verify with the given key (a wrong key, a changed "
                           "receipt, or a signature made with another domain-separation prefix)",
    "E_CRYPTO_UNAVAILABLE": "a key was given but the cryptography package is not installed",
    "E_SIGNATURE_NOT_CHECKED": "no --key and no --structural-only: the command fails closed",
    "E_USAGE": "--key and --structural-only together",
    "E_STRICT_WARNING": "--strict: a transition warning (T-1 .. T-7) is treated as a failure",
    "E_DISCLOSURE_NOT_OBJECT": "the disclosure is not a JSON object",
    "E_DISCLOSURE_SALT_REQUIRED": "hash_only receipt: the disclosure has no salt",
    "E_DISCLOSURE_SALT_FORMAT": "the disclosure salt is not base64url",
    "E_DISCLOSURE_PROMPT_MISMATCH": "prompt_hash does not match the disclosed messages",
    "E_DISCLOSURE_TOKEN_IDS": "output_token_ids is not a list of integers from 0 to 2^32-1",
    "E_DISCLOSURE_OUTPUT_MISMATCH": "output_token_hash does not match the disclosed output token ids",
    "E_DISCLOSURE_NO_TEXT_HASH": "output_text disclosed but the receipt has no output_text_hash",
    "E_DISCLOSURE_TEXT_TYPE": "output_text is not a string",
    "E_DISCLOSURE_TEXT_MISMATCH": "output_text_hash does not match the disclosed answer text",
    "E_DISCLOSURE_EMPTY": "the disclosure supplies nothing to check",
    "E_DISCLOSURE_SALT_TOO_SHORT": "hash_only receipt: the disclosure salt is shorter than 16 bytes (128 bits)",
    "E_TRUST_FILE_INVALID": "the --trust file cannot be read or is not a valid trust file",
    "E_KEY_NOT_TRUSTED": "the receipt's key_id is not listed in the --trust file",
    "E_KEY_NOT_TRUSTED_AT_ISSUED_AT": "issued_at is before the key's not_before or after its not_after",
    "E_KEY_REVOKED": "the key was revoked or compromised at or before the receipt's issued_at",
    "E_RECEIPT_SET_FORMAT": "the receipt set file cannot be read or is not a valid receipt set",
    "E_DUPLICATE_RECEIPT_ID": "two receipts in the set have the same receipt_id",
}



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
    check_codes: List[str] = field(default_factory=list)  # one stable code per entry of errors, same order
    level_reached: Optional[str] = None
    checks_not_performed: List[str] = field(default_factory=list)


def _calendar_ok(m: "re.Match[str]") -> bool:
    y, mo, d, h, mi, s = (int(m.group(i)) for i in range(1, 7))
    if not (1 <= y and 1 <= mo <= 12 and h <= 23 and mi <= 59 and s <= 60):  # year 0001..9999 (0000 is rejected)
        return False
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[mo - 1]
    return 1 <= d <= days


class JsonDepthError(ValueError):
    """The JSON text nests deeper than MAX_JSON_DEPTH."""


def json_depth(text: str) -> int:
    """Maximum nesting depth of JSON text, counted outside strings (1 for a top-level object or array)."""
    depth = best = 0
    in_str = esc = False
    for ch in text:
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
        elif ch == '"':
            in_str = True
        elif ch in "{[":
            depth += 1
            best = max(best, depth)
        elif ch in "}]":
            depth -= 1
    return best


def find_non_integer_numbers(obj: Any, path: str = "$") -> List[str]:
    """Paths of float values in a parsed document (a whole number written with a fraction part or exponent
    is read as an integer by parse_receipt_json, with warning T-3, and is not reported here)."""
    out: List[str] = []
    stack = [(path, obj)]
    while stack:
        p, v = stack.pop()
        if isinstance(v, float):
            out.append(p)
        elif isinstance(v, dict):
            stack.extend((f"{p}.{k}", x) for k, x in v.items())
        elif isinstance(v, list):
            stack.extend((f"{p}[{i}]", x) for i, x in enumerate(v))
    return sorted(out)


def parse_receipt_json(text: str) -> Tuple[Any, List[str]]:
    """Parse JSON text. A duplicate object key or an integer written with a fraction part or exponent (20.0,
    2e1) is accepted with the warning T-3 (the last duplicate wins; the number is read as a whole number).
    NaN and the infinities are errors. A document deeper than MAX_JSON_DEPTH raises JsonDepthError."""
    if json_depth(text) > MAX_JSON_DEPTH:
        raise JsonDepthError(f"JSON nesting is deeper than {MAX_JSON_DEPTH} levels")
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
        if k not in req and k not in opt and k not in R6_DRAFT["optional_lists"] and k not in R6_DRAFT["optional_objects"]:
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
        errs.extend(_attachment_errors(i, a))
    if "training_provenance_ref" in r:
        errs.extend(_training_provenance_ref_errors(r["training_provenance_ref"]))
    return errs


def _training_provenance_ref_errors(ref: Any) -> List[str]:
    """Validate draft-wick-ai-inference-receipt-03 Section 7.4 training_provenance_ref object."""
    if not isinstance(ref, dict):
        return ["field training_provenance_ref must be dict"]
    allowed = R6_DRAFT["training_provenance_ref_fields"]
    if not ref:
        return [f"field training_provenance_ref must contain at least one of {', '.join(allowed)}"]
    errs: List[str] = []
    for k, v in ref.items():
        if k not in allowed:
            errs.append(f"unknown field training_provenance_ref.{k}")
        elif not isinstance(v, str) or not _HEX64.fullmatch(v):
            errs.append(f"training_provenance_ref.{k} must be 64 lowercase hex")
    return errs


_ATT_ID = re.compile(r"^att_[0-9a-f]{24}$")
_ATT_UPLOADED = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d{1,6})?Z", re.ASCII)


def _attachment_errors(i: int, a: Any) -> List[str]:
    """Errors of one attachments entry. Text receipts carry exactly name and sha256; vision and OCR receipts
    may also carry the image metadata id, bytes, mime, width, height, uploaded_at and exif."""
    at = f"attachments[{i}]"
    base = f"{at} must be an object with name (string) and sha256 (64 lowercase hex)"
    if not isinstance(a, dict) or "name" not in a or "sha256" not in a:
        return [base]
    meta = R6_DRAFT["attachment_meta"]
    if any(k not in ("name", "sha256") and k not in meta for k in a):
        return [base + ", plus the image fields " + ", ".join(meta)]
    if set(a) == {"name", "sha256"} and (not isinstance(a["name"], str) or not isinstance(a["sha256"], str)
                                         or not _HEX64.fullmatch(a["sha256"])):
        return [base]   # unchanged message for text attachments
    errs: List[str] = []
    if not isinstance(a["name"], str):
        errs.append(f"{at}.name must be a string")
    if not isinstance(a["sha256"], str) or not _HEX64.fullmatch(a["sha256"]):
        errs.append(f"{at}.sha256 must be 64 lowercase hex")
    if "id" in a and (not isinstance(a["id"], str) or not _ATT_ID.fullmatch(a["id"])):
        errs.append(f"{at}.id must be att_ followed by 24 lowercase hex")
    for k in ("bytes", "width", "height"):
        if k in a and (not isinstance(a[k], int) or isinstance(a[k], bool) or a[k] < 1 or a[k] > MAX_SAFE):
            errs.append(f"{at}.{k} must be a positive integer")
    if "mime" in a and (not isinstance(a["mime"], str) or a["mime"] not in R6_DRAFT["attachment_mimes"]):
        errs.append(f"{at}.mime is not a supported image format")
    if "uploaded_at" in a and (not isinstance(a["uploaded_at"], str) or not _ATT_UPLOADED.fullmatch(a["uploaded_at"])):
        errs.append(f"{at}.uploaded_at must be RFC 3339 UTC (Z)")
    if "exif" in a:
        e = a["exif"]
        if not isinstance(e, dict) or not e:
            errs.append(f"{at}.exif must be a non-empty object")
        else:
            for k, x in e.items():
                if k not in ("datetime_original", "make", "model"):
                    errs.append(f"{at}.exif: unknown field {k}")
                elif not isinstance(x, str) or not x or len(x) > 64:
                    errs.append(f"{at}.exif.{k} must be a string (max 64)")
    return errs


def _canonical(obj: Any) -> bytes:
    def _encode(v: Any) -> str:
        if isinstance(v, dict):
            items = sorted(v.items(), key=lambda kv: kv[0].encode("utf-16-be"))
            return "{" + ",".join(
                json.dumps(k, ensure_ascii=False, allow_nan=False) + ":" + _encode(val)
                for k, val in items
            ) + "}"
        if isinstance(v, list):
            return "[" + ",".join(_encode(x) for x in v) + "]"
        return json.dumps(v, ensure_ascii=False, allow_nan=False)
    return _encode(obj).encode("utf-8")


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
        # Strict acceptance (RFC 8032 decoding, S < L, no small-order A or R) before the library check.
        if strict_problem(raw, sig) is not None:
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
    floats = find_non_integer_numbers(receipt)
    if floats:
        ver = receipt.get("receipt_version") if isinstance(receipt, dict) else None
        errs = [f"non-integer number at {p}: canonical JSON allows whole numbers only" for p in floats]
        return ReceiptCheck(False, ver, errs, warnings=warns, check_codes=["E_NON_INTEGER_NUMBER"] * len(errs))
    errs = check_receipt_format(receipt, experimental=True, warnings=warns)
    ver = receipt.get("receipt_version") if isinstance(receipt, dict) else None
    if errs:
        return ReceiptCheck(False, ver, errs, warnings=warns, check_codes=[format_error_code(e) for e in errs])
    lg = check_log(parse_log_text(log_text))
    errs = list(lg.errors)
    codes = ["E_LOG_INVALID"] * len(errs)
    warns += lg.warnings
    claimed = receipt[R6_DRAFT["commit_field"]]
    if lg.ok and lg.chain_recomputed != claimed:
        errs.append(f"{R6_DRAFT['commit_field']} mismatch: receipt {claimed}, log {lg.chain_recomputed}")
        codes.append("E_LOG_CHAIN_MISMATCH")
    want = receipt["prompt_tokens"] + receipt["output_tokens"]
    if lg.ok and lg.n_positions != want:
        errs.append(f"log covers {lg.n_positions} positions, receipt says {want}")
        codes.append("E_POSITION_COUNT")
    raw = None
    if jwk is not None:
        kerrs, kwarns, raw = check_key(jwk)
        errs += kerrs
        codes += ["E_KEY_INVALID"] * len(kerrs)
        warns += kwarns
    sig = _signature(receipt, raw)
    if sig == "failed":
        errs.append("signature does not verify with the given key")
        codes.append("E_SIGNATURE_INVALID")
    elif sig == "unavailable":
        errs.append(CRYPTO_REQUIRED)
        codes.append("E_CRYPTO_UNAVAILABLE")
        sig = "not checked"
    not_perf: List[str] = []
    if sig == "not checked":
        not_perf.append("signature_verification")
    lvl = "L2" if (not errs and sig == "ok") else None
    return ReceiptCheck(not errs, ver, errs, lg.n_positions, claimed, lg.chain_recomputed, sig, warns, codes, lvl, not_perf)


def check_receipt_text(receipt_text: str, log_text: str, jwk: Optional[Mapping[str, Any]] = None, *,
                       experimental: bool = False) -> ReceiptCheck:
    """Like check_receipt, from the receipt's JSON text (so duplicate keys and number literals are seen: T-3)."""
    _require(experimental)
    try:
        receipt, warns = parse_receipt_json(receipt_text)
    except JsonDepthError as e:
        return ReceiptCheck(False, None, [str(e)], check_codes=["E_JSON_DEPTH"])
    except RecursionError:
        return ReceiptCheck(False, None, [f"JSON nesting is deeper than {MAX_JSON_DEPTH} levels"],
                            check_codes=["E_JSON_DEPTH"])
    except ValueError as e:
        return ReceiptCheck(False, None, [f"receipt is not valid JSON: {e}"], check_codes=["E_JSON_INVALID"])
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


def format_error_code(e: str) -> str:
    """The check code of an error from check_receipt_format."""
    if e == "receipt is not a JSON object":
        return "E_NOT_OBJECT"
    if e.startswith("receipt_version "):
        return "E_RECEIPT_VERSION"
    if e.startswith("missing field "):
        return "E_MISSING_FIELD"
    if e.startswith("unknown field "):
        return "E_UNKNOWN_FIELD"
    if e.startswith("field attachments must be"):
        return "E_ATTACHMENTS_FORMAT"
    if e.startswith("attachments"):
        return "E_ATTACHMENTS_FORMAT"
    if e.startswith("field "):
        return "E_FIELD_TYPE"
    if "must be 64 lowercase hex" in e:
        return "E_HASH_FORMAT"
    if e.endswith("is above 2^53-1"):
        return "E_INTEGER_RANGE"
    if e.startswith("log_format must be"):
        return "E_LOG_FORMAT"
    if e.startswith("privacy must be"):
        return "E_PRIVACY"
    if e == "token counts out of range":
        return "E_TOKEN_COUNTS"
    if e.startswith("issued_at must be"):
        return "E_ISSUED_AT_FORMAT"
    if e.startswith("issued_at is not"):
        return "E_ISSUED_AT_CALENDAR"
    if e.startswith("key_id must be"):
        return "E_KEY_ID_FORMAT"
    if e.startswith("signature must be"):
        return "E_SIGNATURE_FORMAT"
    return "E_FIELD_TYPE"


def input_error_code(e: BaseException) -> str:
    """The check code of an error raised while loading the receipt, log, key or disclosure file."""
    if isinstance(e, (JsonDepthError, RecursionError)):
        return "E_JSON_DEPTH"
    if isinstance(e, OSError):
        return "E_INPUT_UNREADABLE"
    msg = str(e)
    if msg.startswith("no log given"):
        return "E_NO_LOG"
    if msg.startswith("log_format is "):
        return "E_SHARE_LOG_FORMAT"
    if isinstance(e, UnicodeDecodeError):
        return "E_INPUT_UNREADABLE"
    return "E_JSON_INVALID"
