# SPDX-License-Identifier: Apache-2.0
"""Opt-in receiver-reliance appraisal layer (outside the issuer's signature).

Issuer verification answers: "what ran, and is the issuer's commitment intact?"
Receiver appraisal answers: "may this receiver rely on this output now?"

The two layers are emitted separately. The 12-field receiver-appraisal record is
unsigned by the issuer (signed_by_issuer: false) and is never folded into
the issuer's signing preimage.

Verdict precedence (highest wins):
    REFUSE > NOT_EVALUABLE > STALE > ESCALATE > ALLOW_CONDITIONAL > ALLOW

Closed-shape declared-state entrance (v1.1.1):
    appraise_state / `idemcore-verify appraise --state` validates declared states
    against explicit required-field manifests for the `don` (13-field) and `pin`
    (11-field) shapes. Empty states, missing required fields, unknown enum values,
    wrong types, null required fields, unknown extra fields, and unparseable
    escalation deadlines all fail closed to NOT_EVALUABLE (never ALLOW).

C05 / V07 / V21 split (adopted 2026-12-30):
    - Verified cryptographic failure under a provided, trusted key -> REFUSE.
    - Missing key, missing cryptography dependency, or unproven denial on an
      intact record -> NOT_EVALUABLE.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
from typing import Any, Dict, FrozenSet, List, Mapping, Optional, Tuple

from .disclosure import check_disclosure
from .keys import check_key, key_id_of
from .receipt_r6 import (
    _ISSUED,
    _calendar_ok,
    check_receipt,
    check_receipt_text,
    parse_receipt_json,
)
from .trust import check_key_trust, check_trust_file

VERDICT_PRECEDENCE: Tuple[str, ...] = (
    "REFUSE",
    "NOT_EVALUABLE",
    "STALE",
    "ESCALATE",
    "ALLOW_CONDITIONAL",
    "ALLOW",
)

_VERDICT_RANK: Dict[str, int] = {v: i for i, v in enumerate(VERDICT_PRECEDENCE)}

APPRAISAL_RECORD_FIELDS: Tuple[str, ...] = (
    "receipt_ref",
    "weights_hash",
    "receiver_verdict",
    "reason_code",
    "evidence_as_of",
    "model_qualification_state",
    "change_authorisation_ref",
    "envelope_ref",
    "upstream_proof_ref",
    "policy_ref",
    "appraised_at",
    "appraiser_ref",
)

PROFILES: Tuple[str, ...] = ("draft-04-proposal", "draft-03")
STATE_SHAPES: Tuple[str, ...] = ("auto", "don", "pin")

_ALLOWED_TIMEOUT_OUTCOMES = frozenset({"REFUSE", "NOT_EVALUABLE", "STALE"})

# Closed-shape required-field manifests for declared states (v1.1.1).
DON_REQUIRED_FIELDS: Tuple[str, ...] = (
    "signature",
    "key",
    "qualification",
    "change",
    "disclosure",
    "drift",
    "tool_binding",
    "evidence_as_of",
    "level",
    "log_checked",
    "condition",
    "envelope",
    "upstream",
)

PIN_REQUIRED_FIELDS: Tuple[str, ...] = (
    "integrity",
    "identity_pinned",
    "binding",
    "clearance",
    "status",
    "revoked_at_relation",
    "valid_until",
    "control",
    "condition",
    "escalation",
    "restore",
)

_DON_ENUMS: Dict[str, FrozenSet[str]] = {
    "signature": frozenset({"valid", "invalid", "unchecked", "missing", "unavailable"}),
    "signature_state": frozenset({"valid", "invalid", "unchecked", "missing", "unavailable"}),
    "key": frozenset({"ok", "revoked", "revoked_independent", "missing", "unknown"}),
    "key_provenance": frozenset({"trusted_provided", "missing_key", "crypto_unavailable", "unproven_denial", "revoked", "unknown"}),
    "qualification": frozenset({"qualified", "retired", "superseded", "unknown"}),
    "model_qualification_state": frozenset({"qualified", "retired", "superseded", "unknown"}),
    "change": frozenset({"authorised", "none_no_change", "unauthorised", "unknown"}),
    "disclosure": frozenset({"present", "missing", "absent", "unavailable", "mismatch"}),
    "drift": frozenset({"within_bound", "beyond_bound", "unknown"}),
    "tool_binding": frozenset({"match", "mismatch", "unknown"}),
    "level": frozenset({"L1", "L2", "L3"}),
    "condition": frozenset({"none", "named", "unnamed"}),
    "envelope": frozenset({"verified", "unverified", "missing", "none", "failed"}),
    "upstream": frozenset({"verified", "unverified", "missing", "none", "failed"}),
    "escalation_timeout_outcome": _ALLOWED_TIMEOUT_OUTCOMES,
}

_DON_OPTIONAL_STR_FIELDS: FrozenSet[str] = frozenset({
    "reviewer",
    "deadline",
    "change_authorisation_ref",
    "condition_detail",
    "receipt_ref",
    "weights_hash",
    "envelope_ref",
    "upstream_proof_ref",
    "policy_ref",
    "appraiser_ref",
})

_DON_ALLOWED_FIELDS: FrozenSet[str] = (
    frozenset(DON_REQUIRED_FIELDS)
    | frozenset(_DON_ENUMS.keys())
    | _DON_OPTIONAL_STR_FIELDS
)

_PIN_ENUMS: Dict[str, FrozenSet[str]] = {
    "integrity": frozenset({"pass", "fail", "unchecked", "unknown", "missing"}),
    "binding": frozenset({"match", "mismatch", "missing", "unknown"}),
    "clearance": frozenset({"present", "absent", "missing", "unknown", "denied", "wrong_authority", "revoked", "refused", "denied_proven", "denial_proven", "denial_unproven", "denied_unproven"}),
    "status": frozenset({"fresh", "stale", "missing", "unknown"}),
    "revoked_at_relation": frozenset({"none", "before_issued", "before_or_at_issued", "after_issued_before_rely", "after_rely", "future_scheduled"}),
    "valid_until": frozenset({"future", "past", "expired", "missing", "unknown"}),
    "control": frozenset({"declared_fail_failed", "declared_fail_passed", "declared_none", "silent", "missing", "bypassed", "failed"}),
    "condition": frozenset({"none", "named", "unnamed"}),
    "escalation": frozenset({"none", "pending", "open_bounded", "named_owner_deadline", "unowned", "open_unbounded", "missing_owner", "expired"}),
    "restore": frozenset({"none", "dated_pass_bounded", "no_pass", "undated_or_unbounded", "withdrawn_revived", "failed", "rejected", "unauthorised"}),
    "denial_provenance": frozenset({"independent", "integrity_failed_only", "unknown"}),
    "governing_effective_instant": frozenset({"signed", "unstated"}),
    "applied_at_relation": frozenset({"before_rely", "after_rely", "at_rely", "unknown"}),
    "key_provenance": frozenset({"trusted_provided", "missing_key", "crypto_unavailable", "unproven_denial", "revoked", "unknown"}),
}

_PIN_ALLOWED_FIELDS: FrozenSet[str] = frozenset(PIN_REQUIRED_FIELDS) | frozenset(_PIN_ENUMS.keys())

_PIN_SIGNATURE_KEYS: FrozenSet[str] = frozenset({
    "integrity", "identity_pinned", "binding", "clearance", "status",
    "revoked_at_relation", "valid_until", "control", "escalation", "restore",
    "denial_provenance", "governing_effective_instant", "applied_at_relation",
})

_DON_SIGNATURE_KEYS: FrozenSet[str] = frozenset({
    "signature", "signature_state", "key", "qualification", "model_qualification_state",
    "change", "disclosure", "drift", "tool_binding", "evidence_as_of",
    "level", "log_checked", "envelope", "upstream",
})

# v1.0 issuer check codes mapped cleanly to receiver-appraisal verdicts.
_NOT_EVALUABLE_CHECK_CODES = frozenset({
    "E_CRYPTO_UNAVAILABLE",
    "E_SIGNATURE_NOT_CHECKED",
    "E_KEY_NOT_TRUSTED",
    "E_TRUST_FILE_INVALID",
    "E_DISCLOSURE_UNREADABLE",
    "E_DISCLOSURE_EMPTY",
    "E_DISCLOSURE_SALT_REQUIRED",
    "E_NO_LOG",
    "E_INPUT_UNREADABLE",
})

_REFUSE_CHECK_CODES = frozenset({
    "E_SIGNATURE_INVALID",
    "E_KEY_REVOKED",
    "E_KEY_NOT_TRUSTED_AT_ISSUED_AT",
    "E_KEY_INVALID",
    "E_KEY_FILE_INVALID",
    "E_LOG_CHAIN_MISMATCH",
    "E_LOG_INVALID",
    "E_POSITION_COUNT",
    "E_DISCLOSURE_PROMPT_MISMATCH",
    "E_DISCLOSURE_OUTPUT_MISMATCH",
    "E_DISCLOSURE_TEXT_MISMATCH",
    "E_DISCLOSURE_SALT_FORMAT",
    "E_DISCLOSURE_SALT_TOO_SHORT",
    "E_DISCLOSURE_TOKEN_IDS",
    "E_DISCLOSURE_NO_TEXT_HASH",
    "E_DISCLOSURE_TEXT_TYPE",
    "E_DISCLOSURE_NOT_OBJECT",
    "E_JSON_INVALID",
    "E_JSON_DEPTH",
    "E_NON_INTEGER_NUMBER",
    "E_NOT_OBJECT",
    "E_RECEIPT_VERSION",
    "E_MISSING_FIELD",
    "E_FIELD_TYPE",
    "E_UNKNOWN_FIELD",
    "E_ATTACHMENTS_FORMAT",
    "E_HASH_FORMAT",
    "E_INTEGER_RANGE",
    "E_LOG_FORMAT",
    "E_PRIVACY",
    "E_TOKEN_COUNTS",
    "E_ISSUED_AT_FORMAT",
    "E_ISSUED_AT_CALENDAR",
    "E_KEY_ID_FORMAT",
    "E_SIGNATURE_FORMAT",
    "E_SHARE_LOG_FORMAT",
    "E_STRICT_WARNING",
    "E_DUPLICATE_RECEIPT_ID",
    "E_RECEIPT_SET_FORMAT",
})


def normalize_verdict(verdict: str) -> str:
    """Normalize verdict spellings (e.g. 'NOT EVALUABLE' -> 'NOT_EVALUABLE')."""
    v = verdict.strip().upper().replace(" ", "_")
    if v not in _VERDICT_RANK:
        raise ValueError(f"unknown receiver verdict: {verdict!r}")
    return v


def _parse_utc(ts: Optional[str]) -> Optional[_dt.datetime]:
    if not isinstance(ts, str):
        return None
    m = _ISSUED.fullmatch(ts)
    if not m or not _calendar_ok(m):
        return None
    body = ts[:-1]
    if "." in body:
        head, frac = body.split(".", 1)
        frac = (frac + "000000")[:6]
        body = f"{head}.{frac}"
    return _dt.datetime.fromisoformat(body).replace(tzinfo=_dt.timezone.utc)


def _now_utc_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _resolve_faults(
    faults: List[Tuple[str, str]],
    *,
    default_reason: str = "qualified_fresh_bound",
) -> Tuple[str, str, List[str]]:
    """Resolve collected (verdict, reason_code) faults by strict precedence.

    Returns (winning_verdict, primary_reason_code, secondary_reason_codes).
    """
    if not faults:
        return "ALLOW", default_reason, []
    seen: List[Tuple[str, str]] = []
    seen_set = set()
    for v, rc in faults:
        nv = normalize_verdict(v)
        key = (nv, rc)
        if key not in seen_set:
            seen_set.add(key)
            seen.append(key)
    seen.sort(key=lambda pair: _VERDICT_RANK[pair[0]])
    win_verdict, win_reason = seen[0]
    secondary = [rc for _, rc in seen[1:]]
    return win_verdict, win_reason, secondary


def _validate_declared_state_closed_shape(
    state: Any,
    state_shape: str = "auto",
) -> Tuple[str, List[Tuple[str, str]]]:
    """Validate a declared state against the closed-shape required-field manifest.

    Returns (resolved_shape, validation_faults). Any missing required field,
    unknown extra field, wrong type, null required field, or unknown enum value
    emits NOT_EVALUABLE (never ALLOW).
    """
    if state_shape not in STATE_SHAPES:
        raise ValueError(f"unknown state_shape {state_shape!r}; expected one of {STATE_SHAPES}")
    if not isinstance(state, Mapping) or len(state) == 0:
        return "unknown", [("NOT_EVALUABLE", "declared_state_empty")]

    keys = set(state.keys())
    if state_shape == "auto":
        has_pin = bool(keys & _PIN_SIGNATURE_KEYS)
        has_don = bool(keys & _DON_SIGNATURE_KEYS)
        if has_pin and not has_don:
            resolved = "pin"
        elif has_don and not has_pin:
            resolved = "don"
        elif has_pin and has_don:
            # Mixed shapes: pick whichever has more signature keys; extras will be rejected as unknown.
            resolved = "pin" if len(keys & _PIN_SIGNATURE_KEYS) >= len(keys & _DON_SIGNATURE_KEYS) else "don"
        else:
            faults = [("NOT_EVALUABLE", f"unknown_state_field:{k}") for k in sorted(keys)]
            faults.append(("NOT_EVALUABLE", "declared_state_shape_unknown"))
            return "unknown", faults
    else:
        resolved = state_shape

    faults: List[Tuple[str, str]] = []
    if resolved == "pin":
        # 1. Missing required fields (all 11 pin fields).
        for req in PIN_REQUIRED_FIELDS:
            if req not in state:
                faults.append(("NOT_EVALUABLE", f"missing_required_field:{req}"))
        # 2. Unknown extra fields.
        for k in sorted(keys):
            if k not in _PIN_ALLOWED_FIELDS:
                faults.append(("NOT_EVALUABLE", f"unknown_state_field:{k}"))
        # 3. Type & enum validation for all present known fields.
        for k in sorted(keys & _PIN_ALLOWED_FIELDS):
            val = state[k]
            if k == "identity_pinned":
                if not isinstance(val, bool):
                    faults.append(("NOT_EVALUABLE", f"invalid_field_type:{k}"))
            else:
                if not isinstance(val, str):
                    faults.append(("NOT_EVALUABLE", f"invalid_field_type:{k}"))
                elif val not in _PIN_ENUMS[k]:
                    faults.append(("NOT_EVALUABLE", f"unknown_enum_value:{k}"))
        return resolved, faults

    # resolved == 'don' (13 required slots; signature_state/key_provenance/model_qualification_state aliases supported).
    if "signature" not in state and "signature_state" not in state:
        faults.append(("NOT_EVALUABLE", "missing_required_field:signature"))
    if "key" not in state and "key_provenance" not in state:
        faults.append(("NOT_EVALUABLE", "missing_required_field:key"))
    if "qualification" not in state and "model_qualification_state" not in state:
        faults.append(("NOT_EVALUABLE", "missing_required_field:qualification"))
    for req in DON_REQUIRED_FIELDS:
        if req in ("signature", "key", "qualification"):
            continue
        if req not in state:
            faults.append(("NOT_EVALUABLE", f"missing_required_field:{req}"))

    # Unknown extra fields.
    for k in sorted(keys):
        if k not in _DON_ALLOWED_FIELDS:
            faults.append(("NOT_EVALUABLE", f"unknown_state_field:{k}"))

    # Type & enum validation for present known fields.
    for k in sorted(keys & _DON_ALLOWED_FIELDS):
        val = state[k]
        if k == "log_checked":
            if not isinstance(val, bool):
                faults.append(("NOT_EVALUABLE", f"invalid_field_type:{k}"))
        elif k == "evidence_as_of":
            if not isinstance(val, str):
                faults.append(("NOT_EVALUABLE", f"invalid_field_type:{k}"))
            elif val not in ("fresh", "stale", "missing") and _parse_utc(val) is None:
                faults.append(("NOT_EVALUABLE", f"unknown_enum_value:{k}"))
        elif k in _DON_ENUMS:
            if not isinstance(val, str):
                faults.append(("NOT_EVALUABLE", f"invalid_field_type:{k}"))
            elif val not in _DON_ENUMS[k]:
                faults.append(("NOT_EVALUABLE", f"unknown_enum_value:{k}"))
        elif k in _DON_OPTIONAL_STR_FIELDS:
            if val is not None and not isinstance(val, str):
                faults.append(("NOT_EVALUABLE", f"invalid_field_type:{k}"))

    return resolved, faults


def verify_training_provenance_ref(
    receipt: Mapping[str, Any],
    bundle: Optional[Mapping[str, Any]] = None,
    *,
    required: bool = False,
) -> Tuple[Optional[str], Optional[str]]:
    """Dereference and check training_provenance_ref against a local upstream bundle.

    Per draft-wick-ai-inference-receipt-03 Section 7.4:
      - If present and dereferenced, the bundle's committed output weight or adapter
        digest MUST equal the inference receipt's weights_hash; a mismatch fails
        upstream provenance linkage (REFUSE).
      - If required by receiver policy but absent or unavailable, returns NOT_EVALUABLE.
    """
    ref = receipt.get("training_provenance_ref")
    if ref is None:
        if required:
            return "NOT_EVALUABLE", "upstream_provenance_unavailable"
        return None, None
    if not isinstance(ref, Mapping) or not ref:
        return "REFUSE", "upstream_provenance_malformed"
    if bundle is None:
        if required:
            return "NOT_EVALUABLE", "upstream_provenance_unavailable"
        return None, None
    if not isinstance(bundle, Mapping):
        return "REFUSE", "upstream_provenance_malformed"

    if "training_receipt_sha256" in ref:
        want = ref["training_receipt_sha256"]
        got = bundle.get("receipt_sha256") or bundle.get("training_receipt_sha256")
        if got is None:
            canon = json.dumps(bundle, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            got = hashlib.sha256(canon).hexdigest()
        if got != want:
            return "REFUSE", "upstream_provenance_mismatch"

    if "training_bundle_merkle_root" in ref:
        want = ref["training_bundle_merkle_root"]
        got = bundle.get("training_bundle_merkle_root") or bundle.get("merkle_root")
        if got != want:
            return "REFUSE", "upstream_provenance_mismatch"

    if "oms_bundle_sha256" in ref:
        want = ref["oms_bundle_sha256"]
        got = bundle.get("oms_bundle_sha256") or bundle.get("bundle_sha256")
        if got != want:
            return "REFUSE", "upstream_provenance_mismatch"

    receipt_weights = receipt.get("weights_hash")
    bundle_weights = (
        bundle.get("weights_hash")
        or bundle.get("final_weights_sha256")
        or bundle.get("output_weights_sha256")
        or bundle.get("adapter_sha256")
    )
    if bundle_weights is None:
        return "NOT_EVALUABLE", "upstream_weights_digest_missing"
    if receipt_weights != bundle_weights:
        return "REFUSE", "upstream_provenance_mismatch"

    return None, None


def _build_12_field_record(
    *,
    receipt_ref: Optional[str],
    weights_hash: Optional[str],
    receiver_verdict: str,
    reason_code: str,
    evidence_as_of: Optional[str],
    model_qualification_state: str,
    change_authorisation_ref: Optional[str],
    envelope_ref: Optional[str],
    upstream_proof_ref: Optional[str],
    policy_ref: Optional[str],
    appraised_at: str,
    appraiser_ref: Optional[str],
) -> Dict[str, Any]:
    record = {
        "receipt_ref": receipt_ref,
        "weights_hash": weights_hash,
        "receiver_verdict": receiver_verdict,
        "reason_code": reason_code,
        "evidence_as_of": evidence_as_of,
        "model_qualification_state": model_qualification_state,
        "change_authorisation_ref": change_authorisation_ref,
        "envelope_ref": envelope_ref,
        "upstream_proof_ref": upstream_proof_ref,
        "policy_ref": policy_ref,
        "appraised_at": appraised_at,
        "appraiser_ref": appraiser_ref,
    }
    assert tuple(record.keys()) == APPRAISAL_RECORD_FIELDS
    return record


def appraise_state(
    state: Mapping[str, Any],
    *,
    profile: str = "draft-04-proposal",
    state_shape: str = "auto",
    appraised_at: Optional[str] = None,
    meta: Optional[Mapping[str, Any]] = None,
    require_escalation_owner: bool = True,
) -> Dict[str, Any]:
    """Independently appraise a declared receiver-reliance state (closed-shape).

    Enforces required-field manifests for `don` (13 required fields) and `pin`
    (11 required fields). Empty states, missing required fields, unknown enum
    values, wrong types, null required fields, unknown extra fields, and
    unparseable escalation deadlines all fail closed to NOT_EVALUABLE.

    Envelope and upstream proof verification flags never cure another fault.
    """
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}; expected one of {PROFILES}")

    ts_appraised = appraised_at if appraised_at is not None else _now_utc_iso()
    info = dict(meta) if meta else {}
    resolved_shape, shape_faults = _validate_declared_state_closed_shape(state, state_shape=state_shape)
    faults: List[Tuple[str, str]] = list(shape_faults)
    escalation_out: Optional[Dict[str, Any]] = None
    condition_out: Optional[str] = None

    if resolved_shape == "pin":
        _collect_pin_pack_faults(
            state,
            faults,
            profile=profile,
            appraised_at=ts_appraised,
            require_escalation_owner=require_escalation_owner,
        )
        cond_val = state.get("condition")
        if isinstance(cond_val, str) and cond_val != "none":
            condition_out = cond_val
    elif resolved_shape == "don":
        escalation_out, condition_out = _collect_don_state_faults(
            state,
            faults,
            profile=profile,
            appraised_at=ts_appraised,
            require_escalation_owner=require_escalation_owner,
        )

    verdict, reason_code, secondary = _resolve_faults(faults)

    raw_qual = (
        info.get("model_qualification_state")
        if "model_qualification_state" in info
        else (state.get("model_qualification_state") if isinstance(state, Mapping) and "model_qualification_state" in state else (
            state.get("qualification") if isinstance(state, Mapping) and "qualification" in state else (
                "qualified" if isinstance(state, Mapping) and state.get("clearance") == "present" else "unknown"
            )
        ))
    )
    qual = raw_qual if isinstance(raw_qual, str) else "unknown"
    ev_as_of = (
        info.get("evidence_as_of")
        or (state.get("evidence_as_of") if isinstance(state, Mapping) else None)
        or (state.get("status") if isinstance(state, Mapping) else None)
    )

    record = _build_12_field_record(
        receipt_ref=info.get("receipt_ref") or (state.get("receipt_ref") if isinstance(state, Mapping) else None),
        weights_hash=info.get("weights_hash") or (state.get("weights_hash") if isinstance(state, Mapping) else None),
        receiver_verdict=verdict,
        reason_code=reason_code,
        evidence_as_of=str(ev_as_of) if ev_as_of is not None else None,
        model_qualification_state=qual,
        change_authorisation_ref=info.get("change_authorisation_ref") or (state.get("change_authorisation_ref") if isinstance(state, Mapping) else None),
        envelope_ref=info.get("envelope_ref") or (state.get("envelope_ref") if isinstance(state, Mapping) else None),
        upstream_proof_ref=info.get("upstream_proof_ref") or (state.get("upstream_proof_ref") if isinstance(state, Mapping) else None),
        policy_ref=info.get("policy_ref") or (state.get("policy_ref") if isinstance(state, Mapping) else None),
        appraised_at=ts_appraised,
        appraiser_ref=info.get("appraiser_ref") or (state.get("appraiser_ref") if isinstance(state, Mapping) else None),
    )

    out: Dict[str, Any] = {
        "receiver_appraisal": record,
        "signed_by_issuer": False,
        "profile": profile,
        "state_shape": resolved_shape,
        "secondary_reason_codes": secondary,
    }
    if escalation_out is not None:
        out["escalation"] = escalation_out
    if condition_out is not None:
        out["condition"] = condition_out
    return out


def _collect_don_state_faults(
    state: Mapping[str, Any],
    faults: List[Tuple[str, str]],
    *,
    profile: str,
    appraised_at: str,
    require_escalation_owner: bool,
) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Collect faults for Don-vector / v1.1 receiver-reliance state."""
    escalation_out: Optional[Dict[str, Any]] = None
    condition_out: Optional[str] = None

    # 1. Explicit C05 / V07 / V21 split: separate signature_state and key_provenance.
    sig_state = state.get("signature_state") if "signature_state" in state else state.get("signature")
    key_prov = state.get("key_provenance")
    key_state = state.get("key")

    if key_prov in ("missing_key", "crypto_unavailable", "unproven_denial", "unknown"):
        faults.append(("NOT_EVALUABLE", f"key_provenance_{key_prov}"))
    elif key_prov == "revoked":
        faults.append(("REFUSE", "key_revoked"))

    if sig_state == "invalid":
        if key_prov not in ("missing_key", "crypto_unavailable"):
            faults.append(("REFUSE", "signature_invalid"))
    elif sig_state in ("unchecked", "missing", "unavailable"):
        faults.append(("NOT_EVALUABLE", "signature_not_checked"))

    if key_state in ("revoked", "revoked_independent"):
        faults.append(("REFUSE", "key_revoked"))
    elif key_state in ("missing", "unknown"):
        faults.append(("NOT_EVALUABLE", "key_provenance_missing_key"))

    # 2. Tool / action binding.
    if state.get("tool_binding") == "mismatch":
        faults.append(("REFUSE", "tool_binding_mismatch"))
    elif state.get("tool_binding") == "unknown":
        faults.append(("NOT_EVALUABLE", "tool_binding_unknown"))

    # 3. Change authorisation.
    change = state.get("change")
    if change == "unauthorised":
        faults.append(("REFUSE", "change_unauthorised"))
    elif change == "unknown":
        faults.append(("NOT_EVALUABLE", "change_authorisation_unknown"))

    # 4. Disclosure / evidence completeness.
    disclosure = state.get("disclosure")
    if disclosure in ("missing", "absent", "unavailable"):
        faults.append(("NOT_EVALUABLE", "disclosure_missing"))
    elif disclosure == "mismatch":
        faults.append(("REFUSE", "disclosure_mismatch"))

    # 5. Model qualification lifecycle.
    qual = state.get("model_qualification_state") if "model_qualification_state" in state else state.get("qualification")
    if qual == "unknown":
        faults.append(("NOT_EVALUABLE", "qualification_unknown"))
    elif qual == "retired":
        if profile == "draft-03":
            faults.append(("REFUSE", "model_no_longer_qualified"))
        else:
            faults.append(("STALE", "model_no_longer_qualified"))
    elif qual == "superseded":
        if change == "unauthorised":
            faults.append(("REFUSE", "change_unauthorised"))
        elif profile == "draft-03":
            faults.append(("REFUSE", "model_superseded"))
        else:
            faults.append(("STALE", "model_superseded_authorised"))
    elif qual is not None and qual != "qualified":
        faults.append(("NOT_EVALUABLE", "unknown_enum_value:qualification"))

    # 6. Evidence freshness (evidence_as_of).
    ev = state.get("evidence_as_of")
    if ev == "stale":
        faults.append(("STALE", "evidence_stale"))
    elif ev == "missing":
        faults.append(("NOT_EVALUABLE", "evidence_as_of_missing"))

    # 7. Drift beyond bound -> ESCALATE (with mandatory reviewer + parseable RFC 3339 deadline).
    drift = state.get("drift")
    if drift == "beyond_bound":
        if profile == "draft-03":
            faults.append(("REFUSE", "drift_beyond_bound"))
        else:
            reviewer = state.get("reviewer")
            deadline = state.get("deadline")
            timeout_outcome = str(state.get("escalation_timeout_outcome") or "REFUSE").upper()
            if timeout_outcome not in _ALLOWED_TIMEOUT_OUTCOMES:
                timeout_outcome = "REFUSE"

            has_reviewer = isinstance(reviewer, str) and bool(reviewer.strip())
            has_deadline = isinstance(deadline, str) and bool(deadline.strip())
            dt_dl = _parse_utc(deadline) if has_deadline else None
            explicit_fields = ("reviewer" in state) or ("deadline" in state)

            if (require_escalation_owner or explicit_fields) and (not has_reviewer or not has_deadline or dt_dl is None):
                faults.append(("NOT_EVALUABLE", "escalation_owner_or_deadline_missing"))
                status = "unparseable_deadline" if (has_deadline and dt_dl is None) else "incomplete_owner_or_deadline"
                escalation_out = {
                    "reviewer": reviewer if has_reviewer else None,
                    "deadline": deadline if has_deadline else None,
                    "timeout_outcome": timeout_outcome,
                    "status": status,
                }
            else:
                dt_now = _parse_utc(appraised_at)
                if dt_now is not None and dt_dl is not None and dt_now > dt_dl:
                    faults.append((timeout_outcome, "escalation_deadline_expired"))
                    escalation_out = {
                        "reviewer": reviewer,
                        "deadline": deadline,
                        "timeout_outcome": timeout_outcome,
                        "status": "expired",
                    }
                else:
                    faults.append(("ESCALATE", "drift_beyond_bound"))
                    if has_reviewer or has_deadline:
                        escalation_out = {
                            "reviewer": reviewer if has_reviewer else None,
                            "deadline": deadline if has_deadline else None,
                            "timeout_outcome": timeout_outcome,
                            "status": "pending",
                        }
    elif drift == "unknown":
        faults.append(("NOT_EVALUABLE", "drift_unknown"))

    # 8. Conditional allowance (L1-only / named pending check).
    cond = state.get("condition")
    level = state.get("level")
    if cond == "unnamed":
        faults.append(("NOT_EVALUABLE", "condition_unnamed"))
    elif cond == "named" or (level == "L1" and state.get("log_checked") is False):
        if profile != "draft-03":
            faults.append(("ALLOW_CONDITIONAL", "named_log_or_disclosure_check_receipt_required"))
            condition_out = str(state.get("condition_detail") or "named_log_or_disclosure_check_receipt_required")

    return escalation_out, condition_out


