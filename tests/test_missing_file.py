# SPDX-License-Identifier: Apache-2.0
import os, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EX = os.path.join(HERE, "vectors", "v2_example.log")


def run(*args):
    p = subprocess.run([sys.executable, "-m", "idemcore_verify", *args], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


class MissingFile(unittest.TestCase):
    def test_check_missing_file_is_one_line_and_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            missing = os.path.join(d, "missing.log")
            rc, out, err = run("check", missing)
        self.assertEqual(rc, 2)
        self.assertEqual(out, "")
        self.assertEqual(err.strip().splitlines(), [f"idemcore-verify: cannot read {missing}: No such file or directory"])
        self.assertNotIn("Traceback", err)

    def test_check_missing_file_among_good_files_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            rc, out, err = run("check", EX, os.path.join(d, "missing.log"))
        self.assertEqual(rc, 2)
        self.assertNotIn("Traceback", err)

    def test_directory_is_one_line_and_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            rc, out, err = run("check", d)
        self.assertEqual(rc, 2)
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertNotIn("Traceback", err)

    def test_compare_and_batch_missing_file_exit_2(self):
        with tempfile.TemporaryDirectory() as d:
            missing = os.path.join(d, "missing.log")
            for args in (("compare", missing, EX), ("compare", EX, missing),
                         ("check-batch", missing), ("compare-batch", EX, missing)):
                rc, out, err = run(*args)
                self.assertEqual(rc, 2, args)
                self.assertNotIn("Traceback", err, args)

    def test_existing_files_unchanged(self):
        rc, out, err = run("check", EX)
        self.assertEqual(rc, 0, out + err)
        rc, out, err = run("compare", EX, EX)
        self.assertEqual(rc, 0, out + err)


if __name__ == "__main__":
    unittest.main()
