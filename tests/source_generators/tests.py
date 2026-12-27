"""Tests for the source file generator for test source files."""

import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools.source_generators import tests as tests_generator

from tests import test_lib


class TestSourceFileGeneratorTest(test_lib.BaseTestCase):
    """Test source files generator tests."""

    def _CreateGenerator(self):
        """Creates a test source file generator."""
        source_directory = os.path.abspath(__file__)
        source_directory = os.path.dirname(source_directory)
        source_directory = os.path.dirname(source_directory)
        source_directory = os.path.dirname(source_directory)

        projects_directory = os.path.dirname(source_directory)
        data_directory = os.path.join(source_directory, "data")
        template_directory = os.path.join(data_directory, "source", "tests")

        return tests_generator.TestSourceFileGenerator(
            projects_directory, data_directory, template_directory
        )

    def _CreateProjectConfiguration(self):
        """Creates a project configuration with data files and tools."""
        project_configuration = configuration.ProjectConfiguration()
        project_configuration.project_name = "libnsfdb"
        project_configuration.project_year_of_creation = 2010
        project_configuration.project_authors = [
            "Joachim Metz <joachim.metz@gmail.com>"
        ]
        project_configuration.python_module_authors = (
            project_configuration.project_authors
        )
        project_configuration.python_module_name = "pynsfdb"
        project_configuration.python_module_year_of_creation = 2010
        project_configuration.python_module_tests = []
        project_configuration.python_module_tests_with_input = []
        project_configuration.tools_authors = project_configuration.project_authors
        project_configuration.tools_description = "Test tools"
        project_configuration.tools_directory = "nsfdbtools"
        project_configuration.tools_features = ["export_tool", "info_tool"]
        project_configuration.tools_names = ["nsfdbexport", "nsfdbinfo"]
        project_configuration.tools_tests = ["getopt", "output"]
        project_configuration.tools_tests_with_input = []
        project_configuration.tests_authors = project_configuration.project_authors
        project_configuration.library_name = "libnsfdb"
        project_configuration.library_name_suffix = "nsfdb"
        project_configuration.library_description = "Test library"
        project_configuration.library_tests = ["error", "notify"]
        project_configuration.library_tests_with_input = ["file", "support"]
        project_configuration.library_tests_with_data_input = [
            "file",
            "support",
            "corrupted_input",
        ]
        project_configuration.tests_data_files = ["file.1", "file.2"]
        project_configuration.tests_option_sets = []
        project_configuration.tests_export_tool_option_sets = []
        project_configuration.tests_export_tool_output = "files"
        project_configuration.tests_export_tool_profiles = ["nsfdbexport"]
        project_configuration.tests_info_tool_options = ""
        project_configuration.tests_info_tool_option_sets = []
        project_configuration.tests_info_tool_profiles = ["nsfdbinfo"]
        project_configuration.tests_verify_tool_option_sets = []
        project_configuration.tests_verify_tool_profiles = []
        return project_configuration

    def testGenerateAutotestFilesWithDataInput(self):
        """Tests generating test_library.at and test_tools.at with data files."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            test_library_path = os.path.join(temp_directory, "test_library.at")
            # pylint: disable=protected-access
            generator._GenerateSectionsFromOperationsFile(
                "test_library.at.yaml",
                "main",
                project_configuration,
                template_mappings,
                test_library_path,
            )
            with open(test_library_path, "r", encoding="utf8") as file_object:
                test_library_content = file_object.read()

            self.assertIn("RUN_TEST_BINARIES_WITH_DATA_INPUT(", test_library_content)
            self.assertIn("[file support corrupted_input]", test_library_content)
            self.assertIn("[file.1 file.2]", test_library_content)

            test_tools_path = os.path.join(temp_directory, "test_tools.at")
            # pylint: disable=protected-access
            generator._GenerateSectionsFromOperationsFile(
                "test_tools.at.yaml",
                "main",
                project_configuration,
                template_mappings,
                test_tools_path,
            )
            with open(test_tools_path, "r", encoding="utf8") as file_object:
                test_tools_content = file_object.read()

            self.assertIn(
                "TEST_FILE=`ath_fn_resolve_test_file "
                '"$abs_srcdir/data/test_data_file"`',
                test_tools_content,
            )
            self.assertIn(
                "TEST_FILE=`ath_fn_resolve_test_file "
                '"$abs_srcdir/data/tool_name_missing_source"`',
                test_tools_content,
            )
            self.assertIn(
                'TEST_FILE=`ath_fn_resolve_test_file "$abs_srcdir/data/file.1"`',
                test_tools_content,
            )
            self.assertIn("nsfdbinfo nsfdbexport", test_tools_content)
            self.assertIn("nsfdbexport with log and target options", test_tools_content)

    def testGenerateAutotestFilesWithoutDataInput(self):
        """Tests generating test_library.at and test_tools.at without data files."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        project_configuration.library_tests_with_data_input = []
        project_configuration.tests_data_files = []
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            test_library_path = os.path.join(temp_directory, "test_library.at")
            # pylint: disable=protected-access
            generator._GenerateSectionsFromOperationsFile(
                "test_library.at.yaml",
                "main",
                project_configuration,
                template_mappings,
                test_library_path,
            )
            with open(test_library_path, "r", encoding="utf8") as file_object:
                test_library_content = file_object.read()

            self.assertNotIn("RUN_TEST_BINARIES_WITH_DATA_INPUT", test_library_content)

            test_tools_path = os.path.join(temp_directory, "test_tools.at")
            # pylint: disable=protected-access
            generator._GenerateSectionsFromOperationsFile(
                "test_tools.at.yaml",
                "main",
                project_configuration,
                template_mappings,
                test_tools_path,
            )
            with open(test_tools_path, "r", encoding="utf8") as file_object:
                test_tools_content = file_object.read()

            self.assertNotIn("with data input", test_tools_content)
            self.assertNotIn(
                "nsfdbexport with log and target options", test_tools_content
            )
            self.assertIn("tool_name with help option", test_tools_content)


if __name__ == "__main__":
    unittest.main()
