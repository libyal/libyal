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

            test_macros_path = os.path.join(temp_directory, "test_macros.at")
            # pylint: disable=protected-access
            generator._GenerateSectionsFromOperationsFile(
                "test_macros.at.yaml",
                "main",
                project_configuration,
                template_mappings,
                test_macros_path,
            )
            with open(test_macros_path, "r", encoding="utf8") as file_object:
                test_macros_content = file_object.read()

            self.assertIn("m4_define([RUN_TEST_BINARIES],", test_macros_content)
            self.assertIn(
                "m4_define([RUN_TEST_BINARIES_WITH_DATA_INPUT],", test_macros_content
            )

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

            test_macros_path = os.path.join(temp_directory, "test_macros.at")
            # pylint: disable=protected-access
            generator._GenerateSectionsFromOperationsFile(
                "test_macros.at.yaml",
                "main",
                project_configuration,
                template_mappings,
                test_macros_path,
            )
            with open(test_macros_path, "r", encoding="utf8") as file_object:
                test_macros_content = file_object.read()

            self.assertIn("m4_define([RUN_TEST_BINARIES],", test_macros_content)
            self.assertNotIn("RUN_TEST_BINARIES_WITH_DATA_INPUT", test_macros_content)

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
            self.assertIn("RUN_TEST_NSFDBTOOL_ONLY_STATUS(", test_tools_content)
            self.assertIn("[-l tmp_nsfdb_test_tools.log]", test_tools_content)

    def testGenerateToolsOptionStatusTests(self):
        """Tests generating tool CLI option status tests in test_tools.at."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        project_configuration.project_name = "libevtx"
        project_configuration.library_name = "libevtx"
        project_configuration.library_name_suffix = "evtx"
        project_configuration.tools_directory = "evtxtools"
        project_configuration.tools_names = ["evtxexport", "evtxinfo"]
        project_configuration.export_tool_features = ["codepage"]
        project_configuration.info_tool_features = ["codepage"]
        project_configuration.tests_data_files = []
        project_configuration.tests_export_tool_output = "stdout"
        project_configuration.tests_export_tool_profiles = ["evtxexport"]
        project_configuration.tests_export_tool_option_tests = [
            ["-f xml", 0],
            ["-L invalid", 1],
        ]
        project_configuration.tests_info_tool_profiles = ["evtxinfo"]
        project_configuration.tests_info_tool_option_tests = [["-q", 0]]

        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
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
                "m4_define([RUN_TEST_EVTXTOOL_ONLY_STATUS],", test_tools_content
            )
            self.assertIn("[-v]", test_tools_content)
            self.assertIn("[-c windows-1252]", test_tools_content)
            self.assertIn("[-c invalid-codepage]", test_tools_content)
            self.assertIn("[-l tmp_evtx_test_tools.log]", test_tools_content)
            self.assertIn("[-f xml]", test_tools_content)
            self.assertIn("[-L invalid]", test_tools_content)
            self.assertIn("[-q]", test_tools_content)
            self.assertIn("test_inputs_evtxinfo)", test_tools_content)
            self.assertIn("test_inputs_evtxexport)", test_tools_content)

    def testGenerateToolsOutputTests(self):
        """Tests generating yal_test_tools_output.c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            output_path = os.path.join(temp_directory, "nsfdb_test_tools_output.c")
            # pylint: disable=protected-access
            template_filename = os.path.join(
                generator._templates_path, "yal_test_tools_output.c"
            )
            # pylint: disable=protected-access
            generator._GenerateSection(
                template_filename, template_mappings, output_path
            )
            with open(output_path, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn("nsfdb_test_tools_output_copyright_fprint(", content)
            self.assertIn("nsfdb_test_tools_output_version_fprint(", content)
            self.assertIn("nsfdb_test_tools_output_version_detailed_fprint(", content)
            self.assertIn("tmpfile()", content)
            self.assertIn('"nsfdbtools_output_copyright_fprint"', content)
            self.assertNotIn("TODO add tests", content)

    def testGenerateToolsInfoHandleTests(self):
        """Tests generating yal_test_tools_info_handle.c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        project_configuration.info_tool_features = ["codepage"]
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            # Test default generation without an info_handle.h file.
            # pylint: disable=protected-access
            generator._projects_directory = temp_directory
            output_path = os.path.join(temp_directory, "nsfdb_test_tools_info_handle.c")
            # pylint: disable=protected-access
            result = generator._GenerateToolsInfoHandleTests(
                project_configuration,
                template_mappings,
                None,
                output_filename=output_path,
            )
            self.assertTrue(result)

            with open(output_path, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn("nsfdb_test_tools_info_handle_initialize(", content)
            self.assertIn("nsfdb_test_tools_info_handle_free(", content)
            self.assertIn("nsfdb_test_tools_info_handle_signal_abort(", content)
            self.assertIn("nsfdb_test_tools_info_handle_set_ascii_codepage(", content)
            self.assertIn("nsfdb_test_tools_info_handle_open(", content)
            self.assertIn("nsfdb_test_tools_info_handle_close(", content)

            # Test header-driven 3-arg initialize, 4-arg open_input, close_input.
            header_dir = os.path.join(temp_directory, "libnsfdb", "nsfdbtools")
            os.makedirs(header_dir)
            with open(
                os.path.join(header_dir, "info_handle.h"), "w", encoding="utf8"
            ) as file_object:
                file_object.write(
                    "int info_handle_initialize(\n"
                    "     info_handle_t **info_handle,\n"
                    "     int unattended_mode,\n"
                    "     libcerror_error_t **error );\n"
                    "int info_handle_free(\n"
                    "     info_handle_t **info_handle,\n"
                    "     libcerror_error_t **error );\n"
                    "int info_handle_signal_abort(\n"
                    "     info_handle_t *info_handle,\n"
                    "     libcerror_error_t **error );\n"
                    "int info_handle_open_input(\n"
                    "     info_handle_t *info_handle,\n"
                    "     system_character_t * const * filenames,\n"
                    "     int number_of_filenames,\n"
                    "     libcerror_error_t **error );\n"
                    "int info_handle_close_input(\n"
                    "     info_handle_t *info_handle,\n"
                    "     libcerror_error_t **error );\n"
                )

            output_path_custom_sig = os.path.join(
                temp_directory, "nsfdb_test_tools_info_handle_multi.c"
            )
            # pylint: disable=protected-access
            result = generator._GenerateToolsInfoHandleTests(
                project_configuration,
                template_mappings,
                None,
                output_filename=output_path_custom_sig,
            )
            self.assertTrue(result)

            with open(output_path_custom_sig, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn(
                "info_handle_initialize(\n\t          &info_handle,\n\t          0,",
                content,
            )
            self.assertIn("nsfdb_test_tools_info_handle_open_input(", content)
            self.assertIn(
                "info_handle_open_input(\n\t          NULL,\n\t          NULL,\n"
                "\t          0,",
                content,
            )
            self.assertIn("nsfdb_test_tools_info_handle_close_input(", content)
            self.assertNotIn("set_ascii_codepage", content)

            # Test preserving files with custom test functions.
            with open(output_path_custom_sig, "a", encoding="utf8") as file_object:
                file_object.write(
                    "\n/* Custom test\n */\n"
                    "int nsfdb_test_tools_info_handle_custom(\n     void )\n"
                    "{\n\treturn( 1 );\n}\n"
                )

            # pylint: disable=protected-access
            result = generator._GenerateToolsInfoHandleTests(
                project_configuration,
                template_mappings,
                None,
                output_filename=output_path_custom_sig,
            )
            self.assertFalse(result)


if __name__ == "__main__":
    unittest.main()
