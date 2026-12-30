#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 MATEIAM COMPANY LIMITED
"""Tests for Zenodo bundle and Training API receipt verification.

    python3 -m unittest discover -s proof-of-training -p 'test_*.py' -v
"""
import base64
import builtins
import contextlib
import copy
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "verify_pot_receipts.py"
sys.path.insert(0, str(HERE))
import verify_pot_receipts as v

try:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False


def sha(data):
    return hashlib.sha256(data).hexdigest()


def b64u(data):
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def encoded(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def seal(r):
    body = {k: x for k, x in r.items() if k != "receipt_sha256"}
    r["receipt_sha256"] = sha(b"idemcore-pot-public-receipt/v1\n" + encoded(body))
    return r


def tree_root(leaves):
    level = [bytes.fromhex(x) for x in leaves]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


class BundleTests(unittest.TestCase):
    def test_default_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("12/12 receipts valid, 7 Merkle roots recomputed", p.stdout)
        self.assertIn("bundle_merkle_root 92798790dbeae0055fd80f5c9e4be8a64ff8f2431936742b760f3573f0566b5b", p.stdout)
        self.assertEqual(sum(line.startswith("PASS ") for line in p.stdout.splitlines()), 12)
        self.assertTrue(p.stdout.endswith("RESULT: PASS\n"))

    def test_explicit_bundle_directory(self):
        p = subprocess.run([sys.executable, str(SCRIPT), str(HERE)], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("12/12 receipts valid", p.stdout)


class CustomerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        self.artifact_data = b"test model artifact\n" * 3 + os.urandom(v.CHUNK_SIZE + 17)
        self.artifact = self.dir / "model.safetensors"
        self.artifact.write_bytes(self.artifact_data)
        self.receipt = self.make_receipt()
        if HAVE_CRYPTO:
            self.private = Ed25519PrivateKey.generate()
            raw = self.private.public_key().public_bytes(
                encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw)
            self.kid = "ed25519:" + hashlib.sha256(raw).digest()[:8].hex()
            self.keys_doc = {"keys": [{"kty": "OKP", "crv": "Ed25519", "x": b64u(raw), "kid": self.kid}]}
            self.keys = self.save("keys.json", self.keys_doc)

    def make_receipt(self, workload="deterministic-lora", job="trjob_test_a"):
        leaves = [sha(b"step 1"), sha(b"step 2"), sha(self.artifact_data)]
        final = "adapter_sha256" if workload == "deterministic-lora" else "model_sha256"
        return seal({
            "format": "idemcore-pot-public-receipt/v1",
            "id": job,
            "date": "2026-12-30",
            "workload": workload,
            "comparison": "single-device",
            "model": {"kind": "dense", "name": "Qwen3-0.6B"},
            "commitments": {
                "dataset_sha256": sha(b"dataset"),
                "dataset_merkle_root": sha(b"dataset root"),
            },
            "hyperparameters": {"steps": 3, "batch_size": 4, "seq_len": 128, "learning_rate": "0.0002"},
            "runs": [{
                "run": "training-api",
                "chip": "NVIDIA L40S",
                "digests": {
                    final: leaves[-1],
                    "step3_optimizer_state_sha256": sha(b"optimizer"),
                    "step3_resume_state_sha256": sha(b"resume"),
                    "step_merkle_root": tree_root(leaves),
                },
            }],
            "trees": {"step_merkle_root": {"count": 3, "leaves": leaves}},
            "results": {"steps": 3, "training_tokens": 1536},
            "verdict": "PASS",
        })

    def save(self, name, obj):
        path = self.dir / name
        path.write_text(json.dumps(obj), encoding="utf-8")
        return str(path)

    def wrap(self, r=None):
        r = copy.deepcopy(self.receipt if r is None else r)
        return {
            "object": "training.receipt",
            "job_id": r["id"],
            "receipt": r,
            "signature": {
                "alg": "Ed25519",
                "key_id": self.kid,
                "value": b64u(self.private.sign(encoded(r))),
                "signed": "canonical receipt bytes (sorted keys, no whitespace, ASCII)",
            },
            "public_keys_url": "/v1/keys",
        }

    def cli(self, *args, success=True):
        p = subprocess.run([sys.executable, str(SCRIPT)] + [str(a) for a in args],
                           capture_output=True, text=True, timeout=30)
        if success:
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("RESULT: PASS", p.stdout)
        else:
            self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertNotIn("Traceback", p.stderr)
        return p

    def in_process(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = v.main([str(SCRIPT)] + [str(a) for a in args])
        return code, out.getvalue()

    @staticmethod
    def flip(d):
        return ("0" if d[0] != "0" else "1") + d[1:]

    def test_wrapped_and_raw_integrity(self):
        self.cli("--receipt", self.save("raw.json", self.receipt))
        wrapped = {"object": "training.receipt", "job_id": self.receipt["id"],
                   "receipt": self.receipt, "signature": {}}
        p = self.cli("--receipt", self.save("wrapped.json", wrapped), "--no-sig")
        self.assertIn("SKIPPED signature", p.stdout)
        full = self.make_receipt("full-parameter-training")
        self.cli("--receipt", self.save("full.json", full), "--artifact", self.artifact)

    def test_wrapped_tampered_digest(self):
        wrapped = {"object": "training.receipt", "job_id": self.receipt["id"],
                   "receipt": copy.deepcopy(self.receipt), "signature": {}}
        wrapped["receipt"]["commitments"]["dataset_sha256"] = self.flip(
            self.receipt["commitments"]["dataset_sha256"])
        p = self.cli("--receipt", self.save("wrapped.json", wrapped), "--no-sig", success=False)
        self.assertIn("receipt_sha256 mismatch", p.stdout)

    def test_raw_tampered_digest(self):
        r = copy.deepcopy(self.receipt)
        r["receipt_sha256"] = self.flip(r["receipt_sha256"])
        p = self.cli("--receipt", self.save("raw.json", r), success=False)
        self.assertIn("receipt_sha256 mismatch", p.stdout)

    def test_required_fields_and_merkle(self):
        r = copy.deepcopy(self.receipt)
        del r["commitments"]["dataset_merkle_root"]
        p = self.cli("--receipt", self.save("missing.json", seal(r)), success=False)
        self.assertIn("missing or invalid commitments.dataset_merkle_root", p.stdout)

        r = copy.deepcopy(self.receipt)
        r["trees"]["step_merkle_root"]["leaves"][0] = sha(b"changed")
        p = self.cli("--receipt", self.save("tree.json", seal(r)), success=False)
        self.assertIn("merkle root mismatch", p.stdout)

        r = copy.deepcopy(self.receipt)
        r["verdict"] = "FAIL"
        self.cli("--receipt", self.save("verdict.json", seal(r)), success=False)

    def test_artifact(self):
        path = self.save("raw.json", self.receipt)
        p = self.cli("--receipt", path, "--artifact", self.artifact)
        self.assertIn("PASS artifact sha256 " + sha(self.artifact_data), p.stdout)
        changed = bytearray(self.artifact_data)
        changed[-1] ^= 1
        self.artifact.write_bytes(changed)
        p = self.cli("--receipt", path, "--artifact", self.artifact, success=False)
        self.assertIn("artifact sha256 mismatch", p.stdout)

    def test_artifact_streaming(self):
        sizes = []
        real_open = builtins.open

        class Reader:
            def __init__(self, f):
                self.f = f

            def __enter__(self):
                return self

            def __exit__(self, *args):
                self.f.close()

            def read(self, n=-1):
                sizes.append(n)
                return self.f.read(n)

        with mock.patch("builtins.open", side_effect=lambda *a, **kw: Reader(real_open(*a, **kw))):
            self.assertEqual(v.file_sha256(str(self.artifact)), sha(self.artifact_data))
        self.assertGreaterEqual(len(sizes), 3)
        self.assertTrue(all(n == 1024 * 1024 for n in sizes))

    def test_missing_artifact(self):
        p = self.cli("--receipt", self.save("raw.json", self.receipt),
                     "--artifact", self.dir / "absent", success=False)
        self.assertIn("FAIL artifact", p.stdout)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_signature(self):
        path = self.save("wrapped.json", self.wrap())
        p = self.cli("--receipt", path, "--keys", self.keys, "--artifact", self.artifact)
        self.assertIn("PASS Ed25519 signature", p.stdout)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_tampered_signature(self):
        w = self.wrap()
        value = w["signature"]["value"]
        sig = bytearray(base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)))
        sig[0] ^= 1
        w["signature"]["value"] = b64u(bytes(sig))
        p = self.cli("--receipt", self.save("wrapped.json", w), "--keys", self.keys, success=False)
        self.assertIn("Ed25519 signature mismatch", p.stdout)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_recomputed_digest_does_not_bypass_signature(self):
        w = self.wrap()
        w["receipt"]["date"] = "2026-12-31"
        seal(w["receipt"])
        p = self.cli("--receipt", self.save("wrapped.json", w), "--keys", self.keys, success=False)
        self.assertIn("Ed25519 signature mismatch", p.stdout)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_invalid_signature_metadata(self):
        for field, value in (("key_id", "ed25519:unknown"), ("alg", "none"), ("value", "not valid!")):
            with self.subTest(field=field):
                w = self.wrap()
                w["signature"][field] = value
                self.cli("--receipt", self.save("wrapped.json", w), "--keys", self.keys, success=False)
        w = self.wrap()
        del w["signature"]
        self.cli("--receipt", self.save("stripped.json", w), "--keys", self.keys, success=False)
        self.cli("--receipt", self.save("raw.json", self.receipt), "--keys", self.keys, success=False)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_default_key_fetch_and_credential_scope(self):
        path = self.save("wrapped.json", self.wrap())
        requests = []
        body = json.dumps(self.keys_doc).encode()

        class Opener:
            def open(self, req, timeout=None):
                requests.append(req)
                return io.BytesIO(body)

        with mock.patch.object(v, "build_opener", return_value=Opener()), \
                mock.patch.dict(os.environ, {"IDEMCORE_API_KEY": "test-only-token"}):
            code, out = self.in_process("--receipt", path)
            self.assertEqual(code, 0, out)
            self.assertEqual(requests[0].full_url, "https://api.idemcore.net/v1/keys")
            self.assertEqual(requests[0].get_header("Authorization"), "Bearer test-only-token")
            self.assertNotIn("test-only-token", out)

            code, out = self.in_process("--receipt", path, "--keys", "https://example.org/v1/keys")
            self.assertEqual(code, 0, out)
            self.assertIsNone(requests[1].get_header("Authorization"))

            code, out = self.in_process("--receipt", path, "--no-sig")
            self.assertEqual(code, 0, out)
            self.assertEqual(len(requests), 2)

            code, out = self.in_process("--receipt", path, "--keys", "http://api.idemcore.net/v1/keys")
            self.assertEqual(code, 1, out)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_key_fetch_authentication_error(self):
        from urllib.error import HTTPError
        opener = mock.Mock()
        opener.open.side_effect = HTTPError(v.DEFAULT_KEYS_URL, 401, "Unauthorized", {}, None)
        with mock.patch.object(v, "build_opener", return_value=opener), \
                mock.patch.dict(os.environ, {}, clear=True):
            code, out = self.in_process("--receipt", self.save("wrapped.json", self.wrap()))
        self.assertEqual(code, 1)
        self.assertIn("IDEMCORE_API_KEY", out)

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_missing_cryptography(self):
        w = self.wrap()
        real_import = builtins.__import__

        def blocked(name, *args, **kwargs):
            if name == "cryptography" or name.startswith("cryptography."):
                raise ImportError("blocked for test")
            return real_import(name, *args, **kwargs)

        with mock.patch("builtins.__import__", side_effect=blocked):
            code, out = self.in_process("--receipt", self.save("wrapped.json", w), "--keys", self.keys)
        self.assertEqual(code, 1)
        self.assertIn("python3 -m pip install", out)

    def test_compare_identical(self):
        a = self.save("a.json", self.receipt)
        second = self.make_receipt(job="trjob_test_b")
        second["runs"][0]["chip"] = "NVIDIA H100"
        b = self.save("b.json", seal(second))
        p = self.cli("--compare", a, b)
        for name in ("dataset_merkle_root", "step3_optimizer_state_sha256",
                     "step3_resume_state_sha256", "output_sha256"):
            self.assertRegex(p.stdout, name + r"\s+PASS")

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography is not installed")
    def test_compare_signed(self):
        a = self.save("a.json", self.wrap())
        b = self.save("b.json", self.wrap(self.make_receipt(job="trjob_test_b")))
        self.cli("--compare", a, b, "--keys", self.keys)
        w = self.wrap()
        w["signature"]["value"] = b64u(bytes(64))
        b = self.save("b.json", w)
        p = self.cli("--compare", a, b, "--keys", self.keys, success=False)
        self.assertIn("Ed25519 signature mismatch", p.stdout)

    def test_compare_divergent(self):
        a = self.save("a.json", self.receipt)
        for field in ("dataset_merkle_root", "step3_optimizer_state_sha256",
                      "step3_resume_state_sha256", "output_sha256"):
            with self.subTest(field=field):
                r = copy.deepcopy(self.receipt)
                d = r["runs"][0]["digests"]
                if field == "dataset_merkle_root":
                    r["commitments"][field] = self.flip(r["commitments"][field])
                elif field == "output_sha256":
                    d["adapter_sha256"] = self.flip(d["adapter_sha256"])
                    leaves = r["trees"]["step_merkle_root"]["leaves"]
                    leaves[-1] = d["adapter_sha256"]
                    d["step_merkle_root"] = tree_root(leaves)
                else:
                    d[field] = self.flip(d[field])
                p = self.cli("--compare", a, self.save("b.json", seal(r)), success=False)
                self.assertRegex(p.stdout, field + r"\s+FAIL")

    def test_compare_missing_checkpoint(self):
        r = copy.deepcopy(self.receipt)
        r["runs"][0]["digests"]["step2_optimizer_state_sha256"] = sha(b"earlier")
        p = self.cli("--compare", self.save("a.json", self.receipt),
                     self.save("b.json", seal(r)), success=False)
        self.assertRegex(p.stdout, r"step2_optimizer_state_sha256\s+FAIL")

    def test_compare_published_handoff(self):
        self.cli("--compare", HERE / "receipts" / "07-m3-full-parameter-qwen3-0.6b.json",
                 HERE / "receipts" / "08-m3-handoff-qwen3-0.6b.json")

    def test_canonical_forms(self):
        obj = {"z": [None, True, False, -1], "a": "Vi\u1ec7t \U0001f600\n\u007f"}
        self.assertEqual(v.api_canonical_bytes(obj), encoded(obj))
        r = copy.deepcopy(self.receipt)
        r["scope"] = "Ti\u1ebfng Vi\u1ec7t"
        self.cli("--receipt", self.save("unicode.json", seal(r)))

    def test_malformed_input_and_usage(self):
        bad = self.dir / "bad.json"
        for content in ("{", "[]", '{"format":"a","format":"b"}', '{"x":NaN}'):
            with self.subTest(content=content):
                bad.write_text(content)
                self.cli("--receipt", bad, success=False)
        self.cli("--artifact", self.artifact, success=False)
        a = self.save("a.json", self.receipt)
        self.cli("--receipt", a, "--compare", a, a, success=False)


if __name__ == "__main__":
    unittest.main()
