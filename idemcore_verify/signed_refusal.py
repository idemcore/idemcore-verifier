# SPDX-License-Identifier: Apache-2.0
"""Check a signed refusal against the request it refused. DRAFT, for draft-wick-ai-inference-receipt-02.

A signed refusal is only meaningful for the exact request it refused. If the signature covers only the
mandate, a refusal issued against one request (for example one payment amount) can be replayed and
presented as the refusal of a different request (another amount) under the same mandate. This module
therefore requires the refusal to bind three values together, all covered by one Ed25519 signature:

* ``mandate_version``: the version of the mandate the decision was made under;
* ``request_digest``: SHA-256 (lowercase hex) of the canonical JSON of the refused request;
* ``refusal_reason_code``: the reason the request was refused.

A refusal is accepted only when its fields are well formed, its ``request_digest`` equals the digest of the
presented request, its ``mandate_version`` equals the presented request's ``mandate_version``, its
``refusal_reason_code`` equals the expected reason code when one is given, and the signature verifies over

    b"idemcore-refusal/r1\\n" + canonical JSON of the refusal without ``signature``

with the strict Ed25519 acceptance rules (ed25519_strict). The domain prefix differs from the receipt
prefix, so a receipt signature can never be read as a refusal signature, or the other way round.

Canonical JSON: keys sorted, no whitespace, UTF-8, whole numbers only (a floating-point number is
rejected). The canonical request must contain ``mandate_id`` and ``mandate_version``.

Values before hashing (no normalisation is applied):

* Strings are hashed as their UTF-8 code points, with no Unicode normalisation: NFC and NFD spellings of
  the same text (for example a payee "Cafe" with an acute accent, written as U+00E9 or as U+0065 U+0301)
  give different digests. This matches RFC 8785 (JCS), which does not normalise strings either.
* Numeric strings are not normalised: "150.0" and "150.00" are different strings and give different
  digests.
* Every JSON floating-point number is rejected with ``E_REFUSAL_NON_INTEGER_NUMBER``, including integral
  floats such as 150.0. The check works on the parsed value, so a verifier in a language whose JSON
  parser reads 150.0 as the integer 150 must inspect the raw JSON number tokens to apply this rule.
* Keys are sorted by Unicode code point (Python sorted()), which equals the UTF-16 code unit order of
  RFC 8785 for keys whose characters are all in the Basic Multilingual Plane. Keys containing characters
  outside the BMP would need UTF-16 code unit ordering to match RFC 8785.

Standard library, except the signature check, which needs the optional ``cryptography`` package, as the
receipt signature check does. Without a public key the signature is reported as not checked and the
refusal is never accepted.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from typing import Any, Dict, List, Mapping, Optional

from .ed25519_strict import strict_problem
from .keys import check_key, decode_b64url, key_id_of

REFUSAL_VERSION = "refusal-draft"
SIGNING_DOMAIN = b"idemcore-refusal/r1\n"
REQUIRED: Dict[str, Any] = {
    "refusal_version": str, "mandate_id": str, "mandate_version": int, "request_digest": str,
    "refusal_reason_code": str, "key_id": str, "signature": str,
}
BOUND_FIELDS = ("mandate_version", "request_digest", "refusal_reason_code")
REQUEST_REQUIRED = ("mandate_id", "mandate_version")

_HEX64 = re.compile(r"^[0-9a-f]{64}$")
_REASON = re.compile(r"^[A-Z][A-Z0-9_]{0,63}$")
_KEY_ID = re.compile(r"^ed25519:[0-9a-f]{16}$")
_SIGNATURE = re.compile(r"^[A-Za-z0-9_-]{86}$")
MAX_SAFE = 2 ** 53 - 1

CHECK_CODES = {
    "E_REFUSAL_NOT_OBJECT": "the refusal or the presented request is not a JSON object",
    "E_REFUSAL_NON_INTEGER_NUMBER": "a JSON number that is not a whole number (canonical JSON allows whole numbers only)",
    "E_REFUSAL_VERSION": "refusal_version is not refusal-draft",
    "E_REFUSAL_MISSING_FIELD": "a required refusal field other than request_digest is missing",
    "E_REFUSAL_UNBOUND": "the refusal has no request_digest, so it is not bound to the request it refused",
    "E_REFUSAL_FIELD_TYPE": "a refusal or request field has the wrong JSON type or value",
    "E_REFUSAL_UNKNOWN_FIELD": "a refusal field that the refusal schema does not define",
    "E_REFUSAL_REQUEST_FORMAT": "the presented request lacks mandate_id or mandate_version",
    "E_REFUSAL_REQUEST_MISMATCH": "request_digest differs from the SHA-256 of the presented request's canonical JSON",
    "E_REFUSAL_MANDATE_MISMATCH": "mandate_id or mandate_version differs from the presented request",
    "E_REFUSAL_REASON_MISMATCH": "refusal_reason_code differs from the expected reason code",
    "E_REFUSAL_KEY_INVALID": "the supplied public key fails its checks, or its key_id differs from the refusal's",
    "E_REFUSAL_SIGNATURE_INVALID": "the Ed25519 signature does not verify with the given key under the refusal domain",
    "E_REFUSAL_SIGNATURE_NOT_CHECKED": "no public key was given: the check fails closed",
    "E_CRYPTO_UNAVAILABLE": "a key was given but the cryptography package is not installed",
}


@dataclass
class RefusalCheck:
    ok: bool
    errors: List[str] = field(default_factory=list)
    check_codes: List[str] = field(default_factory=list)
    signature: str = "not checked"          # ok | failed | not checked
    request_digest: Optional[str] = None    # recomputed from the presented request

    def as_dict(self) -> Dict[str, Any]:
        return {"status": "OK" if self.ok else "FAIL", "ok": self.ok, "errors": list(self.errors),
                "check_codes": list(self.check_codes), "signature": self.signature,
                "request_digest": self.request_digest}


def canonical(obj: Any) -> bytes:
    """Canonical JSON bytes: sorted keys, no whitespace, UTF-8, no NaN or infinities."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


