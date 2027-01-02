# SPDX-License-Identifier: Apache-2.0
"""Command line: python -m idemcore_verify {check,compare,check-batch,compare-batch,samples,keys,receipt,receipt-set} ..."""
from __future__ import annotations

import argparse
import dataclasses
import gzip
import json
import os
import sys

from .core import (check_batch_log, check_log, compare_batch, compare_logs, parse_batch_log, parse_log)
from . import __version__
from .appraisal import PROFILES, STATE_SHAPES, appraise_receipt, appraise_state
from .samples import run_samples
from .keys import check_key_set, check_key, decode_b64url, key_id_of
from .receipt_r6 import check_receipt, load_receipt_document, input_error_code
from .disclosure import check_disclosure
from .trust import check_trust_file, check_key_trust
from .receipt_set import load_set, check_set, SetFormatError
from .zk_poe import SUPPORTED_MODES, parse_trusted_policy, verify_zk_poe_wasm


def _print_check(path, res, as_json):
    if as_json:
        print(json.dumps({"file": path, **dataclasses.asdict(res)}))
        return
    if res.format == "legacy":
        print(f"FAIL {path}: {res.errors[0]}")
        return
    print(f"{'OK  ' if res.ok else 'FAIL'} {path}: format v2, {res.n_positions} positions, "
          f"CHAIN {res.chain_claimed} (recomputed {res.chain_recomputed})")
    for e in res.errors[:20]:
        print(f"     - {e}")
    _print_warnings(res.warnings)


def _pick_key(keys, receipt):
    """The key whose key id (computed from x; kid may be absent) is the receipt's key_id, else the first key."""
    want = receipt.get("key_id") if isinstance(receipt, dict) else None
    keys = [x for x in keys if isinstance(x, dict)] if isinstance(keys, list) else []
    for x in keys:
        raw, _ = decode_b64url(x.get("x"))
        if raw is not None and key_id_of(raw) == want:
            return x
    return keys[0] if keys else None


def _receipt_set(a) -> int:
    def fail(msg, code, rc=1):
        if a.json:
            print(json.dumps({"file": a.set, "ok": False, "status": "FAIL", "errors": [msg], "check_codes": [code]}))
        else:
            print(f"FAIL {a.set}: {msg}")
        return rc

    if not a.key and not a.structural_only:
        return fail("signature not checked: pass --key PUBLIC_KEY.jwk.json to check the Ed25519 signatures, "
                    "or --structural-only to check without signatures", "E_SIGNATURE_NOT_CHECKED")
    if a.key and a.structural_only:
        print(f"FAIL {a.set}: --key and --structural-only cannot be used together")
        return 2
    try:
        items, _ = load_set(a.set)
    except SetFormatError as e:
        return fail(str(e), "E_RECEIPT_SET_FORMAT")
    except (OSError, ValueError, RecursionError) as e:
        return fail(str(e), "E_RECEIPT_SET_FORMAT" if isinstance(e, ValueError) else "E_INPUT_UNREADABLE")
    keys = None
    if a.key:
        try:
            with open(a.key, encoding="utf-8") as f:
                k = json.load(f)
        except (OSError, ValueError, RecursionError) as e:
            return fail(f"key file: {e}", "E_KEY_FILE_INVALID")
        keys = k.get("keys", [k]) if isinstance(k, dict) else k
        if _pick_key(keys, None) is None:
            return fail("the key file holds no key", "E_KEY_FILE_INVALID")
    trust = None
    if a.trust:
        trust, terr = _load_trust(a.trust)
        if terr:
            return fail(terr, "E_TRUST_FILE_INVALID")
    pick = (lambda receipt: _pick_key(keys, receipt)) if keys is not None else None
    out = check_set(items, pick, trust=trust, trust_check=check_key_trust, experimental=True)
    ok = out["ok"]
    status = "FAIL" if not ok else ("UNVERIFIED" if not a.key else "OK")
    if a.json:
        print(json.dumps({"file": a.set, "ok": ok, "status": status, "items": out["items"],
                          "errors": out["errors"], "check_codes": out["check_codes"]}))
    else:
        label = {"OK": "OK  ", "UNVERIFIED": "UNVERIFIED (signature not checked)", "FAIL": "FAIL"}[status]
        print(f"{label} {a.set}: {len(out['items'])} receipts")
        for it in out["items"]:
            print(f"     {'ok  ' if it['ok'] else 'FAIL'} {it['item']}: receipt_id {it['receipt_id']}, "
                  f"signature {it['signature']}")
        for e in out["errors"][:20]:
            print(f"     - {e}")
    return 0 if ok else 1


