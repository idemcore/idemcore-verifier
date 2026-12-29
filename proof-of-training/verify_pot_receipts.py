#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MATEIAM COMPANY LIMITED
"""Offline checker for Idemcore Proof-of-Training public receipts.

Standard library only. Python 3.9 or newer.

    python3 verify_pot_receipts.py [bundle_dir]

Exit status 0 means every check passed.
"""
import copy
import hashlib
import json
import os
import re
import sys

FORMAT = "idemcore-pot-public-receipt/v1"
HEX = re.compile(r"^[0-9a-f]{64}$")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _check_types(v):
    if isinstance(v, dict):
        for k, x in v.items():
            _check_types(k)
            _check_types(x)
    elif isinstance(v, list):
        for x in v:
            _check_types(x)
    elif isinstance(v, str):
        if not v.isascii():
            raise ValueError("non-ASCII text")
    elif isinstance(v, bool) or type(v) is int:
        pass
    else:
        raise ValueError("unsupported value type: " + type(v).__name__)


def canonical(obj):
    _check_types(obj)
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def receipt_digest(receipt):
    body = {k: v for k, v in receipt.items() if k != "receipt_sha256"}
    return sha(b"idemcore-pot-public-receipt/v1\n" + canonical(body))


def merkle_root(leaves):
    if not leaves:
        raise ValueError("empty tree")
    for leaf in leaves:
        if not isinstance(leaf, str) or not HEX.match(leaf):
            raise ValueError("bad leaf")
    level = [bytes.fromhex(x) for x in leaves]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def _no_dupes(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate key " + k)
        out[k] = v
    return out


def parse(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dupes)


def check_receipt(r):
    """Return a list of problems; an empty list means the receipt is valid."""
    errs = []
    try:
        if r.get("format") != FORMAT:
            errs.append("unknown format")
        if receipt_digest(r) != r.get("receipt_sha256"):
            errs.append("receipt_sha256 mismatch")
        for name, d in r["commitments"].items():
            if not HEX.match(d):
                errs.append("bad digest " + name)
        runs = r["runs"]
        if not runs:
            errs.append("no runs")
        ref = runs[0]["digests"]
        for run in runs:
            for name, d in run["digests"].items():
                if not HEX.match(d):
                    errs.append("bad digest " + name)
            if r["comparison"] == "identical" and run["digests"] != ref:
                errs.append("run differs: " + run["run"])
        if r["comparison"] not in ("identical", "single-device"):
            errs.append("unknown comparison")
        if r["comparison"] == "identical" and len({run["chip"] for run in runs}) < 2:
            errs.append("comparison needs two chips")
        for name, tree in r.get("trees", {}).items():
            if len(tree["leaves"]) != tree["count"]:
                errs.append("leaf count mismatch " + name)
            if merkle_root(tree["leaves"]) != ref.get(name):
                errs.append("merkle root mismatch " + name)
        for name, parts in r.get("joined", {}).items():
            if sha("".join(parts).encode("ascii")) != r["commitments"].get(name):
                errs.append("joined digest mismatch " + name)
        for name, seq in r.get("sequences", {}).items():
            if seq[-1] != ref.get(name):
                errs.append("sequence end mismatch " + name)
        if "handoff" in r:
            h = r["handoff"]
            if h["step500_before_transfer"] != h["step500_after_load"]:
                errs.append("handoff state changed in transfer")
            for name, d in h["step500_after_load"].items():
                if ref.get("step500_" + name) != d:
                    errs.append("handoff state mismatch " + name)
        if r["verdict"] != "PASS":
            errs.append("verdict is not PASS")
    except (KeyError, TypeError, ValueError, IndexError, AttributeError) as e:
        errs.append("malformed receipt: %s" % e)
    return errs


def check_file(raw, expected):
    if sha(raw) != expected:
        return ["file digest mismatch"]
    try:
        return check_receipt(parse(raw))
    except ValueError as e:
        return ["unreadable receipt: %s" % e]


def tamper_demo(raw, expected):
    """Change one byte in several places; every change must be rejected."""
    pos = raw.index(b'"verdict"') + 12
    t = bytearray(raw)
    t[pos] ^= 0x01
    if not check_file(bytes(t), expected):
        return False
    r = parse(raw)
    key = sorted(r["runs"][0]["digests"])[0]
    d = r["runs"][0]["digests"][key]
    flipped = ("0" if d[0] != "0" else "1") + d[1:]
    t2 = copy.deepcopy(r)
    t2["runs"][0]["digests"][key] = flipped
    if not check_receipt(t2):
        return False
    for name in r.get("trees", {}):
        t3 = copy.deepcopy(r)
        leaf = t3["trees"][name]["leaves"][0]
        t3["trees"][name]["leaves"][0] = ("0" if leaf[0] != "0" else "1") + leaf[1:]
        t3["receipt_sha256"] = receipt_digest(t3)
        if not check_receipt(t3):
            return False
    return True


def main(argv):
    base = argv[1] if len(argv) > 1 else os.path.dirname(os.path.abspath(__file__))
    try:
        with open(os.path.join(base, "manifest.json"), "rb") as f:
            man = parse(f.read())
        entries = man["receipts"]
        on_disk = sorted(n for n in os.listdir(os.path.join(base, "receipts")))
    except (OSError, ValueError, KeyError) as e:
        print("FAIL: cannot read bundle: %s" % e)
        return 1
    bad = 0
    if sorted(e["file"] for e in entries) != on_disk or not entries:
        print("FAIL: receipt files do not match the manifest")
        return 1
    digests, trees = [], 0
    for e in entries:
        with open(os.path.join(base, "receipts", e["file"]), "rb") as f:
            raw = f.read()
        errs = check_file(raw, e["file_sha256"])
        if not errs:
            r = parse(raw)
            if r["receipt_sha256"] != e["receipt_sha256"]:
                errs.append("manifest digest mismatch")
            elif not tamper_demo(raw, e["file_sha256"]):
                errs.append("tamper test not detected")
            trees += len(r.get("trees", {}))
        digests.append(e["receipt_sha256"])
        if errs:
            bad += 1
            print("FAIL %s: %s" % (e["file"], "; ".join(errs)))
        else:
            print("PASS %s %s (tamper rejected)" % (e["file"], e["receipt_sha256"]))
    try:
        root = merkle_root(digests)
    except ValueError:
        root = None
    if root != man.get("bundle_merkle_root"):
        bad += 1
        print("FAIL: bundle_merkle_root mismatch")
    print("%d/%d receipts valid, %d Merkle roots recomputed" % (len(entries) - min(bad, len(entries)), len(entries), trees))
    print("bundle_merkle_root %s" % root)
    print("RESULT: " + ("FAIL" if bad else "PASS"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
