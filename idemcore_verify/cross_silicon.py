#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MATEIAM COMPANY LIMITED
"""Offline verifier for draft-wick-ai-cross-silicon-handoff-00.

Unsigned receipts need only the Python 3.9+ standard library.
Ed25519 checks need the optional cryptography package or PyNaCl.
No network access is performed.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import hmac
import json
import math
import re
import struct
import sys
from decimal import Decimal
from pathlib import Path

try:
    from . import ed25519_strict
except ImportError:  # direct execution: python3 idemcore_verify/cross_silicon.py
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from idemcore_verify import ed25519_strict

SCHEMA = "idemcore-cross-silicon-handoff/v1"
CHAIN_PROFILE = "sha256-step-chain/v1"
RECEIPT_DOMAIN = b"idemcore-cross-silicon-handoff/v1\n"
CHAIN_DOMAIN = b"idemcore-cross-silicon-chain/v1"
HEX = re.compile(r"[0-9a-f]{64}")
ANY_HEX = re.compile(r"[0-9a-fA-F]{64}")
LABEL = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
MAX_SAFE = 2 ** 53 - 1

EQUIVALENCE_FIELDS = (
    "continuous_class_a_verified",
    "continuous_class_b_verified",
    "forward_handoff_verified",
    "reverse_handoff_verified",
    "multi_hop_roundtrip_verified",
)
TOP_FIELDS = (
    "schema", "receipt_id", "created_at", "workload_digest", "genesis_digest",
    "chain_profile", "handoff_mode", "segments", "terminal_state_digest",
    "terminal_chain_digest", "reference_equivalence",
)
SEGMENT_FIELDS = (
    "segment_index", "silicon_class", "device_attestation_digest",
    "start_step", "end_step", "start_state_digest", "end_state_digest",
    "start_chain_digest", "end_chain_digest", "digest_origin",
)
SEGMENT_DIGESTS = (
    "device_attestation_digest", "start_state_digest", "end_state_digest",
    "start_chain_digest", "end_chain_digest",
)
IDENTITY_FIELDS = ("workload_digest", "genesis_digest", "chain_profile")


class VerificationError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


def fail(code: str, message: str):
    raise VerificationError(code, message)


def _number(x) -> str:
    """ECMAScript Number serialization as required by RFC 8785."""
    try:
        f = float(x)
    except (OverflowError, ValueError):
        fail("NV-6", "number is outside the IEEE 754 double range")
    if not math.isfinite(f):
        fail("NV-6", "non-finite number")
    if f == 0:
        return "0"
    sign = "-" if f < 0 else ""
    f = abs(f)
    d = Decimal(repr(f)).normalize()
    tup = d.as_tuple()
    digits = "".join(str(c) for c in tup.digits)
    k = len(digits)
    n = tup.exponent + k
    if k <= n <= 21:
        out = digits + "0" * (n - k)
    elif 0 < n <= 21:
        out = digits[:n] + "." + digits[n:]
    elif -6 < n <= 0:
        out = "0." + "0" * (-n) + digits
    else:
        mantissa = digits[0] + ("." + digits[1:] if k > 1 else "")
        e = n - 1
        out = mantissa + "e" + ("+" if e >= 0 else "-") + str(abs(e))
    return sign + out


def _string(s: str) -> str:
    try:
        s.encode("utf-8")
    except UnicodeEncodeError:
        fail("NV-6", "string contains an unpaired surrogate")
    return json.dumps(s, ensure_ascii=False)


def _jcs(v) -> str:
    if v is None:
        return "null"
    if v is True:
        return "true"
    if v is False:
        return "false"
    if isinstance(v, str):
        return _string(v)
    if isinstance(v, (int, float)):
        return _number(v)
    if isinstance(v, list):
        return "[" + ",".join(_jcs(x) for x in v) + "]"
    if isinstance(v, dict):
        for k in v:
            if not isinstance(k, str):
                fail("NV-6", "object key is not a string")
            _string(k)
        keys = sorted(v, key=lambda k: k.encode("utf-16-be"))
        return "{" + ",".join(_string(k) + ":" + _jcs(v[k]) for k in keys) + "}"
    fail("NV-6", "unsupported JSON value")


def jcs(v) -> bytes:
    """Return RFC 8785 canonical UTF-8 bytes."""
    try:
        return _jcs(v).encode("utf-8")
    except RecursionError:
        fail("NV-6", "JSON nesting is too deep")


def _pairs(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            fail("NV-6", "duplicate object key: " + k)
        out[k] = v
    return out


def _constant(name):
    fail("NV-6", "invalid JSON constant: " + name)


def parse_canonical(raw: bytes):
    if not isinstance(raw, (bytes, bytearray)):
        fail("NV-6", "input must be bytes")
    raw = bytes(raw)
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs,
                         parse_constant=_constant)
    except VerificationError:
        raise
    except (UnicodeDecodeError, ValueError, RecursionError) as e:
        fail("NV-6", "invalid JSON: %s" % type(e).__name__)
    if jcs(obj) != raw:
        fail("NV-6", "input is not RFC 8785 canonical JSON")
    return obj


def h_chain_0(genesis_digest: str) -> bytes:
    return hashlib.sha256(CHAIN_DOMAIN + bytes.fromhex(genesis_digest)).digest()


def h_chain_step(previous: bytes, state_digest: str, step: int) -> bytes:
    return hashlib.sha256(previous + bytes.fromhex(state_digest) + struct.pack(">Q", step)).digest()


def compute_receipt_id(receipt: dict) -> str:
    body = {k: v for k, v in receipt.items() if k != "receipt_id"}
    return hashlib.sha256(RECEIPT_DOMAIN + jcs(body)).hexdigest()


def _fields(obj, fields, where):
    if not isinstance(obj, dict):
        fail("E_SCHEMA", where + " must be an object")
    missing = [k for k in fields if k not in obj]
    extra = sorted(set(obj) - set(fields))
    if missing:
        fail("E_SCHEMA", where + " missing fields: " + ", ".join(missing))
    if extra:
        fail("E_SCHEMA", where + " unknown fields: " + ", ".join(extra))


def _digest(v, where):
    if not isinstance(v, str):
        fail("E_SCHEMA", where + " must be a SHA-256 digest string")
    if not HEX.fullmatch(v):
        if ANY_HEX.fullmatch(v):
            fail("NV-6", where + " is not lowercase hexadecimal")
        fail("E_SCHEMA", where + " must be 64 lowercase hexadecimal characters")


def _step(v, where):
    if type(v) is not int or not 0 <= v <= MAX_SAFE:
        fail("E_SCHEMA", where + " must be a non-negative safe whole number")


def _label(v, where):
    if not isinstance(v, str) or len(v) > 64 or not LABEL.fullmatch(v):
        fail("E_SCHEMA", where + " must be a coarse lowercase label")


def _timestamp(v):
    if not isinstance(v, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})", v, flags=re.ASCII):
        fail("E_SCHEMA", "created_at must be an RFC 3339 timestamp")
    try:
        datetime.date(int(v[0:4]), int(v[5:7]), int(v[8:10]))
        hh, mm, ss = int(v[11:13]), int(v[14:16]), int(v[17:19])
        if hh > 23 or mm > 59 or ss > 60:
            raise ValueError()
        if not v.endswith("Z"):
            if int(v[-5:-3]) > 23 or int(v[-2:]) > 59:
                raise ValueError()
    except ValueError:
        fail("E_SCHEMA", "created_at is not a valid timestamp")


def check_schema(r):
    _fields(r, TOP_FIELDS, "receipt")
    if r["schema"] != SCHEMA:
        fail("E_SCHEMA", "unsupported schema")
    _timestamp(r["created_at"])
    for k in ("receipt_id", "workload_digest", "genesis_digest",
              "terminal_state_digest", "terminal_chain_digest"):
        _digest(r[k], k)
    if not isinstance(r["chain_profile"], str) or not r["chain_profile"]:
        fail("E_SCHEMA", "chain_profile must be a non-empty string")
    if r["chain_profile"] != CHAIN_PROFILE:
        fail("E_UNSUPPORTED_PROFILE", "unsupported chain_profile: " + r["chain_profile"])
    _label(r["handoff_mode"], "handoff_mode")
    segs = r["segments"]
    if not isinstance(segs, list) or not segs:
        fail("E_SCHEMA", "segments must be a non-empty array")
    for i, s in enumerate(segs):
        w = "segments[%d]" % i
        _fields(s, SEGMENT_FIELDS, w)
        for k in ("segment_index", "start_step", "end_step"):
            _step(s[k], w + "." + k)
        if s["segment_index"] != i:
            fail("E_SCHEMA", w + ".segment_index must equal %d" % i)
        if s["end_step"] <= s["start_step"]:
            fail("E_SCHEMA", w + ".end_step must be greater than start_step")
        for k in SEGMENT_DIGESTS:
            _digest(s[k], w + "." + k)
        _label(s["silicon_class"], w + ".silicon_class")
        _label(s["digest_origin"], w + ".digest_origin")
    eq = r["reference_equivalence"]
    _fields(eq, EQUIVALENCE_FIELDS, "reference_equivalence")
    for k in EQUIVALENCE_FIELDS:
        if type(eq[k]) is not bool:
            fail("E_SCHEMA", "reference_equivalence.%s must be a boolean" % k)


def check_boundary(a, b, where=""):
    if a["end_step"] != b["start_step"]:
        fail("NV-1", where + "step gap or overlap")
    if a["end_state_digest"] != b["start_state_digest"]:
        fail("NV-2", where + "state commitment discontinuity")
    if a["end_chain_digest"] != b["start_chain_digest"]:
        fail("NV-3", where + "chain break")


def check_identity(a, b):
    for k in IDENTITY_FIELDS:
        if a[k] != b[k]:
            fail("E_WORKLOAD_MISMATCH", "compared receipts differ in " + k)


def verify_steps(r, steps):
    """Recompute every chain value from a sequence of state commitments."""
    _fields(steps, ("start_step", "state_digests"), "steps")
    start = steps["start_step"]
    _step(start, "steps.start_step")
    states = steps["state_digests"]
    segs = r["segments"]
    if not isinstance(states, list) or len(states) < 2:
        fail("E_SCHEMA", "steps.state_digests must contain at least two digests")
    if start != segs[0]["start_step"] or start + len(states) - 1 != segs[-1]["end_step"]:
        fail("NV-1", "step sequence does not cover the receipt's step range")
    for i, d in enumerate(states):
        _digest(d, "steps.state_digests[%d]" % i)
    # Store only boundary values to keep memory use linear in the input.
    chain = segs[0]["start_chain_digest"]
    chains = {start: chain}
    boundaries = set()
    for s in segs:
        boundaries.add(s["start_step"])
        boundaries.add(s["end_step"])
    c = bytes.fromhex(chain)
    for i in range(1, len(states)):
        c = h_chain_step(c, states[i], start + i)
        if start + i in boundaries:
            chains[start + i] = c.hex()
    for s in segs:
        for edge in ("start", "end"):
            k = s[edge + "_step"]
            if s[edge + "_state_digest"] != states[k - start]:
                fail("NV-2", "segment %d %s state differs from step sequence" % (s["segment_index"], edge))
            if s[edge + "_chain_digest"] != chains[k]:
                fail("NV-3", "segment %d %s chain differs from recomputed chain" % (s["segment_index"], edge))


def verify_receipt(r, steps=None):
    check_schema(r)
    segs = r["segments"]
    first = segs[0]
    if first["start_step"] == 0:
        if first["start_chain_digest"] != h_chain_0(r["genesis_digest"]).hex():
            fail("NV-3", "initial start_chain_digest does not equal H_chain(0)")
    for i in range(len(segs) - 1):
        check_boundary(segs[i], segs[i + 1], "handoff %d -> %d: " % (i, i + 1))
    for s in segs:
        if s["end_step"] == s["start_step"] + 1:
            expected = h_chain_step(bytes.fromhex(s["start_chain_digest"]),
                                    s["end_state_digest"], s["end_step"]).hex()
            if s["end_chain_digest"] != expected:
                fail("NV-3", "segment %d: single-step chain does not recompute" % s["segment_index"])
    last = segs[-1]
    if last["end_state_digest"] != r["terminal_state_digest"]:
        fail("NV-4", "terminal_state_digest does not match the last segment")
    if last["end_chain_digest"] != r["terminal_chain_digest"]:
        fail("NV-4", "terminal_chain_digest does not match the last segment")
    if steps is not None:
        verify_steps(r, steps)
    if not hmac.compare_digest(compute_receipt_id(r), r["receipt_id"]):
        fail("NV-5", "receipt_id does not match the recomputed digest")
    return r


def compare_references(a, b):
    check_identity(a, b)
    x, y = a["segments"][-1], b["segments"][-1]
    if (x["end_step"] != y["end_step"]
            or x["end_state_digest"] != y["end_state_digest"]
            or x["end_chain_digest"] != y["end_chain_digest"]):
        fail("NV-4", "terminal step or digest differs from the reference trajectory")


def crypto_available() -> bool:
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey  # noqa: F401
        return True
    except ImportError:
        try:
            from nacl.signing import VerifyKey  # noqa: F401
            return True
        except ImportError:
            return False


def verify_ed25519(public_key: bytes, signature: bytes, message: bytes):
    if not isinstance(public_key, bytes) or not isinstance(signature, bytes):
        fail("NV-5", "public key and signature must be bytes")
    why = ed25519_strict.strict_problem(public_key, signature)
    if why:
        fail("NV-5", "Ed25519: " + why)
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        try:
            from nacl.exceptions import CryptoError
            from nacl.signing import VerifyKey
        except ImportError:
            fail("E_CRYPTO_UNAVAILABLE", "Ed25519 verification requires cryptography or PyNaCl")
        try:
            VerifyKey(public_key).verify(message, signature)
        except (CryptoError, ValueError):
            fail("NV-5", "Ed25519 signature verification failed")
        return
    try:
        Ed25519PublicKey.from_public_bytes(public_key).verify(signature, message)
    except (InvalidSignature, ValueError):
        fail("NV-5", "Ed25519 signature verification failed")


def verify_bytes(raw: bytes, public_key=None, signature=None, require_signature=False,
                 references=(), steps=None) -> dict:
    """Verify canonical receipt bytes. Raises VerificationError on any failure."""
    obj = parse_canonical(raw)
    signed = False
    sig = signature
    if isinstance(obj, dict) and "receipt" in obj and "schema" not in obj:
        _fields(obj, ("alg", "receipt", "signature"), "signature envelope")
        if obj["alg"] != "Ed25519":
            fail("NV-5", "signature algorithm must be Ed25519")
        if signature is not None:
            fail("NV-5", "both enveloped and detached signatures were supplied")
        enc = obj["signature"]
        if not isinstance(enc, str) or not re.fullmatch(r"[0-9a-f]{128}", enc):
            fail("NV-5", "envelope signature must be 128 lowercase hexadecimal characters")
        sig = bytes.fromhex(enc)
        r = obj["receipt"]
    else:
        r = obj
    verify_receipt(r, steps=steps)
    if sig is not None:
        if public_key is None:
            fail("NV-5", "signed receipt requires an out-of-band pinned public key")
        verify_ed25519(public_key, sig, jcs(r))
        signed = True
    else:
        if require_signature:
            fail("NV-5", "signature is required")
        if public_key is not None:
            fail("NV-5", "public key was supplied but the receipt has no signature")
    for ref in references:
        if isinstance(ref, (bytes, bytearray)):
            ref = verify_bytes(bytes(ref))["receipt"]
        else:
            verify_receipt(ref)
        compare_references(r, ref)
    return {
        "ok": True,
        "status": "PASS",
        "receipt": r,
        "receipt_id": r["receipt_id"],
        "signature": "verified" if signed else "not present",
        "segments": len(r["segments"]),
        "start_step": r["segments"][0]["start_step"],
        "end_step": r["segments"][-1]["end_step"],
        "reference_checked": bool(references),
        "steps_checked": steps is not None,
        "initial_chain_checked": r["segments"][0]["start_step"] == 0,
    }


def join_receipts(receipts):
    """Check separately emitted receipts that form consecutive parts of one trajectory."""
    if len(receipts) < 2:
        fail("E_SCHEMA", "joining requires at least two receipts")
    for r in receipts:
        verify_receipt(r)
    for i in range(len(receipts) - 1):
        a, b = receipts[i], receipts[i + 1]
        check_identity(a, b)
        check_boundary(a["segments"][-1], b["segments"][0],
                       "receipt %d -> %d: " % (i, i + 1))


def read_file(path) -> bytes:
    try:
        if str(path) == "-":
            return sys.stdin.buffer.read()
        return Path(path).read_bytes()
    except OSError as e:
        fail("E_INPUT", "cannot read %s: %s" % (path, e.strerror or type(e).__name__))


def load_public_key(value) -> bytes:
    if value is None:
        return None
    if HEX.fullmatch(value):
        return bytes.fromhex(value)
    raw = read_file(value).strip()
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        fail("NV-5", "public key file must contain 64 lowercase hexadecimal characters")
    if not HEX.fullmatch(text):
        fail("NV-5", "public key must be 64 lowercase hexadecimal characters")
    return bytes.fromhex(text)


def load_signature(path):
    if path is None:
        return None
    raw = read_file(path)
    if len(raw) == 64:
        return raw
    if re.fullmatch(rb"[0-9a-f]{128}", raw):
        return bytes.fromhex(raw.decode("ascii"))
    fail("NV-5", "detached signature must be 64 raw bytes or 128 lowercase hexadecimal characters")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        prog="idemcore-verify cross-silicon",
        description="Offline verification of idemcore-cross-silicon-handoff/v1 receipts "
                    "(draft-wick-ai-cross-silicon-handoff-00).")
    ap.add_argument("receipt", help="canonical receipt or signature envelope; '-' reads standard input")
    ap.add_argument("--reference", action="append", default=[],
                    help="reference trajectory receipt to compare (repeatable)")
    ap.add_argument("--join", action="append", default=[],
                    help="following separately emitted receipt in the same trajectory (repeatable, ordered)")
    ap.add_argument("--steps", help="canonical JSON sequence of per-step state commitments")
    ap.add_argument("--key", help="pinned Ed25519 public key: 64 lowercase hex characters or a file containing them")
    ap.add_argument("--signature", help="detached Ed25519 signature file (64 raw bytes or 128 lowercase hex characters)")
    ap.add_argument("--require-signature", action="store_true", help="reject unsigned receipts")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    a = ap.parse_args(argv)
    try:
        if a.join and (a.key or a.signature or a.require_signature or a.reference or a.steps):
            fail("E_INPUT", "--join cannot be combined with --key, --signature, --require-signature, --reference or --steps")
        raw = read_file(a.receipt)
        steps = parse_canonical(read_file(a.steps)) if a.steps else None
        if a.steps and steps is None:
            fail("E_SCHEMA", "steps must be an object")
        res = verify_bytes(raw, public_key=load_public_key(a.key),
                           signature=load_signature(a.signature),
                           require_signature=a.require_signature,
                           references=[read_file(p) for p in a.reference],
                           steps=steps)
        if a.join:
            joined = [res["receipt"]]
            for p in a.join:
                joined.append(verify_bytes(read_file(p))["receipt"])
            join_receipts(joined)
            res["joined_receipts"] = len(joined)
        res.pop("receipt")
    except VerificationError as e:
        if a.json:
            print(json.dumps({"file": a.receipt, "ok": False, "status": "FAIL",
                              "code": e.code, "error": e.message}, sort_keys=True))
        else:
            print("FAIL %s: %s: %s" % (a.receipt, e.code, e.message))
        return 1
    if a.json:
        print(json.dumps({"file": a.receipt, **res}, sort_keys=True))
    else:
        details = ["signature: " + res["signature"]]
        details.append("reference: " + ("matched" if res["reference_checked"] else "not supplied"))
        details.append("per-step chain: " + ("recomputed" if res["steps_checked"] else "boundaries only"))
        if not res["initial_chain_checked"]:
            details.append("partial trajectory: initial chain not present")
        print("PASS %s: %s (%s)" % (a.receipt, res["receipt_id"], "; ".join(details)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
