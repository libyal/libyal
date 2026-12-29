"""Tests for the template string generator."""

import os
import tempfile
import unittest

from yaldevtools import template_string

from tests import test_lib


class TemplateStringGeneratorTest(test_lib.BaseTestCase):
    """Template string generator tests."""

    def testInitialize(self):
        """Tests the __init__ function."""
        generator = template_string.TemplateStringGenerator()
        self.assertIsNotNone(generator)

    def testGenerate(self):
        """Tests the Generate function."""
        generator = template_string.TemplateStringGenerator()

        with tempfile.TemporaryDirectory() as temp_dir:
            template_path = os.path.join(temp_dir, "sample.tmpl")
            with open(template_path, "w", encoding="utf8") as file_object:
                file_object.write("Hello ${name}!\n")

            output = generator.Generate(template_path, {"name": "libyal"})
            self.assertEqual(output, "Hello libyal!\n")

            with self.assertRaises(RuntimeError):
                generator.Generate(template_path, {})

            bad_template_path = os.path.join(temp_dir, "bad.tmpl")
            with open(bad_template_path, "w", encoding="utf8") as file_object:
                file_object.write("Invalid $1 placeholder\n")

            with self.assertRaises(RuntimeError):
                generator.Generate(bad_template_path, {"name": "libyal"})


if __name__ == "__main__":
    unittest.main()
