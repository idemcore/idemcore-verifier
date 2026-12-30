#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MATEIAM COMPANY LIMITED
"""Offline checker for Idemcore Proof-of-Training public receipts.

Bundle verification uses the standard library only. Python 3.9 or newer.
Training API signature verification additionally requires the cryptography package.

    python3 verify_pot_receipts.py [bundle_dir]
    python3 verify_pot_receipts.py --receipt receipt.json [--artifact model.safetensors] [--keys URL_OR_PATH]
    python3 verify_pot_receipts.py --compare receipt-a.json receipt-b.json

Exit status 0 means every check passed.
"""
import argparse
import base64
import binascii
import copy
import hashlib
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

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


_CUSTOMER_DISPATCH = ("--receipt", "--artifact", "--keys", "--compare", "--no-sig", "--help", "-h")


def main(argv):
    if any(a.split("=", 1)[0] in _CUSTOMER_DISPATCH for a in argv[1:]):
        return customer_main(argv[1:])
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


# ------------------------------------------------------------------ Training API customer receipts

DEFAULT_KEYS_URL = "https://api.idemcore.net/v1/keys"
CHUNK_SIZE = 1024 * 1024
MAX_SAFE_INTEGER = 2 ** 53 - 1
STATE_FIELD = re.compile(r"step([0-9]+)_(optimizer_state_sha256|resume_state_sha256)")


def _api_string(s):
    # Escape UTF-16 code units exactly as the API does.
    units = s.encode("utf-16-be", "surrogatepass")
    out = ['"']
    escapes = {8: "\\b", 9: "\\t", 10: "\\n", 12: "\\f", 13: "\\r", 34: '\\"', 92: "\\\\"}
    for i in range(0, len(units), 2):
        c = (units[i] << 8) | units[i + 1]
        if c in escapes:
            out.append(escapes[c])
        elif c < 0x20 or c > 0x7E:
            out.append("\\u%04x" % c)
        else:
            out.append(chr(c))
    out.append('"')
    return "".join(out)


def api_canonical(v):
    """Canonical JSON used by api.idemcore.net for Training API receipts."""
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        return _api_string(v)
    if type(v) in (int, float):
        if (type(v) is float and not v.is_integer()) or abs(v) > MAX_SAFE_INTEGER:
            raise ValueError("only safe integers are allowed in receipt numbers")
        return str(int(v))
    if isinstance(v, list):
        return "[" + ",".join(api_canonical(x) for x in v) + "]"
    if isinstance(v, dict):
        for k in v:
            if not isinstance(k, str):
                raise ValueError("object keys must be strings")
        keys = sorted(v, key=lambda k: k.encode("utf-16-be", "surrogatepass"))
        return "{" + ",".join(_api_string(k) + ":" + api_canonical(v[k]) for k in keys) + "}"
    raise ValueError("unsupported value type: " + type(v).__name__)


def api_canonical_bytes(v):
    return api_canonical(v).encode("ascii")


def api_receipt_digest(r):
    body = {k: v for k, v in r.items() if k != "receipt_sha256"}
    return sha(b"idemcore-pot-public-receipt/v1\n" + api_canonical_bytes(body))


def _is_hex(v):
    return isinstance(v, str) and HEX.fullmatch(v) is not None


def _require(cond, message):
    if not cond:
        raise ValueError(message)


def _reject_constant(name):
    raise ValueError("invalid JSON constant: " + name)


def parse_customer_json(raw):
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dupes, parse_constant=_reject_constant)


def _customer_error(e):
    s = str(e)
    return "".join(c if 32 <= ord(c) < 127 else ascii(c)[1:-1] for c in s)


def _say(text=""):
    print(_customer_error(text))


def load_customer_receipt(path):
    with open(path, "rb") as f:
        doc = parse_customer_json(f.read())
    _require(isinstance(doc, dict), "receipt JSON must be an object")
    if doc.get("object") == "training.receipt" or ("receipt" in doc and "format" not in doc):
        _require(doc.get("object") == "training.receipt", "unsupported receipt envelope")
        r = doc.get("receipt")
        _require(isinstance(r, dict), "envelope is missing the receipt object")
        if "job_id" in doc:
            _require(doc["job_id"] == r.get("id"), "envelope job_id does not match receipt id")
        return r, doc.get("signature"), True
    return doc, None, False