def _collect_pin_pack_faults(
    state: Mapping[str, Any],
    faults: List[Tuple[str, str]],
    *,
    profile: str,
    appraised_at: str,
    require_escalation_owner: bool,
) -> None:
    """Collect faults for pin-pack v0.2 declared-state vectors.

    Applies the adopted C05/V07/V21 split:
      - integrity == 'fail' (verified cryptographic/integrity failure) -> REFUSE.
      - integrity == 'pass' with unproven denial -> NOT_EVALUABLE.
    """
    integrity = state.get("integrity")
    key_prov = state.get("key_provenance")
    if integrity == "fail":
        if key_prov in ("missing_key", "crypto_unavailable"):
            faults.append(("NOT_EVALUABLE", f"key_provenance_{key_prov}"))
        else:
            faults.append(("REFUSE", "integrity_failed"))
    elif integrity in ("unchecked", "unknown", "missing"):
        faults.append(("NOT_EVALUABLE", "integrity_not_checked"))

    if state.get("identity_pinned") is False:
        faults.append(("NOT_EVALUABLE", "identity_not_pinned"))

    binding = state.get("binding")
    if binding == "mismatch":
        faults.append(("REFUSE", "binding_mismatch"))
    elif binding in ("missing", "unknown"):
        faults.append(("NOT_EVALUABLE", "binding_unknown"))

    clearance = state.get("clearance")
    denial_prov = state.get("denial_provenance")
    if clearance in ("missing", "unknown", "absent"):
        faults.append(("NOT_EVALUABLE", "clearance_missing"))
    elif clearance == "wrong_authority":
        faults.append(("REFUSE", "clearance_wrong_authority"))
    elif clearance in ("denied", "revoked", "refused", "denied_proven", "denial_proven"):
        if denial_prov == "unknown":
            faults.append(("NOT_EVALUABLE", "denial_unproven"))
        else:
            faults.append(("REFUSE", "clearance_denied"))
    elif clearance in ("denial_unproven", "denied_unproven"):
        faults.append(("NOT_EVALUABLE", "denial_unproven"))

    rev = state.get("revoked_at_relation")
    gov = state.get("governing_effective_instant")
    if rev in ("before_issued", "before_or_at_issued"):
        faults.append(("REFUSE", "key_revoked_before_issued"))
    elif rev == "after_issued_before_rely":
        if gov == "unstated":
            faults.append(("NOT_EVALUABLE", "revocation_effective_instant_unstated"))
        else:
            faults.append(("REFUSE", "key_revoked_before_rely"))
    elif rev == "after_rely":
        faults.append(("STALE", "key_revoked_after_rely_historical"))
    elif rev == "future_scheduled":
        if profile != "draft-03":
            faults.append(("ALLOW_CONDITIONAL", "revocation_scheduled_future"))

    if state.get("status") == "stale":
        faults.append(("STALE", "evidence_stale"))
    elif state.get("status") in ("missing", "unknown"):
        faults.append(("NOT_EVALUABLE", "status_unknown"))

    if state.get("valid_until") in ("expired", "past"):
        faults.append(("STALE", "validity_expired"))
    elif state.get("valid_until") in ("missing", "unknown"):
        faults.append(("NOT_EVALUABLE", "validity_unknown"))

    control = state.get("control")
    restore = state.get("restore")
    if control in ("missing", "silent"):
        faults.append(("NOT_EVALUABLE", "control_missing"))
    elif control in ("bypassed", "declared_fail_passed"):
        faults.append(("REFUSE", "control_failed"))
    elif control == "declared_fail_failed":
        if restore == "none":
            pass
        elif restore == "dated_pass_bounded":
            if profile != "draft-03":
                faults.append(("ALLOW_CONDITIONAL", "restore_dated_pass_bounded"))
        elif restore in ("undated_or_unbounded", "no_pass"):
            faults.append(("NOT_EVALUABLE", "restore_unbounded"))
        elif restore in ("failed", "rejected", "unauthorised", "withdrawn_revived"):
            faults.append(("REFUSE", "restore_failed"))
    elif control == "failed":
        if restore == "dated_pass_bounded":
            if profile != "draft-03":
                faults.append(("ALLOW_CONDITIONAL", "restore_dated_pass_bounded"))
        elif restore == "undated_or_unbounded":
            faults.append(("NOT_EVALUABLE", "restore_unbounded"))
        else:
            faults.append(("REFUSE", "control_failed"))
    else:
        if restore == "dated_pass_bounded":
            if profile != "draft-03":
                faults.append(("ALLOW_CONDITIONAL", "restore_dated_pass_bounded"))
        elif restore == "undated_or_unbounded":
            faults.append(("NOT_EVALUABLE", "restore_unbounded"))
        elif restore in ("failed", "rejected", "unauthorised"):
            faults.append(("REFUSE", "restore_failed"))

    esc = state.get("escalation")
    if esc in ("pending", "open_bounded", "named_owner_deadline"):
        if profile == "draft-03":
            faults.append(("REFUSE", "escalation_required"))
        else:
            faults.append(("ESCALATE", "escalation_pending"))
    elif esc in ("unowned", "open_unbounded", "missing_owner"):
        faults.append(("NOT_EVALUABLE", "escalation_owner_or_deadline_missing"))
    elif esc == "expired":
        faults.append(("REFUSE", "escalation_deadline_expired"))

    if state.get("condition") == "unnamed":
        faults.append(("NOT_EVALUABLE", "condition_unnamed"))
    elif state.get("condition") == "named" and profile != "draft-03":
        faults.append(("ALLOW_CONDITIONAL", "named_condition_pending"))