def _print_warnings(warnings):
    for w in warnings[:20]:
        print(f"     ! warning {w}")


def _unreadable(paths):
    """Print one line per input file that cannot be read (missing, a directory, no permission) and say whether any failed."""
    bad = False
    for p in paths:
        if p is None:
            continue
        try:
            opener = gzip.open if p.endswith(".gz") else open
            with opener(p, "rb") as f:
                f.read(1)
        except OSError as e:
            print(f"idemcore-verify: cannot read {p}: {e.strerror or e}", file=sys.stderr)
            bad = True
    return bad


def _load_trust(path):
    """(trust doc, error message or None)."""
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError, RecursionError) as e:
        return None, f"trust file: {e}"
    errs = check_trust_file(doc)
    if errs:
        return None, "trust file: " + "; ".join(errs[:5])
    return doc, None


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] == "cross-silicon":
        from .cross_silicon import main as cross_silicon_main
        return cross_silicon_main(args[1:])
    ap = argparse.ArgumentParser(prog="idemcore-verify",
                                 description="Check per-position hash logs in format v2 (SHA-256).")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="validate a log and recompute its CHAIN")
    c.add_argument("logs", nargs="+")
    c.add_argument("--json", action="store_true")
    c.add_argument("--strict", action="store_true",
                   help="treat a transition warning (T-1 .. T-7) as a failure, as 1.0.0 will")
    m = sub.add_parser("compare", help="compare a candidate log against a reference log")
    m.add_argument("reference")
    m.add_argument("candidate")
    m.add_argument("--subset", action="store_true", help="allow one log to cover only part of the other (spot check)")
    m.add_argument("--json", action="store_true")
    cb = sub.add_parser("check-batch", help="validate a batched (multi-stream) log and recompute every stream's CHAIN")
    cb.add_argument("logs", nargs="+")
    mb = sub.add_parser("compare-batch", help="compare every row of a batched log against a single-stream reference log")
    mb.add_argument("reference")
    mb.add_argument("batch")
    sm = sub.add_parser("samples", help="one-command self-check: recompute every published CHAIN in "
                        "samples/HASHES.tsv and re-check every pair in samples/PAIRS.tsv")
    sm.add_argument("--dir", default=None, help="samples directory (default: ./samples)")
    sm.add_argument("-v", "--verbose", action="store_true", help="print one line per file and pair")
    kp = sub.add_parser("keys", help="check a public key set (JWKS) or one key (JWK): kid optional but must "
                        "match, canonical base64url, no private member")
    kp.add_argument("keys")
    kp.add_argument("--json", action="store_true")
    kp.add_argument("--strict", action="store_true", help="treat a transition warning as a failure")
    rc = sub.add_parser("receipt", help="check an r6-draft receipt against its format v2 log and, with --key, "
                        "its Ed25519 signature (needs the cryptography package). Without --key the signature is "
                        "not checked: the command fails closed unless --structural-only is given")
    rc.add_argument("--experimental-r6", action="store_true",
                    help="accepted for compatibility with earlier versions; no longer required")
    rc.add_argument("--strict", action="store_true", help="treat a transition warning as a failure")
    rc.add_argument("receipt", help="receipt JSON, or an API/share JSON response that has receipt and log_text")
    rc.add_argument("log", nargs="?", help="format v2 log file (omit when the JSON has log_text)")
    rc.add_argument("--key", help="public key JWK (or JWKS) file for the signature check")
    rc.add_argument("--structural-only", "--skip-signature", dest="structural_only", action="store_true",
                    help="check the receipt fields and the log without checking the signature; the result is "
                         "printed as UNVERIFIED (signature not checked), never as OK")
    rc.add_argument("--disclosure", help="disclosure JSON file (salt, messages, output_token_ids, output_text) "
                    "to check against the receipt's commitments")
    rc.add_argument("--json", action="store_true")
    rc.add_argument("--trust", help="trust file JSON ({\"keys\": [...]}) with each key's validity window and "
                    "revocation time; checks that the key is trusted and was trusted at issued_at")
    rs = sub.add_parser("receipt-set", help="check a set of r6-draft receipts (each as the receipt command does) "
                        "and reject two receipts with the same receipt_id")
    rs.add_argument("set", help='receipt set JSON: {"receipts": [...]}')
    rs.add_argument("--key", help="public key JWK (or JWKS) file for the signature checks")
    rs.add_argument("--structural-only", dest="structural_only", action="store_true",
                    help="check without signatures; the result is UNVERIFIED, never OK")
    rs.add_argument("--trust", help="trust file JSON, as for receipt --trust")
    rs.add_argument("--json", action="store_true")
    ap_cmd = sub.add_parser("appraise", help="opt-in receiver-reliance appraisal (outside issuer signature): "
                            "emits issuer_verification and the 12-field receiver_appraisal separately")
    ap_cmd.add_argument("receipt", nargs="?", help="r6-draft receipt JSON (omit when using --state)")
    ap_cmd.add_argument("log", nargs="?", help="format v2 log file (omit when receipt JSON has log_text)")
    ap_cmd.add_argument("--state", help="declared receiver-reliance state JSON (closed-shape synthetic/policy check)")
    ap_cmd.add_argument("--state-shape", dest="state_shape", choices=STATE_SHAPES, default="auto",
                        help="declared-state shape manifest: auto (default), don (13 fields), or pin (11 fields)")
    ap_cmd.add_argument("--key", help="public key JWK (or JWKS) file for issuer signature check")
    ap_cmd.add_argument("--trust", help="trust file JSON for key validity/revocation check")
    ap_cmd.add_argument("--disclosure", help="disclosure JSON file")
    ap_cmd.add_argument("--policy", help="receiver-local policy JSON (qualification, evidence_as_of, drift, etc.)")
    ap_cmd.add_argument("--upstream-bundle", dest="upstream_bundle",
                        help="local upstream training/OMS provenance bundle JSON to check training_provenance_ref")
    ap_cmd.add_argument("--profile", choices=PROFILES, default="draft-04-proposal",
                        help="appraisal profile (default: draft-04-proposal; legacy: draft-03)")
    ap_cmd.add_argument("--appraised-at", dest="appraised_at",
                        help="explicit RFC 3339 UTC timestamp for deterministic replay")
    ap_cmd.add_argument("--strict", action="store_true", help="treat transition warnings as failure")
    ap_cmd.add_argument("--json", action="store_true", help="emit JSON output")
    sub.add_parser("cross-silicon", help="offline check of an idemcore-cross-silicon-handoff/v1 receipt")
    zp = sub.add_parser("zk-poe", help="inspect a Layer-4 ZK-PoE TrustedPolicy or verify a bundle via standalone WASM")
    zp.add_argument("--mode", choices=SUPPORTED_MODES, default="single", help="proof mode (default: single)")
    zp.add_argument("--bundle", help="path to binary ZK-PoE proof bundle (omit to inspect policy only)")
    zp.add_argument("--policy", required=True, help="path to binary caller-pinned policy (IDEMPOL1, IDZKV2P1, IDEMV3PL, ZAGP, IDEMZREP, IDEMZKVP, IDEMZPOP, IDEMZUNP, ZMUP, ZPRP, or ZMVP)")
    zp.add_argument("--wasm", help="path to standalone idemcore_zk_poe_m5_wasm.wasm")
    zp.add_argument("--json", action="store_true", help="emit JSON output")
    a = ap.parse_args(argv)

    if a.cmd == "zk-poe":
        try:
            if not a.bundle:
                with open(a.policy, "rb") as fh:
                    info = parse_trusted_policy(fh.read())
                if a.json:
                    print(json.dumps({"ok": True, "policy": info}, sort_keys=True))
                else:
                    if info["magic"] == "ZAGP":
                        print(f"OK   {a.policy}: ZAGP v{info['version']} layer={info['layer']} policy_root={info['policy_root']}")
                    else:
                        print(f"OK   {a.policy}: {info['magic']} profile={info['soundness_profile']} "
                              f"min_queries={info.get('min_queries', '-')} min_pow_bits={info.get('min_pow_bits', '-')} "
                              f"root={info.get('model_weight_root', info.get('policy_root', '-'))}")
                return 0
            res = verify_zk_poe_wasm(a.mode, a.bundle, a.policy, wasm_path=a.wasm, runs=1)
        except Exception as e:
            print(f"FAIL zk-poe: {e}", file=sys.stderr)
            return 2
        if a.json:
            print(json.dumps(res, sort_keys=True))
        else:
            print(f"{'OK  ' if res['ok'] else 'FAIL'} {a.bundle}: mode={res['mode']} "
                  f"profile={res['policy']['soundness_profile']} bundle_sha256={res['bundle_sha256']}")
        return 0 if res["ok"] else 1

    if a.cmd == "appraise":
        if a.state:
            try:
                with open(a.state, encoding="utf-8") as fh:
                    state_doc = json.load(fh)
            except (OSError, ValueError) as e:
                print(f"idemcore-verify: cannot read state {a.state}: {e}", file=sys.stderr)
                return 2
            out = appraise_state(state_doc, profile=a.profile, state_shape=a.state_shape, appraised_at=a.appraised_at)
        else:
            if not a.receipt:
                print("idemcore-verify appraise: pass RECEIPT [LOG] or --state STATE.json", file=sys.stderr)
                return 2
            pol_doc = None
            if a.policy:
                try:
                    with open(a.policy, encoding="utf-8") as fh:
                        pol_doc = json.load(fh)
                except (OSError, ValueError) as e:
                    print(f"idemcore-verify: cannot read policy {a.policy}: {e}", file=sys.stderr)
                    return 2
            up_doc = None
            if a.upstream_bundle:
                try:
                    with open(a.upstream_bundle, encoding="utf-8") as fh:
                        up_doc = json.load(fh)
                except (OSError, ValueError) as e:
                    print(f"idemcore-verify: cannot read upstream bundle {a.upstream_bundle}: {e}", file=sys.stderr)
                    return 2
            out = appraise_receipt(
                a.receipt,
                a.log,
                key_path=a.key,
                trust_path=a.trust,
                disclosure_path=a.disclosure,
                policy=pol_doc,
                upstream_bundle=up_doc,
                profile=a.profile,
                appraised_at=a.appraised_at,
                strict=a.strict,
            )
        verdict = out["receiver_appraisal"]["receiver_verdict"]
        if a.json:
            print(json.dumps(out, sort_keys=True))
        else:
            rec = out["receiver_appraisal"]
            print(f"{verdict} ({rec['reason_code']}) profile={out['profile']} signed_by_issuer=false")
            if out.get("secondary_reason_codes"):
                print("  secondary: " + ", ".join(out["secondary_reason_codes"]))
        return 0 if verdict in ("ALLOW", "ALLOW_CONDITIONAL") else 1

    if a.cmd == "keys":
        try:
            with open(a.keys, encoding="utf-8") as f:
                doc = json.load(f)
        except (OSError, ValueError) as e:
            print(f"FAIL {a.keys}: {e}")
            return 1
        if isinstance(doc, dict) and "keys" in doc:
            kerrs, kwarns = check_key_set(doc)
        else:
            kerrs, kwarns, _ = check_key(doc)
        ok = not kerrs and not (a.strict and kwarns)
        if a.json:
            print(json.dumps({"file": a.keys, "ok": not kerrs, "errors": kerrs, "warnings": kwarns}))
        else:
            print(f"{'OK  ' if ok else 'FAIL'} {a.keys}")
            for e in kerrs[:20]:
                print(f"     - {e}")
            _print_warnings(kwarns)
        return 0 if ok else 1

    if a.cmd == "receipt":
        if not a.key and not a.structural_only:
            msg = ("signature not checked: pass --key PUBLIC_KEY.jwk.json to check the Ed25519 "
                   "signature, or --structural-only to check the fields and the log without the signature")
            if a.json:
                print(json.dumps({"file": a.receipt, "ok": False, "status": "FAIL", "errors": [msg],
                                  "check_codes": ["E_SIGNATURE_NOT_CHECKED"]}))
            else:
                print(f"FAIL {a.receipt}: {msg}")
            return 1
        if a.key and a.structural_only:
            print(f"FAIL {a.receipt}: --key and --structural-only cannot be used together")
            return 2
        stage = "input"
        try:
            receipt, log_text, parse_warnings = load_receipt_document(a.receipt, a.log)
            jwk = None
            if a.key:
                stage = "key"
                with open(a.key, encoding="utf-8") as f:
                    k = json.load(f)
                keys = k.get("keys", [k]) if isinstance(k, dict) else k
                jwk = _pick_key(keys, receipt)
                if jwk is None:
                    raise ValueError("the key file holds no key")
            disclosure = None
            if a.disclosure:
                stage = "disclosure"
                with open(a.disclosure, encoding="utf-8") as f:
                    disclosure = json.load(f)
        except (OSError, ValueError, RecursionError) as e:
            code = input_error_code(e)
            if stage == "key" and code in ("E_JSON_INVALID", "E_JSON_DEPTH"):
                code = "E_KEY_FILE_INVALID"
            elif stage == "disclosure" and code in ("E_JSON_INVALID", "E_JSON_DEPTH"):
                code = "E_DISCLOSURE_UNREADABLE"
            if a.json:
                print(json.dumps({"file": a.receipt, "ok": False, "status": "FAIL", "errors": [str(e)],
                                  "check_codes": [code]}))
            else:
                print(f"FAIL {a.receipt}: {e}")
            return 1
        trust = None
        if a.trust:
            trust, terr = _load_trust(a.trust)
            if terr:
                if a.json:
                    print(json.dumps({"file": a.receipt, "ok": False, "status": "FAIL", "errors": [terr],
                                      "check_codes": ["E_TRUST_FILE_INVALID"]}))
                else:
                    print(f"FAIL {a.receipt}: {terr}")
                return 1
        res = check_receipt(receipt, log_text, jwk, experimental=True, extra_warnings=parse_warnings)
        tinfo = None
        if trust is not None and isinstance(receipt, dict):
            terrs, tcodes, tinfo = check_key_trust(receipt, trust)
            if terrs:
                res.errors += terrs
                res.check_codes += tcodes
                res.ok = False
        disc = None
        if disclosure is not None and isinstance(receipt, dict):
            disc = check_disclosure(receipt, disclosure)
            if not disc["ok"]:
                res.ok = False
        ok = res.ok and not (a.strict and res.warnings)
        unverified = ok and not a.key
        if a.json:
            out = {"file": a.receipt, **dataclasses.asdict(res)}
            out["ok"] = ok
            out["signature_verified"] = res.signature == "ok"
            out["status"] = "FAIL" if not ok else ("UNVERIFIED" if unverified else "OK")
            codes = list(res.check_codes)
            if tinfo is not None:
                out["trust"] = tinfo
            if disc is not None:
                out["disclosure"] = disc
                codes += list(disc.get("check_codes", []))
            if a.strict and res.ok and res.warnings:
                codes.append("E_STRICT_WARNING")
            out["check_codes"] = codes
            print(json.dumps(out))
        else:
            label = "FAIL" if not ok else ("UNVERIFIED (signature not checked)" if unverified else "OK  ")
            print(f"{label} {a.receipt}: receipt {res.receipt_version}, log_chain {res.log_chain} "
                  f"(log CHAIN recomputed {res.chain_recomputed}), {res.positions} positions, signature {res.signature}")
            if tinfo is not None:
                print(f"     key trust: listed {'yes' if tinfo['key_trusted_for_issuer'] else 'no'}, "
                      f"trusted at issued_at {'yes' if tinfo['key_trusted_at_issued_at'] else 'no'}")
            if disc is not None:
                print(f"     disclosure {'ok' if disc['ok'] else 'failed'}: checked {', '.join(disc['checked']) or 'nothing'}")
                for e in disc["errors"][:20]:
                    print(f"     - {e}")
            for e in res.errors[:20]:
                print(f"     - {e}")
            _print_warnings(res.warnings)
        return 0 if ok else 1

    if a.cmd == "receipt-set":
        return _receipt_set(a)
    if a.cmd == "samples":
        d = a.dir or ("samples" if os.path.isdir("samples") else
                      os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "samples"))
        if not os.path.isfile(os.path.join(d, "HASHES.tsv")):
            print(f"idemcore-verify: no samples found at {os.path.abspath(d)}\n"
                  "The sample logs are not part of the pip package. Run this command inside a\n"
                  "clone of https://github.com/idemcore/idemcore-verifier or the unzipped release\n"
                  "archive, or pass --dir PATH/TO/samples.", file=sys.stderr)
            return 2
        return run_samples(d, verbose=a.verbose)

    if a.cmd == "check":
        if _unreadable(a.logs):
            return 2
        ok = True
        for p in a.logs:
            r = check_log(parse_log(p))
            _print_check(p, r, a.json)
            ok &= r.ok and not (a.strict and r.warnings)
        return 0 if ok else 1

    if a.cmd == "check-batch":
        if _unreadable(a.logs):
            return 2
        ok = True
        for p in a.logs:
            r = check_batch_log(parse_batch_log(p))
            if r.format == "legacy":
                print(f"FAIL {p}: {r.errors[0]}")
            else:
                print(f"{'OK  ' if r.ok else 'FAIL'} {p}: format v2, {r.n_streams} streams, {r.n_rows} rows "
                      f"({r.n_filler_rows} filler), CHAIN[0] {r.chain_by_stream.get(0)}, STREAMS {r.streams_digest}")
                for e in r.errors[:20]:
                    print(f"     - {e}")
            ok &= r.ok
        return 0 if ok else 1

    if a.cmd == "compare-batch":
        if _unreadable([a.reference, a.batch]):
            return 2
        ref, b = parse_log(a.reference), parse_batch_log(a.batch)
        rr, rb = check_log(ref), check_batch_log(b)
        res = compare_batch(ref, b)
        ok = rr.ok and rb.ok and res.ok
        _print_check(a.reference, rr, False)
        print(f"{'OK  ' if rb.ok else 'FAIL'} {a.batch}: {rb.n_streams} streams, {rb.n_rows} rows")
        for e in rb.errors[:20]:
            print(f"     - {e}")
        if res.error:
            print(f"  error: {res.error}")
        print(f"{'MATCH' if ok else 'DIVERGE'}: {res.matched}/{res.compared} batched rows identical to the "
              f"reference (missing in reference {res.missing_in_ref})")
        if res.first_divergence:
            print(f"  first divergence: {res.first_divergence}")
        return 0 if ok else 1

    if _unreadable([a.reference, a.candidate]):
        return 2
    ref, cand = parse_log(a.reference), parse_log(a.candidate)
    rr, rc = check_log(ref), check_log(cand)
    res = compare_logs(ref, cand, subset=a.subset)
    ok = rr.ok and rc.ok and res.ok
    if a.json:
        print(json.dumps({"ok": ok, "reference": dataclasses.asdict(rr), "candidate": dataclasses.asdict(rc),
                          "compare": dataclasses.asdict(res)}))
    else:
        _print_check(a.reference, rr, False)
        _print_check(a.candidate, rc, False)
        if res.error:
            print(f"  error: {res.error}")
        print(f"{'MATCH' if ok else 'DIVERGE'}: {res.matched}/{res.compared} positions identical "
              f"(mode {res.mode}; only-in-ref {res.only_in_ref}, only-in-cand {res.only_in_cand})")
        if res.first_divergence:
            d = res.first_divergence
            print(f"  first divergence at payload {d['pi']} position {d['j']}: fields {d['fields']}")
            print(f"    ref  (line {d['ref_line']}): {d['ref']}")
            print(f"    cand (line {d['cand_line']}): {d['cand']}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
