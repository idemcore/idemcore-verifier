# SPDX-License-Identifier: Apache-2.0
"""r6-draft receipt check (DRAFT spec) against its format v2 log. Synthetic test vector and test key."""
import io, json, os, sys, unittest
from contextlib import redirect_stdout
from unittest.mock import patch
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.receipt_r6 import R6_DRAFT, check_receipt, check_receipt_format  # r6-draft calls pass experimental=True
from idemcore_verify.__main__ import main

V = lambda n: os.path.join(HERE, "vectors", n)
R = json.load(open(V("r6_draft_receipt.json")))
LOG = open(V("r6_draft.log")).read()
JWK = json.load(open(V("r6_draft_test_key.jwk.json")))
R_OPT = json.load(open(V("r6_draft_receipt_optional.json")))
JWK_OPT = json.load(open(V("r6_draft_optional_key.jwk.json")))
try:
    import cryptography  # noqa: F401
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False

# sys.modules entries that make `from cryptography...` raise ImportError
_NO_CRYPTO = {
    name: None
    for name in list(sys.modules) + [
        "cryptography",
        "cryptography.exceptions",
        "cryptography.hazmat",
        "cryptography.hazmat.primitives",
        "cryptography.hazmat.primitives.asymmetric",
        "cryptography.hazmat.primitives.asymmetric.ed25519",
    ]
    if name == "cryptography" or name.startswith("cryptography.")
}


def run(*args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = main(list(args))
    return rc, buf.getvalue()


class R6Draft(unittest.TestCase):
    def test_vector(self):
        res = check_receipt(R, LOG, experimental=True)
        self.assertTrue(res.ok, res.errors)
        self.assertEqual(res.positions, R["prompt_tokens"] + R["output_tokens"])
        self.assertEqual(res.chain_recomputed, R["log_chain"])
        self.assertEqual(res.signature, "not checked")

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_signature(self):
        self.assertEqual(check_receipt(R, LOG, JWK, experimental=True).signature, "ok")
        bad = check_receipt({**R, "output_tokens": R["output_tokens"]}, LOG, {**JWK, "x": "A" * 43}, experimental=True)
        self.assertFalse(bad.ok)

    def test_mismatches(self):
        self.assertIn("log_chain mismatch", " ".join(check_receipt({**R, "log_chain": "0" * 64}, LOG, experimental=True).errors))
        self.assertIn("positions", " ".join(check_receipt({**R, "output_tokens": 4}, LOG, experimental=True).errors))
        edited = LOG.replace(LOG.splitlines()[3][-1] + "\n", ("0" if LOG.splitlines()[3][-1] != "0" else "1") + "\n", 1)
        self.assertFalse(check_receipt(R, edited, experimental=True).ok)
        self.assertIn("unknown field chain_digest", check_receipt_format({**R, "chain_digest": "0" * 64}, experimental=True))
        self.assertIn("missing field log_chain", check_receipt_format({k: v for k, v in R.items() if k != "log_chain"}, experimental=True))
        self.assertTrue(check_receipt_format({**R, "receipt_version": "r2"}, experimental=True)[0].startswith("receipt_version"))
        self.assertEqual(R6_DRAFT["commit_field"], "log_chain")

    def test_optional_attachments_and_request_id(self):
        self.assertIn("request_id", R_OPT)
        self.assertIsInstance(R_OPT["attachments"], list)
        self.assertTrue(R_OPT["attachments"])
        self.assertEqual(check_receipt_format(R_OPT, experimental=True), [])
        res = check_receipt(R_OPT, LOG, experimental=True)
        self.assertTrue(res.ok, res.errors)
        self.assertEqual(res.signature, "not checked")
        self.assertTrue(any("request_id" in e for e in check_receipt_format({**R_OPT, "request_id": 1}, experimental=True)))
        self.assertTrue(any("attachments" in e for e in check_receipt_format({**R_OPT, "attachments": []}, experimental=True)))
        self.assertTrue(any("attachments" in e for e in check_receipt_format({**R_OPT, "attachments": "x"}, experimental=True)))
        if HAVE_CRYPTO:
            self.assertEqual(check_receipt(R_OPT, LOG, JWK_OPT, experimental=True).signature, "ok")
            tampered = {**R_OPT, "request_id": R_OPT["request_id"] + "x"}
            self.assertFalse(check_receipt(tampered, LOG, JWK_OPT, experimental=True).ok)
            rc, out = run("receipt", "--experimental-r6", V("r6_draft_receipt_optional.json"), V("r6_draft.log"),
                          "--key", V("r6_draft_optional_key.jwk.json"))
            self.assertEqual(rc, 0, out)
            self.assertIn("signature ok", out)

    def test_key_without_cryptography_never_ok(self):
        """Regression: --key with no cryptography package must not print OK or exit 0."""
        with patch.dict(sys.modules, _NO_CRYPTO):
            res = check_receipt(R, LOG, JWK, experimental=True)
            self.assertFalse(res.ok, res.errors)
            self.assertEqual(res.signature, "not checked")
            self.assertTrue(any("cryptography" in e for e in res.errors), res.errors)
            # no key: still a pass, signature not checked
            res = check_receipt(R, LOG, experimental=True)
            self.assertTrue(res.ok, res.errors)
            self.assertEqual(res.signature, "not checked")
            rc, out = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"), V("r6_draft.log"),
                          "--key", V("r6_draft_test_key.jwk.json"))
            self.assertNotEqual(rc, 0, out)
            self.assertFalse(out.startswith("OK"), out)
            self.assertIn("FAIL", out)
            self.assertIn("cryptography", out)
            self.assertNotRegex(out, r"^OK\b")
            # no key: fail-closed unless --structural-only, which never prints OK
            rc, out = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"), V("r6_draft.log"))
            self.assertEqual(rc, 1, out)
            self.assertTrue(out.startswith("FAIL"), out)
            rc, out = run("receipt", "--experimental-r6", "--structural-only", V("r6_draft_receipt.json"), V("r6_draft.log"))
            self.assertEqual(rc, 0, out)
            self.assertTrue(out.startswith("UNVERIFIED (signature not checked)"), out)
            self.assertIn("signature not checked", out)

    def test_cli(self):
        rc, out = run("receipt", "--experimental-r6", "--structural-only", V("r6_draft_receipt.json"), V("r6_draft.log"))
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.startswith("UNVERIFIED (signature not checked)"), out)
        rc, out = run("receipt", "--experimental-r6", "--structural-only", V("r6_draft_share.json"))  # a public share / API log JSON in one file
        self.assertEqual(rc, 0, out)
        rc, out = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"))
        self.assertEqual(rc, 1, out)
        if HAVE_CRYPTO:
            rc, out = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"), V("r6_draft.log"), "--key", V("r6_draft_test_key.jwk.json"))
            self.assertIn("signature ok", out)


if __name__ == "__main__":
    unittest.main()
