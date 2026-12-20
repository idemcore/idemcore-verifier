# SPDX-License-Identifier: Apache-2.0
"""Every vector listed in tests/vectors/INDEX.md is checked with the command line, positive and negative."""
import hashlib, io, json, os, shlex, sys, unittest
from contextlib import redirect_stdout, redirect_stderr
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from idemcore_verify.__main__ import main

VD = os.path.join(HERE, "vectors")
BT = chr(96)
try:
    import cryptography  # noqa: F401
    HAVE_CRYPTO = True
except ImportError:
    HAVE_CRYPTO = False


def run(args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        rc = main(args)
    return rc, out.getvalue()


def index_rows():
    rows = []
    with open(os.path.join(VD, "INDEX.md"), encoding="utf-8") as fh:
      for line in fh:
        if line.startswith("## "):
            break  # only the vector table at the top; later tables list check codes
        if not line.startswith("| " + BT):
            continue
        rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


class VectorIndex(unittest.TestCase):
    def test_index_lists_every_vector_file(self):
        listed = {cells[0].strip(BT) for cells in index_rows()}
        files = {f for f in os.listdir(VD) if f != "INDEX.md"}
        self.assertEqual(files, listed)

    def test_sha256_column(self):
        for cells in index_rows():
            name = cells[0].strip(BT)
            want = cells[-1].strip(BT)
            with open(os.path.join(VD, name), "rb") as f:
                got = hashlib.sha256(f.read()).hexdigest()
            self.assertEqual(got, want, name)

    def test_commands(self):
        for cells in index_rows():
            cmd, want_exit, want_text, needs_crypto = cells[3], cells[4], cells[5].strip(BT), cells[6]
            if cmd in ("-", ""):
                continue
            if needs_crypto == "yes" and not HAVE_CRYPTO:
                continue
            args = shlex.split(cmd.strip(BT))
            self.assertIn(args[0], ("receipt", "receipt-set", "check"), cmd)
            with self.subTest(cmd=cmd):
                rc, out = run(args)
                self.assertEqual(rc, int(want_exit), out)
                self.assertIn(want_text, out)
                if int(want_exit) != 0 or want_text.startswith("UNVERIFIED"):
                    self.assertFalse(out.startswith("OK"), out)


if __name__ == "__main__":
    unittest.main()
