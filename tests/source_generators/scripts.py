"""Tests for the source file generator for script files."""

import os
import stat
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import output_writers
from yaldevtools.source_generators import scripts

from tests import test_lib


class TestProfileTest(test_lib.BaseTestCase):
    """Tests for TestProfile."""

    def testInitialize(self):
        """Tests the __init__ function."""
        profile = scripts.TestProfile("sampleinfo")
        self.assertEqual(profile.name, "sampleinfo")
        self.assertEqual(profile.glob, "*")
        self.assertEqual(profile.options, "")


class ScriptFileGeneratorTest(test_lib.BaseTestCase):
    """Script files generator tests."""

    def testGenerate(self):
        """Tests Generate for shell, PowerShell, dokan, and synctestdata scripts."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "scripts")

        project_config = configuration.ProjectConfiguration()
        project_config.project_name = "libsample"
        project_config.project_year_of_creation = 2015
        project_config.project_authors = ["Author <a@example.com>"]
        project_config.python_module_authors = project_config.project_authors
        project_config.python_module_name = "pysample"
        project_config.python_module_year_of_creation = 2015
        project_config.tools_authors = project_config.project_authors
        project_config.tools_directory = "sampletools"
        project_config.tools_description = "Sample tools"
        project_config.tests_authors = project_config.project_authors
        project_config.library_name = "libsample"
        project_config.library_name_suffix = "sample"
        project_config.library_description = "Sample library"
        project_config.tests_profiles = ["sampleinfo"]
        project_config.tests_glob_per_profile = ["*.dat"]
        project_config.tests_options_per_profile = ["-q"]
        project_config.test_data_files = ["sample.dat"]
        project_config.test_data_path = "test_data"
        project_config.test_data_repository = "log2timeline/dfvfs"

        with tempfile.TemporaryDirectory() as temp_dir:
            proj_root = os.path.join(temp_dir, "libsample")
            tools_dir = os.path.join(proj_root, "sampletools")
            os.makedirs(tools_dir)

            with open(
                os.path.join(proj_root, "Makefile.am"), "w", encoding="utf8"
            ) as fh:
                fh.write(
                    "SUBDIRS = \\\n\tlibcerror \\\n\tlibcrypto \\\n\tlibdl \\\n"
                    "\tlibsample\n"
                )
            with open(
                os.path.join(tools_dir, "samplemount.c"), "w", encoding="utf8"
            ) as fh:
                fh.write("")
            with open(
                os.path.join(proj_root, "synczlib.ps1"), "w", encoding="utf8"
            ) as fh:
                fh.write("")
            with open(
                os.path.join(proj_root, "synctestdata.sh"), "w", encoding="utf8"
            ) as fh:
                fh.write("")

            generator = scripts.ScriptFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(proj_root)

            with self._ChangeDirectory(proj_root):
                generator.Generate(project_config, writer)

            autogen_sh = os.path.join(proj_root, "autogen.sh")
            self.assertTrue(os.path.exists(autogen_sh))
            self.assertTrue(os.stat(autogen_sh).st_mode & stat.S_IEXEC)
            self.assertTrue(os.path.exists(os.path.join(proj_root, "builddokan.ps1")))
            self.assertTrue(os.path.exists(os.path.join(proj_root, "synczlib.ps1")))
            self.assertFalse(os.path.exists(os.path.join(proj_root, "syncbzip2.ps1")))

            with open(
                os.path.join(proj_root, "synctestdata.sh"), "r", encoding="utf8"
            ) as fh:
                sync_text = fh.read()
            self.assertIn("sample.dat", sync_text)
            self.assertIn("log2timeline/dfvfs", sync_text)


if __name__ == "__main__":
    unittest.main()
