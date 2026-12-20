# SPDX-License-Identifier: Apache-2.0
"""Key trust at `issued_at` for r6-draft receipts (EXPERIMENTAL, like the receipt checks).

Offline verification of a receipt separates three claims:

1. the signature is valid under key K (checked by the `receipt` command with --key);
2. K is a trusted key for the issuer (K is listed in the trust file);
3. K was trusted at the receipt's `issued_at`: `issued_at` is not before the key's `not_before`,
   not after its `not_after`, and the key was not revoked or compromised at or before `issued_at`.

A trust file is a JSON object `{"keys": [...]}`. Each entry names a `key_id` (`ed25519:` plus 16 lowercase
hex digits) and may carry `not_before`, `not_after`, `revoked_at` (RFC 3339 UTC, like `issued_at`) and
`revocation_reason` (`rotated`, `compromised`, `superseded` or another short string; informational only).
A receipt issued before `revoked_at` still passes claim 3; a receipt issued at or after `revoked_at` is
rejected with `E_KEY_REVOKED`, even when its signature is valid. Standard library only.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Mapping, Optional, Tuple

_KEY_ID = re.compile(r"^ed25519:[0-9a-f]{16}$")
_TS = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(\.\d{1,6})?Z", re.ASCII)
_TIME_FIELDS = ("not_before", "not_after", "revoked_at")
_ENTRY_FIELDS = ("key_id",) + _TIME_FIELDS + ("revocation_reason",)


def parse_time(s: Any) -> Optional[datetime]:
    """A real RFC 3339 UTC instant, or None."""
    if not isinstance(s, str):
        return None
    m = _TS.fullmatch(s)
    if not m:
        return None
    y, mo, d, h, mi, sec = (int(m.group(i)) for i in range(1, 7))
    frac = m.group(7)
    micro = int((frac[1:] + "000000")[:6]) if frac else 0
    try:
        base = datetime(y, mo, d, h, mi, min(sec, 59), micro, tzinfo=timezone.utc)
    except ValueError:
        return None
    if sec > 60 or h > 23 or mi > 59:
        return None
    return base + timedelta(seconds=1) if sec == 60 else base


def check_trust_file(doc: Any) -> List[str]:
    """Errors of a trust file document (empty list: usable)."""
    if not isinstance(doc, dict) or not isinstance(doc.get("keys"), list):
        return ["a trust file is an object with a keys array"]
    errs: List[str] = []
    for k in doc:
        if k != "keys":
            errs.append(f"trust file: unknown field {k}")
    seen = set()
    for i, e in enumerate(doc["keys"]):
        lab = f"keys[{i}]"
        if not isinstance(e, dict):
            errs.append(f"{lab} is not an object")
            continue
        kid = e.get("key_id")
        if not isinstance(kid, str) or not _KEY_ID.fullmatch(kid):
            errs.append(f"{lab}: key_id must be ed25519: followed by 16 lowercase hex digits")
        elif kid in seen:
            errs.append(f"{lab}: key_id listed twice")
        else:
            seen.add(kid)
        for f in e:
            if f not in _ENTRY_FIELDS:
                errs.append(f"{lab}: unknown field {f}")
        for f in _TIME_FIELDS:
            if f in e and parse_time(e[f]) is None:
                errs.append(f"{lab}: {f} must be RFC 3339 UTC (Z) and a real date and time")
        if "revocation_reason" in e and not isinstance(e["revocation_reason"], str):
            errs.append(f"{lab}: revocation_reason must be a string")
    return errs


def check_key_trust(receipt: Mapping[str, Any], trust: Mapping[str, Any]) -> Tuple[List[str], List[str], Dict[str, Any]]:
    """Claims 2 and 3 for a receipt whose fields are valid. Returns (errors, check codes, details)."""
    kid = receipt.get("key_id")
    issued = parse_time(receipt.get("issued_at"))
    entry = next((e for e in trust["keys"] if isinstance(e, dict) and e.get("key_id") == kid), None)
    details: Dict[str, Any] = {"key_id": kid, "key_trusted_for_issuer": entry is not None,
                               "key_trusted_at_issued_at": False}
    if entry is None:
        return [f"key {kid} is not in the trust file"], ["E_KEY_NOT_TRUSTED"], details
    if issued is None:
        return [], [], details
    errs: List[str] = []
    codes: List[str] = []
    nb, na, rv = (parse_time(entry[f]) if f in entry else None for f in _TIME_FIELDS)
    if nb is not None and issued < nb:
        errs.append(f"issued_at {receipt['issued_at']} is before the key's not_before {entry['not_before']}")
        codes.append("E_KEY_NOT_TRUSTED_AT_ISSUED_AT")
    if na is not None and issued > na:
        errs.append(f"issued_at {receipt['issued_at']} is after the key's not_after {entry['not_after']}")
        codes.append("E_KEY_NOT_TRUSTED_AT_ISSUED_AT")
    if rv is not None and issued >= rv:
        reason = entry.get("revocation_reason")
        errs.append(f"key {kid} was revoked{' (' + reason + ')' if reason else ''} at {entry['revoked_at']}, "
                    f"at or before issued_at {receipt['issued_at']}")
        codes.append("E_KEY_REVOKED")
    details["key_trusted_at_issued_at"] = not errs
    if rv is not None:
        details["revoked_at"] = entry["revoked_at"]
    return errs, codes, details
