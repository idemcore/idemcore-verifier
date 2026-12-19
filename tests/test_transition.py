# SPDX-License-Identifier: Apache-2.0
"""0.5 line: immediate fixes, transition warnings T-1 .. T-7, key rules (A6), experimental flag for r6-draft.
Synthetic data. No network: every socket connect fails in this module."""
import contextlib, io, json, os, socket, sys, tempfile, unittest
from unittest.mock import patch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify import core as C, keys as K, receipt_r6 as R6
from idemcore_verify.__main__ import main

V = lambda n: os.path.join(HERE, "vectors", n)
RECEIPT = json.load(open(V("r6_draft_receipt.json")))
RECEIPT_TEXT = open(V("r6_draft_receipt.json")).read()
LOG = open(V("r6_draft.log")).read()
JWK = json.load(open(V("r6_draft_test_key.jwk.json")))
H1, H2 = "a" * 64, "b" * 64
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
try:
    import cryptography  # noqa: F401
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False
_REAL_CONNECT = socket.socket.connect


def setUpModule():
    def blocked(*a, **k):
        raise AssertionError("a test tried to open a network connection")
    socket.socket.connect = blocked


def tearDownModule():
    socket.socket.connect = _REAL_CONNECT


def make_log(rows=((0, 0),), comments=()):
    return C.format_v2_log([(pi, j, H1, H2) for pi, j in rows], comments)


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = main(list(args))
    return rc, out.getvalue(), err.getvalue()


def tmp(text, suffix=".txt"):
    f = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8", newline="")
    f.write(text)
    f.close()
    return f.name


def fmt(**over):
    r = dict(RECEIPT)
    r.update(over)
    return r


def errs_warns(r):
    w = []
    return R6.check_receipt_format(r, experimental=True, warnings=w), w


class ImmediateLog(unittest.TestCase):
    def check(self, text):
        return C.check_log(C.parse_log_text(text))

    def test_base_log_ok(self):
        res = self.check(make_log([(0, 0), (0, 1)]))
        self.assertTrue(res.ok)
        self.assertEqual(res.warnings, [])

    def test_f01_missing_final_lf_rejected_in_text_and_file(self):
        text = make_log().rstrip("\n")
        self.assertFalse(self.check(text).ok)
        self.assertFalse(C.check_log(C.parse_log(tmp(text, ".log"))).ok)
        self.assertTrue(C.check_log(C.parse_log(tmp(text + "\n", ".log"))).ok)

    def test_f12_non_printable_or_non_ascii_rejected(self):
        for bad in ("\x01", "\x00", "\x7f", "\t", "\u00e9", "\u2028"):
            with self.subTest(char=repr(bad)):
                text = make_log(comments=[f"a{bad}b"])
                self.assertFalse(self.check(text).ok)
        self.assertFalse(self.check("\ufeff" + make_log()).ok)
        self.assertFalse(self.check(make_log().replace("FORMAT idemcore-log/v2\n", "FORMAT idemcore-log/v2\nNOTE caf\u00e9\n")).ok)

    def test_f12_non_ascii_file_rejected(self):
        p = tmp(make_log(comments=["caf\u00e9"]), ".log")
        self.assertFalse(C.check_log(C.parse_log(p)).ok)

    def test_printable_ascii_comment_ok(self):
        self.assertTrue(self.check(make_log(comments=["plain ascii ~!@ 0123"])).ok)

    def test_w03_keyword_lines(self):
        base = make_log()
        self.assertTrue(self.check("# c\n" + base).ok)                               # comment before FORMAT
        self.assertTrue(self.check(base.replace("FORMAT idemcore-log/v2\n", "FORMAT idemcore-log/v2\nNOTE x y\n")).ok)
        self.assertTrue(self.check(base + "NOTE x y\n").ok)                          # keyword line after CHAIN
        self.assertFalse(self.check("NOTE x y\n" + base).ok)                         # keyword line before FORMAT

    def test_w05_zero_positions_rejected_one_position_ok(self):
        zero = "FORMAT idemcore-log/v2\nCHAIN " + C.chain_v2([]) + "\n"
        self.assertFalse(self.check(zero).ok)
        self.assertTrue(self.check(make_log([(0, 0)])).ok)


