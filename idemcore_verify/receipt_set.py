# SPDX-License-Identifier: Apache-2.0
"""Check a set of r6-draft receipts together (EXPERIMENTAL, like the receipt checks).

A receipt set file is a JSON object `{"receipts": [item, ...]}` with at least one item. Each item is one of:

* a share / API JSON object with `receipt` and `log_text` (the same shape the `receipt` command accepts);
* an object `{"receipt": FILE, "log": FILE}` naming files relative to the set file's directory.

Every item is checked exactly as the `receipt` command checks it (fields, log, `log_chain`, signature with
the given key, and key trust at `issued_at` with a trust file). In addition, `receipt_id` must not repeat
within the set: two items with the same `receipt_id` are rejected with `E_DUPLICATE_RECEIPT_ID`.
Standard library only (the signature check needs the optional `cryptography` package, as for `receipt`).
"""
from __future__ import annotations

import os
from typing import Any, Callable, Dict, List, Mapping, Optional, Tuple

from .core import V2_TAG
from .receipt_r6 import check_receipt, parse_receipt_json

SET_FORMAT_ERROR = "E_RECEIPT_SET_FORMAT"


def load_set(path: str) -> Tuple[List[Tuple[str, Any, str, List[str]]], List[str]]:
    """Returns (items, parse warnings). Each item is (label, receipt, log text, warnings).
    Raises ValueError / OSError when the set file or an item cannot be read or has the wrong shape."""
    with open(path, encoding="utf-8") as f:
        doc, warns = parse_receipt_json(f.read())
    if not isinstance(doc, dict) or set(doc) != {"receipts"} or not isinstance(doc["receipts"], list):
        raise SetFormatError('a receipt set is an object {"receipts": [...]}')
    if not doc["receipts"]:
        raise SetFormatError("the receipt set has no receipt")
    base = os.path.dirname(os.path.abspath(path))
    items = []
    for i, it in enumerate(doc["receipts"]):
        label = f"receipts[{i}]"
        if not isinstance(it, dict):
            raise SetFormatError(f"{label} is not an object")
        if "log_text" in it:
            if set(it) - {"receipt", "log_text", "log_format", "public"}:
                raise SetFormatError(f"{label} has an unknown field")
            if not isinstance(it.get("receipt"), dict) or not isinstance(it["log_text"], str):
                raise SetFormatError(f"{label} needs a receipt object and log_text (string)")
            if it.get("log_format") not in (None, V2_TAG):
                raise SetFormatError(f"{label}: log_format is {it.get('log_format')!r}, not {V2_TAG}")
            items.append((label, it["receipt"], it["log_text"], warns))
        elif "receipt" in it and "log" in it:
            if set(it) != {"receipt", "log"} or not isinstance(it["receipt"], str) or not isinstance(it["log"], str):
                raise SetFormatError(f"{label} must be {{\"receipt\": FILE, \"log\": FILE}}")
            with open(os.path.join(base, it["receipt"]), encoding="utf-8") as f:
                rdoc, rw = parse_receipt_json(f.read())
            receipt = rdoc.get("receipt", rdoc) if isinstance(rdoc, dict) else rdoc
            with open(os.path.join(base, it["log"]), encoding="utf-8") as f:
                items.append((label, receipt, f.read(), rw))
        else:
            raise SetFormatError(f"{label} needs receipt and log_text, or receipt and log file names")
    return items, warns


class SetFormatError(ValueError):
    pass


def check_set(items: List[Tuple[str, Any, str, List[str]]], pick_key: Optional[Callable[[Any], Any]] = None, *,
              trust: Optional[Mapping[str, Any]] = None, trust_check: Optional[Callable[..., Any]] = None,
              experimental: bool = False) -> Dict[str, Any]:
    """Check every item and that no receipt_id repeats. pick_key(receipt) returns the JWK to use, or None
    for no signature check. Returns {"ok", "items", "errors", "check_codes"}."""
    results = []
    errors: List[str] = []
    codes: List[str] = []
    seen: Dict[str, str] = {}
    for label, receipt, log_text, warns in items:
        jwk = pick_key(receipt) if pick_key is not None else None
        res = check_receipt(receipt, log_text, jwk, experimental=experimental, extra_warnings=warns)
        item_codes = list(res.check_codes)
        item_errors = list(res.errors)
        tdetails = None
        if trust is not None and trust_check is not None and isinstance(receipt, dict) and res.receipt_version:
            terrs, tcodes, tdetails = trust_check(receipt, trust)
            item_errors += terrs
            item_codes += tcodes
        rid = receipt.get("receipt_id") if isinstance(receipt, dict) else None
        if isinstance(rid, str):
            if rid in seen:
                msg = f"{label}: receipt_id {rid} is already used by {seen[rid]}"
                item_errors.append(msg)
                item_codes.append("E_DUPLICATE_RECEIPT_ID")
            else:
                seen[rid] = label
        ok = res.ok and not any(c != "E_STRICT_WARNING" for c in item_codes)
        results.append({"item": label, "receipt_id": rid, "ok": ok, "signature": res.signature,
                        "errors": item_errors, "warnings": list(res.warnings), "check_codes": item_codes,
                        **({"trust": tdetails} if tdetails is not None else {})})
        for e, c in zip(item_errors, item_codes):
            errors.append(f"{label}: {e}" if not e.startswith(label) else e)
            codes.append(c)
    return {"ok": not codes, "items": results, "errors": errors, "check_codes": codes}