def appraise_receipt(
    receipt_path: str,
    log_path: Optional[str] = None,
    *,
    key_path: Optional[str] = None,
    trust_path: Optional[str] = None,
    disclosure_path: Optional[str] = None,
    policy: Optional[Mapping[str, Any]] = None,
    upstream_bundle: Optional[Mapping[str, Any]] = None,
    profile: str = "draft-04-proposal",
    appraised_at: Optional[str] = None,
    strict: bool = False,
) -> Dict[str, Any]:
    """Run existing issuer verification and separately evaluate receiver-local policy.

    Emits issuer_verification and the 12-field receiver_appraisal as two
    separate layers. Never modifies or resigns the issuer receipt.
    """
    if profile not in PROFILES:
        raise ValueError(f"unknown profile {profile!r}; expected one of {PROFILES}")

    ts_appraised = appraised_at if appraised_at is not None else _now_utc_iso()
    pol = dict(policy) if policy else {}
    faults: List[Tuple[str, str]] = []
    issuer_check_codes: List[str] = []
    issuer_errors: List[str] = []
    receipt_obj: Optional[Dict[str, Any]] = None
    signature_status = "not checked"
    trust_out: Optional[Dict[str, Any]] = None
    disclosure_out: Optional[Dict[str, Any]] = None

    try:
        with open(receipt_path, encoding="utf-8") as fh:
            receipt_text = fh.read()
    except OSError as e:
        issuer_errors.append(f"cannot read receipt: {e}")
        issuer_check_codes.append("E_INPUT_UNREADABLE")
        receipt_text = None

    log_text: Optional[str] = None
    if receipt_text is not None:
        try:
            parsed, _ = parse_receipt_json(receipt_text)
            if isinstance(parsed, dict) and "receipt" in parsed and "log_text" in parsed:
                receipt_obj = parsed["receipt"] if isinstance(parsed["receipt"], dict) else None
                log_text = parsed["log_text"] if isinstance(parsed["log_text"], str) else None
            elif isinstance(parsed, dict):
                receipt_obj = parsed
        except Exception:
            receipt_obj = None

    if log_path is not None:
        try:
            with open(log_path, encoding="utf-8") as fh:
                log_text = fh.read()
        except OSError as e:
            issuer_errors.append(f"cannot read log: {e}")
            issuer_check_codes.append("E_INPUT_UNREADABLE")

    jwk_obj: Optional[Dict[str, Any]] = None
    if key_path is not None:
        want_kid = receipt_obj.get("key_id") if isinstance(receipt_obj, dict) else None
        try:
            with open(key_path, encoding="utf-8") as fh:
                kdoc = json.load(fh)
            if isinstance(kdoc, dict) and isinstance(kdoc.get("keys"), list):
                chosen = None
                for item in kdoc["keys"]:
                    _, _, raw_b = check_key(item)
                    if raw_b is not None and (want_kid is None or key_id_of(raw_b) == want_kid):
                        chosen = item
                        break
                if chosen is None and kdoc["keys"]:
                    chosen = kdoc["keys"][0]
                if chosen is None:
                    issuer_errors.append("key file holds no usable key")
                    issuer_check_codes.append("E_KEY_FILE_INVALID")
                else:
                    jwk_obj = chosen
            elif isinstance(kdoc, dict):
                jwk_obj = kdoc
            else:
                issuer_errors.append("key file is not a JSON object")
                issuer_check_codes.append("E_KEY_FILE_INVALID")
        except (OSError, ValueError, RecursionError) as e:
            issuer_errors.append(f"key file: {e}")
            issuer_check_codes.append("E_KEY_FILE_INVALID")

    if receipt_text is not None and log_text is not None and "E_INPUT_UNREADABLE" not in issuer_check_codes:
        if isinstance(receipt_obj, dict) and log_path is None:
            res = check_receipt(receipt_obj, log_text, jwk=jwk_obj, experimental=True)
        else:
            res = check_receipt_text(receipt_text, log_text, jwk=jwk_obj, experimental=True)
        signature_status = res.signature
        issuer_errors.extend(res.errors)
        issuer_check_codes.extend(res.check_codes)
        if strict and res.warnings:
            issuer_errors.append("strict mode: transition warnings present")
            issuer_check_codes.append("E_STRICT_WARNING")
        if key_path is None:
            issuer_check_codes.append("E_SIGNATURE_NOT_CHECKED")
            issuer_errors.append("signature not checked: no --key supplied")
    elif receipt_text is not None and log_text is None and "E_INPUT_UNREADABLE" not in issuer_check_codes:
        issuer_check_codes.append("E_NO_LOG")
        issuer_errors.append("no log file supplied and receipt JSON has no log_text")

    if trust_path is not None and isinstance(receipt_obj, dict):
        try:
            with open(trust_path, encoding="utf-8") as fh:
                trust_doc = json.load(fh)
            terrs = check_trust_file(trust_doc)
            if terrs:
                issuer_errors.extend(terrs)
                issuer_check_codes.append("E_TRUST_FILE_INVALID")
            else:
                t_errs, t_codes, trust_out = check_key_trust(receipt_obj, trust_doc)
                if t_errs or t_codes:
                    issuer_errors.extend(t_errs)
                    issuer_check_codes.extend(t_codes)
        except (OSError, ValueError, RecursionError) as e:
            issuer_errors.append(f"trust file: {e}")
            issuer_check_codes.append("E_TRUST_FILE_INVALID")

    if disclosure_path is not None and isinstance(receipt_obj, dict):
        try:
            with open(disclosure_path, encoding="utf-8") as fh:
                disc_doc = json.load(fh)
            disclosure_out = check_disclosure(receipt_obj, disc_doc)
            if not disclosure_out.get("ok"):
                issuer_errors.extend(disclosure_out.get("errors", []))
                issuer_check_codes.extend(disclosure_out.get("check_codes", []))
        except (OSError, ValueError, RecursionError) as e:
            issuer_errors.append(f"disclosure file: {e}")
            issuer_check_codes.append("E_DISCLOSURE_UNREADABLE")
    elif pol.get("disclosure_required"):
        faults.append(("NOT_EVALUABLE", "disclosure_missing"))

    for code in issuer_check_codes:
        if code in _NOT_EVALUABLE_CHECK_CODES:
            faults.append(("NOT_EVALUABLE", code.lower()))
        elif code in _REFUSE_CHECK_CODES:
            faults.append(("REFUSE", code.lower()))
        else:
            faults.append(("REFUSE", code.lower()))

    receipt_id = receipt_obj.get("receipt_id") if isinstance(receipt_obj, dict) else None
    weights_hash = receipt_obj.get("weights_hash") if isinstance(receipt_obj, dict) else None
    if pol.get("expected_receipt_ref") and receipt_id != pol["expected_receipt_ref"]:
        faults.append(("REFUSE", "receipt_ref_mismatch"))
    if pol.get("expected_weights_hash") and weights_hash != pol["expected_weights_hash"]:
        faults.append(("REFUSE", "weights_hash_mismatch"))

    if isinstance(receipt_obj, dict):
        up_v, up_rc = verify_training_provenance_ref(
            receipt_obj,
            upstream_bundle,
            required=bool(pol.get("require_training_provenance")),
        )
        if up_v is not None and up_rc is not None:
            faults.append((up_v, up_rc))

    escalation_out, condition_out = _collect_don_state_faults(
        pol,
        faults,
        profile=profile,
        appraised_at=ts_appraised,
        require_escalation_owner=True,
    )

    ev_as_of = pol.get("evidence_as_of")
    max_age = pol.get("max_evidence_age_seconds")
    if isinstance(ev_as_of, str) and isinstance(max_age, (int, float)):
        dt_ev = _parse_utc(ev_as_of)
        dt_now = _parse_utc(ts_appraised)
        if dt_ev is not None and dt_now is not None:
            if (dt_now - dt_ev).total_seconds() > max_age:
                faults.append(("STALE", "evidence_stale"))

    qual_raw = pol.get("model_qualification_state") if "model_qualification_state" in pol else pol.get("qualification")
    qual = qual_raw if isinstance(qual_raw, str) else "unknown"
    if "model_qualification_state" not in pol and "qualification" not in pol:
        faults.append(("NOT_EVALUABLE", "qualification_unknown"))

    verdict, reason_code, secondary = _resolve_faults(faults)

    record = _build_12_field_record(
        receipt_ref=pol.get("receipt_ref") or receipt_id,
        weights_hash=weights_hash,
        receiver_verdict=verdict,
        reason_code=reason_code,
        evidence_as_of=str(ev_as_of) if ev_as_of is not None else None,
        model_qualification_state=qual,
        change_authorisation_ref=pol.get("change_authorisation_ref"),
        envelope_ref=pol.get("envelope_ref"),
        upstream_proof_ref=pol.get("upstream_proof_ref"),
        policy_ref=pol.get("policy_ref"),
        appraised_at=ts_appraised,
        appraiser_ref=pol.get("appraiser_ref"),
    )

    issuer_ok = len(issuer_check_codes) == 0 and signature_status == "ok"
    issuer_layer: Dict[str, Any] = {
        "ok": issuer_ok,
        "signature": signature_status,
        "signature_verified": signature_status == "ok",
        "check_codes": issuer_check_codes,
        "errors": issuer_errors,
    }
    if trust_out is not None:
        issuer_layer["trust"] = trust_out
    if disclosure_out is not None:
        issuer_layer["disclosure"] = disclosure_out

    result: Dict[str, Any] = {
        "issuer_verification": issuer_layer,
        "receiver_appraisal": record,
        "signed_by_issuer": False,
        "profile": profile,
        "secondary_reason_codes": secondary,
    }
    if escalation_out is not None:
        result["escalation"] = escalation_out
    if condition_out is not None:
        result["condition"] = condition_out
    return result