class TransitionLog(unittest.TestCase):
    def check(self, text):
        return C.check_log(C.parse_log_text(text))

    def test_t1_empty_line_each_place(self):
        base = make_log([(0, 0), (0, 1)]).split("\n")          # FORMAT, 2 positions, CHAIN, ''
        for place in (1, 2, 3, 4):
            lines = base[:-1]
            lines.insert(place, "")
            text = "\n".join(lines) + "\n"
            res = self.check(text)
            with self.subTest(place=place):
                self.assertTrue(res.ok, res.errors)
                self.assertEqual(C.warning_ids(res.warnings), ["T-1"])
        res = self.check(make_log() + "\n")                    # an empty line at the end
        self.assertTrue(res.ok)
        self.assertEqual(C.warning_ids(res.warnings), ["T-1"])

    def test_t1_chain_unchanged_by_empty_line(self):
        a, b = self.check(make_log([(0, 0), (0, 1)])), self.check(make_log([(0, 0), (0, 1)]).replace("\n0 1", "\n\n0 1"))
        self.assertEqual(a.chain_recomputed, b.chain_recomputed)

    def test_t2_index_above_2pow53(self):
        for pi, j, expect in ((C.MAX_SAFE, 0, []), (0, C.MAX_SAFE, []), (C.MAX_SAFE + 1, 0, ["T-2"]),
                              (0, C.MAX_SAFE + 1, ["T-2"]), (2 ** 64, 0, ["T-2"])):
            res = self.check(make_log([(pi, j)]))
            with self.subTest(pi=pi, j=j):
                self.assertTrue(res.ok, res.errors)
                self.assertEqual(C.warning_ids(res.warnings), expect)

    def test_a_log_with_an_error_still_lists_its_warnings(self):
        res = self.check(make_log().replace("FORMAT idemcore-log/v2\n", "FORMAT idemcore-log/v2\n\n").replace("CHAIN ", "CHAIN 0"))
        self.assertFalse(res.ok)
        self.assertEqual(C.warning_ids(res.warnings), ["T-1"])

    def test_cli_warns_and_strict_fails(self):
        p = tmp(make_log() + "\n", ".log")
        rc, out, _ = run("check", p)
        self.assertEqual(rc, 0)
        self.assertIn("warning T-1", out)
        self.assertEqual(run("check", "--strict", p)[0], 1)
        rc, out, _ = run("check", "--json", p)
        self.assertEqual(json.loads(out)["warnings"][0][:3], "T-1")
        clean = tmp(make_log(), ".log")
        self.assertEqual(run("check", "--strict", clean)[0], 0)


class ReceiptImmediate(unittest.TestCase):
    def test_valid_receipt_has_no_error_or_warning(self):
        e, w = errs_warns(RECEIPT)
        self.assertEqual((e, w), ([], []))

    def test_f02_output_text_hash_lowercase_hex(self):
        for v in ("A" * 64, "g" * 64, "a" * 63, "a" * 64 + "\n"):
            with self.subTest(v=v[:6]):
                self.assertTrue(errs_warns(fmt(output_text_hash=v))[0])
        self.assertEqual(errs_warns(fmt(output_text_hash="a" * 64))[0], [])
        self.assertTrue(errs_warns(fmt(weights_hash=RECEIPT["weights_hash"].upper()))[0])

    def test_f03_numbers_above_2pow53_rejected(self):
        for k in ("prompt_tokens", "output_tokens", "variant"):
            with self.subTest(k=k):
                self.assertEqual(errs_warns(fmt(**{k: C.MAX_SAFE}))[0], [])
                self.assertTrue(any("2^53-1" in e for e in errs_warns(fmt(**{k: C.MAX_SAFE + 1}))[0]))

    def test_f07_calendar(self):
        bad = ("2026-02-30T00:00:00Z", "2026-04-31T00:00:00Z", "2026-00-10T00:00:00Z", "2026-13-10T00:00:00Z",
               "2026-12-00T00:00:00Z", "2026-02-29T00:00:00Z", "2026-12-10T24:00:00Z", "2026-12-10T00:60:00Z",
               "2026-12-10T00:00:61Z")
        good = ("2026-12-10T23:59:60Z", "2024-02-29T00:00:00Z", "2026-12-10T00:00:00.123456Z", "2000-02-29T12:00:00Z")
        for t in bad:
            with self.subTest(t=t):
                self.assertTrue(errs_warns(fmt(issued_at=t))[0])
        for t in good:
            with self.subTest(t=t):
                self.assertEqual(errs_warns(fmt(issued_at=t))[0], [])
        self.assertTrue(errs_warns(fmt(issued_at="1900-02-29T00:00:00Z"))[0])
        self.assertTrue(errs_warns(fmt(issued_at="\u0662\u0660\u0662\u0666-12-10T00:00:00Z"))[0])   # non-ASCII digits

    def test_n01_key_id_and_signature_format(self):
        for k, v in (("key_id", "ed25519:xyz"), ("key_id", "rsa:" + "0" * 16), ("key_id", "ed25519:" + "A" * 16),
                     ("signature", "short"), ("signature", "+" * 86), ("signature", RECEIPT["signature"] + "A")):
            with self.subTest(k=k, v=v[:8]):
                self.assertTrue(errs_warns(fmt(**{k: v}))[0])

    def test_w08_attachment_items(self):
        ok = {"name": "a.txt", "sha256": "0" * 64}
        self.assertEqual(errs_warns(fmt(attachments=[ok]))[0], [])
        for item in ({"name": "a"}, {"sha256": "0" * 64}, {"name": 1, "sha256": "0" * 64}, {"name": "a", "sha256": "0" * 63},
                     {"name": "a", "sha256": "A" * 64}, {**ok, "x": 1}, 7, 1.5, "s"):
            with self.subTest(item=item):
                self.assertTrue(errs_warns(fmt(attachments=[item]))[0])