def _put(fields, name, value):
    _require(_is_hex(value), "%s is not a lowercase SHA-256 digest" % name)
    if name in fields and fields[name] != value:
        raise ValueError("conflicting values for " + name)
    fields[name] = value


def _is_training_api(r):
    runs = r.get("runs")
    if isinstance(runs, list) and any(isinstance(x, dict) and x.get("run") == "training-api" for x in runs):
        return True
    trees = r.get("trees")
    return isinstance(trees, dict) and "step_merkle_root" in trees


def customer_fields(r):
    """Extract comparable digests from nested public receipts or flat receipts."""
    fields = {}
    output = {}

    def collect(obj):
        for name in ("dataset_sha256", "dataset_merkle_root"):
            if name in obj:
                _put(fields, name, obj[name])
        for name, value in obj.items():
            if STATE_FIELD.fullmatch(name):
                _put(fields, name, value)
        for name in ("output_sha256", "artifact_sha256"):
            if name in obj:
                _put(output, "output_sha256", obj[name])

    collect(r)
    commitments = r.get("commitments", {})
    _require(isinstance(commitments, dict), "commitments must be an object")
    collect(commitments)

    runs = r.get("runs", [])
    _require(isinstance(runs, list), "runs must be a list")
    for run in runs:
        _require(isinstance(run, dict), "run must be an object")
        d = run.get("digests")
        _require(isinstance(d, dict), "run digests must be an object")
        for name, value in d.items():
            _require(_is_hex(value), "bad digest " + name)
        collect(d)
        if _is_training_api(r):
            final = {"deterministic-lora": "adapter_sha256", "full-parameter-training": "model_sha256"}.get(r.get("workload"))
            _require(final is not None, "unsupported Training API workload")
            _require(final in d, "missing " + final)
            other = "model_sha256" if final == "adapter_sha256" else "adapter_sha256"
            _require(other not in d, "ambiguous artifact digest")
            _put(output, "output_sha256", d[final])
        else:
            # Published research receipts name the final output by its step.
            candidates = []
            for name, value in d.items():
                m = re.fullmatch(r"step([0-9]+)_(?:model|adapter)_sha256", name)
                m2 = re.fullmatch(r"(?:model|adapter)_step([0-9]+)_sha256", name)
                m = m or m2
                if m:
                    candidates.append((int(m.group(1)), value))
            if candidates:
                _put(output, "output_sha256", max(candidates, key=lambda x: x[0])[1])
            else:
                for name in ("adapter_sha256", "model_sha256"):
                    if name in d:
                        _put(output, "output_sha256", d[name])
    fields.update(output)
    return fields


