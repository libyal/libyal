"""Tests for the source file generator for document files."""

import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import output_writers
from yaldevtools.source_generators import documents

from tests import test_lib


class DocumentFileGeneratorTest(test_lib.BaseTestCase):
    """Document file generator tests."""

    def testGenerateFreshAndExisting(self):
        """Tests Generate for both new and existing AUTHORS and README files."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "documents")

        project_config = configuration.ProjectConfiguration()
        project_config.project_name = "libsample"
        project_config.project_description = "libsample is a sample library."
        project_config.project_status = "experimental"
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

        with tempfile.TemporaryDirectory() as temp_dir:
            generator = documents.DocumentFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(temp_dir)

            with self._ChangeDirectory(temp_dir):
                generator.Generate(project_config, writer)

            with open(
                os.path.join(temp_dir, "AUTHORS"), "r", encoding="utf8"
            ) as file_object:
                authors_text = file_object.read()
            self.assertIn("Acknowledgements: libsample", authors_text)

            # Append custom acknowledgements and README middle lines, regenerate.
            with open(
                os.path.join(temp_dir, "AUTHORS"), "a", encoding="utf8"
            ) as file_object:
                file_object.write("Extra Contributor\n")

            readme_path = os.path.join(temp_dir, "README")
            with open(readme_path, "r", encoding="utf8") as file_object:
                readme_lines = file_object.readlines()
            readme_lines.insert(7, "Custom project notes.\n")
            with open(readme_path, "w", encoding="utf8") as file_object:
                file_object.writelines(readme_lines)

            with self._ChangeDirectory(temp_dir):
                generator.Generate(project_config, writer)

            with open(
                os.path.join(temp_dir, "AUTHORS"), "r", encoding="utf8"
            ) as file_object:
                self.assertIn("Extra Contributor", file_object.read())
            with open(readme_path, "r", encoding="utf8") as file_object:
                self.assertIn("Custom project notes.", file_object.read())


if __name__ == "__main__":
    unittest.main()