class ReceiptWarnings(unittest.TestCase):
    def text_with(self, repl):
        return RECEIPT_TEXT.replace(*repl)

    def test_t3_duplicate_key_and_literals(self):
        dup = RECEIPT_TEXT.replace('"variant": 0', '"variant": 5, "variant": 0') if '"variant": 0' in RECEIPT_TEXT else None
        self.assertIsNotNone(dup)
        res = R6.check_receipt_text(dup, LOG, experimental=True)
        self.assertEqual(C.warning_ids(res.warnings), ["T-3"])
        lit = RECEIPT_TEXT.replace('"variant": 0', '"variant": 0.0')
        for text in (lit, RECEIPT_TEXT.replace('"variant": 0', '"variant": 0e0')):
            obj, w = R6.parse_receipt_json(text)
            self.assertEqual(obj["variant"], 0)
            self.assertIsInstance(obj["variant"], int)
            self.assertEqual(C.warning_ids(w), ["T-3"])

    def test_t3_non_whole_number_and_nan_rejected(self):
        obj, w = R6.parse_receipt_json(RECEIPT_TEXT.replace('"variant": 0', '"variant": 0.5'))
        self.assertTrue(errs_warns(obj)[0])
        with self.assertRaises(ValueError):
            R6.parse_receipt_json(RECEIPT_TEXT.replace('"variant": 0', '"variant": NaN'))
        self.assertFalse(R6.check_receipt_text("{not json", LOG, experimental=True).ok)

    def test_t4_empty_ids(self):
        for k in ("receipt_id", "model_id", "engine_build", "engine_version"):
            e, w = errs_warns(fmt(**{k: ""}))
            with self.subTest(k=k):
                self.assertEqual(e, [])
                self.assertEqual(C.warning_ids(w), ["T-4"])
        e, w = errs_warns(fmt(tenant_id=""))
        self.assertEqual((e, w), ([], []))

    def test_t5_negative_variant(self):
        e, w = errs_warns(fmt(variant=-1))
        self.assertEqual(e, [])
        self.assertEqual(C.warning_ids(w), ["T-5"])

    @unittest.skipUnless(HAVE_CRYPTO, "needs cryptography")
    def test_t6_signature_not_canonical_still_verifies(self):
        sig = RECEIPT["signature"]
        self.assertEqual(B64.index(sig[-1]) % 16, 0, "the fixture signature is canonical")
        alt = sig[:-1] + B64[B64.index(sig[-1]) + 1]
        res = R6.check_receipt(fmt(signature=alt), LOG, JWK, experimental=True)
        self.assertTrue(res.ok, res.errors)
        self.assertEqual(res.signature, "ok")
        self.assertEqual(C.warning_ids(res.warnings), ["T-6"])
        clean = R6.check_receipt(RECEIPT, LOG, JWK, experimental=True)
        self.assertEqual(clean.warnings, [])

    def test_warnings_reach_the_command_output(self):
        p = tmp(RECEIPT_TEXT.replace('"variant": 0', '"variant": 0.0'))
        rc, out, _ = run("receipt", "--experimental-r6", "--structural-only", p, V("r6_draft.log"))
        self.assertEqual(rc, 0)
        self.assertIn("warning T-3", out)
        self.assertEqual(run("receipt", "--experimental-r6", "--structural-only", "--strict", p, V("r6_draft.log"))[0], 1)
        rc, out, _ = run("receipt", "--experimental-r6", "--structural-only", "--json", p, V("r6_draft.log"))
        self.assertTrue(json.loads(out)["warnings"][0].startswith("T-3"))


