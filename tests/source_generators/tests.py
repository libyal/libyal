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

    def testGenerateI18nTests(self):
        """Tests generating yal_test_i18n.c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            output_path = os.path.join(temp_directory, "nsfdb_test_i18n.c")
            # pylint: disable=protected-access
            template_filename = os.path.join(
                generator._templates_path, "yal_test_i18n.c"
            )
            # pylint: disable=protected-access
            generator._GenerateSection(
                template_filename, template_mappings, output_path
            )
            with open(output_path, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn('#include "../libnsfdb/libnsfdb_i18n.h"', content)
            self.assertIn("HAVE_NSFDB_TEST_FUNCTION_HOOK", content)
            self.assertIn("nsfdb_test_bindtextdomain_attempts_before_fail", content)
            self.assertIn("nsfdb_test_i18n_initialize(", content)
            self.assertIn('"libnsfdb_i18n_initialize"', content)

    def testGenerateNotifyTests(self):
        """Tests generating yal_test_notify.c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            output_path = os.path.join(temp_directory, "nsfdb_test_notify.c")
            # pylint: disable=protected-access
            template_filename = os.path.join(
                generator._templates_path, "yal_test_notify.c"
            )
            # pylint: disable=protected-access
            generator._GenerateSection(
                template_filename, template_mappings, output_path
            )
            with open(output_path, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn("HAVE_NSFDB_TEST_FUNCTION_HOOK", content)
            self.assertIn("nsfdb_test_fclose_attempts_before_fail", content)
            self.assertIn("nsfdb_test_notify_set_stream(", content)
            self.assertIn("nsfdb_test_notify_stream_close(", content)
            self.assertNotIn("TODO test libcnotify_stream_", content)

    def testGenerateToolsGetoptTests(self):
        """Tests generating yal_test_tools_getopt.c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            output_path = os.path.join(temp_directory, "nsfdb_test_tools_getopt.c")
            # pylint: disable=protected-access
            template_filename = os.path.join(
                generator._templates_path, "yal_test_tools_getopt.c"
            )
            # pylint: disable=protected-access
            generator._GenerateSection(
                template_filename, template_mappings, output_path
            )
            with open(output_path, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn('#include "../nsfdbtools/nsfdbtools_getopt.h"', content)
            self.assertIn("nsfdb_test_tools_getopt(", content)
            self.assertIn("nsfdb_test_tools_getopt_wrapped_fprint(", content)
            self.assertIn("nsfdb_test_tools_getopt_usage_fprint(", content)
            self.assertIn("nsfdb_test_tools_getopt_get_options_string(", content)
            self.assertIn("tmpfile()", content)
            self.assertIn('"nsfdbtools_getopt_wrapped_fprint"', content)
            self.assertIn('"nsfdbtools_getopt_usage_fprint"', content)
            self.assertIn('"nsfdbtools_getopt_get_options_string"', content)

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
            self.assertIn("nsfdb_test_function_hooks.h", content)
            self.assertIn("HAVE_NSFDB_TEST_FUNCTION_HOOKS", content)
            self.assertIn("tmpfile()", content)
            self.assertIn('"nsfdbtools_output_copyright_fprint"', content)
            self.assertNotIn("TODO add tests", content)

    def testGenerateToolsSignalTests(self):
        """Tests generating yal_test_tools_signal.c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            output_path = os.path.join(temp_directory, "nsfdb_test_tools_signal.c")
            # pylint: disable=protected-access
            template_filename = os.path.join(
                generator._templates_path, "yal_test_tools_signal.c"
            )
            # pylint: disable=protected-access
            generator._GenerateSection(
                template_filename, template_mappings, output_path
            )
            with open(output_path, "r", encoding="utf8") as file_object:
                content = file_object.read()

            self.assertIn("nsfdb_test_function_hooks.h", content)
            self.assertIn("HAVE_NSFDB_TEST_FUNCTION_HOOKS", content)
            self.assertIn("nsfdb_test_signal_attempts_before_fail", content)
            self.assertIn("nsfdb_test_tools_signal_attach(", content)
            self.assertIn("nsfdb_test_tools_signal_detach(", content)

    def testGenerateFunctionHooks(self):
        """Tests generating yal_test_function_hooks.h and .c."""
        generator = self._CreateGenerator()
        project_configuration = self._CreateProjectConfiguration()
        # pylint: disable=protected-access
        template_mappings = generator._GetTemplateMappings(project_configuration, None)

        with tempfile.TemporaryDirectory() as temp_directory:
            for suffix in ("h", "c"):
                output_path = os.path.join(
                    temp_directory, f"nsfdb_test_function_hooks.{suffix:s}"
                )
                # pylint: disable=protected-access
                template_filename = os.path.join(
                    generator._templates_path, f"yal_test_function_hooks.{suffix:s}"
                )
                # pylint: disable=protected-access
                generator._GenerateSection(
                    template_filename, template_mappings, output_path
                )
                with open(output_path, "r", encoding="utf8") as file_object:
                    content = file_object.read()

                self.assertIn("HAVE_NSFDB_TEST_FUNCTION_HOOKS", content)
                self.assertIn("nsfdb_test_setvbuf_attempts_before_fail", content)
                self.assertIn("nsfdb_test_signal_attempts_before_fail", content)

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

    def testHelperMethods(self):
        """Tests helper methods on TestSourceFileGenerator."""
        # pylint: disable=protected-access
        generator = self._CreateGenerator()
        project_config = self._CreateProjectConfiguration()

        self.assertEqual(
            generator._GetTestFunctionName(project_config, "file", "open"),
            "nsfdb_test_file_open",
        )
        self.assertEqual(
            generator._GetTestFunctionName(project_config, "file", "internal_read"),
            "nsfdb_test_internal_file_read",
        )

        for lib_name, type_name in (
            ("libbde", "volume"),
            ("libfvde", "volume"),
            ("libfsapfs", "container"),
            ("libfsext", "volume"),
            ("libfsfat", "volume"),
            ("libfshfs", "volume"),
            ("libfsntfs", "volume"),
            ("libfsrefs", "volume"),
            ("libluksde", "volume"),
            ("libqcow", "file"),
            ("libvshadow", "volume"),
        ):
            cfg = self._CreateProjectConfiguration()
            cfg.library_name = lib_name
            self.assertTrue(generator._GetTestOptions(cfg, type_name))

        cfg_qcow = self._CreateProjectConfiguration()
        cfg_qcow.library_name = "libqcow"
        self.assertEqual(generator._GetTypeSizeName(cfg_qcow, "file"), "media_size")
        cfg_ewf = self._CreateProjectConfiguration()
        cfg_ewf.library_name = "libewf"
        self.assertEqual(generator._GetTypeSizeName(cfg_ewf, "handle"), "media_size")
        self.assertEqual(generator._GetTypeSizeName(project_config, "file"), "size")

        with tempfile.TemporaryDirectory() as temp_dir:
            makefile_path = os.path.join(temp_dir, "Makefile.am")
            with open(makefile_path, "w", encoding="utf8") as fh:
                fh.write("sample_test_SOURCES = \\\n\tz.c \\\n\ta.c\n\nEXTRA = 1\n")
            generator._SortSources(makefile_path)
            with open(makefile_path, "r", encoding="utf8") as fh:
                sorted_text = fh.read()
            self.assertLess(sorted_text.index("a.c"), sorted_text.index("z.c"))

            data_dir = os.path.join(temp_dir, "tests", "data")
            os.makedirs(data_dir)
            with open(os.path.join(data_dir, "item.1"), "wb") as fh:
                fh.write(b"\x01\x02")
            with self._ChangeDirectory(temp_dir):
                self.assertEqual(generator._ReadTestDataFile("item"), b"\x01\x02")
                self.assertEqual(generator._ReadTestDataFile("missing"), b"")

    def testGenerateFullTestSuite(self):
        """Tests Generate on a complete mock project with library, python, and tools."""
        project_config = self._CreateProjectConfiguration()
        project_config.project_name = "libsample"
        project_config.project_features = ["python_bindings", "tools"]
        project_config.library_name = "libsample"
        project_config.library_name_suffix = "sample"
        project_config.python_module_name = "pysample"
        project_config.tools_directory = "sampletools"
        project_config.tools_names = ["sampleexport", "sampleinfo", "sampleverify"]
        project_config.tools_features = ["export_tool", "info_tool", "verify_tool"]
        project_config.tools_tests = ["getopt", "info_handle", "output"]
        project_config.tests_profiles = ["sampleinfo"]
        project_config.tests_verify_tool_profiles = ["sampleverify"]

        sep = "/* " + "-" * 73 + "\n"
        sep_end = " * " + "-" * 73 + " */\n"
        include_header = (
            sep + " * Support functions\n" + sep_end + "LIBSAMPLE_EXTERN \\\n"
            "const char *libsample_get_version(\n     void );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_check_file_signature(\n     const char *filename,\n"
            "     libsample_error_t **error );\n"
            + sep
            + " * Error functions\n"
            + sep_end
            + "LIBSAMPLE_EXTERN \\\n"
            "void libsample_error_free(\n     libsample_error_t **error );\n"
            + sep
            + " * Notify functions\n"
            + sep_end
            + "LIBSAMPLE_EXTERN \\\n"
            "void libsample_notify_set_verbose(\n     int verbose );\n"
            + sep
            + " * File functions\n"
            + sep_end
            + "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_initialize(\n     libsample_file_t **file,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_free(\n     libsample_file_t **file,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_open(\n     libsample_file_t *file,\n"
            "     const char *filename,\n     int access_flags,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_close(\n     libsample_file_t *file,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_get_size(\n     libsample_file_t *file,\n"
            "     size64_t *size,\n     libsample_error_t **error );\n"
        )
        file_header = (
            "typedef struct libsample_internal_file libsample_internal_file_t;\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_initialize(\n     libsample_file_t **file,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_free(\n     libsample_file_t **file,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_open(\n     libsample_file_t *file,\n"
            "     const char *filename,\n     int access_flags,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_close(\n     libsample_file_t *file,\n"
            "     libsample_error_t **error );\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_file_get_size(\n     libsample_file_t *file,\n"
            "     size64_t *size,\n     libsample_error_t **error );\n"
        )
        record_header = (
            "typedef struct libsample_record libsample_record_t;\n"
            "int libsample_record_initialize(\n     libsample_record_t **record,\n"
            "     libcerror_error_t **error );\n"
            "int libsample_record_free(\n     libsample_record_t **record,\n"
            "     libcerror_error_t **error );\n"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            proj_root = os.path.join(temp_dir, "libsample")
            os.makedirs(os.path.join(proj_root, "include"))
            os.makedirs(os.path.join(proj_root, "libsample"))
            os.makedirs(os.path.join(proj_root, "tests"))

            with open(
                os.path.join(proj_root, "include", "libsample.h.in"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write(include_header)
            with open(
                os.path.join(proj_root, "libsample", "Makefile.am"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write(
                    "libsample_la_SOURCES = \\\n\tlibsample_file.h \\\n"
                    "\tlibsample_i18n.h \\\n"
                    "\tlibsample_record.h \\\n\tlibsample_io_handle.h\n\n"
                    "libsample_la_LIBADD = \\\n\t@LIBCERROR_LIBADD@\n"
                )
            with open(
                os.path.join(proj_root, "libsample", "libsample_i18n.h"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write(
                    "int libsample_i18n_initialize(\n"
                    "     libcerror_error_t **error );\n"
                )
            with open(
                os.path.join(proj_root, "libsample", "libsample_file.h"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write(file_header)
            with open(
                os.path.join(proj_root, "libsample", "libsample_record.h"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write(record_header)
            with open(
                os.path.join(proj_root, "libsample", "libsample_io_handle.h"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write("int libsample_io_handle_clear(\n     void );\n")

            data_directory = self._GetDataDirectory()
            template_directory = os.path.join(data_directory, "source", "tests")
            generator = tests_generator.TestSourceFileGenerator(
                temp_dir, data_directory, template_directory
            )

            with self._ChangeDirectory(proj_root):
                generator.Generate(project_config, None)

            for expected in (
                "Makefile.am",
                "atlocal.in",
                "runtests.py",
                "sample_test_error.c",
                "sample_test_file.c",
                "sample_test_i18n.c",
                "sample_test_notify.c",
                "sample_test_record.c",
                "sample_test_support.c",
                "sample_test_tools_getopt.c",
                "sample_test_tools_info_handle.c",
                "pysample_test_file.py",
                "pysample_test_support.py",
                "test_library.at",
                "test_macros.at",
                "test_manpages.at",
                "test_python_module.at",
                "test_tools.at",
            ):
                self.assertTrue(
                    os.path.exists(os.path.join(proj_root, "tests", expected)),
                    f"Missing generated test file: {expected:s}",
                )

            with open(
                os.path.join(proj_root, "tests", "Makefile.am"), "r", encoding="utf8"
            ) as fh:
                makefile_content = fh.read()

            self.assertIn("sample_test_i18n_SOURCES =", makefile_content)
            self.assertIn("sample_test_i18n_LDADD =", makefile_content)
            self.assertIn("sample_test_tools_getopt_SOURCES =", makefile_content)
            self.assertIn("sample_test_tools_getopt_LDADD =", makefile_content)


if __name__ == "__main__":
    unittest.main()