def check_customer_receipt(r):
    errs = []
    try:
        _require(isinstance(r, dict), "receipt must be an object")
        if r.get("format") != FORMAT:
            errs.append("unknown format")
        computed = api_receipt_digest(r)
        if not _is_hex(r.get("receipt_sha256")) or computed != r.get("receipt_sha256"):
            errs.append("receipt_sha256 mismatch")
        if r.get("verdict") != "PASS":
            errs.append("verdict is not PASS")

        api = _is_training_api(r)
        flat = "runs" not in r
        if api:
            for name in ("id", "date", "workload"):
                if not isinstance(r.get(name), str) or not r.get(name):
                    errs.append("missing or invalid " + name)
            model = r.get("model")
            _require(isinstance(model, dict), "missing or invalid model")
            if not isinstance(model.get("name"), str) or not model["name"]:
                errs.append("missing or invalid model.name")
            if model.get("kind") == "mixture-of-experts":
                for name in ("total_params", "active_params"):
                    if not isinstance(model.get(name), str) or not model[name]:
                        errs.append("missing or invalid model." + name)
            for name in ("commitments", "hyperparameters", "trees", "results"):
                _require(isinstance(r.get(name), dict), "missing or invalid " + name)
            for name in ("dataset_sha256", "dataset_merkle_root"):
                if not _is_hex(r["commitments"].get(name)):
                    errs.append("missing or invalid commitments." + name)
            results = r["results"]
            n = results.get("steps")
            _require(type(n) is int and n > 0, "missing or invalid results.steps")
            hp = r["hyperparameters"]
            if "steps" in hp and hp["steps"] != n:
                errs.append("hyperparameters.steps does not match results.steps")
            tree = r["trees"].get("step_merkle_root")
            _require(isinstance(tree, dict), "missing trees.step_merkle_root")
            _require(type(tree.get("count")) is int and tree["count"] == n, "step count mismatch")

        for name, d in (r.get("commitments") or {}).items():
            if not _is_hex(d):
                errs.append("bad digest commitments." + name)

        fields = customer_fields(r)
        for name in ("dataset_merkle_root", "output_sha256"):
            if name not in fields:
                errs.append("missing " + name)
        for suffix in ("_optimizer_state_sha256", "_resume_state_sha256"):
            if not any(STATE_FIELD.fullmatch(k) and k.endswith(suffix) for k in fields):
                errs.append("missing stepN" + suffix)

        if not flat:
            runs = r["runs"]
            _require(isinstance(runs, list) and len(runs) > 0, "no runs")
            ref = runs[0]["digests"]
            comparison = r.get("comparison")
            if comparison not in ("identical", "single-device"):
                errs.append("unknown comparison")
            if comparison == "identical" and len({run["chip"] for run in runs}) < 2:
                errs.append("comparison needs two chips")
            for run in runs:
                d = run["digests"]
                if (api or comparison == "identical") and d != ref:
                    errs.append("run differs: " + str(run.get("run")))
                if api:
                    for suffix in ("optimizer_state_sha256", "resume_state_sha256"):
                        name = "step%d_%s" % (n, suffix)
                        if name not in d:
                            errs.append("missing " + name)
                    leaves = r["trees"]["step_merkle_root"].get("leaves")
                    _require(isinstance(leaves, list) and len(leaves) > 0, "missing step Merkle leaves")
                    if leaves[-1] != fields.get("output_sha256"):
                        errs.append("final step digest does not match output digest")
            trees = r.get("trees", {})
            _require(isinstance(trees, dict), "trees must be an object")
            for name, tree in trees.items():
                leaves = tree["leaves"]
                _require(isinstance(leaves, list), "tree leaves must be a list")
                if len(leaves) != tree["count"]:
                    errs.append("leaf count mismatch " + name)
                if any(not _is_hex(x) for x in leaves):
                    errs.append("bad leaf in " + name)
                elif merkle_root(leaves) != ref.get(name):
                    errs.append("merkle root mismatch " + name)
            for name, parts in r.get("joined", {}).items():
                if sha("".join(parts).encode("ascii")) != r["commitments"].get(name):
                    errs.append("joined digest mismatch " + name)
            for name, seq in r.get("sequences", {}).items():
                if not seq or seq[-1] != ref.get(name):
                    errs.append("sequence end mismatch " + name)
            if "handoff" in r:
                h = r["handoff"]
                if h["step500_before_transfer"] != h["step500_after_load"]:
                    errs.append("handoff state changed in transfer")
                for name, d in h["step500_after_load"].items():
                    if ref.get("step500_" + name) != d:
                        errs.append("handoff state mismatch " + name)
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, RecursionError, OverflowError) as e:
        errs.append("malformed receipt: %s" % e)
    return errs


def file_sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _decode_b64u(value, size, label):
    _require(isinstance(value, str) and re.fullmatch(r"[A-Za-z0-9_-]+", value) is not None,
             "invalid base64url " + label)
    try:
        raw = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))
    except (ValueError, binascii.Error):
        raise ValueError("invalid base64url " + label)
    encoded = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    _require(len(raw) == size and encoded == value, "invalid " + label)
    return raw