class Keys(unittest.TestCase):
    X = "6NTON403AArFPFXqdKqbefMDHp1TvUIKph_NVKbZbNY"
    KID = "ed25519:7f10893e4b1ce5be"

    def key(self, **over):
        k = {"kty": "OKP", "crv": "Ed25519", "x": self.X, "kid": self.KID}
        k.update(over)
        return {a: b for a, b in k.items() if b is not None}

    def test_valid_and_kid_optional(self):
        self.assertEqual(K.check_key(self.key())[:2], ([], []))
        self.assertEqual(K.check_key(self.key(kid=None))[:2], ([], []))

    def test_kid_must_match_when_present(self):
        for kid in ("ed25519:0000000000000000", "ed25519:xyz", "ed25519:" + "A" * 16, 7, ""):
            with self.subTest(kid=kid):
                self.assertTrue(K.check_key(self.key(kid=kid))[0])

    def test_kid_format_is_checked_even_when_x_is_unusable(self):
        e, _, raw = K.check_key(self.key(x="AAAA", kid="ed25519:xyz"))
        self.assertIsNone(raw)
        self.assertTrue(any("kid must be" in x for x in e))

    def test_x_rules(self):
        for x in (None, "AAAA", "A" * 44, "+" + self.X[1:], 5):
            with self.subTest(x=x):
                self.assertTrue(K.check_key(self.key(x=x, kid=None))[0])
        e, w, raw = K.check_key(self.key(x=self.X[:-1] + "Z", kid=None))
        self.assertEqual((e, C.warning_ids(w)), ([], ["T-6"]))
        self.assertEqual(len(raw), 32)
        e, w, _ = K.check_key(self.key(x=self.X[:-1] + "Z"))     # same key bytes, so the kid still matches
        self.assertEqual((e, C.warning_ids(w)), ([], ["T-6"]))

    def test_private_member_any_value_rejected_and_never_printed(self):
        canary = "CANARY-private-part-0123456789"
        for d in (canary, "", None, 7, {"a": 1}):
            k = self.key()
            k["d"] = d
            e, _ = K.check_key_set({"keys": [k]})
            with self.subTest(d=d):
                self.assertTrue(e)
                self.assertNotIn(canary, " ".join(e))
        p = tmp(json.dumps({"keys": [self.key(d=canary)]}))
        rc, out, err = run("keys", p)
        self.assertEqual(rc, 1)
        self.assertNotIn(canary, out + err)
        rc, out, err = run("keys", "--json", p)
        self.assertNotIn(canary, out + err)

    def test_each_private_member_name_rejected_and_never_printed(self):
        canary = "CANARY-private-part-9876543210"
        self.assertEqual(K.PRIVATE_MEMBERS, ("d", "p", "q", "dp", "dq", "qi", "oth", "k"))
        for name in K.PRIVATE_MEMBERS:
            for val in (canary, "", None, 7, [{"r": canary}]):
                k = self.key()
                k[name] = val
                with self.subTest(name=name, val=val):
                    e, w, _ = K.check_key(k)
                    self.assertTrue(any("private member" in x and name in x for x in e))
                    self.assertNotIn(canary, " ".join(e + w))
                    e2, _ = K.check_key_set({"keys": [self.key(), k]})
                    self.assertTrue(e2)
                    self.assertNotIn(canary, " ".join(e2))
            p = tmp(json.dumps({"keys": [self.key(**{name: canary})]}))
            rc, out, err = run("keys", p)
            self.assertEqual(rc, 1)
            self.assertNotIn(canary, out + err)
        k = self.key()
        k.update({"p": "x", "k": "y"})
        e, _, _ = K.check_key(k)
        self.assertEqual(len(e), 1)
        self.assertIn("(p, k)", e[0])
        # a member name next to the eight is not a private member
        self.assertEqual(K.check_key(self.key(ext="x"))[0], [])

    def test_key_set_shapes(self):
        for bad in (None, [], {}, {"keys": None}, {"keys": {}}, {"keys": [5]}, {"keys": [{}]}):
            with self.subTest(bad=bad):
                self.assertTrue(K.check_key_set(bad)[0])
        e, w = K.check_key_set({"keys": []})
        self.assertEqual((e, C.warning_ids(w)), ([], ["T-7"]))
        self.assertEqual(K.check_key_set({"keys": [self.key(), self.key(kid=None, x="Kcly21XQKRfpn_Z0YHfMV7KGPmwZah3F6HKwVOb-Kkg")]}), ([], []))
        e, _ = K.check_key_set({"keys": [self.key(), self.key(d="x")]})
        self.assertIn("keys[1]", e[0])

    def test_keys_command(self):
        good = tmp(json.dumps({"keys": [self.key()]}))
        empty = tmp(json.dumps({"keys": []}))
        self.assertEqual(run("keys", good)[0], 0)
        rc, out, _ = run("keys", empty)
        self.assertEqual(rc, 0)
        self.assertIn("warning T-7", out)
        self.assertEqual(run("keys", "--strict", empty)[0], 1)
        self.assertEqual(run("keys", tmp("{"))[0], 1)

    @unittest.skipUnless(HAVE_CRYPTO, "needs cryptography")
    def test_key_file_selection_without_kid(self):
        other = {"kty": "OKP", "crv": "Ed25519", "x": self.X}
        mine = {k: v for k, v in JWK.items() if k != "kid"}
        p = tmp(json.dumps({"keys": [other, mine]}))
        rc, out, _ = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"), V("r6_draft.log"), "--key", p)
        self.assertEqual(rc, 0, out)
        self.assertIn("signature ok", out)
        rc, out, _ = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"), V("r6_draft.log"), "--key", tmp('{"keys": []}'))
        self.assertEqual(rc, 1)
        self.assertIn("no key", out)

    def test_receipt_check_uses_key_rules(self):
        bad_jwk = dict(JWK, kid="ed25519:0000000000000000")
        res = R6.check_receipt(RECEIPT, LOG, bad_jwk, experimental=True)
        self.assertFalse(res.ok)
        res = R6.check_receipt(RECEIPT, LOG, dict(JWK, d="x"), experimental=True)
        self.assertFalse(res.ok)
        self.assertTrue(any("private member" in e for e in res.errors))