def request_digest(request: Any) -> str:
    """SHA-256 lowercase hex of the canonical JSON of the request object."""
    return hashlib.sha256(canonical(request)).hexdigest()


def signing_preimage(refusal: Mapping[str, Any]) -> bytes:
    """Domain prefix followed by the canonical JSON of the refusal without its signature."""
    return SIGNING_DOMAIN + canonical({k: v for k, v in refusal.items() if k != "signature"})


def _floats(obj: Any, path: str = "$") -> List[str]:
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


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def check_signed_refusal(refusal: Any, request: Any, jwk: Optional[Mapping[str, Any]] = None, *,
                         expected_reason_code: Optional[str] = None) -> RefusalCheck:
    """Check a parsed signed refusal against the parsed request it is presented with.

    ``jwk`` is the issuer's public key (Ed25519 JWK). ``expected_reason_code``, when given, is the reason
    code the verifier expects for this refusal."""
    res = RefusalCheck(False)

    def err(msg: str, code: str) -> None:
        res.errors.append(msg)
        res.check_codes.append(code)

    if not isinstance(refusal, dict):
        err("refusal is not a JSON object", "E_REFUSAL_NOT_OBJECT")
        return res
    if not isinstance(request, dict):
        err("presented request is not a JSON object", "E_REFUSAL_NOT_OBJECT")
        return res
    floats = [f"refusal{p[1:]}" for p in _floats(refusal)] + [f"request{p[1:]}" for p in _floats(request)]
    if floats:
        for p in floats:
            err(f"non-integer number at {p}: canonical JSON allows whole numbers only", "E_REFUSAL_NON_INTEGER_NUMBER")
        return res

    # 1. refusal fields
    if refusal.get("refusal_version") != REFUSAL_VERSION:
        err(f"refusal_version {refusal.get('refusal_version')!r} is not {REFUSAL_VERSION}", "E_REFUSAL_VERSION")
        return res
    if "request_digest" not in refusal:
        err("missing field request_digest: the refusal is not bound to the request it refused", "E_REFUSAL_UNBOUND")
    for k, t in REQUIRED.items():
        if k == "request_digest" and k not in refusal:
            continue
        if k not in refusal:
            err(f"missing field {k}", "E_REFUSAL_MISSING_FIELD")
        elif (not _is_int(refusal[k])) if t is int else (not isinstance(refusal[k], t)):
            err(f"field {k} must be {t.__name__}", "E_REFUSAL_FIELD_TYPE")
    for k in refusal:
        if k not in REQUIRED:
            err(f"unknown field {k}", "E_REFUSAL_UNKNOWN_FIELD")
    if res.errors:
        return res
    if not _HEX64.fullmatch(refusal["request_digest"]):
        err("request_digest must be 64 lowercase hex", "E_REFUSAL_FIELD_TYPE")
    if not _REASON.fullmatch(refusal["refusal_reason_code"]):
        err("refusal_reason_code must be 1 to 64 characters A-Z, 0-9 or _, starting with A-Z", "E_REFUSAL_FIELD_TYPE")
    if not refusal["mandate_id"]:
        err("mandate_id is empty", "E_REFUSAL_FIELD_TYPE")
    if not 0 <= refusal["mandate_version"] <= MAX_SAFE:
        err("mandate_version is out of range", "E_REFUSAL_FIELD_TYPE")
    if not _KEY_ID.fullmatch(refusal["key_id"]):
        err("key_id must be ed25519: followed by 16 lowercase hex digits", "E_REFUSAL_FIELD_TYPE")
    if not _SIGNATURE.fullmatch(refusal["signature"]):
        err("signature must be 86 base64url characters", "E_REFUSAL_FIELD_TYPE")

    # 2. presented request
    for k in REQUEST_REQUIRED:
        if k not in request:
            err(f"presented request has no {k}", "E_REFUSAL_REQUEST_FORMAT")
    if "mandate_id" in request and not isinstance(request["mandate_id"], str):
        err("presented request: mandate_id must be str", "E_REFUSAL_REQUEST_FORMAT")
    if "mandate_version" in request and not _is_int(request["mandate_version"]):
        err("presented request: mandate_version must be int", "E_REFUSAL_REQUEST_FORMAT")
    if res.errors:
        return res

    # 3. binding: the refusal must be about this request, under this mandate version
    res.request_digest = request_digest(request)
    if refusal["request_digest"] != res.request_digest:
        err(f"request_digest mismatch: refusal {refusal['request_digest']}, presented request {res.request_digest}",
            "E_REFUSAL_REQUEST_MISMATCH")
    if refusal["mandate_id"] != request["mandate_id"]:
        err("mandate_id differs from the presented request", "E_REFUSAL_MANDATE_MISMATCH")
    if refusal["mandate_version"] != request["mandate_version"]:
        err(f"mandate_version mismatch: refusal {refusal['mandate_version']}, presented request "
            f"{request['mandate_version']}", "E_REFUSAL_MANDATE_MISMATCH")
    if expected_reason_code is not None and refusal["refusal_reason_code"] != expected_reason_code:
        err(f"refusal_reason_code {refusal['refusal_reason_code']} differs from the expected {expected_reason_code}",
            "E_REFUSAL_REASON_MISMATCH")

    # 4. signature over the bound fields, with strict Ed25519 acceptance
    if jwk is None:
        err("signature not checked: no public key given", "E_REFUSAL_SIGNATURE_NOT_CHECKED")
        return res
    kerrs, _, raw = check_key(jwk)
    if kerrs or raw is None:
        for e in kerrs or ["key is invalid"]:
            err(e, "E_REFUSAL_KEY_INVALID")
        return res
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        err("cryptography is required to check a signature when a key is given", "E_CRYPTO_UNAVAILABLE")
        return res
    ok = key_id_of(raw) == refusal["key_id"]
    if not ok:
        err("key_id does not match the given key", "E_REFUSAL_KEY_INVALID")
    sig, _ = decode_b64url(refusal["signature"])
    try:
        if sig is None or strict_problem(raw, sig) is not None:
            raise InvalidSignature()
        Ed25519PublicKey.from_public_bytes(raw).verify(sig, signing_preimage(refusal))
    except (InvalidSignature, ValueError):
        ok = False
        err("signature does not verify with the given key", "E_REFUSAL_SIGNATURE_INVALID")
    res.signature = "ok" if ok else "failed"
    res.ok = not res.errors
    return res
