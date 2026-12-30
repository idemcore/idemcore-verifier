# SPDX-License-Identifier: Apache-2.0
"""Check codes of negative vectors, per-check coverage, and the vector manifest.
Synthetic data only."""
import contextlib, hashlib, io, json, os, re, shlex, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.__main__ import main
from idemcore_verify.receipt_r6 import CHECK_CODES

VD = os.path.join(HERE, "vectors")
BT = chr(96)
ENV_ONLY = {"E_CRYPTO_UNAVAILABLE"}  # depends on the environment, not on a vector file
try:
    import cryptography  # noqa: F401
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False

_NO_CRYPTO = {n: None for n in list(sys.modules) + [
    "cryptography", "cryptography.exceptions", "cryptography.hazmat", "cryptography.hazmat.primitives",
    "cryptography.hazmat.primitives.asymmetric", "cryptography.hazmat.primitives.asymmetric.ed25519"]
    if n == "cryptography" or n.startswith("cryptography.")}


def run(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = main(args)
    return rc, out.getvalue()


def index_rows():
    rows = []
    with open(os.path.join(VD, "INDEX.md"), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("## "):
                break  # only the vector table at the top
            if line.startswith("| " + BT):
                rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def is_negative(cells):
    return "negative" in cells[1] or "fail-closed" in cells[1]


class NegativeVectorCheckCodes(unittest.TestCase):
    def test_every_negative_row_names_a_known_check(self):
        for cells in index_rows():
            code = cells[7].strip(BT)
            if is_negative(cells):
                self.assertIn(code, CHECK_CODES, cells[2])
            else:
                self.assertEqual(code, "-", cells[2])

    def test_negative_vectors_fail_on_their_expected_check(self):
        n = 0
        for cells in index_rows():
            if not is_negative(cells) or cells[3] in ("-", ""):
                continue
            if cells[6] == "yes" and not HAVE_CRYPTO:
                continue
            cmd = shlex.split(cells[3].strip(BT))
            want = cells[7].strip(BT)
            if "--key" in cmd and not HAVE_CRYPTO and want not in ("E_CRYPTO_UNAVAILABLE", "E_USAGE", "E_KEY_FILE_INVALID", "E_KEY_INVALID"):
                continue
            with self.subTest(cmd=cells[3], expected=want):
                if want == "E_USAGE":
                    rc, out = run(cmd)
                    self.assertEqual(rc, 2, out)
                    self.assertIn("cannot be used together", out)
                else:
                    rc, out = run(cmd + ["--json"])
                    self.assertEqual(rc, int(cells[4]), out)
                    res = json.loads(out)
                    self.assertEqual(res["status"], "FAIL", out)
                    # the expected check is the first reported failure; only the tampered log_chain vector also
                    # breaks the signature, because log_chain is part of the signed body
                    self.assertTrue(res["check_codes"], out)
                    self.assertEqual(res["check_codes"][0], want, out)
                    if "tampered_log_chain" not in cells[3]:
                        self.assertEqual(res["check_codes"], [want], out)
                    for c in res["check_codes"]:
                        self.assertIn(c, CHECK_CODES)
                n += 1
        self.assertGreater(n, 30 if HAVE_CRYPTO else 25)

    def test_positive_vectors_report_no_check_code(self):
        for cells in index_rows():
            cmd = cells[3].strip(BT)
            if not cmd.startswith("receipt") or cells[4] != "0":
                continue
            if cells[6] == "yes" and not HAVE_CRYPTO:
                continue
            with self.subTest(cmd=cmd):
                rc, out = run(shlex.split(cmd) + ["--json"])
                self.assertEqual(rc, 0, out)
                self.assertEqual(json.loads(out)["check_codes"], [])


class Coverage(unittest.TestCase):
    def test_every_check_has_a_negative_vector(self):
        covered = {c[7].strip(BT) for c in index_rows() if is_negative(c)}
        missing = sorted(set(CHECK_CODES) - covered - ENV_ONLY)
        self.assertEqual(missing, [])

    def test_coverage_table_matches_index(self):
        neg = {}
        for c in index_rows():
            if is_negative(c):
                code = c[7].strip(BT)
                neg[code] = neg.get(code, 0) + 1
        npos = sum(1 for c in index_rows() if c[3].strip(BT).split(" ")[0] == "receipt" and c[4] == "0")
        seen = set()
        with open(os.path.join(VD, "INDEX.md"), encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"\| " + BT + r"(E_[A-Z0-9_]+)" + BT + r" \| .* \| (\d+) \| (\d+)", line)
                if m:
                    code, p, n = m.group(1), int(m.group(2)), int(m.group(3))
                    seen.add(code)
                    self.assertEqual(p, npos, code)
                    self.assertEqual(n, neg.get(code, 0), code)
        self.assertEqual(seen, set(CHECK_CODES))

    def test_crypto_unavailable_code(self):
        from unittest.mock import patch
        args = ["receipt", os.path.join(VD, "r6_draft_receipt.json"), os.path.join(VD, "r6_draft.log"),
                "--key", os.path.join(VD, "r6_draft_test_key.jwk.json"), "--json"]
        with patch.dict(sys.modules, _NO_CRYPTO):
            rc, out = run(args)
        self.assertEqual(rc, 1, out)
        self.assertIn("E_CRYPTO_UNAVAILABLE", json.loads(out)["check_codes"])


class Manifest(unittest.TestCase):
    def read(self):
        entries = {}
        with open(os.path.join(VD, "MANIFEST.sha256"), encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    h, name = line.split(None, 1)
                    entries[name.strip()] = h
        return entries

    def test_manifest_hashes_match(self):
        entries = self.read()
        self.assertTrue(entries)
        for name, want in entries.items():
            with open(os.path.join(VD, name), "rb") as f:
                self.assertEqual(hashlib.sha256(f.read()).hexdigest(), want, name)

    def test_manifest_lists_every_vector_file(self):
        files = {f for f in os.listdir(VD) if f not in ("INDEX.md", "MANIFEST.sha256")}
        self.assertEqual(files, set(self.read()))


class ParserRules(unittest.TestCase):
    def test_depth_limit_boundary(self):
        from idemcore_verify import receipt_r6 as R
        with open(os.path.join(VD, "r6_draft_receipt.json")) as fh:
            base = fh.read()
        def nested(levels):  # total depth = levels + 1 (the receipt object)
            return base.replace('\n}', ',\n "extra": ' + "[" * levels + "1" + "]" * levels + "\n}", 1)
        ok = R.check_receipt_text(nested(R.MAX_JSON_DEPTH - 1), "", experimental=True)
        self.assertNotIn("E_JSON_DEPTH", ok.check_codes)
        deep = R.check_receipt_text(nested(R.MAX_JSON_DEPTH), "", experimental=True)
        self.assertEqual(deep.check_codes, ["E_JSON_DEPTH"])

    def test_brackets_inside_strings_do_not_count(self):
        from idemcore_verify import receipt_r6 as R
        self.assertEqual(R.json_depth('{"a": "' + "[" * 100 + '"}'), 1)


if __name__ == "__main__":
    unittest.main()
