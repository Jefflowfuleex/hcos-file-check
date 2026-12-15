"""Tests use invented data in memory or in temporary files."""

import contextlib
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import file_check as fc


class FileChecks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.left = Path(tmp.name) / "one file 甲"
        self.right = Path(tmp.name) / "two"
        self.left.write_bytes(b"abc")
        self.right.write_bytes(b"abc")

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = fc.main(list(map(str, args)))
        self.assertNotIn(str(self.left.parent), out.getvalue() + err.getvalue())
        return (
            code,
            json.loads(out.getvalue()) if out.getvalue() else {},
            err.getvalue(),
        )

    def test_standard_vector(self):
        code, data, _ = self.cli("digest", self.left)
        self.assertEqual(code, 0)
        self.assertEqual(data["size"], 3)
        self.assertEqual(
            data["sha256"],
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )

    def test_empty(self):
        self.left.write_bytes(b"")
        self.assertEqual(
            fc.inspect_file(self.left), fc.Summary(0, hashlib.sha256(b"").hexdigest())
        )

    def test_identical(self):
        code, data, _ = self.cli("compare", self.left, self.right)
        self.assertEqual(code, 0)
        self.assertIs(data["match"], True)

    def test_one_byte_difference(self):
        self.right.write_bytes(b"abd")
        code, data, _ = self.cli("compare", self.left, self.right)
        self.assertEqual(code, 1)
        self.assertIs(data["match"], False)
        self.assertEqual(data["left"]["size"], data["right"]["size"])

    def test_line_endings(self):
        self.left.write_bytes(b"a\n")
        self.right.write_bytes(b"a\r\n")
        self.assertEqual(self.cli("compare", self.left, self.right)[0], 1)

    def test_binary_across_chunks(self):
        raw = b"\0" * fc.CHUNK + b"\xff"
        self.left.write_bytes(raw)
        self.assertEqual(
            fc.inspect_file(self.left),
            fc.Summary(len(raw), hashlib.sha256(raw).hexdigest()),
        )

    def test_uppercase_digest(self):
        self.assertEqual(
            self.cli("verify", self.left, hashlib.sha256(b"abc").hexdigest().upper())[
                0
            ],
            0,
        )

    def test_wrong_digest(self):
        self.assertEqual(self.cli("verify", self.left, "0" * 64)[0], 1)

    def test_malformed_digest(self):
        for value in ("", "f" * 63, "g" * 64, "a" * 65):
            with self.subTest(value=value):
                self.assertEqual(self.cli("verify", self.left, value)[0], 2)

    def test_missing(self):
        self.left.unlink()
        self.assertEqual(self.cli("digest", self.left)[0], 2)

    def test_directory(self):
        self.assertEqual(self.cli("digest", self.left.parent)[0], 2)

    def test_unstable_input(self):
        with patch.object(fc, "summarize", return_value=fc.Summary(50, "0" * 64)):
            self.assertEqual(self.cli("digest", self.left)[0], 2)

    def test_demo(self):
        code, data, _ = self.cli("demo")
        self.assertEqual(code, 0)
        self.assertTrue(data["copy"]["match"])
        self.assertFalse(data["revision"]["match"])


if __name__ == "__main__":
    unittest.main()
