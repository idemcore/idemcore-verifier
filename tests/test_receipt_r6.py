# SPDX-License-Identifier: Apache-2.0
"""r6-draft receipt check (DRAFT spec) against its format v2 log. Synthetic test vector and test key."""
import io, json, os, sys, unittest
from contextlib import redirect_stdout
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.receipt_r6 import R6_DRAFT, check_receipt, check_receipt_format
from idemcore_verify.__main__ import main

V = lambda n: os.path.join(HERE, "vectors", n)
R = json.load(open(V("r6_draft_receipt.json")))
LOG = open(V("r6_draft.log")).read()
JWK = json.load(open(V("r6_draft_test_key.jwk.json")))
try:
    import cryptography  # noqa: F401
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False


def run(*args):
    buf = io.StringIO()
    with redirect_stdout(buf):
        rc = main(list(args))
    return rc, buf.getvalue()


class R6Draft(unittest.TestCase):
    def test_vector(self):
        res = check_receipt(R, LOG)
        self.assertTrue(res.ok, res.errors)
        self.assertEqual(res.positions, R["prompt_tokens"] + R["output_tokens"])
        self.assertEqual(res.chain_recomputed, R["log_chain"])
        self.assertEqual(res.signature, "not checked")

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_signature(self):
        self.assertEqual(check_receipt(R, LOG, JWK).signature, "ok")
        bad = check_receipt({**R, "output_tokens": R["output_tokens"]}, LOG, {**JWK, "x": "A" * 43})
        self.assertFalse(bad.ok)

    def test_mismatches(self):
        self.assertIn("log_chain mismatch", " ".join(check_receipt({**R, "log_chain": "0" * 64}, LOG).errors))
        self.assertIn("positions", " ".join(check_receipt({**R, "output_tokens": 4}, LOG).errors))
        edited = LOG.replace(LOG.splitlines()[3][-1] + "\n", ("0" if LOG.splitlines()[3][-1] != "0" else "1") + "\n", 1)
        self.assertFalse(check_receipt(R, edited).ok)
        self.assertIn("unknown field chain_digest", check_receipt_format({**R, "chain_digest": "0" * 64}))
        self.assertIn("missing field log_chain", check_receipt_format({k: v for k, v in R.items() if k != "log_chain"}))
        self.assertTrue(check_receipt_format({**R, "receipt_version": "r2"})[0].startswith("receipt_version"))
        self.assertEqual(R6_DRAFT["commit_field"], "log_chain")

    def test_cli(self):
        rc, out = run("receipt", V("r6_draft_receipt.json"), V("r6_draft.log"))
        self.assertEqual(rc, 0, out)
        self.assertTrue(out.startswith("OK"), out)
        rc, out = run("receipt", V("r6_draft_share.json"))  # a public share / API log JSON in one file
        self.assertEqual(rc, 0, out)
        rc, out = run("receipt", V("r6_draft_receipt.json"))
        self.assertEqual(rc, 1, out)
        if HAVE_CRYPTO:
            rc, out = run("receipt", V("r6_draft_receipt.json"), V("r6_draft.log"), "--key", V("r6_draft_test_key.jwk.json"))
            self.assertIn("signature ok", out)


if __name__ == "__main__":
    unittest.main()