def load_public_keys(source):
    parsed = urlsplit(source)
    if parsed.scheme and ("://" in source or parsed.scheme.lower() in ("http", "https", "file", "ftp")):
        _require(parsed.scheme == "https", "public key URLs must use HTTPS")
        _require(bool(parsed.hostname) and parsed.username is None and parsed.password is None,
                 "invalid public key URL")

        class NoRedirect(HTTPRedirectHandler):
            def redirect_request(self, req, fp, code, msg, headers, newurl):
                return None

        headers = {"Accept": "application/json", "User-Agent": "idemcore-verifier-pot"}
        # Never send an API credential to any origin other than the official API.
        if (parsed.hostname == "api.idemcore.net" and parsed.port in (None, 443)
                and parsed.path == "/v1/keys"):
            token = os.environ.get("IDEMCORE_API_KEY")
            if token:
                headers["Authorization"] = "Bearer " + token
        req = Request(source, headers=headers, method="GET")
        try:
            with build_opener(NoRedirect()).open(req, timeout=20) as resp:
                raw = resp.read(2 * 1024 * 1024 + 1)
        except HTTPError as e:
            if e.code in (401, 403):
                raise ValueError("public keys request returned HTTP %d; set IDEMCORE_API_KEY to your API key "
                                 "or pass a saved key set with --keys keys.json" % e.code)
            raise ValueError("public keys request returned HTTP %d" % e.code)
        except (URLError, OSError) as e:
            raise ValueError("cannot fetch public keys: %s" % e)
        _require(len(raw) <= 2 * 1024 * 1024, "public key response is too large")
    else:
        with open(source, "rb") as f:
            raw = f.read()
    doc = parse_customer_json(raw)
    _require(isinstance(doc, dict) and isinstance(doc.get("keys"), list), "public keys JSON must contain a keys array")
    return doc


def verify_customer_signature(r, signature, keys_doc):
    _require(isinstance(signature, dict), "missing or invalid signature block")
    _require(signature.get("alg") == "Ed25519", "unsupported signature algorithm")
    key_id = signature.get("key_id")
    _require(isinstance(key_id, str) and bool(key_id), "missing signature.key_id")
    sig = _decode_b64u(signature.get("value"), 64, "Ed25519 signature")
    matches = [k for k in keys_doc["keys"] if isinstance(k, dict) and k.get("kid") == key_id]
    _require(len(matches) != 0, "public key not found for " + key_id)
    _require(len(matches) == 1, "multiple public keys found for " + key_id)
    key = matches[0]
    _require(key.get("kty") == "OKP" and key.get("crv") == "Ed25519", "public key is not an Ed25519 JWK")
    _require("alg" not in key or key["alg"] == "Ed25519", "public key algorithm is not Ed25519")
    if "use" in key:
        _require(key["use"] == "sig", "public key is not a signing key")
    raw_key = _decode_b64u(key.get("x"), 32, "Ed25519 public key")
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError:
        raise ValueError("Ed25519 verification requires the 'cryptography' package. Install it with: "
                         "python3 -m pip install 'cryptography>=41' "
                         "(or use --no-sig for an integrity-only check)")
    try:
        Ed25519PublicKey.from_public_bytes(raw_key).verify(sig, api_canonical_bytes(r))
    except InvalidSignature:
        raise ValueError("Ed25519 signature mismatch")
    return key_id


def _verify_customer_file(path, args, cache):
    """Print verification lines and return the receipt, or None if it cannot be loaded."""
    ok = True

    def line(passed, label):
        nonlocal ok
        if not passed:
            ok = False
        _say(("PASS " if passed else "FAIL ") + label)

    try:
        r, signature, wrapped = load_customer_receipt(path)
    except (OSError, ValueError, RecursionError) as e:
        line(False, "cannot read receipt %s: %s" % (path, e))
        return None, False

    errs = check_customer_receipt(r)
    if errs:
        for e in errs:
            line(False, e)
    else:
        line(True, "required fields, receipt_sha256 and Merkle data")
        _say("receipt_sha256 " + r["receipt_sha256"])

    if args.no_sig:
        _say("SKIPPED signature (--no-sig); issuer authenticity was not checked")
    elif wrapped or signature is not None:
        try:
            source = args.keys if args.keys is not None else DEFAULT_KEYS_URL
            _require(isinstance(signature, dict), "missing or invalid signature block")
            if source not in cache:
                try:
                    cache[source] = (load_public_keys(source), None)
                except (OSError, ValueError, RecursionError) as e:
                    cache[source] = (None, e)
            keys_doc, error = cache[source]
            if error is not None:
                raise ValueError(str(error))
            key_id = verify_customer_signature(r, signature, keys_doc)
            line(True, "Ed25519 signature (%s)" % key_id)
        except (OSError, ValueError, TypeError, KeyError, RecursionError) as e:
            line(False, "signature: %s" % e)
    else:
        if args.keys is not None:
            line(False, "signature: raw public receipt has no signature; use the default wrapped receipt response")
        else:
            _say("SKIPPED signature (raw public receipt is unsigned); integrity only, issuer authenticity was not checked")
    return r, ok


