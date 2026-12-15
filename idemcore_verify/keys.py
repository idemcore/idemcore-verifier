# SPDX-License-Identifier: Apache-2.0
"""Public keys (Ed25519 JWK) and key sets (JWKS), rules of the 1.0.0-rc.1 text, Python standard library alone.

* A key is `{kty: OKP, crv: Ed25519, x: <base64url of the 32 key bytes>}`. `kid` may be absent; when present it
  must be `ed25519:` plus the first 16 hex digits of SHA-256 of the key bytes (it must match the key).
* `x` must be canonical base64url (no padding, no spare bits set). A non-canonical value is accepted with
  the warning T-6 in the 0.5 line and rejected from 1.0.0.
* A private member (`d`, `p`, `q`, `dp`, `dq`, `qi`, `oth` or `k`, with any value, also null or empty) makes the key invalid. The value is never printed.
* A key set with no key is accepted with the warning T-7 in the 0.5 line and rejected from 1.0.0.
"""
from __future__ import annotations

import base64
import hashlib
import re
from typing import Any, List, Optional, Tuple

from .core import transition_warning

_B64U = re.compile(r"^[A-Za-z0-9_-]*$")
_KID = re.compile(r"^ed25519:[0-9a-f]{16}$")


def decode_b64url(s: Any) -> Tuple[Optional[bytes], bool]:
    """(bytes, canonical). bytes is None when s is not base64url (no padding). canonical is True when
    encoding the bytes again gives s."""
    if not isinstance(s, str) or not _B64U.fullmatch(s) or len(s) % 4 == 1:
        return None, False
    raw = base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    return raw, base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=") == s


def key_id_of(raw: bytes) -> str:
    return "ed25519:" + hashlib.sha256(raw).hexdigest()[:16]


# F-10: a public key holds none of these members (RFC 7517 / 7518 private-key members of any key type).
PRIVATE_MEMBERS = ("d", "p", "q", "dp", "dq", "qi", "oth", "k")


def check_key(jwk: Any, label: str = "key") -> Tuple[List[str], List[str], Optional[bytes]]:
    """(errors, warnings, key bytes or None)."""
    errs: List[str] = []
    warns: List[str] = []
    if not isinstance(jwk, dict):
        return [f"{label} is not a JSON object"], warns, None
    present = [m for m in PRIVATE_MEMBERS if m in jwk]      # names only; a value is never printed
    if present:
        errs.append(f"{label} has a private member ({', '.join(present)}); a public key set holds no private part")
    if jwk.get("kty") != "OKP":
        errs.append(f"{label}: kty must be OKP")
    if jwk.get("crv") != "Ed25519":
        errs.append(f"{label}: crv must be Ed25519")
    raw: Optional[bytes] = None
    if "x" not in jwk:
        errs.append(f"{label}: missing x")
    else:
        raw, canon = decode_b64url(jwk["x"])
        if raw is None or len(raw) != 32:
            errs.append(f"{label}: x must be base64url of 32 bytes")
            raw = None
        elif not canon:
            warns.append(transition_warning("T-6", f"{label}: x is not canonical base64url"))
    if "kid" in jwk:
        kid = jwk["kid"]
        if not isinstance(kid, str) or not _KID.fullmatch(kid):
            errs.append(f"{label}: kid must be ed25519: followed by 16 lowercase hex digits")
        elif raw is not None and kid != key_id_of(raw):
            errs.append(f"{label}: kid does not match the key")
    return errs, warns, raw


def check_key_set(doc: Any) -> Tuple[List[str], List[str]]:
    """(errors, warnings) of a key set document `{"keys": [...]}`."""
    if not isinstance(doc, dict) or not isinstance(doc.get("keys"), list):
        return ["a key set is an object with a keys array"], []
    errs: List[str] = []
    warns: List[str] = []
    if not doc["keys"]:
        warns.append(transition_warning("T-7", "the key set has no key"))
    for i, k in enumerate(doc["keys"]):
        e, w, _ = check_key(k, f"keys[{i}]")
        errs += e
        warns += w
    return errs, warns
