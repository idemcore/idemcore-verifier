# SPDX-License-Identifier: Apache-2.0
"""Conformance tests for draft-wick-ai-cross-silicon-handoff-00."""
import builtins
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from idemcore_verify import cross_silicon as c
from idemcore_verify.__main__ import main as cli_main

ROOT = Path(__file__).resolve().parents[1]
EV = ROOT / "evidence" / "cross-silicon-handoff-v1"


def load_runner():
    spec = importlib.util.spec_from_file_location("cross_silicon_bundle_tests", str(EV / "verify_bundle.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


bundle = load_runner()


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def flip(d):
    b = bytearray.fromhex(d)
    b[-1] ^= 1
    return b.hex()


def set_receipt_id(r):
    body = {k: v for k, v in r.items() if k != "receipt_id"}
    data = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    r["receipt_id"] = hashlib.sha256(b"idemcore-cross-silicon-handoff/v1\n" + data).hexdigest()
    return r


class Base(unittest.TestCase):
    def setUp(self):
        self.r = json.loads((EV / "vectors/positive-four-vendor.json").read_bytes())
        self.ref = json.loads((EV / "vectors/positive-continuous-reference.json").read_bytes())
        self.steps = json.loads((EV / "vectors/synthetic-steps.json").read_bytes())
        self.manifest = json.loads((EV / "vectors/manifest.json").read_bytes())
        self.key = bytes.fromhex(self.manifest["test_public_key"])

    def verify(self, r=None, **kw):
        return c.verify_bytes(c.jcs(self.r if r is None else r), **kw)

    def assertCode(self, code, fn, *args, **kw):
        with self.assertRaises(c.VerificationError) as cm:
            fn(*args, **kw)
        self.assertEqual(cm.exception.code, code, cm.exception.message)

    def changed(self, fn, recompute=True):
        r = copy.deepcopy(self.r)
        fn(r)
        return set_receipt_id(r) if recompute else r

    def run_cli(self, args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli_main(["cross-silicon"] + [str(x) for x in args])
        return rc, out.getvalue()


class HashAndCanonicalTests(Base):
    def test_initial_chain_uses_binary_genesis(self):
        g = self.r["genesis_digest"]
        expected = hashlib.sha256(b"idemcore-cross-silicon-chain/v1" + bytes.fromhex(g)).digest()
        self.assertEqual(c.h_chain_0(g), expected)
        self.assertEqual(self.r["segments"][0]["start_chain_digest"], expected.hex())

    def test_step_chain_uses_big_endian_counter(self):
        prev = c.h_chain_0(self.r["genesis_digest"])
        d = digest("state")
        for n in (1, 255, 256, 2 ** 32 + 7):
            expected = hashlib.sha256(prev + bytes.fromhex(d) + struct.pack(">Q", n)).digest()
            self.assertEqual(c.h_chain_step(prev, d, n), expected)

    def test_receipt_id_domain_and_exclusion(self):
        self.assertEqual(c.compute_receipt_id(self.r), self.r["receipt_id"])
        r = copy.deepcopy(self.r)
        r["receipt_id"] = "0" * 64
        self.assertEqual(c.compute_receipt_id(r), self.r["receipt_id"])
        body = {k: v for k, v in self.r.items() if k != "receipt_id"}
        self.assertNotEqual(hashlib.sha256(c.jcs(body)).hexdigest(), self.r["receipt_id"])

    def test_jcs_utf16_key_order(self):
        # U+10000 encodes as D800 DC00, which sorts before U+E000 in UTF-16.
        obj = {"\ue000": 1, "\U00010000": 2, "a": 3}
        self.assertEqual(c.jcs(obj).decode(), '{"a":3,"\U00010000":2,"\ue000":1}')

    def test_jcs_string_escaping(self):
        obj = {"x": "\u0000\b\t\n\f\r\"\\/\u2028é€"}
        expected = '{"x":"\\u0000\\b\\t\\n\\f\\r\\"\\\\/\u2028é€"}'.encode("utf-8")
        self.assertEqual(c.jcs(obj), expected)

    def test_jcs_rfc8785_numbers(self):
        cases = [
            (0.0, "0"), (-0.0, "0"), (1.0, "1"), (-1.5, "-1.5"),
            (1e-6, "0.000001"), (1e-7, "1e-7"),
            (1e20, "100000000000000000000"), (1e21, "1e+21"),
            (333333333.3333333, "333333333.3333333"),
            (1.5e-10, "1.5e-10"), (5e-324, "5e-324"),
            (1.7976931348623157e308, "1.7976931348623157e+308"),
            (9007199254740992, "9007199254740992"),
            (1e30, "1e+30"), (0.0000000000000000000001, "1e-22"),
        ]
        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(c.jcs(value).decode(), expected)
        self.assertEqual(c.jcs([None, True, False, {}, []]), b"[null,true,false,{},[]]")

    def test_jcs_rejects_invalid_values(self):
        for value in (float("nan"), float("inf"), float("-inf"), "\ud800", {1: "x"}, b"x", 10 ** 400):
            with self.subTest(value=repr(value)):
                self.assertCode("NV-6", c.jcs, value)

    def test_nv6_noncanonical_encodings(self):
        raw = c.jcs(self.r)
        reordered = json.dumps(dict(reversed(list(sorted(self.r.items())))), separators=(",", ":")).encode()
        variants = {
            "leading space": b" " + raw,
            "trailing newline": raw + b"\n",
            "trailing crlf": raw + b"\r\n",
            "bom": b"\xef\xbb\xbf" + raw,
            "duplicate": raw[:-1] + b',"schema":"idemcore-cross-silicon-handoff/v1"}',
            "nested duplicate": raw.replace(b'"segment_index":0', b'"segment_index":0,"segment_index":0'),
            "key order": reordered,
            "escaped character": raw.replace(b'"commercial-gpu"', b'"\\u0063ommercial-gpu"', 1),
            "decimal spelling": raw.replace(b'"start_step":0', b'"start_step":0.0', 1),
            "negative zero": raw.replace(b'"start_step":0', b'"start_step":-0', 1),
            "exponent": raw.replace(b'"end_step":20', b'"end_step":2e1', 1),
            "nan": b'{"x":NaN}',
            "infinity": b'{"x":Infinity}',
            "invalid utf8": b"\xff",
            "empty": b"",
            "trailing data": raw + b"{}",
            "surrogate": b'"\\ud800"',
            "deep nesting": b"[" * 2000 + b"]" * 2000,
        }
        for name, data in variants.items():
            with self.subTest(name=name):
                self.assertCode("NV-6", c.verify_bytes, data)

    def test_nv6_uppercase_in_every_digest(self):
        locations = [(None, k) for k in ("receipt_id", "workload_digest", "genesis_digest",
                                         "terminal_state_digest", "terminal_chain_digest")]
        locations += [(0, k) for k in c.SEGMENT_DIGESTS]
        for index, key in locations:
            with self.subTest(key=key):
                r = copy.deepcopy(self.r)
                target = r if index is None else r["segments"][index]
                target[key] = "A" * 64
                self.assertCode("NV-6", self.verify, r)

    def test_malformed_digest(self):
        for value in ("abc", "g" * 64, "0" * 65, None, 7, "0" * 64 + "\n"):
            with self.subTest(value=value):
                r = copy.deepcopy(self.r)
                r["workload_digest"] = value
                self.assertCode("E_SCHEMA", self.verify, r)


class InvariantTests(Base):
    def test_positive_and_reference(self):
        res = self.verify(references=[c.jcs(self.ref)], steps=self.steps)
        self.assertTrue(res["ok"])
        self.assertEqual(res["signature"], "not present")
        self.assertTrue(res["reference_checked"])
        self.assertTrue(res["steps_checked"])
        self.assertEqual(res["segments"], 5)
        self.assertEqual([s["silicon_class"] for s in self.r["segments"]],
                         ["commercial-gpu", "commercial-gpu", "cloud-tpu", "server-cpu", "commercial-gpu"])

    def test_single_segment_and_additional_coarse_classes(self):
        self.assertTrue(self.verify(self.ref)["ok"])
        for cls in ("dedicated-accelerator", "edge-npu", "other-accelerator"):
            r = self.changed(lambda x: x["segments"][0].update(silicon_class=cls))
            self.assertTrue(self.verify(r)["ok"])

    def test_nv1_gap_and_overlap_at_every_boundary(self):
        for i in range(1, 5):
            for delta in (-1, 1):
                with self.subTest(segment=i, delta=delta):
                    r = self.changed(lambda x: x["segments"][i].update(
                        start_step=x["segments"][i]["start_step"] + delta))
                    self.assertCode("NV-1", self.verify, r)

    def test_nv2_state_discontinuity_at_every_boundary(self):
        for i in range(1, 5):
            with self.subTest(segment=i):
                r = self.changed(lambda x: x["segments"][i].update(
                    start_state_digest=flip(x["segments"][i]["start_state_digest"])))
                self.assertCode("NV-2", self.verify, r)

    def test_nv3_chain_break_at_every_boundary(self):
        for i in range(1, 5):
            with self.subTest(segment=i):
                r = self.changed(lambda x: x["segments"][i].update(
                    start_chain_digest=flip(x["segments"][i]["start_chain_digest"])))
                self.assertCode("NV-3", self.verify, r)

    def test_nv3_wrong_genesis_chain(self):
        r = self.changed(lambda x: x.update(genesis_digest=flip(x["genesis_digest"])))
        self.assertCode("NV-3", self.verify, r)

    def test_nv4_both_terminal_digests(self):
        for key in ("terminal_state_digest", "terminal_chain_digest"):
            with self.subTest(key=key):
                r = self.changed(lambda x: x.update({key: flip(x[key])}))
                self.assertCode("NV-4", self.verify, r)

    def test_nv4_reference_mismatches(self):
        for field, terminal in (("end_state_digest", "terminal_state_digest"),
                                ("end_chain_digest", "terminal_chain_digest")):
            with self.subTest(field=field):
                ref = copy.deepcopy(self.ref)
                ref["segments"][-1][field] = flip(ref["segments"][-1][field])
                ref[terminal] = ref["segments"][-1][field]
                set_receipt_id(ref)
                self.assertCode("NV-4", self.verify, references=[ref])
        ref = copy.deepcopy(self.ref)
        ref["segments"][-1]["end_step"] = 101
        set_receipt_id(ref)
        self.assertCode("NV-4", self.verify, references=[ref])

    def test_workload_identity_mismatches(self):
        for key in ("workload_digest", "genesis_digest"):
            with self.subTest(key=key):
                other = copy.deepcopy(self.ref)
                other[key] = flip(other[key])
                if key == "genesis_digest":
                    other["segments"][0]["start_chain_digest"] = c.h_chain_0(other[key]).hex()
                set_receipt_id(other)
                self.assertCode("E_WORKLOAD_MISMATCH", self.verify, references=[other])
        other = copy.deepcopy(self.ref)
        other["chain_profile"] = "another-profile/v1"
        self.assertCode("E_WORKLOAD_MISMATCH", c.check_identity, self.r, other)
        set_receipt_id(other)
        self.assertCode("E_UNSUPPORTED_PROFILE", self.verify, other)

    def test_invalid_reference_is_rejected(self):
        ref = copy.deepcopy(self.ref)
        ref["receipt_id"] = flip(ref["receipt_id"])
        self.assertCode("NV-5", self.verify, references=[c.jcs(ref)])
        self.assertCode("NV-5", self.verify, references=[ref])

    def test_nv5_tampering_every_top_level_committed_field(self):
        mutations = [
            lambda r: r.update(created_at="2027-01-01T00:00:00Z"),
            lambda r: r.update(workload_digest=flip(r["workload_digest"])),
            lambda r: r.update(receipt_id=flip(r["receipt_id"])),
            lambda r: r.update(handoff_mode="forward"),
            lambda r: r["segments"][0].update(device_attestation_digest=digest("other")),
            lambda r: r["reference_equivalence"].update(forward_handoff_verified=True),
        ]
        for i, m in enumerate(mutations):
            with self.subTest(i=i):
                self.assertCode("NV-5", self.verify, self.changed(m, recompute=False))

    def test_per_step_recomputation(self):
        c.verify_receipt(self.r, steps=self.steps)
        steps = copy.deepcopy(self.steps)
        steps["state_digests"][5] = flip(steps["state_digests"][5])
        self.assertCode("NV-3", self.verify, steps=steps)
        for value in (self.steps["state_digests"][:-1], self.steps["state_digests"] + [digest("extra")]):
            steps = {"start_step": 0, "state_digests": value}
            self.assertCode("NV-1", self.verify, steps=steps)
        steps = copy.deepcopy(self.steps)
        steps["state_digests"][0] = flip(steps["state_digests"][0])
        self.assertCode("NV-2", self.verify, steps=steps)
        self.assertCode("E_SCHEMA", self.verify, steps={"start_step": 0, "state_digests": []})

    def single_step(self):
        r = copy.deepcopy(self.ref)
        s = r["segments"][0]
        s["end_step"] = 1
        s["end_state_digest"] = self.steps["state_digests"][1]
        s["end_chain_digest"] = c.h_chain_step(bytes.fromhex(s["start_chain_digest"]),
                                              s["end_state_digest"], 1).hex()
        r["terminal_state_digest"] = s["end_state_digest"]
        r["terminal_chain_digest"] = s["end_chain_digest"]
        return set_receipt_id(r)

    def test_single_step_segment_chain(self):
        r = self.single_step()
        self.assertTrue(self.verify(r)["ok"])
        r["segments"][0]["end_chain_digest"] = flip(r["terminal_chain_digest"])
        r["terminal_chain_digest"] = r["segments"][0]["end_chain_digest"]
        set_receipt_id(r)
        self.assertCode("NV-3", self.verify, r)

    def partial(self, start, end):
        r = copy.deepcopy(self.r)
        segs = copy.deepcopy(self.r["segments"][start:end])
        for i, s in enumerate(segs):
            s["segment_index"] = i
        r["segments"] = segs
        r["terminal_state_digest"] = segs[-1]["end_state_digest"]
        r["terminal_chain_digest"] = segs[-1]["end_chain_digest"]
        return set_receipt_id(r)

    def test_partial_receipts_and_join(self):
        a, b = self.partial(0, 2), self.partial(2, 5)
        self.assertFalse(self.verify(b)["initial_chain_checked"])
        c.join_receipts([a, b])
        self.assertCode("NV-1", c.join_receipts, [b, a])
        self.assertCode("NV-1", c.join_receipts, [a, self.partial(3, 5)])
        self.assertCode("E_SCHEMA", c.join_receipts, [a])
        bad = copy.deepcopy(b)
        bad["segments"][0]["start_state_digest"] = digest("bad")
        self.assertCode("NV-2", c.join_receipts, [a, set_receipt_id(bad)])
        bad = copy.deepcopy(b)
        bad["segments"][0]["start_chain_digest"] = digest("bad")
        self.assertCode("NV-3", c.join_receipts, [a, set_receipt_id(bad)])
        bad = copy.deepcopy(b)
        bad["workload_digest"] = digest("bad")
        self.assertCode("E_WORKLOAD_MISMATCH", c.join_receipts, [a, set_receipt_id(bad)])
        partial_steps = {"start_step": 40, "state_digests": self.steps["state_digests"][40:]}
        self.assertTrue(self.verify(b, steps=partial_steps)["ok"])


class SchemaTests(Base):
    def reject(self, fn, code="E_SCHEMA"):
        r = self.changed(fn)
        self.assertCode(code, self.verify, r)

    def test_required_fields(self):
        for key in c.TOP_FIELDS:
            with self.subTest(key=key):
                r = copy.deepcopy(self.r)
                del r[key]
                self.assertCode("E_SCHEMA", self.verify, r)
        for key in c.SEGMENT_FIELDS:
            with self.subTest(segment=key):
                r = copy.deepcopy(self.r)
                del r["segments"][0][key]
                self.assertCode("E_SCHEMA", self.verify, r)
        for key in c.EQUIVALENCE_FIELDS:
            with self.subTest(equivalence=key):
                r = copy.deepcopy(self.r)
                del r["reference_equivalence"][key]
                self.assertCode("E_SCHEMA", self.verify, r)

    def test_unknown_fields_rejected(self):
        self.reject(lambda r: r.update(extra="x"))
        self.reject(lambda r: r["segments"][0].update(extra="x"))
        self.reject(lambda r: r["reference_equivalence"].update(extra=True))

    def test_wrong_types_and_empty_segments(self):
        for raw in (b"[]", b"null", b"true", b'"text"', b"1"):
            self.assertCode("E_SCHEMA", c.verify_bytes, raw)
        for value in ([], {}, None, "segments", [None]):
            with self.subTest(value=value):
                self.reject(lambda r: r.update(segments=value))
        self.reject(lambda r: r.update(schema="other/v1"))
        self.reject(lambda r: r.update(reference_equivalence=None))
        self.reject(lambda r: r["reference_equivalence"].update(forward_handoff_verified=1))
        self.reject(lambda r: r.update(chain_profile=""))
        self.reject(lambda r: r.update(handoff_mode=None))
        self.reject(lambda r: r["segments"][0].update(silicon_class=""))
        self.reject(lambda r: r["segments"][0].update(digest_origin=[]))
        self.reject(lambda r: r.update(chain_profile="unsupported/v1"), "E_UNSUPPORTED_PROFILE")

    def test_segment_indices_and_ranges(self):
        self.reject(lambda r: r["segments"][0].update(segment_index=1))
        self.reject(lambda r: r["segments"][0].update(segment_index=False))
        self.reject(lambda r: r["segments"][0].update(end_step=0))
        for value in (-1, True, "0", None, 2 ** 53):
            with self.subTest(value=value):
                self.reject(lambda r: r["segments"][0].update(start_step=value))

    def test_timestamps(self):
        for value in ("2026-12-31", "2026-02-30T00:00:00Z", "2026-12-31T24:00:00Z",
                      "2026-12-31T00:00:00", "2026-12-31T00:00:00+24:00", None,
                      "２０２６-12-31T00:00:00Z"):
            with self.subTest(value=value):
                self.reject(lambda r: r.update(created_at=value))
        for value in ("2026-12-31T07:00:00+07:00", "2026-12-31T00:00:00.123Z"):
            self.assertTrue(self.verify(self.changed(lambda r: r.update(created_at=value)))["ok"])


class SignatureTests(Base):
    def setUp(self):
        super().setUp()
        self.envelope = json.loads((EV / "vectors/positive-signed.json").read_bytes())

    def test_unsigned_and_missing_key_fail_when_required(self):
        self.assertCode("NV-5", self.verify, require_signature=True)
        self.assertCode("NV-5", self.verify, public_key=self.key)
        self.assertCode("NV-5", self.verify, self.envelope)

    def test_malformed_envelope(self):
        for key, value in (("alg", "none"), ("signature", "00"), ("signature", None),
                           ("signature", self.envelope["signature"].upper())):
            with self.subTest(key=key, value=value):
                e = copy.deepcopy(self.envelope)
                e[key] = value
                self.assertCode("NV-5", self.verify, e, public_key=self.key)
        e = copy.deepcopy(self.envelope)
        e["public_key"] = self.key.hex()
        self.assertCode("E_SCHEMA", self.verify, e, public_key=self.key)
        self.assertCode("NV-5", self.verify, self.envelope, public_key=self.key,
                        signature=bytes.fromhex(self.envelope["signature"]))

    @unittest.skipUnless(c.crypto_available(), "Ed25519 library not installed")
    def test_enveloped_and_detached_signatures(self):
        self.assertEqual(self.verify(self.envelope, public_key=self.key, require_signature=True)["signature"],
                         "verified")
        sig = bytes.fromhex(self.envelope["signature"])
        self.assertEqual(self.verify(public_key=self.key, signature=sig)["signature"], "verified")

    @unittest.skipUnless(c.crypto_available(), "Ed25519 library not installed")
    def test_bad_signatures(self):
        sig = bytes.fromhex(self.envelope["signature"])
        changed = self.changed(lambda r: r.update(created_at="2027-01-01T00:00:00Z"))
        self.assertCode("NV-5", self.verify, changed, public_key=self.key, signature=sig)
        for bad in (b"", sig[:-1], sig[:-1] + bytes([sig[-1] ^ 1]),
                    sig[:32] + c.ed25519_strict.L.to_bytes(32, "little"),
                    (1).to_bytes(32, "little") + sig[32:]):
            with self.subTest(signature=bad.hex()):
                self.assertCode("NV-5", self.verify, public_key=self.key, signature=bad)
        for key in (b"", b"\x00" * 32, (1).to_bytes(32, "little"), b"\xff" * 32):
            with self.subTest(key=key.hex()):
                self.assertCode("NV-5", self.verify, public_key=key, signature=sig)

    def test_missing_crypto_fails_closed(self):
        real_import = builtins.__import__

        def blocked(name, *args, **kwargs):
            if name == "cryptography" or name.startswith("cryptography.") or name == "nacl" or name.startswith("nacl."):
                raise ImportError(name)
            return real_import(name, *args, **kwargs)

        with mock.patch("builtins.__import__", side_effect=blocked):
            self.assertFalse(c.crypto_available())
            self.assertCode("E_CRYPTO_UNAVAILABLE", self.verify, self.envelope, public_key=self.key)
            self.assertTrue(self.verify()["ok"])

    def test_pynacl_fallback(self):
        # Exercise the fallback adapter without requiring PyNaCl to be installed.
        import types
        real_import = builtins.__import__
        nacl = types.ModuleType("nacl")
        signing = types.ModuleType("nacl.signing")
        exceptions = types.ModuleType("nacl.exceptions")

        class CryptoError(Exception):
            pass

        expected = bytes.fromhex(self.envelope["signature"])
        message = c.jcs(self.r)

        class VerifyKey:
            def __init__(self, key):
                self.key = key

            def verify(self, msg, sig):
                if msg != message or sig != expected:
                    raise CryptoError("bad signature")
                return msg

        signing.VerifyKey = VerifyKey
        exceptions.CryptoError = CryptoError

        def blocked(name, *args, **kwargs):
            if name == "cryptography" or name.startswith("cryptography."):
                raise ImportError(name)
            return real_import(name, *args, **kwargs)

        with mock.patch.dict(sys.modules, {"nacl": nacl, "nacl.signing": signing,
                                          "nacl.exceptions": exceptions}):
            with mock.patch("builtins.__import__", side_effect=blocked):
                self.assertTrue(c.crypto_available())
                c.verify_ed25519(self.key, expected, message)
                self.assertCode("NV-5", c.verify_ed25519, self.key, expected, message + b"x")


class CommandAndBundleTests(Base):
    def setUp(self):
        super().setUp()
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, data):
        p = self.dir / name
        p.write_bytes(data if isinstance(data, bytes) else c.jcs(data))
        return p

    def test_cli_positive_reference_and_steps(self):
        rc, out = self.run_cli([EV / "vectors/positive-four-vendor.json", "--reference",
                                EV / "vectors/positive-continuous-reference.json",
                                "--steps", EV / "vectors/synthetic-steps.json", "--json"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["status"], "PASS")

    def test_cli_negative_and_input_errors(self):
        rc, out = self.run_cli([EV / "vectors/NV-1.json", "--json"])
        self.assertEqual(rc, 1)
        self.assertEqual(json.loads(out)["code"], "NV-1")
        rc, out = self.run_cli([self.dir / "missing.json"])
        self.assertEqual(rc, 1)
        self.assertIn("E_INPUT", out)
        p = EV / "vectors/positive-four-vendor.json"
        rc, out = self.run_cli([p, "--steps", self.write("null.json", b"null")])
        self.assertEqual(rc, 1)
        rc, out = self.run_cli([p, "--join", p, "--require-signature"])
        self.assertEqual(rc, 1)
        rc, out = self.run_cli([p, "--key", self.write("key.txt", b"not a key")])
        self.assertEqual(rc, 1)
        self.assertIn("NV-5", out)
        rc, out = self.run_cli([p, "--signature", self.write("sig.txt", b"bad")])
        self.assertEqual(rc, 1)

    def test_cli_join(self):
        helper = InvariantTests()
        helper.r = self.r
        a, b = helper.partial(0, 2), helper.partial(2, 5)
        rc, out = self.run_cli([self.write("a.json", a), "--join", self.write("b.json", b), "--json"])
        self.assertEqual(rc, 0, out)
        self.assertEqual(json.loads(out)["joined_receipts"], 2)

    @unittest.skipUnless(c.crypto_available(), "Ed25519 library not installed")
    def test_cli_detached_signatures(self):
        env = json.loads((EV / "vectors/positive-signed.json").read_bytes())
        key = self.write("public.txt", (self.key.hex() + "\n").encode())
        for name, data in (("raw", bytes.fromhex(env["signature"])), ("hex", env["signature"].encode())):
            rc, out = self.run_cli([EV / "vectors/positive-four-vendor.json", "--key", key,
                                    "--signature", self.write(name, data), "--json"])
            self.assertEqual(rc, 0, out)
            self.assertEqual(json.loads(out)["signature"], "verified")

    def test_standalone_module(self):
        p = subprocess.run([sys.executable, str(ROOT / "idemcore_verify/cross_silicon.py"),
                            str(EV / "vectors/positive-four-vendor.json")],
                           cwd=str(self.dir), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(p.returncode, 0, p.stderr.decode() + p.stdout.decode())

    def test_all_published_vectors(self):
        lines = []
        self.assertEqual(bundle.run(EV, out=lines.append), 0, "\n".join(lines))
        for i in range(1, 7):
            self.assertTrue(any("expected NV-%d" % i in line for line in lines))

    def copy_bundle(self):
        dest = self.dir / "bundle"
        shutil.copytree(str(EV), str(dest), ignore=shutil.ignore_patterns("__pycache__"))
        return dest

    def test_bundle_detects_modified_missing_and_extra_files(self):
        dest = self.copy_bundle()
        target = dest / "vectors/NV-1.json"
        original = target.read_bytes()
        for action in ("modify", "remove", "extra", "unsafe"):
            with self.subTest(action=action):
                target.write_bytes(original)
                if action == "modify":
                    target.write_bytes(original + b" ")
                elif action == "remove":
                    target.unlink()
                elif action == "extra":
                    (dest / "extra.txt").write_text("extra")
                elif action == "unsafe":
                    with (dest / "SHA256SUMS.txt").open("a") as f:
                        f.write("0" * 64 + "  ../outside\n")
                self.assertEqual(bundle.run(dest, out=lambda _: None), 1)
                target.write_bytes(original)
                if (dest / "extra.txt").exists():
                    (dest / "extra.txt").unlink()

    def test_bundle_rejects_wrong_expected_negative_result(self):
        dest = self.copy_bundle()
        (dest / "vectors/NV-1.json").write_bytes((dest / "vectors/NV-2.json").read_bytes())
        sums = dest / "SHA256SUMS.txt"
        lines = []
        for line in sums.read_text().splitlines():
            name = line[66:]
            lines.append(hashlib.sha256((dest / name).read_bytes()).hexdigest() + "  " + name)
        sums.write_text("\n".join(lines) + "\n")
        out = []
        self.assertEqual(bundle.run(dest, out=out.append), 1)
        self.assertTrue(any(line.startswith("FAIL synthetic negative (expected NV-1) vectors/NV-1.json") for line in out))

    def test_bundle_without_crypto_reports_skips(self):
        out = []
        with mock.patch.object(c, "crypto_available", return_value=False):
            self.assertEqual(bundle.run(EV, out=out.append), 0)
        self.assertEqual(sum(line.startswith("SKIP ") for line in out), 2)

    def test_live_evidence_is_distinct_and_checked(self):
        pot = bundle.load_pot()
        receipt = json.loads((EV / ("live/%s.receipt.json" % bundle.LIVE_ID)).read_bytes())
        summary = json.loads((EV / ("live/%s.handoff-summary.json" % bundle.LIVE_ID)).read_bytes())
        bundle.check_live(receipt, summary, pot)
        self.assertEqual(receipt["receipt_sha256"],
                         "1355611ccbae0824d72b485be8cbb70d9f2f27964b61bd63ed927e7a0c1c9fcd")
        self.assertEqual(summary["final_adapter_sha256"],
                         "6ecf6cf3b663ed6fad8b7bf5f1e931f46052094b1b6782044208f2705748940c")
        self.assertEqual([(s["hardware"], s["start_step"], s["end_step"]) for s in summary["hardware_segments"]],
                         [("NVIDIA L40S", 0, 32), ("AMD MI300X", 32, 50), ("NVIDIA L40S", 50, 60)])
        bad = copy.deepcopy(receipt)
        bad["trees"]["step_merkle_root"]["leaves"][0] = digest("changed")
        with self.assertRaises(ValueError):
            bundle.check_live(bad, summary, pot)
        for fn in (
            lambda s: s.update(job_id="other"),
            lambda s: s["hardware_segments"][1].update(start_step=33),
            lambda s: s["handoff_boundaries"].pop(),
            lambda s: s.update(final_adapter_sha256=digest("other")),
        ):
            s = copy.deepcopy(summary)
            fn(s)
            with self.assertRaises(ValueError):
                bundle.check_live(receipt, s, pot)
        self.assertCode("E_SCHEMA", c.verify_receipt, receipt)


if __name__ == "__main__":
    unittest.main()
