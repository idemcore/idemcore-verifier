# SPDX-License-Identifier: Apache-2.0
"""Disclosure check for r6-draft receipts: are the supplied messages, output token ids or answer text
the ones the receipt committed to?

Commitments (salt is the 32-byte per-request salt for hash_only receipts, the empty byte string for
full receipts):

    prompt_hash       = H("prompt", salt, canonical_json(messages))
    output_token_hash = H("tokens", salt, u32le(id) for each output token id)
    output_text_hash  = H("text",   salt, UTF-8(normalize(text)))

    H(tag, p1..pk) = SHA-256("idemcore/" || tag || "/r1" || 0x00 || u64le(len(p1)) || p1 || ...)

Standard library only.
"""
from __future__ import annotations

import hashlib
import json
import struct
import unicodedata
from typing import Any, Dict, List, Mapping

from .keys import decode_b64url

# Minimum length of the per-request salt of a hash_only receipt. A short salt (or a salt with little
# entropy) lets someone who sees prompt_hash test guesses of a low-entropy prompt offline.
MIN_SALT_BYTES = 16

_WS = set("\t\n\x0b\x0c\r \u0085\u00a0\u1680" + "".join(chr(c) for c in range(0x2000, 0x200B))
          + "\u2028\u2029\u202f\u205f\u3000\ufeff")


def canonical_json(obj: Any) -> bytes:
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


def tagged_hash(tag: str, *parts: bytes) -> str:
    m = hashlib.sha256()
    m.update(b"idemcore/" + tag.encode("ascii") + b"/r1" + b"\0")
    for p in parts:
        m.update(struct.pack("<Q", len(p)))
        m.update(p)
    return m.hexdigest()


def normalize_text(text: str) -> str:
    """Unicode NFC, every run of whitespace replaced by one SPACE, one leading and one trailing SPACE removed."""
    text = unicodedata.normalize("NFC", text)
    out: List[str] = []
    in_ws = False
    for ch in text:
        if ch in _WS:
            if not in_ws:
                out.append(" ")
            in_ws = True
        else:
            out.append(ch)
            in_ws = False
    s = "".join(out)
    if s.startswith(" "):
        s = s[1:]
    if s.endswith(" "):
        s = s[:-1]
    return s


def check_disclosure(receipt: Mapping[str, Any], disclosure: Any) -> Dict[str, Any]:
    """Check the values in a disclosure object against the receipt. Returns
    {"ok": bool, "checked": [commitment names], "errors": [...]}. At least one value must be supplied."""
    errors: List[str] = []
    codes: List[str] = []
    checked: List[str] = []
    if not isinstance(disclosure, dict):
        return {"ok": False, "checked": [], "errors": ["disclosure is not a JSON object"],
                "check_codes": ["E_DISCLOSURE_NOT_OBJECT"]}
    salt = b""
    if receipt.get("privacy") == "hash_only":
        s = disclosure.get("salt")
        if not isinstance(s, str) or not s:
            return {"ok": False, "checked": [], "errors": ["hash_only receipt: disclosure needs the salt (base64url)"],
                    "check_codes": ["E_DISCLOSURE_SALT_REQUIRED"]}
        raw, _ = decode_b64url(s)
        if raw is None:
            return {"ok": False, "checked": [], "errors": ["salt is not base64url"],
                    "check_codes": ["E_DISCLOSURE_SALT_FORMAT"]}
        salt = raw
        if len(salt) < MIN_SALT_BYTES:
            return {"ok": False, "checked": [],
                    "errors": [f"hash_only receipt: the disclosure salt is {len(salt)} bytes; "
                               f"at least {MIN_SALT_BYTES} bytes (128 bits) are required"],
                    "check_codes": ["E_DISCLOSURE_SALT_TOO_SHORT"]}
    if "messages" in disclosure:
        checked.append("prompt_hash")
        try:
            got = tagged_hash("prompt", salt, canonical_json(disclosure["messages"]))
        except (TypeError, ValueError):
            got = None
        if got != receipt.get("prompt_hash"):
            errors.append("prompt_hash does not match the disclosed messages")
            codes.append("E_DISCLOSURE_PROMPT_MISMATCH")
    if "output_token_ids" in disclosure:
        checked.append("output_token_hash")
        ids = disclosure["output_token_ids"]
        if not isinstance(ids, list) or not all(
                isinstance(t, int) and not isinstance(t, bool) and 0 <= t < 2**32 for t in ids):
            errors.append("output_token_ids must be a list of integers from 0 to 2^32-1")
            codes.append("E_DISCLOSURE_TOKEN_IDS")
        else:
            got = tagged_hash("tokens", salt, b"".join(struct.pack("<I", t) for t in ids))
            if got != receipt.get("output_token_hash"):
                errors.append("output_token_hash does not match the disclosed output token ids")
                codes.append("E_DISCLOSURE_OUTPUT_MISMATCH")
    if "output_text" in disclosure:
        checked.append("output_text_hash")
        text = disclosure["output_text"]
        if "output_text_hash" not in receipt:
            errors.append("receipt has no output_text_hash")
            codes.append("E_DISCLOSURE_NO_TEXT_HASH")
        elif not isinstance(text, str):
            errors.append("output_text must be a string")
            codes.append("E_DISCLOSURE_TEXT_TYPE")
        elif tagged_hash("text", salt, normalize_text(text).encode("utf-8")) != receipt.get("output_text_hash"):
            errors.append("output_text_hash does not match the disclosed answer text")
            codes.append("E_DISCLOSURE_TEXT_MISMATCH")
    if not checked:
        errors.append("disclosure supplies nothing to check (messages, output_token_ids or output_text)")
        codes.append("E_DISCLOSURE_EMPTY")
    return {"ok": not errors, "checked": checked, "errors": errors, "check_codes": codes}