class ExperimentalFlag(unittest.TestCase):
    def test_library_off_by_default(self):
        for call in (lambda: R6.check_receipt_format(RECEIPT), lambda: R6.check_receipt(RECEIPT, LOG),
                     lambda: R6.check_receipt_text(RECEIPT_TEXT, LOG)):
            with self.assertRaises(R6.ExperimentalDisabled):
                call()

    def test_library_with_flag(self):
        self.assertTrue(R6.check_receipt(RECEIPT, LOG, experimental=True).ok)
        self.assertTrue(R6.check_receipt_text(RECEIPT_TEXT, LOG, experimental=True).ok)

    def test_command_no_longer_needs_the_flag(self):
        # --experimental-r6 is accepted for compatibility but no longer required.
        rc, out, err = run("receipt", "--structural-only", V("r6_draft_receipt.json"), V("r6_draft.log"))
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.startswith("UNVERIFIED (signature not checked)"), out)
        rc, out, err = run("receipt", "--experimental-r6", "--structural-only", V("r6_draft_receipt.json"), V("r6_draft.log"))
        self.assertEqual(rc, 0, out)

    def test_command_without_key_fails_closed(self):
        rc, out, err = run("receipt", V("r6_draft_receipt.json"), V("r6_draft.log"))
        self.assertEqual(rc, 1, out)
        self.assertIn("signature not checked", out)
        self.assertNotIn("OK", out)

    def test_module_still_in_the_package(self):
        self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(C.__file__), "receipt_r6.py")))
        self.assertEqual(R6.R6_DRAFT["version"], "r6-draft")

    def test_log_and_key_checks_do_not_need_the_flag(self):
        self.assertTrue(C.check_log(C.parse_log_text(make_log())).ok)
        self.assertEqual(K.check_key_set({"keys": []})[0], [])


class Hygiene(unittest.TestCase):
    def test_network_is_blocked(self):
        with self.assertRaises(AssertionError):
            socket.socket().connect(("127.0.0.1", 9))

    def test_warning_ids_helper(self):
        self.assertEqual(C.warning_ids(["T-2: a (x)", "T-1: b (y)", "T-2: c (z)"]), ["T-1", "T-2"])


if __name__ == "__main__":
    unittest.main()
