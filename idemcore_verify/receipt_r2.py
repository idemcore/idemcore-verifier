# SPDX-License-Identifier: Apache-2.0
"""Strict raw-JSON verification for r2 AI inference receipts and canonical JSON commitments.

Implements draft-wick-ai-inference-receipt-04 Section 3.2 (Canonical JSON, raw-text inspection before
canonicalization, RFC 8785 UTF-16 code-unit key ordering, and explicit L1/L2 level reporting).

Standard library only (optional ''cryptography'' extra for Ed25519 signature verification).
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import re
from typing import Any, Dict, List, Mapping, Optional, Tuple, Union

from .core import MAX_SAFE, check_log, parse_log_text
from .disclosure import tagged_hash
from .ed25519_strict import strict_problem
from .keys import check_key, decode_b64url, key_id_of

SIGNING_DOMAIN = b"idemcore-receipt/r1\n"
RECEIPT_VERSION = "r2"
MAX_JSON_DEPTH = 32

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_HEX16 = re.compile(r"^[0-9a-f]{16}$")
_KEY_ID = re.compile(r"^ed25519:[0-9a-f]{16}$")
_SIGNATURE = re.compile(r"^[A-Za-z0-9_-]{86}$")
_ISSUED = re.compile(r"^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:\.\d{1,6})?Z$", re.ASCII)

REQUIRED_FIELDS: Dict[str, type] = {
    "receipt_version": str,
    "receipt_id": str,
    "issued_at": str,
    "tenant_id": str,
    "model_id": str,
    "weights_hash": str,
    "engine_build": str,
    "engine_version": str,
    "privacy": str,
    "prompt_hash": str,
    "params_hash": str,
    "decoding": str,
    "variant": int,
    "prompt_tokens": int,
    "output_tokens": int,
    "output_token_hash": str,
    "chain_digest": str,
    "chain_check": str,
    "log_ref": str,
    "key_id": str,
    "signature": str,
}

OPTIONAL_FIELDS: Dict[str, type] = {
    "output_text_hash": str,
    "finish_reason": str,
    "request_id": str,
}

HEX64_FIELDS = ("weights_hash", "prompt_hash", "params_hash", "output_token_hash", "chain_digest")
OPTIONAL_HEX64_FIELDS = ("output_text_hash",)
NONEMPTY_FIELDS = ("receipt_id", "model_id", "engine_build", "engine_version")

CHECK_CODES: Dict[str, str] = {
    "E_RECEIPT_INVALID_JSON": "the receipt or commitment text is not valid JSON (including NaN or Infinity)",
    "E_RECEIPT_JSON_DEPTH": "the JSON text nests deeper than MAX_JSON_DEPTH",
    "E_RECEIPT_NOT_OBJECT": "the receipt is not a JSON object",
    "E_RECEIPT_DUPLICATE_KEY": "raw JSON text repeats an object key at any depth (including escaped forms); rejected before selecting any value",
    "E_RECEIPT_EXPONENT_NUMBER": "raw JSON text contains an exponent-form number literal (e.g. 1.5e2 or 15e1)",
    "E_RECEIPT_NON_CANONICAL_NUMBER": "raw JSON text or parsed object contains a non-integer floating-point number (e.g. 150.0)",
    "E_RECEIPT_VERSION": "receipt_version is not r2",
    "E_RECEIPT_MISSING_FIELD": "a required r2 receipt field is missing",
    "E_RECEIPT_NULL_OPTIONAL": "an optional field is present with the value null (absent fields must be omitted)",
    "E_RECEIPT_FIELD_TYPE": "a receipt field has the wrong JSON type or invalid value syntax",
    "E_RECEIPT_UNKNOWN_FIELD": "a receipt field is not defined by the r2 schema",
    "E_RECEIPT_KEY_INVALID": "the supplied public key fails checks or its key_id differs from the receipt",
    "E_RECEIPT_SIGNATURE_INVALID": "the Ed25519 signature fails strict verification over the canonical signing preimage",
    "E_RECEIPT_SIGNATURE_NOT_CHECKED": "no public key was supplied (L1 requires signature verification)",
    "E_RECEIPT_PROMPT_HASH_MISMATCH": "prompt_hash does not match H('prompt', salt, canonical_json(prompt))",
    "E_RECEIPT_PARAMS_HASH_MISMATCH": "params_hash does not match H('params', salt, canonical_json(params))",
    "E_RECEIPT_PREIMAGE_MISMATCH": "recomputed canonical signing preimage SHA-256 differs from expected_canonical_sha256",
    "E_RECEIPT_LOG_INVALID": "the attached format v2 hash log failed format or chain checks",
    "E_RECEIPT_LOG_CHAIN_MISMATCH": "the attached hash log chain digest differs from the receipt chain_digest",
    "E_RECEIPT_POSITION_COUNT": "the attached hash log position count differs from prompt_tokens + output_tokens",
    "E_RECEIPT_UNPAIRED_SURROGATE": "a receipt field or canonical JSON commitment (prompt_json, params_json) contains an unpaired UTF-16 surrogate (U+D800-U+DFFF), in a string value or an object key",
    "E_RECEIPT_INT_RANGE": "a whole number inside a canonical JSON commitment (prompt_json or params_json) is outside [-(2^53-1), 2^53-1]",
    "E_CRYPTO_UNAVAILABLE": "a key was supplied but the optional cryptography package is not installed",
}


class StrictJSONError(ValueError):
    """The raw text is not valid JSON (including NaN, Infinity, -Infinity or invalid UTF-8)."""


class JsonDepthError(ValueError):
    """The raw JSON text nests deeper than MAX_JSON_DEPTH."""


class DuplicateKeyError(ValueError):
    """The raw JSON text repeats an object key at any depth."""

    def __init__(self, paths: List[str]):
        super().__init__("duplicate object key at " + ", ".join(paths))
        self.paths = list(paths)


class ExponentNumberError(ValueError):
    """The raw JSON text contains an exponent-form number literal (e.g. 1.5e2)."""

    def __init__(self, tokens: List[str]):
        super().__init__("exponent-form number literal in raw JSON: " + ", ".join(tokens))
        self.tokens = list(tokens)


class NonCanonicalNumberError(ValueError):
    """The raw JSON text contains a non-integer floating-point number literal (e.g. 150.0)."""

    def __init__(self, tokens: List[str]):
        super().__init__("non-integer number literal in raw JSON: " + ", ".join(tokens))
        self.tokens = list(tokens)


class _Pairs:
    __slots__ = ("items",)

    def __init__(self, items: List[Tuple[str, Any]]):
        self.items = items


def _json_depth(text: str) -> int:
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


def canonical_json(obj: Any) -> bytes:
    """Canonical JSON bytes per draft-wick-ai-inference-receipt-04 Section 3.2:
    object keys sorted in ascending RFC 8785 UTF-16 code-unit order (UTF-16BE),
    no insignificant whitespace, UTF-8 with literal non-ASCII characters, no NaN/Infinity."""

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


def signing_preimage(receipt: Mapping[str, Any]) -> bytes:
    r"""Domain-separated signing payload: b"idemcore-receipt/r1\n" + canonical_json(receipt without signature)."""
    return SIGNING_DOMAIN + canonical_json({k: v for k, v in receipt.items() if k != "signature"})


def loads_strict_json(text: Union[str, bytes], label: str = "$") -> Any:
    r"""Parse raw JSON text BEFORE canonicalization with strict receipt-layer rules.

    Rejects:
    - invalid UTF-8 / malformed JSON / NaN / Infinity / -Infinity (StrictJSONError)
    - nesting deeper than MAX_JSON_DEPTH (JsonDepthError)
    - duplicate object keys at any depth, including \u-escaped duplicates (DuplicateKeyError)
    - exponent-form number tokens such as 1.5e2 or 15e1 (ExponentNumberError)
    - decimal fractional number tokens such as 150.0 or 1.5 (NonCanonicalNumberError)
    """
    if isinstance(text, (bytes, bytearray)):
        try:
            text = bytes(text).decode("utf-8")
        except UnicodeDecodeError as e:
            raise StrictJSONError(f"not valid UTF-8: {e}") from None
    if not isinstance(text, str):
        raise StrictJSONError("JSON input must be str or bytes")
    if _json_depth(text) > MAX_JSON_DEPTH:
        raise JsonDepthError(f"JSON nesting is deeper than {MAX_JSON_DEPTH} levels")

    exp_tokens: List[str] = []
    frac_tokens: List[str] = []

    def pfloat(s: str) -> float:
        if "e" in s or "E" in s:
            exp_tokens.append(s)
        else:
            frac_tokens.append(s)
        return float(s)

    def pconst(s: str) -> Any:
        raise StrictJSONError(f"{s} is not valid JSON")

    try:
        tree = json.loads(text, object_pairs_hook=_Pairs, parse_float=pfloat, parse_constant=pconst)
    except StrictJSONError:
        raise
    except RecursionError:
        raise JsonDepthError(f"JSON nesting is deeper than {MAX_JSON_DEPTH} levels") from None
    except ValueError as e:
        raise StrictJSONError(f"not valid JSON: {e}") from None

    dups: List[str] = []

    def build(node: Any, path: str) -> Any:
        if isinstance(node, _Pairs):
            out: Dict[str, Any] = {}
            for k, v in node.items:
                if k in out and f"{path}.{k}" not in dups:
                    dups.append(f"{path}.{k}")
                out[k] = build(v, f"{path}.{k}")
            return out
        if isinstance(node, list):
            return [build(x, f"{path}[{i}]") for i, x in enumerate(node)]
        return node

    val = build(tree, label)
    if dups:
        raise DuplicateKeyError(dups)
    if exp_tokens:
        raise ExponentNumberError(exp_tokens)
    if frac_tokens:
        raise NonCanonicalNumberError(frac_tokens)
    return val


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _calendar_ok(m: "re.Match[str]") -> bool:
    y, mo, d, h, mi, s = (int(m.group(i)) for i in range(1, 7))
    if not (1 <= y and 1 <= mo <= 12 and h <= 23 and mi <= 59 and s <= 60):
        return False
    leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
    days = (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[mo - 1]
    return 1 <= d <= days


def _has_surrogate(s: str) -> bool:
    return any(0xD800 <= ord(ch) <= 0xDFFF for ch in s)


def _find_unpaired_surrogates(obj: Any, path: str = "$") -> List[str]:
    """Paths of strings (values or object keys) holding an unpaired UTF-16 surrogate.

    json.loads combines a valid surrogate pair escape (e.g. the pair for U+1F600) into one
    supplementary-plane code point, so any surrogate code point left in a parsed
    string is unpaired and cannot be encoded as UTF-8.
    """
    out: List[str] = []
    stack: List[Tuple[str, Any]] = [(path, obj)]
    while stack:
        p, v = stack.pop()
        if isinstance(v, str):
            if _has_surrogate(v):
                out.append(p)
        elif isinstance(v, dict):
            for k, x in v.items():
                if isinstance(k, str) and _has_surrogate(k):
                    out.append(f"{p}.<key>")
                stack.append((f"{p}.{k}" if not (isinstance(k, str) and _has_surrogate(k)) else f"{p}.<key>", x))
        elif isinstance(v, list):
            stack.extend((f"{p}[{i}]", x) for i, x in enumerate(v))
    return sorted(out)


def _find_int_range(obj: Any, path: str = "$") -> List[Tuple[str, int]]:
    """Paths and values of whole numbers outside [-(2^53-1), 2^53-1]. Booleans are not counted as whole numbers here."""
    out: List[Tuple[str, int]] = []
    stack: List[Tuple[str, Any]] = [(path, obj)]
    while stack:
        p, v = stack.pop()
        if _is_int(v):
            if v > MAX_SAFE or v < -MAX_SAFE:
                out.append((p, v))
        elif isinstance(v, dict):
            stack.extend((f"{p}.{k}", x) for k, x in v.items())
        elif isinstance(v, list):
            stack.extend((f"{p}[{i}]", x) for i, x in enumerate(v))
    return sorted(out, key=lambda t: t[0])


def _find_floats(obj: Any, path: str = "$") -> List[str]:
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


@dataclasses.dataclass
class ReceiptVerificationResult:
    ok: bool
    receipt_version: Optional[str] = None
    level_reached: Optional[str] = None          # "L1" | "L2" | None
    checks_not_performed: List[str] = dataclasses.field(default_factory=list)
    signature: str = "not checked"               # "ok" | "failed" | "not checked"
    canonical_preimage_sha256: Optional[str] = None
    prompt_canonical_sha256: Optional[str] = None
    params_canonical_sha256: Optional[str] = None
    positions: Optional[int] = None
    errors: List[str] = dataclasses.field(default_factory=list)
    check_codes: List[str] = dataclasses.field(default_factory=list)

    def as_dict(self) -> Dict[str, Any]:
        l1_ok = self.level_reached in ("L1", "L2")
        l2_checked = "hash_log_verification" not in self.checks_not_performed
        l2_ok = self.level_reached == "L2"
        levels: Dict[str, Any] = {
            "L1": {"level": "L1", "ok": l1_ok, "signature": self.signature},
            "L2": {
                "level": "L2",
                "ok": l2_ok if l2_checked else None,
                "performed": l2_checked,
                "positions": self.positions,
            },
        }
        return {
            "status": "OK" if self.ok else "FAIL",
            "ok": self.ok,
            "receipt_version": self.receipt_version,
            "level_reached": self.level_reached,
            "checks_not_performed": list(self.checks_not_performed),
            "levels": levels,
            "signature": self.signature,
            "canonical_preimage_sha256": self.canonical_preimage_sha256,
            "prompt_canonical_sha256": self.prompt_canonical_sha256,
            "params_canonical_sha256": self.params_canonical_sha256,
            "errors": list(self.errors),
            "check_codes": list(self.check_codes),
        }


def _validate_r2_fields(r: Mapping[str, Any]) -> Tuple[List[str], List[str]]:
    errs: List[str] = []
    codes: List[str] = []

    def add(msg: str, code: str) -> None:
        errs.append(msg)
        codes.append(code)

    if r.get("receipt_version") != RECEIPT_VERSION:
        add(f"receipt_version {r.get('receipt_version')!r} is not {RECEIPT_VERSION!r}", "E_RECEIPT_VERSION")
        return errs, codes

    for k, t in REQUIRED_FIELDS.items():
        if k not in r:
            add(f"missing required field {k}", "E_RECEIPT_MISSING_FIELD")
        elif (_is_int(r[k]) is False) if t is int else (not isinstance(r[k], t)):
            add(f"field {k} must be {t.__name__}", "E_RECEIPT_FIELD_TYPE")

    for k, t in OPTIONAL_FIELDS.items():
        if k in r:
            if r[k] is None:
                add(f"optional field {k} must be omitted when absent, not null", "E_RECEIPT_NULL_OPTIONAL")
            elif not isinstance(r[k], t):
                add(f"optional field {k} must be {t.__name__}", "E_RECEIPT_FIELD_TYPE")

    for k in r:
        if k not in REQUIRED_FIELDS and k not in OPTIONAL_FIELDS:
            add(f"unknown field {k}", "E_RECEIPT_UNKNOWN_FIELD")

    if errs:
        return errs, codes

    for k in HEX64_FIELDS + tuple(k for k in OPTIONAL_HEX64_FIELDS if k in r):
        if not _HEX64.fullmatch(r[k]):
            add(f"{k} must be 64 lowercase hex digits", "E_RECEIPT_FIELD_TYPE")
    if not _HEX16.fullmatch(r["chain_check"]):
        add("chain_check must be 16 lowercase hex digits", "E_RECEIPT_FIELD_TYPE")
    for k in NONEMPTY_FIELDS:
        if r[k] == "":
            add(f"{k} must not be empty", "E_RECEIPT_FIELD_TYPE")
    if r["privacy"] not in ("hash_only", "full"):
        add("privacy must be 'hash_only' or 'full'", "E_RECEIPT_FIELD_TYPE")
    for k in ("variant", "prompt_tokens", "output_tokens"):
        if r[k] > MAX_SAFE:
            add(f"{k} is above 2^53-1", "E_RECEIPT_FIELD_TYPE")
    if r["variant"] < 0:
        add("variant must be >= 0", "E_RECEIPT_FIELD_TYPE")
    if r["prompt_tokens"] < 1 or r["output_tokens"] < 0:
        add("token counts out of range", "E_RECEIPT_FIELD_TYPE")
    if "finish_reason" in r and r["finish_reason"] not in ("stop", "length"):
        add("finish_reason must be 'stop' or 'length'", "E_RECEIPT_FIELD_TYPE")
    m = _ISSUED.fullmatch(r["issued_at"])
    if not m:
        add("issued_at must be RFC 3339 UTC (Z)", "E_RECEIPT_FIELD_TYPE")
    elif not _calendar_ok(m):
        add("issued_at is not a valid calendar date and time", "E_RECEIPT_FIELD_TYPE")
    if not _KEY_ID.fullmatch(r["key_id"]):
        add("key_id must be ed25519: followed by 16 lowercase hex digits", "E_RECEIPT_FIELD_TYPE")
    if not _SIGNATURE.fullmatch(r["signature"]):
        add("signature must be 86 base64url characters", "E_RECEIPT_FIELD_TYPE")
    elif not decode_b64url(r["signature"])[1]:
        add("signature is not canonical base64url", "E_RECEIPT_FIELD_TYPE")
    return errs, codes


def verify_receipt(
    receipt: Any,
    jwk: Optional[Mapping[str, Any]] = None,
    *,
    log_text: Optional[str] = None,
    prompt_obj: Optional[Any] = None,
    params_obj: Optional[Any] = None,
    salt: bytes = b"",
    expected_canonical_sha256: Optional[str] = None,
) -> ReceiptVerificationResult:
    """Verify a parsed r2 receipt object, optionally checking canonical commitments and hash log.

    Callers holding raw JSON text SHOULD use verify_receipt_json instead so that duplicate keys and
    exponent-form number literals are rejected before canonicalization.
    """
    res = ReceiptVerificationResult(False)
    if log_text is None:
        res.checks_not_performed.append("hash_log_verification")

    def err(msg: str, code: str) -> None:
        res.errors.append(msg)
        res.check_codes.append(code)

    if not isinstance(receipt, dict):
        err("receipt is not a JSON object", "E_RECEIPT_NOT_OBJECT")
        return res

    res.receipt_version = receipt.get("receipt_version") if isinstance(receipt.get("receipt_version"), str) else None

    # Unpaired surrogates cannot be encoded as UTF-8: reject with a named code before canonicalization.
    surrogates = _find_unpaired_surrogates(receipt, "receipt$")
    if prompt_obj is not None:
        surrogates += _find_unpaired_surrogates(prompt_obj, "prompt$")
    if params_obj is not None:
        surrogates += _find_unpaired_surrogates(params_obj, "params$")
    if surrogates:
        for p in surrogates:
            err(f"unpaired UTF-16 surrogate (U+D800-U+DFFF) at {p}", "E_RECEIPT_UNPAIRED_SURROGATE")
        return res

    floats = _find_floats(receipt, "receipt$")
    if prompt_obj is not None:
        floats += _find_floats(prompt_obj, "prompt$")
    if params_obj is not None:
        floats += _find_floats(params_obj, "params$")
    if floats:
        for p in floats:
            err(f"non-integer number at {p}: canonical JSON allows whole numbers only", "E_RECEIPT_NON_CANONICAL_NUMBER")
        return res

    ferrs, fcodes = _validate_r2_fields(receipt)
    if ferrs:
        res.errors.extend(ferrs)
        res.check_codes.extend(fcodes)
        return res

    # Section 4 whole-number bound applies recursively inside canonical JSON commitments.
    ranged: List[Tuple[str, int]] = []
    if prompt_obj is not None:
        ranged += _find_int_range(prompt_obj, "prompt$")
    if params_obj is not None:
        ranged += _find_int_range(params_obj, "params$")
    if ranged:
        for p, n in ranged:
            err(
                f"whole number {n} at {p} is outside [-(2^53-1), 2^53-1]",
                "E_RECEIPT_INT_RANGE",
            )
        return res

    try:
        preimage = signing_preimage(receipt)
        if prompt_obj is not None:
            canonical_json(prompt_obj)
        if params_obj is not None:
            canonical_json(params_obj)
    except UnicodeEncodeError:
        err("unpaired UTF-16 surrogate (U+D800-U+DFFF) cannot be encoded as UTF-8", "E_RECEIPT_UNPAIRED_SURROGATE")
        return res
    res.canonical_preimage_sha256 = hashlib.sha256(preimage).hexdigest()
    if expected_canonical_sha256 is not None and res.canonical_preimage_sha256 != expected_canonical_sha256:
        err(
            f"canonical preimage sha256 mismatch: got {res.canonical_preimage_sha256}, "
            f"expected {expected_canonical_sha256}",
            "E_RECEIPT_PREIMAGE_MISMATCH",
        )

    # Commitment checks (prompt_hash / params_hash) over RFC 8785 UTF-16 canonical JSON
    if prompt_obj is not None:
        pc = canonical_json(prompt_obj)
        res.prompt_canonical_sha256 = hashlib.sha256(pc).hexdigest()
        got_ph = tagged_hash("prompt", salt, pc)
        if got_ph != receipt["prompt_hash"]:
            err(
                f"prompt_hash mismatch: receipt {receipt['prompt_hash']}, computed {got_ph}",
                "E_RECEIPT_PROMPT_HASH_MISMATCH",
            )
    if params_obj is not None:
        pac = canonical_json(params_obj)
        res.params_canonical_sha256 = hashlib.sha256(pac).hexdigest()
        got_pah = tagged_hash("params", salt, pac)
        if got_pah != receipt["params_hash"]:
            err(
                f"params_hash mismatch: receipt {receipt['params_hash']}, computed {got_pah}",
                "E_RECEIPT_PARAMS_HASH_MISMATCH",
            )

    # L1: Strict Ed25519 signature verification
    l1_passed = False
    if jwk is None:
        res.checks_not_performed.append("signature_verification")
        err("signature not checked: no public key given", "E_RECEIPT_SIGNATURE_NOT_CHECKED")
    else:
        kerrs, _, raw = check_key(jwk)
        if kerrs or raw is None:
            for e in kerrs or ["key is invalid"]:
                err(e, "E_RECEIPT_KEY_INVALID")
            res.signature = "failed"
        else:
            try:
                from cryptography.exceptions import InvalidSignature
                from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
            except ImportError:
                err("cryptography is required to check a signature when a key is given", "E_CRYPTO_UNAVAILABLE")
            else:
                sig_ok = True
                if key_id_of(raw) != receipt["key_id"]:
                    sig_ok = False
                    err("key_id does not match the given key", "E_RECEIPT_KEY_INVALID")
                sig, _ = decode_b64url(receipt["signature"])
                try:
                    if sig is None or strict_problem(raw, sig) is not None:
                        raise InvalidSignature()
                    Ed25519PublicKey.from_public_bytes(raw).verify(sig, preimage)
                except (InvalidSignature, ValueError):
                    sig_ok = False
                    err("signature does not verify with the given key", "E_RECEIPT_SIGNATURE_INVALID")
                res.signature = "ok" if sig_ok else "failed"
                l1_passed = sig_ok

    # L2: Hash log verification (only when log_text is supplied)
    l2_passed = False
    if log_text is not None:
        lg = check_log(parse_log_text(log_text))
        res.positions = lg.n_positions
        if not lg.ok:
            for e in lg.errors:
                err(e, "E_RECEIPT_LOG_INVALID")
        else:
            if lg.chain_recomputed != receipt["chain_digest"]:
                err(
                    f"chain_digest mismatch: receipt {receipt['chain_digest']}, log {lg.chain_recomputed}",
                    "E_RECEIPT_LOG_CHAIN_MISMATCH",
                )
            want = receipt["prompt_tokens"] + receipt["output_tokens"]
            if lg.n_positions != want:
                err(f"log covers {lg.n_positions} positions, receipt says {want}", "E_RECEIPT_POSITION_COUNT")
            if lg.chain_recomputed == receipt["chain_digest"] and lg.n_positions == want:
                l2_passed = True

    res.ok = not res.errors
    if res.ok and l1_passed:
        res.level_reached = "L2" if (log_text is not None and l2_passed) else "L1"
    return res


def _parse_strict_or_fail(
    text: Union[str, bytes], label: str, res: ReceiptVerificationResult
) -> Tuple[bool, Any]:
    try:
        return True, loads_strict_json(text, label=label)
    except JsonDepthError as e:
        res.errors.append(f"{label}: {e}")
        res.check_codes.append("E_RECEIPT_JSON_DEPTH")
        return False, None
    except DuplicateKeyError as e:
        for p in e.paths:
            res.errors.append(f"duplicate object key at {p}")
            res.check_codes.append("E_RECEIPT_DUPLICATE_KEY")
        return False, None
    except ExponentNumberError as e:
        for tok in e.tokens:
            res.errors.append(f"{label}: exponent-form number literal {tok!r} is not allowed in canonical JSON")
            res.check_codes.append("E_RECEIPT_EXPONENT_NUMBER")
        return False, None
    except NonCanonicalNumberError as e:
        for tok in e.tokens:
            res.errors.append(f"{label}: non-integer number literal {tok!r} is not allowed in canonical JSON")
            res.check_codes.append("E_RECEIPT_NON_CANONICAL_NUMBER")
        return False, None
    except StrictJSONError as e:
        res.errors.append(f"{label}: {e}")
        res.check_codes.append("E_RECEIPT_INVALID_JSON")
        return False, None


def verify_receipt_json(
    receipt_text: Union[str, bytes],
    jwk: Optional[Mapping[str, Any]] = None,
    *,
    log_text: Optional[str] = None,
    prompt_json: Optional[Union[str, bytes]] = None,
    params_json: Optional[Union[str, bytes]] = None,
    salt: bytes = b"",
    expected_canonical_sha256: Optional[str] = None,
) -> ReceiptVerificationResult:
    r"""Verify an r2 receipt from its raw JSON text (and optional raw JSON commitment payloads).

    Inspects raw JSON text BEFORE canonicalization, rejecting duplicate object keys at any depth
    (including \u-escaped duplicates), exponent-form number literals (e.g. 1.5e2), fractional
    numbers (e.g. 150.0), and invalid JSON (NaN, Infinity).

    When log_text is omitted and L1 verification succeeds, the returned ReceiptVerificationResult
    explicitly records level_reached = "L1" and checks_not_performed = ["hash_log_verification"].
    """
    res = ReceiptVerificationResult(False)
    if log_text is None:
        res.checks_not_performed.append("hash_log_verification")

    ok_r, receipt = _parse_strict_or_fail(receipt_text, "receipt$", res)
    prompt_obj = None
    params_obj = None
    ok_p = True
    ok_pa = True
    if prompt_json is not None:
        ok_p, prompt_obj = _parse_strict_or_fail(prompt_json, "prompt$", res)
    if params_json is not None:
        ok_pa, params_obj = _parse_strict_or_fail(params_json, "params$", res)

    if not (ok_r and ok_p and ok_pa):
        return res

    return verify_receipt(
        receipt,
        jwk=jwk,
        log_text=log_text,
        prompt_obj=prompt_obj,
        params_obj=params_obj,
        salt=salt,
        expected_canonical_sha256=expected_canonical_sha256,
    )
