# SPDX-License-Identifier: Apache-2.0
"""Vision and OCR (multimodal) r6-draft receipts: the optional SHA-256 commitment fields
input_commitment_sha256, output_commitment_sha256 and output_tokens_sha256, and the image metadata on
attachments entries. Fixtures are two real image receipts (with their format v2 logs) issued by the
production vision model qwen3-vl-30b-a3b-fp8; they hold hashes, token ids and the signature only."""
import copy, io, json, os, sys, unittest
from contextlib import redirect_stdout
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.receipt_r6 import check_receipt, check_receipt_format, format_error_code  # noqa: E402
from idemcore_verify.__main__ import main  # noqa: E402

FX = os.path.join(HERE, "fixtures")
V = lambda n: os.path.join(HERE, "vectors", n)
KEY = os.path.join(FX, "idemcore_production_public_key.jwks.json")
COMMITMENTS = ("input_commitment_sha256", "output_commitment_sha256", "output_tokens_sha256")


def load(i):
    with open(os.path.join(FX, f"vlm_image_receipt_{i}.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    return d["receipt"], d["log_text"]


R0, LOG0 = load(0)
R1, LOG1 = load(1)
TEXT = json.load(open(V("r6_draft_receipt.json")))
TEXT_LOG = open(V("r6_draft.log")).read()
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


def flip(h):
    return ("1" if h[0] == "0" else "0") + h[1:]


class VlmImageReceipt(unittest.TestCase):
    def test_fixture_is_a_real_vlm_image_receipt(self):
        for r in (R0, R1):
            self.assertEqual(r["receipt_version"], "r6-draft")
            self.assertEqual(r["model_id"], "qwen3-vl-30b-a3b-fp8")
            for k in COMMITMENTS:
                self.assertRegex(r[k], r"^[0-9a-f]{64}$")
            self.assertEqual(len(r["attachments"]), 1)
            self.assertTrue({"id", "bytes", "mime", "width", "height", "uploaded_at"} <= set(r["attachments"][0]))

    def test_format_accepts_the_three_commitment_fields(self):
        for r in (R0, R1):
            self.assertEqual(check_receipt_format(r, experimental=True), [])

    def test_receipt_and_log_check(self):
        for r, log in ((R0, LOG0), (R1, LOG1)):
            res = check_receipt(r, log, experimental=True)
            self.assertTrue(res.ok, res.errors)
            self.assertEqual(res.chain_recomputed, r["log_chain"])
            self.assertEqual(res.positions, r["prompt_tokens"] + r["output_tokens"])

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_cli_experimental_r6_passes_with_production_key(self):
        for i in (0, 1):
            rc, out = run("receipt", "--experimental-r6", os.path.join(FX, f"vlm_image_receipt_{i}.json"), "--key", KEY)
            self.assertEqual(rc, 0, out)
            self.assertTrue(out.startswith("OK"), out)
            self.assertIn("signature ok", out)
            rc, out = run("receipt", "--experimental-r6", os.path.join(FX, f"vlm_image_receipt_{i}.json"), "--key", KEY, "--json")
            self.assertEqual(rc, 0, out)
            self.assertEqual(json.loads(out)["check_codes"], [])

    def test_cli_structural_only_reports_unverified(self):
        rc, out = run("receipt", "--experimental-r6", "--structural-only", os.path.join(FX, "vlm_image_receipt_0.json"))
        self.assertEqual(rc, 0, out)
        self.assertIn("UNVERIFIED", out)

    def test_each_commitment_is_optional(self):
        for k in COMMITMENTS:
            r = {kk: vv for kk, vv in R0.items() if kk == k or kk not in COMMITMENTS}
            self.assertEqual(check_receipt_format(r, experimental=True), [], k)
        r = {kk: vv for kk, vv in R0.items() if kk not in COMMITMENTS}
        r = dict(r, attachments=[{"name": "image-1.png", "sha256": R0["attachments"][0]["sha256"]}])
        self.assertEqual(check_receipt_format(r, experimental=True), [])

    def test_bad_commitment_values_are_rejected(self):
        h = R0["input_commitment_sha256"]
        for k in COMMITMENTS:
            for bad in ("abc", h.upper(), h + "0", h[1:], "g" * 64):
                errs = check_receipt_format(dict(R0, **{k: bad}), experimental=True)
                self.assertIn(f"{k} must be 64 lowercase hex", errs, (k, bad))
                self.assertEqual([format_error_code(e) for e in errs], ["E_HASH_FORMAT"])
            for bad in (5, None, True, [h]):
                errs = check_receipt_format(dict(R0, **{k: bad}), experimental=True)
                self.assertIn(f"field {k} must be str", errs, (k, bad))

    def test_unknown_fields_still_rejected(self):
        errs = check_receipt_format(dict(R0, input_commitment_sha512=R0["input_commitment_sha256"]), experimental=True)
        self.assertIn("unknown field input_commitment_sha512", errs)
        self.assertIn("unknown field extra_field", check_receipt_format(dict(R0, extra_field="x"), experimental=True))
        self.assertIn("unknown field chain_digest", check_receipt_format(dict(TEXT, chain_digest="0" * 64), experimental=True))

    @unittest.skipUnless(HAVE_CRYPTO, "cryptography not installed")
    def test_changed_commitment_fails_signature(self):
        for k in COMMITMENTS:
            with open(KEY, encoding="utf-8") as fh:
                jwk = json.load(fh)["keys"][0]
            res = check_receipt(dict(R0, **{k: flip(R0[k])}), LOG0, jwk, experimental=True)
            self.assertFalse(res.ok, k)
            self.assertEqual(res.signature, "failed", k)

    def test_image_attachment_metadata_is_checked(self):
        a = R0["attachments"][0]
        def with_a(x):
            return check_receipt_format(dict(R0, attachments=[x]), experimental=True)
        self.assertEqual(with_a({"name": a["name"], "sha256": a["sha256"]}), [])
        self.assertEqual(with_a(dict(a, exif={"make": "Example"})), [])
        for bad in (dict(a, size=1), dict(a, sha256="ab"), dict(a, id="att_xyz"), dict(a, bytes=0), dict(a, width=1.5),
                    dict(a, width=True), dict(a, mime="application/pdf"), dict(a, uploaded_at="yesterday"),
                    dict(a, exif={}), dict(a, exif={"gps": "x"}), {"sha256": a["sha256"]}, 7):
            errs = with_a(bad)
            self.assertTrue(errs, bad)
            self.assertTrue(all(format_error_code(e) == "E_ATTACHMENTS_FORMAT" for e in errs), (bad, errs))

    def test_text_receipts_still_verify(self):
        self.assertEqual(check_receipt_format(TEXT, experimental=True), [])
        self.assertTrue(check_receipt(TEXT, TEXT_LOG, experimental=True).ok)
        with open(V("r6_draft_receipt_optional.json"), encoding="utf-8") as fh:
            opt = json.load(fh)
        self.assertEqual(check_receipt_format(opt, experimental=True), [])
        ok = {"name": "a.txt", "sha256": "0" * 64}
        self.assertEqual(check_receipt_format(dict(TEXT, attachments=[ok]), experimental=True), [])
        self.assertTrue(check_receipt_format(dict(TEXT, attachments=[{**ok, "x": 1}]), experimental=True))
        rc, out = run("receipt", "--experimental-r6", V("r6_draft_receipt.json"), V("r6_draft.log"),
                      "--key", V("r6_draft_test_key.jwk.json"))
        if HAVE_CRYPTO:
            self.assertEqual(rc, 0, out)


if __name__ == "__main__":
    unittest.main()
