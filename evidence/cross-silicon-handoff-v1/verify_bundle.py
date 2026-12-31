#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MATEIAM COMPANY LIMITED
"""Check the complete cross-silicon handoff evidence bundle offline.

    python3 evidence/cross-silicon-handoff-v1/verify_bundle.py [bundle_dir]
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path, PurePosixPath

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT))
from idemcore_verify import cross_silicon as c

LIVE_ID = "trjob_224ef1b8dee02d91e2b13f2f"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def safe_path(base, name):
    require(isinstance(name, str) and name != "", "invalid manifest path")
    p = PurePosixPath(name)
    require(not p.is_absolute() and ".." not in p.parts and "\\" not in name,
            "unsafe manifest path: " + name)
    target = base.joinpath(*p.parts)
    require(target.resolve().is_relative_to(base.resolve()) if hasattr(Path, "is_relative_to")
            else str(target.resolve()).startswith(str(base.resolve()) + "/"),
            "unsafe manifest path: " + name)
    require(not target.is_symlink(), "symbolic links are not allowed: " + name)
    return target


def load_pot():
    path = ROOT / "proof-of-training" / "verify_pot_receipts.py"
    spec = importlib.util.spec_from_file_location("idemcore_pot_for_cross_silicon", str(path))
    require(spec is not None and spec.loader is not None, "cannot load training receipt verifier")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_json(path):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError("duplicate key: " + k)
            out[k] = v
        return out
    return json.loads(path.read_bytes().decode("utf-8"), object_pairs_hook=pairs)


def check_live(receipt, summary, pot):
    errors = pot.check_receipt(receipt)
    require(not errors, "live training receipt: " + "; ".join(errors))
    require(summary.get("format") == "idemcore-cross-silicon-live-summary/v1", "unknown live summary format")
    require(summary.get("provenance") == "RECORDED_LIVE_RUN", "live summary provenance is missing")
    require(receipt["id"] == summary["job_id"], "live job identifiers differ")
    require(receipt["receipt_sha256"] == summary["public_receipt_sha256"], "live receipt digest differs")
    require(receipt["model"] == summary["model"], "live model descriptions differ")
    require(receipt["results"]["steps"] == summary["steps"], "live step counts differ")
    require(len(receipt["runs"]) == 1, "expected one live training receipt run")
    run = receipt["runs"][0]["digests"]
    require(run["adapter_sha256"] == summary["final_adapter_sha256"], "live adapter digest differs")
    ref = summary["continuous_reference"]
    require(ref["final_adapter_sha256"] == summary["final_adapter_sha256"],
            "reported continuous reference adapter differs")
    require(ref["dataset_sha256"] == receipt["commitments"]["dataset_sha256"], "reference dataset differs")
    require(ref["steps"] == summary["steps"], "reference step count differs")
    segs = summary["hardware_segments"]
    require(isinstance(segs, list) and len(segs) > 0, "live hardware segments are missing")
    position = 0
    for s in segs:
        require(type(s["start_step"]) is int and type(s["end_step"]) is int, "invalid live step")
        require(s["start_step"] == position and s["end_step"] > position, "live hardware segments are not contiguous")
        position = s["end_step"]
    require(position == summary["steps"], "live hardware segments do not reach the final step")
    boundaries = summary["handoff_boundaries"]
    require([b["step"] for b in boundaries] == [s["end_step"] for s in segs[:-1]],
            "live handoff boundaries differ from hardware segments")
    for b in boundaries:
        require(isinstance(b["resume_state_sha256"], str) and c.HEX.fullmatch(b["resume_state_sha256"]),
                "invalid live boundary digest")


def run(base, out=print):
    base = Path(base)
    counts = {"PASS": 0, "FAIL": 0, "SKIP": 0}

    def check(name, fn):
        try:
            fn()
        except (ValueError, OSError, KeyError, TypeError, IndexError, AttributeError) as e:
            counts["FAIL"] += 1
            code = e.code + ": " if isinstance(e, c.VerificationError) else ""
            out("FAIL %s: %s%s" % (name, code, e))
            return False
        counts["PASS"] += 1
        out("PASS " + name)
        return True

    def checksums():
        listed = {}
        for line in (base / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            require(len(line) > 66 and line[64:66] == "  ", "malformed SHA256SUMS.txt line")
            digest, name = line[:64], line[66:]
            require(c.HEX.fullmatch(digest) is not None, "malformed checksum")
            require(name not in listed, "duplicate checksum entry: " + name)
            listed[name] = digest
            target = safe_path(base, name)
            require(hashlib.sha256(target.read_bytes()).hexdigest() == digest, "file checksum mismatch: " + name)
        actual = set()
        for p in base.rglob("*"):
            if "__pycache__" in p.parts or p.suffix == ".pyc":
                continue
            require(not p.is_symlink(), "symbolic links are not allowed in the bundle")
            if p.is_file():
                rel = p.relative_to(base).as_posix()
                if rel != "SHA256SUMS.txt":
                    actual.add(rel)
        require(actual == set(listed), "bundle files differ from SHA256SUMS.txt")

    if not check("bundle file checksums", checksums):
        out("RESULT: FAIL")
        return 1

    try:
        man = read_json(base / "vectors/manifest.json")
        require(man["format"] == "idemcore-cross-silicon-test-vectors/v1", "unknown vector manifest")
        require(man["provenance"] == "SYNTHETIC", "vector manifest must identify synthetic data")
        vectors = man["vectors"]
        require(isinstance(vectors, list) and vectors, "vector list is empty")
        key = bytes.fromhex(man["test_public_key"])
        expected_negative = {"NV-%d" % i for i in range(1, 7)}
        actual_negative = {v["expected"] for v in vectors if v["kind"] == "negative"}
        require(actual_negative == expected_negative, "bundle must contain NV-1 through NV-6")
        require(any(v["kind"] == "positive" for v in vectors), "bundle has no positive vector")
        crypto = c.crypto_available()

        for v in vectors:
            name = v["file"]
            signed = bool(v.get("signed", False))
            if signed and not crypto:
                counts["SKIP"] += 1
                out("SKIP %s: Ed25519 check needs cryptography or PyNaCl" % name)
                continue

            def vector_check(v=v, signed=signed):
                raw = safe_path(base, v["file"]).read_bytes()
                pk = key if signed else None
                if v["kind"] == "positive":
                    require(v["expected"] == "PASS", "invalid expected result")
                    c.verify_bytes(raw, public_key=pk, require_signature=signed)
                    return
                require(v["kind"] == "negative", "unknown vector kind")
                try:
                    c.verify_bytes(raw, public_key=pk, require_signature=signed)
                except c.VerificationError as e:
                    require(e.code == v["expected"],
                            "expected %s, got %s (%s)" % (v["expected"], e.code, e.message))
                    return
                raise ValueError("invalid vector was accepted; expected " + v["expected"])

            label = ("synthetic positive " if v["kind"] == "positive"
                     else "synthetic negative (expected %s) " % v["expected"]) + name
            check(label, vector_check)

        def combined():
            steps = c.parse_canonical((base / "vectors/synthetic-steps.json").read_bytes())
            c.verify_bytes((base / "vectors/positive-four-vendor.json").read_bytes(),
                           references=[(base / "vectors/positive-continuous-reference.json").read_bytes()],
                           steps=steps)
        check("synthetic four-vendor vector: per-step chain and continuous reference", combined)

        def live():
            receipt = read_json(base / ("live/%s.receipt.json" % LIVE_ID))
            summary = read_json(base / ("live/%s.handoff-summary.json" % LIVE_ID))
            check_live(receipt, summary, load_pot())
        check("live training receipt " + LIVE_ID + " and accompanying handoff summary", live)
    except (ValueError, OSError, KeyError, TypeError, IndexError, AttributeError) as e:
        counts["FAIL"] += 1
        out("FAIL bundle: %s" % e)

    out("%d passed, %d failed, %d skipped" % (counts["PASS"], counts["FAIL"], counts["SKIP"]))
    out("Note: synthetic vectors test the specification only. Live hardware history and the continuous-run comparison "
        "are accompanying author records; offline checks do not re-execute training.")
    out("RESULT: " + ("FAIL" if counts["FAIL"] else "PASS"))
    return 1 if counts["FAIL"] else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("bundle", nargs="?", default=str(HERE))
    a = ap.parse_args(argv)
    return run(Path(a.bundle))


if __name__ == "__main__":
    sys.exit(main())
