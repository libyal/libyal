"""Tests for the output writers."""

import contextlib
import io
import os
import tempfile
import unittest

from yaldevtools import output_writers

from tests import test_lib


class FileWriterTest(test_lib.BaseTestCase):
    """Tests for the file output writer."""

    def testWriteFile(self):
        """Tests the WriteFile function."""
        with tempfile.TemporaryDirectory() as temp_dir:
            writer = output_writers.FileWriter(temp_dir)
            file_path = os.path.join(temp_dir, "sample.txt")

            writer.WriteFile(file_path, "hello")
            writer.WriteFile(file_path, " world", access_mode="a")

            with open(file_path, "r", encoding="utf8") as file_object:
                self.assertEqual(file_object.read(), "hello world")


class StdoutWriterTest(test_lib.BaseTestCase):
    """Tests for the stdout output writer."""

    def testWriteFile(self):
        """Tests the WriteFile function."""
        writer = output_writers.StdoutWriter()
        captured = io.StringIO()

        with contextlib.redirect_stdout(captured):
            writer.WriteFile("path/file.c", "line1\n")

        output = captured.getvalue()
        self.assertIn("path/file.c", output)
        self.assertTrue(output.endswith("line1\n"))


if __name__ == "__main__":
    unittest.main()