def _comparison_names(a, b):
    def order(name):
        if name == "dataset_sha256":
            return (0, 0, 0, name)
        if name == "dataset_merkle_root":
            return (1, 0, 0, name)
        m = STATE_FIELD.fullmatch(name)
        if m:
            return (2, int(m.group(1)), 0 if m.group(2) == "optimizer_state_sha256" else 1, name)
        return (3, 0, 0, name)

    names = set()
    for fields in (a, b):
        for name in fields:
            if name in ("dataset_merkle_root", "output_sha256") or STATE_FIELD.fullmatch(name):
                names.add(name)
    names.update(("dataset_merkle_root", "output_sha256"))
    # Also compare the exact uploaded-file digest when both receipts record it.
    if "dataset_sha256" in a and "dataset_sha256" in b:
        names.add("dataset_sha256")
    return sorted(names, key=order)


def customer_main(argv):
    p = argparse.ArgumentParser(
        prog="verify_pot_receipts.py",
        description="Verify Idemcore Proof-of-Training receipts. With no arguments, verify the bundled Zenodo evidence.",
        allow_abbrev=False)
    modes = p.add_mutually_exclusive_group(required=True)
    modes.add_argument("--receipt", metavar="PATH", help="Training API receipt JSON (wrapped response or ?format=public)")
    modes.add_argument("--compare", nargs=2, metavar=("RECEIPT_A", "RECEIPT_B"),
                       help="compare two training receipts for exact bit-identical results")
    p.add_argument("--artifact", metavar="PATH", help="downloaded model or adapter file to check against the receipt")
    p.add_argument("--keys", metavar="URL_OR_PATH", help="public keys URL or saved JSON (default: %s)" % DEFAULT_KEYS_URL)
    p.add_argument("--no-sig", action="store_true", help="skip signature verification (integrity-only check)")
    args = p.parse_args(argv)
    if args.artifact is not None and args.receipt is None:
        p.error("--artifact requires --receipt")
    if args.keys is not None and args.no_sig:
        p.error("--keys cannot be combined with --no-sig")

    cache = {}
    if args.receipt is not None:
        r, ok = _verify_customer_file(args.receipt, args, cache)
        if args.artifact is not None:
            try:
                _require(r is not None, "no receipt available")
                expected = customer_fields(r).get("output_sha256")
                _require(_is_hex(expected), "receipt has no valid output digest")
                actual = file_sha256(args.artifact)
                if actual == expected:
                    _say("PASS artifact sha256 " + actual)
                else:
                    ok = False
                    _say("FAIL artifact sha256 mismatch: expected %s, got %s" % (expected, actual))
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as e:
                ok = False
                _say("FAIL artifact: %s" % e)
        _say("RESULT: " + ("PASS" if ok else "FAIL"))
        return 0 if ok else 1

    receipts = []
    ok = True
    for label, path in zip(("A", "B"), args.compare):
        _say("Receipt %s: %s" % (label, path))
        r, valid = _verify_customer_file(path, args, cache)
        ok = valid and ok
        try:
            receipts.append(customer_fields(r) if r is not None else {})
        except (ValueError, TypeError, KeyError, AttributeError):
            ok = False
            receipts.append({})
    a, b = receipts
    names = _comparison_names(a, b)
    width = max([len("field")] + [len(n) for n in names])
    _say("%-*s  %-6s  %-64s  %-64s" % (width, "field", "status", "A", "B"))
    matches = True
    for name in names:
        x, y = a.get(name), b.get(name)
        same = _is_hex(x) and _is_hex(y) and x == y
        matches = matches and same
        _say("%-*s  %-6s  %-64s  %-64s" % (width, name, "PASS" if same else "FAIL", x or "(missing)", y or "(missing)"))
    for suffix in ("_optimizer_state_sha256", "_resume_state_sha256"):
        if not any(STATE_FIELD.fullmatch(n) and n.endswith(suffix) for n in names):
            _say("FAIL missing stepN" + suffix)
            matches = False
    ok = ok and matches
    if ok:
        _say("0-ULP comparison: all compared digests are identical")
    _say("RESULT: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
