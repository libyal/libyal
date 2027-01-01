"""The source file generator for test source files."""

import logging
import os
import re
import stat

from yaldevtools import resources
from yaldevtools import source_file
from yaldevtools.source_generators import interface


class TestSourceFileGenerator(interface.SourceFileGenerator):
    """Test source file generator."""

    _PYTHON_FUNCTION_NAMES = ("support",)

    # TODO: replace by type specific test scripts.
    _PYTHON_FUNCTION_WITH_INPUT_NAMES = ("file", "handle", "volume")

    def _FormatTestData(self, data):
        """Formats the test data as a C byte array.

        Args:
          data (bytes): data.

        Returns:
          str: data as a C byte array.
        """
        # TODO: print text as text?

        hexadecimal_lines = []
        data_size = len(data)
        for block_index in range(0, data_size, 16):
            data_string = data[block_index : block_index + 16]

            hexadecimal_string = ", ".join(
                [f"0x{byte_value:02x}" for byte_value in data_string[0:16]]
            )
            if len(data_string) < 16 or block_index + 16 == data_size:
                hexadecimal_lines.append(f"\t{hexadecimal_string:s}")
            else:
                hexadecimal_lines.append(f"\t{hexadecimal_string:s},")

        return "\n".join(hexadecimal_lines)

    def _GenerateAPISupportTests(
        self,
        project_configuration,
        template_mappings,
        include_header_file,
        test_options,
        output_writer,
    ):
        """Generates an API support tests source file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          include_header_file (LibraryIncludeHeaderFile): library include header
              file.
          test_options (list[tuple[str, str]]): test options.
          output_writer (OutputWriter): output writer.
        """
        if include_header_file:
            signature_type = include_header_file.GetCheckSignatureType()
        else:
            signature_type = None

        templates_path = os.path.join(self._templates_path, "yal_test_support")

        output_filename = (
            f"{project_configuration.library_name_suffix:s}_test_support.c"
        )
        output_filename = os.path.join("tests", output_filename)

        # TODO: add check for has codepage function for libsigscan and include
        # libcerror.
        if signature_type:
            template_mappings["signature_type"] = signature_type

        template_filename = os.path.join(templates_path, "header.c")
        self._GenerateSection(template_filename, template_mappings, output_filename)

        if signature_type:
            template_filename = os.path.join(templates_path, "includes-with_input.c")
        else:
            template_filename = os.path.join(templates_path, "includes.c")

        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )
        for support_function in (
            "get_version",
            "get_access_flags_read",
            "get_codepage",
            "set_codepage",
        ):
            if not include_header_file or not include_header_file.HasFunction(
                support_function
            ):
                continue

            template_filename = f"{support_function:s}.c"
            template_filename = os.path.join(templates_path, template_filename)
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        if signature_type:
            template_filename = os.path.join(templates_path, "check_signature.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            test_getopt_string = []
            test_options_variable_declarations = []
            for option, argument in test_options:
                getopt_string = option
                if argument:
                    getopt_string = f"{getopt_string:s}:"

                test_getopt_string.append(getopt_string)

                if argument == "offset":
                    test_options_variable_declarations.extend(
                        [
                            "\tlibcerror_error_t *error = NULL;",
                            f"\tsystem_character_t *option_{argument:s} = NULL;",
                            f"\toff64_t {signature_type:s}_offset = 0;",
                            "\tsize_t string_length = 0;",
                            "\tint result = 0;",
                        ]
                    )

            variable_declaration = "\tsystem_character_t *source = NULL;"
            test_options_variable_declarations.append(variable_declaration)

            template_mappings["test_getopt_string"] = "".join(test_getopt_string)
            template_mappings["test_options_variable_declarations"] = "\n".join(
                sorted(test_options_variable_declarations)
            )
            template_filename = os.path.join(
                templates_path, "main-start-with_source-start.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            del template_mappings["test_getopt_string"]
            del template_mappings["test_options_variable_declarations"]

            switch_case_unused = []
            for option, argument in test_options:
                if argument == "offset":
                    template_mappings["test_option"] = option
                    template_mappings["test_option_argument"] = argument

                    template_filename = os.path.join(
                        templates_path, "main-start-with_source-switch_case.c"
                    )
                    self._GenerateSection(
                        template_filename,
                        template_mappings,
                        output_filename,
                        access_mode="a",
                    )
                    del template_mappings["test_option"]
                    del template_mappings["test_option_argument"]

                else:
                    switch_case_unused.append(
                        f"\t\t\tcase (system_integer_t) '{option:s}':"
                    )

            if switch_case_unused:
                template_mappings["test_options_switch_case_unused"] = "\n".join(
                    switch_case_unused
                )
                template_filename = os.path.join(
                    templates_path, "main-start-with_source-switch_case_unused.c"
                )
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )
                del template_mappings["test_options_switch_case_unused"]

            template_filename = os.path.join(
                templates_path, "main-start-with_source-end.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            if "offset" in [argument for _, argument in test_options]:
                template_filename = os.path.join(templates_path, "main-option_offset.c")
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )

            template_filename = os.path.join(templates_path, "main-body_with_input.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            if "offset" in [argument for _, argument in test_options]:
                template_filename = "main-end_with_offset.c"
            else:
                template_filename = "main-end_with_input.c"

            template_filename = os.path.join(templates_path, template_filename)
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
        else:
            template_filename = os.path.join(templates_path, "main.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        if signature_type:
            del template_mappings["signature_type"]

        self._SortIncludeHeaders(project_configuration, output_filename)
        self._SortVariableDeclarations(output_filename)

    def _GenerateExistingFunction(
        self,
        test_function_name,
        test_source_file,
        output_writer,
        output_filename,
        access_mode="w",
    ):
        """Writes an existing function to the output.

        Args:
          test_function_name (str): name of the test function.
          test_source_file (TestSourceFile): test source file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          access_mode (Optional[str]): output file access mode.

        Returns:
          bool: True if there was an existing function, False otherwise.
        """
        if not test_source_file:
            return False

        existing_test_function = test_source_file.functions.get(
            test_function_name, None
        )
        if not existing_test_function:
            return False

        output_data = "\n".join(existing_test_function)
        output_writer.WriteFile(output_filename, output_data, access_mode=access_mode)
        return True

    def _GetInfoHandleSignatures(self, project_configuration):
        """Retrieves info_handle function signatures and argument counts.

        Args:
          project_configuration (ProjectConfiguration): project configuration.

        Returns:
          dict[str, int]: argument counts per info_handle function name.
        """
        header_path = None
        if (
            self._projects_directory
            and project_configuration.library_name
            and project_configuration.tools_directory
        ):
            header_path = os.path.join(
                self._projects_directory,
                project_configuration.library_name,
                project_configuration.tools_directory,
                "info_handle.h",
            )

        if header_path and os.path.exists(header_path):
            with open(header_path, "r", encoding="utf8") as file_object:
                header_text = file_object.read()

            signatures = {}
            for match in re.finditer(
                r"^int\s+(info_handle_\w+)\s*\(([^;]*?)\)\s*;",
                header_text,
                re.MULTILINE | re.DOTALL,
            ):
                arguments = [
                    argument.strip()
                    for argument in match.group(2).split(",")
                    if argument.strip()
                ]
                signatures[match.group(1)] = len(arguments)

            if signatures:
                return signatures

        signatures = {
            "info_handle_initialize": 2,
            "info_handle_free": 2,
            "info_handle_signal_abort": 2,
            "info_handle_open": 3,
            "info_handle_close": 2,
        }
        if project_configuration.HasInfoToolFeatureCodepage():
            signatures["info_handle_set_ascii_codepage"] = 3

        return signatures

    def _GenerateToolsInfoHandleTests(
        self,
        project_configuration,
        template_mappings,
        output_writer,
        output_filename=None,
    ):
        """Generates a tools info_handle tests source file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          output_writer (OutputWriter): output writer.
          output_filename (Optional[str]): path of the output file.

        Returns:
          bool: True if the file was generated, False if skipped.
        """
        library_name_suffix = project_configuration.library_name_suffix
        if not output_filename:
            output_filename = os.path.join(
                "tests", f"{library_name_suffix:s}_test_tools_info_handle.c"
            )

        signatures = self._GetInfoHandleSignatures(project_configuration)

        initialize_template = (
            "initialize-with_option.c"
            if signatures.get("info_handle_initialize", 2) == 3
            else "initialize.c"
        )
        test_entries = [
            (
                "info_handle_initialize",
                f"{library_name_suffix:s}_test_tools_info_handle_initialize",
                initialize_template,
            ),
            (
                "info_handle_free",
                f"{library_name_suffix:s}_test_tools_info_handle_free",
                "free.c",
            ),
        ]
        if "info_handle_signal_abort" in signatures:
            test_entries.append(
                (
                    "info_handle_signal_abort",
                    f"{library_name_suffix:s}_test_tools_info_handle_signal_abort",
                    "signal_abort.c",
                )
            )
        if "info_handle_set_ascii_codepage" in signatures:
            test_entries.append(
                (
                    "info_handle_set_ascii_codepage",
                    (
                        f"{library_name_suffix:s}_test_tools_info_handle_"
                        "set_ascii_codepage"
                    ),
                    "set_ascii_codepage.c",
                )
            )

        open_function = None
        if "info_handle_open_input" in signatures:
            open_function = "info_handle_open_input"
        elif "info_handle_open" in signatures:
            open_function = "info_handle_open"

        if open_function:
            open_template = (
                "open-multi_source.c" if signatures[open_function] == 4 else "open.c"
            )
            test_entries.append(
                (
                    open_function,
                    f"{library_name_suffix:s}_test_tools_{open_function:s}",
                    open_template,
                )
            )

        close_function = None
        if "info_handle_close_input" in signatures:
            close_function = "info_handle_close_input"
        elif "info_handle_close" in signatures:
            close_function = "info_handle_close"

        if close_function:
            test_entries.append(
                (
                    close_function,
                    f"{library_name_suffix:s}_test_tools_{close_function:s}",
                    "close.c",
                )
            )

        test_source_file = None
        if os.path.exists(output_filename):
            test_source_file = source_file.TestSourceFile(output_filename)
            try:
                test_source_file.Read(project_configuration)
            except OSError:
                logging.warning(
                    f"Unable to read test source file: {test_source_file.path:s}"
                )
                return False

            standard_test_names = {entry[1] for entry in test_entries}
            custom_test_names = set(test_source_file.functions) - standard_test_names
            if custom_test_names:
                logging.info(
                    f"Preserving custom tools info_handle tests in: {output_filename:s}"
                )
                return False

        templates_path = os.path.join(
            self._templates_path, "yal_test_tools_info_handle"
        )
        if open_function:
            template_mappings["info_handle_open_function"] = open_function
        if close_function:
            template_mappings["info_handle_close_function"] = close_function

        template_filename = os.path.join(templates_path, "header.c")
        self._GenerateSection(template_filename, template_mappings, output_filename)

        library_name_suffix_upper = library_name_suffix.upper()
        tests_to_run_lines = []
        for function_name, test_function_name, template_name in test_entries:
            if not (
                output_writer
                and self._GenerateExistingFunction(
                    test_function_name,
                    test_source_file,
                    output_writer,
                    output_filename,
                    access_mode="a",
                )
            ):
                template_filename = os.path.join(templates_path, template_name)
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )

            if tests_to_run_lines:
                tests_to_run_lines.append("")

            tests_to_run_lines.extend(
                [
                    f"\t{library_name_suffix_upper:s}_TEST_RUN(",
                    f'\t "{function_name:s}",',
                    f"\t {test_function_name:s} );",
                ]
            )

        template_mappings["tests_to_run"] = "\n".join(tests_to_run_lines)
        template_filename = os.path.join(templates_path, "main.c")
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )
        del template_mappings["tests_to_run"]
        if open_function:
            del template_mappings["info_handle_open_function"]
        if close_function:
            del template_mappings["info_handle_close_function"]

        self._SortIncludeHeaders(project_configuration, output_filename)
        return True

    def _GenerateTestFunctions(
        self,
        project_configuration,
        template_mappings,
        output_writer,
        output_filename,
        with_input=False,
        with_offset=False,
    ):
        """Generates the test functions.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          with_input (Optional[bool]): True if tests require input data.
          with_offset (Optional[bool]): True if tests require offset support.
        """
        output_filename = (
            f"{project_configuration.library_name_suffix:s}_test_functions.h"
        )
        output_filename = os.path.join("tests", output_filename)
        self._GenerateTestFunctionsHeader(
            project_configuration,
            template_mappings,
            output_writer,
            output_filename,
            with_input=with_input,
            with_offset=with_offset,
        )
        output_filename = (
            f"{project_configuration.library_name_suffix:s}_test_functions.c"
        )
        output_filename = os.path.join("tests", output_filename)
        self._GenerateTestFunctionsSource(
            project_configuration,
            template_mappings,
            output_writer,
            output_filename,
            with_input=with_input,
            with_offset=with_offset,
        )

    def _GenerateTestFunctionsHeader(
        self,
        project_configuration,
        template_mappings,
        output_writer,
        output_filename,
        with_input=False,
        with_offset=False,
    ):
        """Generates the test functions header file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          with_input (Optional[bool]): True if tests require input data.
          with_offset (Optional[bool]): True if tests require offset support.
        """
        if not with_input:
            return

        templates_path = os.path.join(self._templates_path, "yal_test_functions")

        template_filename = os.path.join(templates_path, "header.h")
        self._GenerateSection(template_filename, template_mappings, output_filename)

        if with_offset:
            template_filename = os.path.join(templates_path, "with_offset.h")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        # TODO: make check more generic based on the source itself.
        if project_configuration.library_name == "libcfile":
            template_filename = os.path.join(templates_path, "get_temporary_filename.h")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        # TODO: make check more generic based on the source itself.
        if project_configuration.library_name not in (
            "libcfile",
            "libsmdev",
            "libtableau",
        ):
            template_filename = os.path.join(templates_path, "file_io_handle.h")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        template_filename = os.path.join(templates_path, "footer.h")
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )

    def _GenerateTestFunctionsSource(
        self,
        project_configuration,
        template_mappings,
        output_writer,
        output_filename,
        with_input=False,
        with_offset=False,
    ):
        """Generates the test functions source file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          with_input (Optional[bool]): True if tests require input data.
          with_offset (Optional[bool]): True if tests require offset support.
        """
        if not with_input:
            return

        templates_path = os.path.join(self._templates_path, "yal_test_functions")

        template_filename = os.path.join(templates_path, "header.c")
        self._GenerateSection(template_filename, template_mappings, output_filename)

        if with_offset:
            template_filename = os.path.join(templates_path, "with_offset.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        # TODO: make check more generic based on the source itself.
        if project_configuration.library_name == "libcfile":
            template_filename = os.path.join(templates_path, "get_temporary_filename.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        # TODO: make check more generic based on the source itself.
        if project_configuration.library_name not in (
            "libcfile",
            "libsmdev",
            "libtableau",
        ):
            template_filename = os.path.join(templates_path, "file_io_handle.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

    # pylint: disable=too-many-arguments
    def _GenerateMakefileAM(
        self,
        project_configuration,
        template_mappings,
        include_header_file,
        makefile_am_file,
        api_functions,
        api_functions_with_input,
        api_types,
        api_types_with_open,
        api_pseudo_types,
        internal_functions,
        internal_types,
        internal_types_with_bfio,
        python_module_types,
        output_writer,
    ):
        """Generates a tests Makefile.am file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          include_header_file (LibraryIncludeHeaderFile): library include header
              file.
          makefile_am_file (LibraryMakefileAMFile): library Makefile.am file.
          api_functions (list[str]): names of API functions to test.
          api_functions_with_input (list[str]): names of API functions to test
              with input data.
          api_types (list[str]): names of API types to test.
          api_types_with_open (list[str]): names of API types that have an open
              function and should be tested with input data.
          api_pseudo_types (list[str]): names of API pseudo types to test.
          internal_functions (list[str]): names of internal functions to test.
          internal_types (list[str]): names of internal types to test.
          internal_types_with_bfio (list[str]): names of internal types that use
              libbfio to test.
          python_module_types (list[str]): names of Python module types to test.
          output_writer (OutputWriter): output writer.
        """
        test_binaries = set(api_functions)
        test_binaries = test_binaries.union(set(api_functions_with_input))
        test_binaries = test_binaries.union(set(api_types))
        test_binaries = test_binaries.union(set(api_types_with_open))
        test_binaries = test_binaries.union(set(api_pseudo_types))
        test_binaries = test_binaries.union(set(internal_functions))
        test_binaries = test_binaries.union(set(internal_types))
        test_binaries = test_binaries.union(set(internal_types_with_bfio))

        templates_path = os.path.join(self._templates_path, "Makefile.am")
        output_filename = os.path.join("tests", "Makefile.am")

        # Note that $(check_SCRIPTS) needs to be escaped
        tests = ["\\$(check_SCRIPTS)"]
        check_autotests = []

        if (
            api_functions
            or api_functions_with_input
            or api_types
            or api_types_with_open
            or api_pseudo_types
        ):
            check_autotests.extend(["test_library", "test_manpages"])

        if project_configuration.HasTools():
            check_autotests.append("test_tools")

        with_tools = False
        with_info_tool = False
        # TODO: use tools_features to generate tools_names
        for tool_name_suffix in ("export", "info", "verify"):
            tool_name = "".join(
                [project_configuration.library_name_suffix, tool_name_suffix]
            )
            if tool_name in project_configuration.tools_names:
                if tool_name_suffix == "info":
                    with_info_tool = True

        check_python_scripts = []

        python_module_name = project_configuration.python_module_name

        if project_configuration.HasPythonModule():
            for python_module_test in project_configuration.python_module_tests:
                test_script = f"{python_module_name:s}_test_{python_module_test:s}.py"
                check_python_scripts.append(test_script)

            for (
                python_module_test
            ) in project_configuration.python_module_tests_with_input:
                test_script = f"{python_module_name:s}_test_{python_module_test:s}.py"
                check_python_scripts.append(test_script)

        if project_configuration.HasPythonModule():
            python_module_name_upper = python_module_name.upper()
            tests.append(f"$(TESTS_{python_module_name_upper:s})")

        check_programs = []
        for test in sorted(test_binaries):
            check_program = (
                f"{project_configuration.library_name_suffix:s}_test_{test:s}"
            )
            check_programs.append(check_program)

        if with_tools or (
            project_configuration.HasTools()
            and "getopt" in (project_configuration.tools_tests or [])
        ):
            test_binaries.add("tools_getopt")
            check_program = (
                f"{project_configuration.library_name_suffix:s}_test_tools_getopt"
            )
            check_programs.append(check_program)

        if with_tools:
            test_binaries.add("tools_output")
            check_program = (
                f"{project_configuration.library_name_suffix:s}_test_tools_output"
            )
            check_programs.append(check_program)

            test_binaries.add("tools_signal")
            check_program = (
                f"{project_configuration.library_name_suffix:s}_test_tools_signal"
            )
            check_programs.append(check_program)

        if with_info_tool:
            test_binaries.add("tools_info_handle")
            check_program = (
                f"{project_configuration.library_name_suffix:s}_test_tools_info_handle"
            )
            check_programs.append(check_program)

        check_programs = sorted(check_programs)

        if makefile_am_file:
            am_cppflags = list(makefile_am_file.cppflags)
        else:
            am_cppflags = []

        if api_functions_with_input or api_types_with_open:
            # Add libcsystem before non libyal cppflags.
            index = 0
            while index < len(am_cppflags):
                cppflag = am_cppflags[index]
                if not cppflag.startswith("lib") or cppflag == "libcrypto":
                    break
                index += 1

        cppflags = []
        for name in am_cppflags:
            name_upper = name.upper()
            cppflags.append(f"@{name_upper:s}_CPPFLAGS@")

        library_name_upper = project_configuration.library_name.upper()
        cppflag = f"@{library_name_upper:s}_DLL_IMPORT@"
        cppflags.append(cppflag)

        template_mappings["cppflags"] = " \\\n".join(
            [f"\t{name:s}" for name in cppflags]
        )
        template_mappings["check_autotests"] = " \\\n".join(
            [f"\t{filename:s}" for filename in check_autotests]
        )
        template_mappings["check_python_scripts"] = " \\\n".join(
            [f"\t{filename:s}" for filename in sorted(check_python_scripts)]
        )
        template_mappings["check_programs"] = " \\\n".join(
            [f"\t{filename:s}" for filename in check_programs]
        )
        template_mappings["tests"] = " \\\n".join(
            [f"\t{filename:s}" for filename in tests]
        )
        template_names = []

        if project_configuration.HasTools():
            template_names.append("automake_options.am")

        template_names.extend(["flags.am", "body.am", "autotests.am"])

        if project_configuration.HasPythonModule():
            template_names.append("autotests-python.am")

        template_names.append("programs.am")

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]
        self._GenerateSections(template_filenames, template_mappings, output_filename)

        # TODO: add support for read_file_io_handle tests
        # TODO: add support for rwlock tests
        for group_name in sorted(test_binaries):
            if group_name in api_functions or group_name in internal_functions:
                has_error_argument = group_name == "i18n" or (
                    include_header_file
                    and include_header_file.HasErrorArgument(group_name)
                )
                if (
                    project_configuration.library_name != "libcerror"
                    and group_name != "error"
                    and has_error_argument
                ):
                    template_filename = "yal_test_function.am"

                elif (
                    project_configuration.library_name == "libcerror"
                    and group_name == "system"
                ):
                    template_filename = "yal_test_function_no_error_with_memory.am"

                else:
                    template_filename = "yal_test_function_no_error.am"

                template_mappings["library_function"] = group_name

            elif group_name in api_functions_with_input:
                if group_name == "support":
                    template_filename = "yal_test_support_with_input.am"
                else:
                    template_filename = "yal_test_function_with_input.am"

                template_mappings["library_function"] = group_name

            elif group_name in internal_types_with_bfio:
                template_filename = "yal_test_type_with_bfio.am"

                self._SetTypeNameInTemplateMappings(template_mappings, group_name)

            elif (
                group_name in api_types
                or group_name in api_pseudo_types
                or group_name in internal_types
            ):
                header_file = self._GetTypeLibraryHeaderFile(
                    project_configuration, group_name
                )
                if project_configuration.library_name == "libcerror":
                    template_filename = "yal_test_type_no_error.am"

                elif (
                    project_configuration.library_name != "libcthreads"
                    and header_file
                    and header_file.has_read_write_lock
                ):
                    template_filename = "yal_test_function_with_rwlock.am"

                else:
                    template_filename = "yal_test_type.am"

                self._SetTypeNameInTemplateMappings(template_mappings, group_name)

            elif group_name in api_types_with_open:
                if project_configuration.library_name == "libcdirectory":
                    template_filename = "yal_test_type.am"
                else:
                    template_filename = "yal_test_type_with_input.am"

                self._SetTypeNameInTemplateMappings(template_mappings, group_name)

            elif group_name == "tools_getopt":
                template_filename = "yal_test_tools_getopt.am"

            elif group_name == "tools_info_handle":
                template_filename = "yal_test_tools_info_handle.am"

            elif group_name == "tools_output":
                template_filename = "yal_test_tools_output.am"

            elif group_name == "tools_signal":
                template_filename = "yal_test_tools_signal.am"

            else:
                logging.warning(
                    f'Unable to generate tests Makefile.am entry for: "{group_name:s}" '
                    f"with error: missing template"
                )
                continue

            template_filename = os.path.join(templates_path, template_filename)

            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        template_filename = os.path.join(templates_path, "rules.am")
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )
        clean_files = [
            "$(check_AUTOTESTS)",
            "*.exe",
            "*.tmp",
        ]
        extra_dist = [
            "package.m4",
            "test_macros.at",
        ]
        extra_dist.extend([f"{name:}.at" for name in check_autotests])

        for test_data_file in project_configuration.tests_data_files or []:
            extra_dist.append(f"data/{test_data_file:s}")

        if project_configuration.HasPythonModule():
            extra_dist.append("test_python_module.at")
        if check_python_scripts:
            extra_dist.append("$(check_SCRIPTS)")

        # if (
        #     project_configuration.library_name != "libcnotify"
        #     and "libcnotify" in makefile_am_file.library_dependencies
        # ):
        #     clean_files.append("notify_stream.log")

        if project_configuration.library_name in (
            "libcdirectory",
            "libcfile",
        ):
            clean_files.append("TestFile")

        if (
            project_configuration.library_tests_with_input
            or project_configuration.python_module_tests_with_input
            or project_configuration.HasInfoTool()
        ):
            clean_files.append("test_inputs_*.at")
            extra_dist.append("generate_test_inputs.sh")

        for test_profile in project_configuration.tests_profiles:
            if (
                test_profile == project_configuration.library_name
                and not project_configuration.library_tests_with_input
            ):
                continue

            if (
                test_profile == project_configuration.python_module_name
                and not project_configuration.python_module_tests_with_input
            ):
                continue

            template_mappings["test_profile"] = test_profile

            template_filename = os.path.join(templates_path, "autotest_rule_inputs.am")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            del template_mappings["test_profile"]

        autotest_rules = []

        autotest_files = ["package.m4", "test_library.at", "test_macros.at"]
        if project_configuration.library_tests_with_input:
            autotest_files.append(
                f"test_inputs_{project_configuration.library_name}.at"
            )
        autotest_rules.append(("test_library", autotest_files))

        autotest_files = ["package.m4", "test_manpages.at"]
        autotest_rules.append(("test_manpages", autotest_files))

        if project_configuration.HasPythonModule():
            autotest_files = ["package.m4", "test_python_module.at"]
            if project_configuration.python_module_tests_with_input:
                autotest_files.extend(
                    [
                        f"test_inputs_{project_configuration.python_module_name}.at",
                        "test_macros.at",
                    ]
                )
            autotest_rules.append(("test_python_module", autotest_files))

        if project_configuration.HasTools():
            autotest_files = ["package.m4", "test_macros.at", "test_tools.at"]
            for test_profile in project_configuration.tests_export_tool_profiles:
                autotest_files.append(f"test_inputs_{test_profile:s}.at")

            for test_profile in project_configuration.tests_info_tool_profiles:
                autotest_files.append(f"test_inputs_{test_profile:s}.at")

            for test_profile in project_configuration.tests_verify_tool_profiles:
                autotest_files.append(f"test_inputs_{test_profile:s}.at")

            autotest_rules.append(("test_tools", autotest_files))

        for autotest_name, autotest_files in autotest_rules:
            template_mappings["autotest_name"] = autotest_name
            template_mappings["autotest_files"] = " \\\n".join(
                [f"\t{name:s}" for name in sorted(autotest_files)]
            )
            template_filename = os.path.join(templates_path, "autotest_rule.am")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            del template_mappings["autotest_name"]
            del template_mappings["autotest_files"]

        template_mappings["clean_files"] = " \\\n".join(
            [f"\t{name:s}" for name in sorted(clean_files)]
        )
        template_mappings["extra_dist"] = " \\\n".join(
            [f"\t{name:s}" for name in sorted(extra_dist)]
        )
        template_filename = os.path.join(templates_path, "footer.am")
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )
        del template_mappings["clean_files"]
        del template_mappings["extra_dist"]

        self._SortSources(output_filename)

    def _GeneratePythonModuleSupportTests(
        self,
        project_configuration,
        template_mappings,
        include_header_file,
        output_writer,
        with_input=False,
        with_offset=False,
    ):
        """Generates a Python module support tests script file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          include_header_file (LibraryIncludeHeaderFile): library include header
              file.
          output_writer (OutputWriter): output writer.
          with_input (Optional[bool]): True if the type is to be tested with
              input data.
          with_offset (Optional[bool]): True if tests require offset support.
        """
        test_options = self._GetTestOptions(project_configuration, "support")
        test_options = [argument for _, argument in test_options]

        templates_path = os.path.join(self._templates_path, "pyyal_test_support")

        output_filename = (
            f"{project_configuration.python_module_name:s}_test_support.py"
        )
        output_filename = os.path.join("tests", output_filename)

        template_names = ["header.py"]

        if with_input:
            template_names.append("imports-with_input.py")
        else:
            template_names.append("imports.py")

        template_names.append("test_case.py")

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]

        self._GenerateSections(template_filenames, template_mappings, output_filename)

        for support_function in ("get_version", "check_file_signature", "open"):
            if not include_header_file.HasFunction(support_function):
                continue

            template_filename = os.path.join(templates_path, f"{support_function:s}.py")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        if with_input:
            template_filename = "main-with_input.py"
        else:
            template_filename = "main.py"

        # TODO: move to separate method
        argument_parser_options = []
        unittest_options = []

        if with_offset:
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    (
                        '      "-o", "--offset", dest="offset", action="store", '
                        "default=None,"
                    ),
                    '      type=int, help="offset of the source file.")',
                    "",
                ]
            )
            unittest_options.append('  setattr(unittest, "offset", options.offset)')

        if "password" in test_options:
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    (
                        '      "-p", "--password", dest="password", action="store", '
                        "default=None,"
                    ),
                    '      type=str, help="password to unlock the source file.")',
                    "",
                ]
            )
            unittest_options.append('  setattr(unittest, "password", options.password)')

        if "recovery_password" in test_options:
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    '      "-r", "--recovery-password", "--recovery_password",',
                    (
                        '      dest="recovery_password", action="store", default=None, '
                        "type=str,"
                    ),
                    '      help="recovery password to unlock the source file.")',
                    "",
                ]
            )
            unittest_options.append(
                '  setattr(unittest, "recovery_password", options.recovery_password)'
            )

        argument_parser_options.extend(
            [
                "  argument_parser.add_argument(",
                '      "source", nargs="?", action="store", metavar="PATH",',
                '      default=None, help="path of the source file.")',
                "",
            ]
        )
        unittest_options.append('  setattr(unittest, "source", options.source)')

        template_mappings["argument_parser_options"] = "\n".join(
            argument_parser_options
        )
        template_mappings["unittest_options"] = "\n".join(unittest_options)

        template_filename = os.path.join(templates_path, template_filename)
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )

        del template_mappings["argument_parser_options"]
        del template_mappings["unittest_options"]

    def _GeneratePythonModuleTypeTests(
        self,
        project_configuration,
        template_mappings,
        type_name,
        output_writer,
        with_input=False,
        with_offset=False,
    ):
        """Generates a Python module type tests script file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          output_writer (OutputWriter): output writer.
          with_input (Optional[bool]): True if the type is to be tested with
              input data.
          with_offset (Optional[bool]): True if tests require offset support.
        """
        header_file = self._GetTypeLibraryHeaderFile(project_configuration, type_name)
        if not header_file:
            return

        function_prototype = header_file.GetTypeFunction(type_name, "read_buffer")

        with_read_buffer_function = bool(function_prototype)

        test_options = self._GetTestOptions(project_configuration, type_name)
        test_options = [argument for _, argument in test_options]

        templates_path = os.path.join(self._templates_path, "pyyal_test_type")

        output_filename = (
            f"{project_configuration.python_module_name:s}_test_{type_name:s}.py"
        )
        output_filename = os.path.join("tests", output_filename)

        template_names = ["header.py", "imports-start.py"]

        if with_read_buffer_function:
            template_names.append("imports-random.py")

        template_names.append("imports-end.py")

        if with_offset:
            template_names.append("data_range_file_object.py")

        template_names.append("test_case.py")

        function_prototype = header_file.GetTypeFunction(type_name, "signal_abort")
        if function_prototype:
            template_names.append("signal_abort.py")

        function_prototype = header_file.GetTypeFunction(type_name, "open")
        if function_prototype:
            template_names.append("open-start.py")
            if with_offset:
                template_names.append("open-with_offset.py")

            template_names.append("open-initialize.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("open-end.py")

            template_names.append("open_file_object-start.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            if with_offset:
                template_names.append("open_file_object-body-with_offset.py")
            else:
                template_names.append("open_file_object-body.py")

            template_names.append("open_file_object-end.py")

            template_names.append("close-start.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("close-end.py")

            template_names.append("open_close-start.py")
            if with_offset:
                template_names.append("open_close-with_offset.py")

            template_names.append("open_close-initialize.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("open_close-end.py")

        function_prototype = header_file.GetTypeFunction(
            type_name, "set_ascii_codepage"
        )
        if function_prototype:
            template_names.append("set_ascii_codepage.py")

        function_prototype = header_file.GetTypeFunction(type_name, "is_locked")
        if function_prototype:
            if "recovery_password" in test_options:
                template_names.append("is_locked-with_recovery_password.py")
            else:
                template_names.append("is_locked.py")

        function_prototype = header_file.GetTypeFunction(type_name, "read_buffer")
        if function_prototype:
            template_names.append("read_buffer-start.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("read_buffer-end.py")

            template_names.append("read_buffer_file_object-start.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("read_buffer_file_object-end.py")

            template_names.append("read_buffer_at_offset-start.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("read_buffer_at_offset-end.py")

        function_prototype = header_file.GetTypeFunction(type_name, "seek_offset")
        if function_prototype:
            template_names.append("seek_offset-start.py")
            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            template_names.append("seek_offset-end.py")

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]

        type_size_name = self._GetTypeSizeName(project_configuration, type_name)

        type_name_pascal_case = type_name.replace("_", "").title()

        template_mappings["type_name"] = type_name
        template_mappings["type_name_pascal_case"] = type_name_pascal_case

        template_mappings["type_size_name"] = type_size_name

        self._GenerateSections(template_filenames, template_mappings, output_filename)

        del template_mappings["type_size_name"]

        value_names = []
        for function_prototype in header_file.functions_per_name.values():
            if "_utf16_" in function_prototype.name:
                continue

            value_name = function_prototype.GetValueName()
            if value_name:
                value_names.append(value_name)

        for value_name in value_names:
            # Skip value name size getter functions.
            if value_name.endswith("_size") and value_name[:-5] in value_names:
                continue

            if value_name == "offset":
                template_names = ["getter-start.py"]
            else:
                template_names = ["getter_with_property-start.py"]

            if "password" in test_options:
                template_names.append("test_function-with_password.py")
            if "recovery_password" in test_options:
                template_names.append("test_function-with_recovery_password.py")

            if value_name == "offset":
                if with_offset:
                    template_names.append("getter-end-with_offset.py")
                else:
                    template_names.append("getter-end.py")
            else:
                if with_offset:
                    template_names.append("getter_with_property-end-with_offset.py")
                else:
                    template_names.append("getter_with_property-end.py")

            template_filenames = [
                os.path.join(templates_path, template_name)
                for template_name in template_names
            ]

            template_mappings["value_name"] = value_name

            self._GenerateSections(
                template_filenames, template_mappings, output_filename, access_mode="a"
            )

            del template_mappings["value_name"]

        template_names = ["main.py"]

        # TODO: move to separate method
        argument_parser_options = []
        unittest_options = []

        if with_offset:
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    (
                        '      "-o", "--offset", dest="offset", action="store", '
                        "default=None,"
                    ),
                    '      type=int, help="offset of the source file.")',
                    "",
                ]
            )
            unittest_options.append('  setattr(unittest, "offset", options.offset)')

        if "password" in test_options:
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    (
                        '      "-p", "--password", dest="password", action="store", '
                        "default=None,"
                    ),
                    '      type=str, help="password to unlock the source file.")',
                    "",
                ]
            )
            unittest_options.append('  setattr(unittest, "password", options.password)')

        if "recovery_password" in test_options:
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    '      "-r", "--recovery-password", "--recovery_password",',
                    (
                        '      dest="recovery_password", action="store", default=None, '
                        "type=str,"
                    ),
                    '      help="recovery password to unlock the source file.")',
                    "",
                ]
            )
            unittest_options.append(
                '  setattr(unittest, "recovery_password", options.recovery_password)'
            )

        if header_file.GetTypeFunction(type_name, "open"):
            argument_parser_options.extend(
                [
                    "  argument_parser.add_argument(",
                    '      "source", nargs="?", action="store", metavar="PATH",',
                    '      default=None, help="path of the source file.")',
                    "",
                ]
            )
            unittest_options.append('  setattr(unittest, "source", options.source)')

        template_mappings["argument_parser_options"] = "\n".join(
            argument_parser_options
        )
        template_mappings["unittest_options"] = "\n".join(unittest_options)

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]

        self._GenerateSections(
            template_filenames, template_mappings, output_filename, access_mode="a"
        )

        del template_mappings["argument_parser_options"]
        del template_mappings["unittest_options"]

        del template_mappings["type_name"]

    # pylint: disable=too-many-arguments
    def _GenerateTypeTest(
        self,
        project_configuration,
        template_mappings,
        type_name,
        type_function,
        last_have_extern,
        header_file,
        test_source_file,
        output_writer,
        output_filename,
        with_input=False,
    ):
        """Generates a test for a type function.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          type_function (str): type function.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          header_file (LibraryHeaderFile): library header file.
          test_source_file (TestSourceFile): test source file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          with_input (Optional[bool]): True if the type is to be tested with
              input data.

        Returns:
          tuple: containing:

            str: name of library type function.
            str: name of the test function corresponding to the library type
                function.
            bool: True if the function prototype was externally available.
        """
        template_filename = f"{type_function:s}.c"

        return self._GenerateTypeTestFromTemplate(
            project_configuration,
            template_mappings,
            template_filename,
            type_name,
            type_function,
            last_have_extern,
            header_file,
            test_source_file,
            output_writer,
            output_filename,
            with_input=with_input,
        )

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestFunction(
        self,
        project_configuration,
        template_mappings,
        type_name,
        type_function,
        last_have_extern,
        header_file,
        test_source_file,
        output_writer,
        output_filename,
        with_input=False,
    ):
        """Generates a test for a type function.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          type_function (str): type function.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          header_file (LibraryHeaderFile): library header file.
          test_source_file (TestSourceFile): test source file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          with_input (Optional[bool]): True if the type is to be tested with
              input data.

        Returns:
          tuple: containing:

            str: name of library type function.
            str: name of the test function corresponding to the library type
                function or None if no test function could be generated.
            bool: True if the function prototype was externally available.
        """
        library_name = project_configuration.library_name
        library_type_prefix = f"{library_name:s}_"

        function_name = self._GetFunctionName(
            project_configuration, type_name, type_function
        )
        test_function_name = self._GetTestFunctionName(
            project_configuration, type_name, type_function
        )
        function_prototype = header_file.GetTypeFunction(type_name, type_function)
        if not function_prototype:
            return function_name, None, last_have_extern

        have_extern = function_prototype.have_extern

        number_of_arguments = len(function_prototype.arguments)

        initialize_number_of_arguments = None
        initialize_value_name = None
        initialize_value_type = None
        initialize_function_prototype = header_file.GetTypeFunction(
            type_name, "initialize"
        )
        if initialize_function_prototype:
            initialize_number_of_arguments = len(
                initialize_function_prototype.arguments
            )

        if initialize_number_of_arguments not in (2, 3):
            if self._GenerateExistingFunction(
                test_function_name,
                test_source_file,
                output_writer,
                output_filename,
                access_mode="a",
            ):
                logging.info(
                    f'Unable to generate tests source code for type: "{type_name:s}" '
                    f'function: "{type_function:s}" with error: unsupported number of '
                    f"arguments"
                )
                return function_name, test_function_name, last_have_extern

            logging.warning(
                f'Unable to generate tests source code for type: "{type_name:s}" '
                f'function: "{type_function:s}" with error: unsupported number of '
                f"arguments"
            )
            return function_name, None, last_have_extern

        if initialize_number_of_arguments == 3:
            function_argument = initialize_function_prototype.arguments[1]

            initialize_value_type, initialize_value_name = (
                self._GetValueTypeFromFunctionArgument(function_argument)
            )
            if not initialize_value_type.startswith(library_type_prefix):
                initialize_value_type = None
                initialize_value_name = None
            else:
                # Remove the trailing _t
                initialize_value_type = initialize_value_type[:-2]

        function_template = None
        value_name = None
        value_type = None

        codepage_argument = function_prototype.arguments[-2]
        codepage_argument_string = codepage_argument.CopyToString()

        with_codepage = False
        if codepage_argument_string.startswith(
            "int "
        ) and codepage_argument_string.endswith("codepage"):
            with_codepage = True

        index_argument = function_prototype.arguments[1]
        index_argument_string = index_argument.CopyToString()

        with_index = False
        if index_argument_string.startswith("int ") and index_argument_string.endswith(
            "_index"
        ):
            with_index = True

        io_handle_argument = function_prototype.arguments[1]
        io_handle_argument_string = io_handle_argument.CopyToString()

        with_io_handle = False
        if io_handle_argument_string == f"{library_name:s}_io_handle_t *io_handle":
            with_io_handle = True

        if with_index or with_io_handle:
            function_argument_index = 2
        else:
            function_argument_index = 1

        file_offset_argument = function_prototype.arguments[-2]
        file_offset_argument_string = file_offset_argument.CopyToString()

        with_file_offset = False
        if file_offset_argument_string.startswith(
            "off64_t "
        ) and file_offset_argument_string.endswith("_offset"):
            with_file_offset = True

        function_value_name = None
        if type_function.startswith("get_utf8_") or type_function.startswith(
            "get_utf16_"
        ):
            function_argument = function_prototype.arguments[function_argument_index]
            function_argument_string = function_argument.CopyToString()

            value_name = type_function[4:]
            value_type, _, _ = function_argument_string.partition(" ")
            utf_type, _, _ = value_name.partition("_")

            if (
                number_of_arguments == function_argument_index + 2
                and type_function.endswith("_size")
            ):
                function_template = f"get_{utf_type:s}_string_size"

            elif number_of_arguments == function_argument_index + 3:
                function_template = f"get_{utf_type:s}_string"

        elif type_function.startswith("get_"):
            function_argument = function_prototype.arguments[function_argument_index]
            function_argument_string = function_argument.CopyToString()

            function_value_name = type_function[4:]

            if with_index:
                value_type, value_name = self._GetValueTypeFromFunctionArgument(
                    function_argument
                )

            else:
                value_name = function_value_name
                value_type, _, _ = function_argument_string.partition(" ")

            if function_argument_string == "uint8_t *guid_data":
                function_template = "get_guid_value"

            if function_argument_string == "uint8_t *uuid_data":
                function_template = "get_uuid_value"

            elif number_of_arguments == function_argument_index + 2:
                if not value_type.startswith(library_type_prefix):
                    function_template = "get_value"
                else:
                    function_template = "get_type_value"

                    value_type = value_type[:-2]

        elif type_function.startswith("has_"):
            function_template = "has_value"

            value_name = type_function[4:]

        elif type_function.startswith("is_"):
            function_template = "is_value"

            value_name = type_function[3:]

        elif "_refers_to_" in type_function:
            function_template = "refers_to_value"

        if function_template and with_index:
            function_template = f"{function_template:s}-with_index"

        if type_function in (
            "copy_from_byte_stream",
            "internal_read_data",
            "read_data",
        ):
            # TODO: add support for read data with value.
            if number_of_arguments == 4 or (
                number_of_arguments == 5 and (with_codepage or with_io_handle)
            ):
                function_template = type_function

        elif type_function in ("internal_read_file_io_handle", "read_file_io_handle"):
            if number_of_arguments == 3 or (
                number_of_arguments == 4 and (with_file_offset or with_io_handle)
            ):
                function_template = type_function

        elif not function_template:
            function_template = type_function

        clone_function = None
        compare_function = None
        free_function = None
        pointer_type_argument_name = None
        pointer_type_argument_type = None

        for argument in function_prototype.arguments:
            argument_string = argument.CopyToString()

            if argument_string.startswith(library_type_prefix):
                argument_type, _, argument_name = argument_string.partition(" ")
                if argument_name.startswith("**"):
                    pointer_type_argument_type = argument_type[
                        len(library_type_prefix) : -2
                    ]
                    pointer_type_argument_name = argument_name[2:]

            if "_clone_function" in argument_string:
                _, _, clone_function = argument_string.partition("*")
                clone_function, _, _ = clone_function.partition(")")

            elif "_compare_function" in argument_string:
                _, _, compare_function = argument_string.partition("*")
                compare_function, _, _ = compare_function.partition(")")

            elif "_free_function" in argument_string:
                _, _, free_function = argument_string.partition("*")
                free_function, _, _ = free_function.partition(")")

        if free_function:
            value_name, _, _ = free_function.rpartition("_free_function")

        templates_path = os.path.join(self._templates_path, "yal_test_type")

        # TODO: add support for functions that don't return 0 to not use is_set in
        # tests.
        # if function_prototype.return_values:

        if function_template in ("has_value", "is_value", "refers_to_value"):
            with_is_set = False
        else:
            with_is_set = bool(
                function_prototype.return_values == set(["-1", "0", "1"])
            )

        body_template_name = None
        if function_template:
            if clone_function:
                body_template_name = (
                    f"function-body-{function_template:s}-with_clone_function.c"
                )
            elif free_function:
                body_template_name = (
                    f"function-body-{function_template:s}-with_free_function.c"
                )
            elif with_codepage:
                body_template_name = (
                    f"function-body-{function_template:s}-with_codepage.c"
                )
            elif with_io_handle:
                body_template_name = (
                    f"function-body-{function_template:s}-with_io_handle.c"
                )
            elif with_is_set:
                body_template_name = (
                    f"function-body-{function_template:s}-with_is_set.c"
                )
            else:
                body_template_name = f"function-body-{function_template:s}.c"

        body_template_filename = None
        if body_template_name:
            body_template_filename = os.path.join(templates_path, body_template_name)

        if not body_template_filename or not os.path.exists(body_template_filename):
            template_filename = None
            if function_template:
                template_filename = f"{function_template:s}.c"
                template_filename = os.path.join(templates_path, template_filename)

            # Generate the test function based on a single template.
            if template_filename and os.path.exists(template_filename):
                self._GenerateTypeTestDefineInternalEnd(
                    template_mappings,
                    last_have_extern,
                    have_extern,
                    output_writer,
                    output_filename,
                )
                self._GenerateTypeTestDefineInternalStart(
                    template_mappings,
                    last_have_extern,
                    have_extern,
                    output_writer,
                    output_filename,
                )
                logging.info(
                    f'Generating tests source code for type: "{type_name:s}" function: '
                    f'"{type_function:s}" with template: {function_template:s}'
                )
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )

                return function_name, test_function_name, have_extern

            # Generate the test function based on the existing code.
            if self._GenerateExistingFunction(
                test_function_name,
                test_source_file,
                output_writer,
                output_filename,
                access_mode="a",
            ):
                logging.info(
                    f'Used existing tests source code for type: "{type_name:s}" '
                    f'function: "{type_function:s}" due to missing template'
                )
                return function_name, test_function_name, last_have_extern

            logging.warning(
                f'Unable to generate tests source code for type: "{type_name:s}" '
                f'function: "{type_function:s}" with error: missing template'
            )
            body_template_name = "function-body.c"
            # TODO: improve generation of default function body.
            return function_name, None, last_have_extern

        self._SetValueNameInTemplateMappings(template_mappings, value_name)
        self._SetValueTypeInTemplateMappings(template_mappings, value_type)

        function_variables = []

        function_template, _, _ = function_template.partition("-")

        if function_template == "get_binary_data_value":
            function_variables.extend([f"{value_type:s} {value_name:s}[ 4096 ];", ""])

        elif function_template == "get_guid_value":
            function_variables.extend(["uint8_t guid_data[ 16 ];", ""])

        elif function_template in (
            "get_string_value",
            "get_utf8_string",
            "get_utf16_string",
        ):
            if function_template in ("get_utf8_string", "get_utf16_string"):
                variable_name = function_template[4:]
            else:
                variable_name = value_name

            function_variables.extend([f"{value_type:s} {variable_name:s}[ 512 ];", ""])

            if with_is_set and not with_index:
                function_variables.append(f"int {value_name:s}_is_set = 0;")

        elif function_template == "get_type_value":
            function_variables.append(f"{value_type:s}_t *{value_name:s} = NULL;")

            if with_is_set and not with_index:
                function_variables.append(f"int {value_name:s}_is_set = 0;")

        elif function_template == "get_uuid_value":
            function_variables.extend(["uint8_t uuid_data[ 16 ];", ""])

        elif function_template in (
            "get_utf8_string_size",
            "get_utf16_string_size",
            "get_value",
        ):
            if function_template in ("get_utf8_string_size", "get_utf16_string_size"):
                variable_name = function_template[4:]
            else:
                variable_name = value_name

            function_variables.append(f"{value_type:s} {variable_name:s} = 0;")

            if with_is_set and not with_index:
                function_variables.append(f"int {value_name:s}_is_set = 0;")

        elif function_template == "read_file_io_handle":
            function_variables.append("libbfio_handle_t *file_io_handle = NULL;")

        function_variables.extend(
            ["libcerror_error_t *error = NULL;", "int result = 0;"]
        )
        if function_template == "clone":
            function_variables.append(
                f"{library_name:s}_{type_name:s}_t *destination_{type_name:s} = NULL;"
            )
            function_variables.append(
                f"{library_name:s}_{type_name:s}_t *source_{type_name:s} = NULL;"
            )
        elif not with_input:
            function_variables.append(
                f"{library_name:s}_{type_name:s}_t *{type_name:s} = NULL;"
            )

        if function_template in (
            "get_binary_data_value",
            "get_guid_value",
            "get_uuid_value",
            "get_string_value",
            "get_type_value",
            "get_value",
        ):
            function_template = f"get_{function_value_name or value_name:s}"

        elif function_template in ("has_value", "is_value", "refers_to_value"):
            function_template = type_function

        if (
            initialize_number_of_arguments == 3
            and initialize_value_type
            and initialize_value_name
        ):
            function_variable = (
                f"{initialize_value_type:s}_t *{initialize_value_name:s} = NULL;"
            )
            function_variables.append(function_variable)

        # TODO: add support for multiple test data files.
        test_data_size = None
        if function_template in (
            "copy_from_byte_stream",
            "internal_read_data",
            "internal_read_file_io_handle",
            "read_data",
            "read_file_io_handle",
        ):
            test_data = self._ReadTestDataFile(type_name)
            test_data_size = len(test_data)
            if not test_data_size:
                logging.warning(
                    f'Unable to generate tests source code for type: "{type_name:s}" '
                    f'function: "{type_function:s}" with error: missing test data'
                )
                return function_name, None, last_have_extern

        function_variable_strings = []
        for variable in function_variables:
            # Do not indent empty lines of function_variables.
            if variable:
                variable = f"\t{variable:s}"

            function_variable_strings.append(variable)

        template_names = []

        if function_template == "clone":
            template_names.append("function-start-clone.c")
        elif with_input:
            template_names.append("function-start-with_input.c")
        else:
            template_names.append("function-start.c")

        if not with_input:
            if initialize_number_of_arguments == 3:
                template_name = "function-initialize-with_value.c"
            else:
                template_name = "function-initialize.c"

            if function_template == "clone":
                template_name = f"{template_name[:-2]:s}-clone.c"

            template_names.append(template_name)

        template_names.append(body_template_name)

        # TODO: refactor to have unified function end handling

        if not with_input:
            template_names.append("function-cleanup-header.c")

        if function_template == "clone":
            template_names.append("function-cleanup-clone.c")

            if initialize_number_of_arguments == 3:
                template_names.append("function-cleanup-with_value.c")

        elif free_function:
            template_names.append("function-cleanup-with_free_function.c")

        elif not with_input:
            template_names.append("function-cleanup-type.c")

            if initialize_number_of_arguments == 3:
                template_names.append("function-cleanup-with_value.c")

        template_names.append("function-end-on_error.c")

        if "libbfio_handle_t *file_io_handle = NULL;" in function_variables:
            template_names.append("function-end-on_error-free_file_io_handle.c")

        if function_template == "clone":
            template_names.append("function-end-on_error-clone.c")
        elif free_function:
            template_names.append("function-end-on_error-with_free_function.c")
        elif not with_input:
            template_names.append("function-end-on_error-free_type.c")

        if function_template != "clone" and pointer_type_argument_name:
            template_names.append("function-end-on_error-free_pointer_type.c")

        if initialize_number_of_arguments == 3:
            template_names.append("function-end-on_error-with_value.c")

        template_names.append("function-end-footer.c")

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]

        template_mappings["function_name"] = function_template
        template_mappings["function_variables"] = "\n".join(function_variable_strings)
        template_mappings["initialize_value_name"] = initialize_value_name
        template_mappings["initialize_value_type"] = initialize_value_type
        template_mappings["pointer_type_name"] = pointer_type_argument_type
        template_mappings["test_data_size"] = test_data_size
        template_mappings["type_function"] = type_function

        self._GenerateTypeTestDefineInternalEnd(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )
        self._GenerateTypeTestDefineInternalStart(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )
        names_string = ", ".join(template_names)
        logging.info(
            f'Generating tests source code for type: "{type_name:s}" function: '
            f'"{type_function:s}" with templates: {names_string:s}'
        )
        self._GenerateSections(
            template_filenames, template_mappings, output_filename, access_mode="a"
        )
        del template_mappings["function_name"]
        del template_mappings["function_variables"]
        del template_mappings["initialize_value_name"]
        del template_mappings["initialize_value_type"]
        del template_mappings["pointer_type_name"]
        del template_mappings["test_data_size"]
        del template_mappings["type_function"]

        return function_name, test_function_name, have_extern

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestFromTemplate(
        self,
        project_configuration,
        template_mappings,
        template_filename,
        type_name,
        type_function,
        last_have_extern,
        header_file,
        test_source_file,
        output_writer,
        output_filename,
        with_input=False,
    ):
        """Generates a test for a type function with a specific template.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          template_filename (str): name of template file.
          type_name (str): name of type.
          type_function (str): type function.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          header_file (LibraryHeaderFile): library header file.
          test_source_file (TestSourceFile): test source file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          with_input (Optional[bool]): True if the type is to be tested with
              input data.

        Returns:
          tuple: containing:

            str: name of library type function.
            str: name of the test function corresponding to the library type
                function.
            bool: True if the function prototype was externally available.
        """
        function_name = self._GetFunctionName(
            project_configuration, type_name, type_function
        )

        test_function_name = self._GetTestFunctionName(
            project_configuration, type_name, type_function
        )

        function_prototype = header_file.GetTypeFunction(type_name, type_function)
        if not function_prototype:
            return function_name, None, last_have_extern

        have_extern = function_prototype.have_extern

        self._GenerateTypeTestDefineInternalEnd(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )

        self._GenerateTypeTestDefineInternalStart(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )

        templates_path = os.path.join(self._templates_path, "yal_test_type")
        # os.path.join will fail if template_filename is None.
        if template_filename:
            template_filename = os.path.join(templates_path, template_filename)

        if not template_filename or not os.path.exists(template_filename):
            if self._GenerateExistingFunction(
                test_function_name,
                test_source_file,
                output_writer,
                output_filename,
                access_mode="a",
            ):
                logging.info(
                    f'Used existing tests source code for type: "{type_name:s}" '
                    f'function: "{type_function:s}" due to missing template'
                )
                return function_name, test_function_name, have_extern

            logging.warning(
                f'Unable to generate tests source code for type: "{type_name:s}" '
                f'function: "{type_function:s}" with error: missing template'
            )
            return function_name, None, have_extern

        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )
        return function_name, test_function_name, have_extern

    def _GenerateTypeTestDefineInternalEnd(
        self,
        template_mappings,
        last_have_extern,
        have_extern,
        output_writer,
        output_filename,
    ):
        """Generates a define to mark the end of internal tests.

        Args:
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          have_extern (bool): True if the function prototype is externally
              available.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
        """
        if have_extern and not last_have_extern:
            templates_path = os.path.join(self._templates_path, "yal_test_type")
            template_filename = os.path.join(templates_path, "define_internal-end.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

    def _GenerateTypeTestDefineInternalStart(
        self,
        template_mappings,
        last_have_extern,
        have_extern,
        output_writer,
        output_filename,
    ):
        """Generates a define to mark the start of internal tests.

        Args:
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          have_extern (bool): True if the function prototype is externally
              available.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
        """
        if not have_extern and last_have_extern:
            templates_path = os.path.join(self._templates_path, "yal_test_type")
            template_filename = os.path.join(templates_path, "define_internal-start.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

    def _GenerateTypeTestDefineWideCharacterTypeEnd(
        self,
        template_mappings,
        last_have_wide_character_type,
        have_wide_character_type,
        output_writer,
        output_filename,
    ):
        """Generates a define to mark the end of a wide character type test.

        Args:
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          last_have_wide_character_type (bool): True if the previoud function
              prototype has wide character type.
          have_wide_character_type (bool): True if the function prototype has
              wide character type.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
        """
        if not have_wide_character_type and last_have_wide_character_type:
            templates_path = os.path.join(self._templates_path, "yal_test_type")
            template_filename = os.path.join(
                templates_path, "define_wide_character_type-end.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

    def _GenerateTypeTestDefineWideCharacterTypeStart(
        self,
        template_mappings,
        last_have_wide_character_type,
        have_wide_character_type,
        output_writer,
        output_filename,
    ):
        """Generates a define to mark the start of a wide character type test.

        Args:
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          last_have_wide_character_type (bool): True if the previoud function
              prototype has wide character type.
          have_wide_character_type (bool): True if the function prototype has
              wide character type.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
        """
        if have_wide_character_type and not last_have_wide_character_type:
            templates_path = os.path.join(self._templates_path, "yal_test_type")
            template_filename = os.path.join(
                templates_path, "define_wide_character_type-start.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestInitializeFunction(
        self,
        project_configuration,
        template_mappings,
        type_name,
        type_function,
        last_have_extern,
        header_file,
        test_source_file,
        output_writer,
        output_filename,
        function_names,
        tests_to_run,
    ):
        """Generates a test for a type initialize function.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          type_function (str): type function.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          header_file (LibraryHeaderFile): library header file.
          test_source_file (TestSourceFile): test source file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          function_names (list[str]): function names.
          tests_to_run (list[tuple[str, str]]): pairs of the function name and
              corresponding test function name that need to be run.

        Returns:
          bool: True if the function prototype was externally available.
        """
        library_type_prefix = f"{project_configuration.library_name:s}_"

        function_prototype = header_file.GetTypeFunction(type_name, type_function)
        if not function_prototype:
            return last_have_extern

        number_of_arguments = len(function_prototype.arguments)
        template_filename = None

        if number_of_arguments == 2:
            template_filename = f"{type_function:s}.c"

        elif number_of_arguments == 3:
            template_filename = f"{type_function:s}-with_value.c"

            function_argument = function_prototype.arguments[1]

            value_type, value_name = self._GetValueTypeFromFunctionArgument(
                function_argument
            )

            # TODO: add support for non pointer value types.
            if not value_type.startswith(
                library_type_prefix
            ) or not value_name.startswith("*"):
                template_filename = None
            else:
                self._SetValueNameInTemplateMappings(template_mappings, value_name)
                self._SetValueTypeInTemplateMappings(template_mappings, value_type)

        function_name, test_function_name, have_extern = (
            self._GenerateTypeTestFromTemplate(
                project_configuration,
                template_mappings,
                template_filename,
                type_name,
                "initialize",
                last_have_extern,
                header_file,
                test_source_file,
                output_writer,
                output_filename,
            )
        )

        tests_to_run.append((function_name, test_function_name))
        function_names.remove(function_name)

        return have_extern

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestOpenFunction(
        self,
        project_configuration,
        template_mappings,
        type_name,
        type_function,
        test_options,
        last_have_extern,
        header_file,
        output_writer,
        output_filename,
        function_names,
        tests_to_run,
    ):
        """Generates a test for a type open function.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          type_function (str): type function.
          test_options (list[tuple[str, str]]): test options.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          header_file (LibraryHeaderFile): library header file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          function_names (list[str]): function names.
          tests_to_run (list[tuple[str, str]]): pairs of the function name and
              corresponding test function name that need to be run.

        Returns:
          bool: True if the function prototype was externally available.
        """
        function_prototype = header_file.GetTypeFunction(type_name, type_function)
        if not function_prototype:
            return last_have_extern

        have_extern = function_prototype.have_extern

        self._GenerateTypeTestDefineInternalEnd(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )

        self._GenerateTypeTestDefineInternalStart(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )

        self._GenerateTypeTestOpen(
            project_configuration,
            template_mappings,
            type_name,
            type_function,
            test_options,
            output_writer,
            output_filename,
        )

        function_name = self._GetFunctionName(
            project_configuration, type_name, type_function
        )
        test_function_name = self._GetTestFunctionName(
            project_configuration, type_name, type_function
        )

        tests_to_run.append((function_name, test_function_name))
        function_names.remove(function_name)

        return have_extern

    def _GenerateTypeTestOpen(
        self,
        project_configuration,
        template_mappings,
        type_name,
        test_name,
        test_options,
        output_writer,
        output_filename,
    ):
        """Generates an open test for a type.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          test_name (str): name of test.
          test_options (list[tuple[str, str]]): test options.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
        """
        templates_path = os.path.join(self._templates_path, "yal_test_type")

        has_glob = self._HasGlob(project_configuration, type_name)

        has_string_test_options = bool(
            set(test_options).difference(set([("o", "offset")]))
        )

        test_options_function_arguments = ["const system_character_t *source"]
        for _, argument in test_options:
            if argument != "offset":
                function_argument = f"const system_character_t *{argument:s}"
                test_options_function_arguments.append(function_argument)

        test_options_function_variables = ["int result = 0;"]
        if has_string_test_options:
            test_options_function_variables.append("size_t string_length = 0;")

        template_names = []

        if has_glob:
            template_names.append(f"{test_name:s}-start-with_glob.c")
        else:
            template_names.append(f"{test_name:s}-start.c")

        for _, argument in test_options:
            if argument != "offset":
                template_names.append(f"{test_name:s}-set_{argument:s}.c")

        if has_glob:
            template_names.append(f"{test_name:s}-end-with_glob.c")
        else:
            template_names.append(f"{test_name:s}-end.c")

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]

        test_options_function_arguments = [
            f"     {function_argument:s}"
            for function_argument in test_options_function_arguments
        ]

        test_options_function_variables = [
            f"\t{function_variable:s}"
            for function_variable in test_options_function_variables
        ]

        template_mappings["test_options_function_arguments"] = ",\n".join(
            test_options_function_arguments
        )
        template_mappings["test_options_function_variables"] = "\n".join(
            test_options_function_variables
        )

        self._GenerateSections(
            template_filenames, template_mappings, output_filename, access_mode="a"
        )

        del template_mappings["test_options_function_arguments"]
        del template_mappings["test_options_function_variables"]

    def _GenerateTypeTests(
        self,
        project_configuration,
        template_mappings,
        type_name,
        test_options,
        output_writer,
        is_internal=False,
        with_input=False,
    ):
        """Generates a type tests source file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          test_options (list[tuple[str, str]]): test options.
          output_writer (OutputWriter): output writer.
          is_internal (Optional[bool]): True if the type is an internal type.
          with_input (Optional[bool]): True if the type is to be tested with
              input data.

        Returns:
          tuple: containing:

            bool: True if successful or False if not.
            bool: True if type uses libbfio or False if not.
        """
        library_name = project_configuration.library_name
        library_name_suffix = project_configuration.library_name_suffix

        output_filename = os.path.join(
            "tests", f"{library_name_suffix:s}_test_{type_name:s}.c"
        )
        has_string_test_options = bool(
            set(test_options).difference(set([("o", "offset")]))
        )
        header_file = self._GetTypeLibraryHeaderFile(project_configuration, type_name)
        if not header_file:
            return False, False

        # Read existing test file.
        test_source_file = None
        if os.path.exists(output_filename):
            test_source_file = source_file.TestSourceFile(output_filename)

            try:
                test_source_file.Read(project_configuration)
            except OSError:
                logging.warning(
                    f"Unable to read test source file: {test_source_file.path:s}"
                )
                return False, False

        type_size_name = self._GetTypeSizeName(project_configuration, type_name)

        templates_path = os.path.join(self._templates_path, "yal_test_type")

        template_names = []

        function_names = list(header_file.functions_per_name.keys())

        function_prototype = header_file.GetTypeFunction(type_name, "open_file_io_pool")
        if function_prototype:
            bfio_type = "pool"
        else:
            bfio_type = "handle"

        template_mappings["bfio_type"] = bfio_type

        self._SetTypeNameInTemplateMappings(template_mappings, type_name)

        function_prototype = header_file.GetTypeFunction(type_name, "read_buffer")

        with_read_buffer_function = bool(function_prototype)

        with_read_file_io_handle_function = False
        with_io_handle = False

        if is_internal:
            for function_prototype in header_file.functions_per_name.values():
                if function_prototype.name.endswith("_read_file_io_handle"):
                    with_read_file_io_handle_function = True

                if len(function_prototype.arguments) >= 2:
                    io_handle_argument = function_prototype.arguments[1]
                    io_handle_argument_string = io_handle_argument.CopyToString()

                    if (
                        io_handle_argument_string
                        == f"{library_name:s}_io_handle_t *io_handle"
                    ):
                        with_io_handle = True

        template_names.append("header.c")

        if with_input:
            template_names.append("includes_common-with_input.c")
        else:
            template_names.append("includes_common.c")

        template_names.append("includes.c")

        if with_read_buffer_function:
            template_names.append("includes_time.c")

        if library_name == "libcaes" and type_name in (
            "context",
            "tweaked_context",
        ):
            template_names.append("includes_dlfcn.c")

        elif library_name == "libcthreads" and type_name in (
            "condition",
            "lock",
            "mutex",
            "queue",
            "read_write_lock",
        ):
            template_names.append("includes_dlfcn.c")

        if with_input:
            template_names.append("includes_local-with_input.c")
        elif with_read_file_io_handle_function:
            template_names.append("includes_local-with_read_file_io_handle.c")
        else:
            template_names.append("includes_local.c")

        if header_file.have_internal_functions:
            if with_io_handle:
                template_names.append("includes_internal-with_io_handle.c")
            else:
                template_names.append("includes_internal.c")

        template_filenames = [
            os.path.join(templates_path, template_name)
            for template_name in template_names
        ]
        self._GenerateSections(template_filenames, template_mappings, output_filename)

        if with_input:
            include_header_file = self._GetLibraryIncludeHeaderFile(
                project_configuration
            )
            signature_type = include_header_file.GetCheckSignatureType()

            test_options_function_arguments = []
            if bfio_type == "pool":
                function_argument = "libbfio_pool_t *file_io_pool"
            else:
                function_argument = "libbfio_handle_t *file_io_handle"
            test_options_function_arguments.append(function_argument)

            for _, argument in test_options:
                if argument != "offset":
                    function_argument = f"const system_character_t *{argument:s}"
                    test_options_function_arguments.append(function_argument)

            test_options_function_variables = ["int result = 0;"]
            if has_string_test_options:
                test_options_function_variables.insert(0, "size_t string_length = 0;")

        template_names = []

        if (
            library_name == "libcaes" and type_name in ("context", "tweaked_context")
        ) or (
            library_name == "libcthreads"
            and type_name
            in (
                "condition",
                "lock",
                "mutex",
                "queue",
                "read_write_lock",
                "thread",
                "thread_pool",
            )
        ):
            template_names.append(f"start_{library_name_suffix:s}_{type_name:s}.c")

        if with_input:
            template_names.append("start_with_input.c")

        if with_read_buffer_function:
            template_names.append("start_read_buffer_size.c")

        if with_input:
            if bfio_type == "pool":
                template_names.append("start_with_input-bfio_pool.c")
            else:
                template_names.append("start_with_input-bfio_handle.c")

            template_names.append("open_source-start.c")

            for _, argument in test_options:
                if argument != "offset":
                    template_names.append(f"open_source-set_{argument:s}.c")

            template_names.append("open_source-body.c")

            function_prototype = header_file.GetTypeFunction(
                type_name, "open_extent_data_files"
            )
            if function_prototype:
                template_names.append("open_source-extend_data_files.c")

            template_names.extend(["open_source-end.c", "close_source.c"])

            test_options_function_arguments = [
                f"     {function_argument:s}"
                for function_argument in test_options_function_arguments
            ]
            test_options_function_variables = [
                f"\t{function_variable:s}"
                for function_variable in test_options_function_variables
            ]
            template_mappings["signature_type"] = signature_type
            template_mappings["test_options_function_arguments"] = ",\n".join(
                test_options_function_arguments
            )
            template_mappings["test_options_function_variables"] = "\n".join(
                test_options_function_variables
            )

        if template_names:
            template_filenames = [
                os.path.join(templates_path, template_name)
                for template_name in template_names
            ]
            self._GenerateSections(
                template_filenames, template_mappings, output_filename, access_mode="a"
            )

        if with_input:
            del template_mappings["signature_type"]
            del template_mappings["test_options_function_arguments"]
            del template_mappings["test_options_function_variables"]

        # Generate test data.
        test_data_directory = os.path.join("tests", "data")
        if os.path.exists(test_data_directory):
            for directory_entry in sorted(os.listdir(test_data_directory)):
                test_type_name, _, test_data_suffix = directory_entry.partition(".")
                if test_type_name != type_name:
                    continue

                test_data_suffix, _, test_data_index = test_data_suffix.rpartition(".")
                if test_data_suffix:
                    test_data_suffix = f"_{test_data_suffix:s}"

                test_data_file = os.path.join(test_data_directory, directory_entry)
                with open(test_data_file, "rb") as file_object:
                    test_data = file_object.read()

                template_mappings["test_data"] = self._FormatTestData(test_data)
                template_mappings["test_data_size"] = len(test_data)
                template_mappings["test_data_index"] = test_data_index
                template_mappings["test_data_suffix"] = test_data_suffix

                template_filename = os.path.join(templates_path, "test_data.c")
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )

        # Generate a clone, compare and/or free test function if necessary.
        clone_function = None
        compare_function = None
        free_function = None

        for function_prototype in header_file.functions_per_name.values():
            for argument in function_prototype.arguments:
                argument_string = argument.CopyToString()

                if "_clone_function" in argument_string:
                    _, _, clone_function = argument_string.partition("*")
                    clone_function, _, _ = clone_function.partition(")")

                elif "_compare_function" in argument_string:
                    _, _, compare_function = argument_string.partition("*")
                    compare_function, _, _ = compare_function.partition(")")

                elif "_free_function" in argument_string:
                    _, _, free_function = argument_string.partition("*")
                    free_function, _, _ = free_function.partition(")")

        if free_function:
            value_name, _, _ = free_function.rpartition("_free_function")
            self._SetValueNameInTemplateMappings(template_mappings, value_name)

            template_filename = os.path.join(templates_path, "free_function.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        if clone_function:
            value_name, _, _ = clone_function.rpartition("_clone_function")
            self._SetValueNameInTemplateMappings(template_mappings, value_name)

            template_filename = os.path.join(templates_path, "clone_function.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        if compare_function:
            value_name, _, _ = compare_function.rpartition("_compare_function")
            self._SetValueNameInTemplateMappings(template_mappings, value_name)

            template_filename = os.path.join(templates_path, "compare_function.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        have_extern = True
        tests_to_run = []
        tests_to_run_with_args = []
        tests_to_run_with_source = []

        have_extern = self._GenerateTypeTestInitializeFunction(
            project_configuration,
            template_mappings,
            type_name,
            "initialize",
            have_extern,
            header_file,
            test_source_file,
            output_writer,
            output_filename,
            function_names,
            tests_to_run,
        )
        have_extern = self._GenerateTypeTestWithFreeFunction(
            project_configuration,
            template_mappings,
            type_name,
            "free",
            have_extern,
            header_file,
            output_writer,
            output_filename,
            function_names,
            tests_to_run,
            free_function=free_function,
        )
        for type_function in ("empty", "clear", "clone", "resize"):
            function_name, test_function_name, have_extern = (
                self._GenerateTypeTestFunction(
                    project_configuration,
                    template_mappings,
                    type_name,
                    type_function,
                    have_extern,
                    header_file,
                    test_source_file,
                    output_writer,
                    output_filename,
                )
            )
            if test_function_name:
                tests_to_run.append((function_name, test_function_name))
                function_names.remove(function_name)

        if with_input:
            # TODO: fix libbfio having no open wide.
            # TODO: make handling open close more generic for libpff attachment
            # handle.
            for type_function in (
                "open",
                "open_wide",
                "open_file_io_handle",
                "open_file_io_pool",
            ):
                have_extern = self._GenerateTypeTestOpenFunction(
                    project_configuration,
                    template_mappings,
                    type_name,
                    type_function,
                    test_options,
                    have_extern,
                    header_file,
                    output_writer,
                    output_filename,
                    function_names,
                    tests_to_run_with_source,
                )

            function_name, test_function_name, have_extern = self._GenerateTypeTest(
                project_configuration,
                template_mappings,
                type_name,
                "close",
                have_extern,
                header_file,
                test_source_file,
                output_writer,
                output_filename,
                with_input=with_input,
            )
            if test_function_name:
                tests_to_run_with_source.append((function_name, test_function_name))
                function_names.remove(function_name)

            self._GenerateTypeTestOpen(
                project_configuration,
                template_mappings,
                type_name,
                "open_close",
                test_options,
                output_writer,
                output_filename,
            )
            function_name = self._GetFunctionName(
                project_configuration, type_name, "open_close"
            )
            test_function_name = self._GetTestFunctionName(
                project_configuration, type_name, "open_close"
            )
            tests_to_run_with_source.append((function_name, test_function_name))

        template_mappings["type_size_name"] = type_size_name

        function_name_prefix = f"{library_name:s}_{type_name:s}_"
        function_name_prefix_length = len(function_name_prefix)

        internal_function_name_prefix = f"{library_name:s}_internal_{type_name:s}_"
        internal_function_name_prefix_length = len(internal_function_name_prefix)

        test_data = self._ReadTestDataFile(type_name)

        for function_name in function_names:
            if function_name.startswith(function_name_prefix):
                type_function = function_name[function_name_prefix_length:]
            elif function_name.startswith(internal_function_name_prefix):
                type_function = (
                    f"internal_{function_name[internal_function_name_prefix_length:]:s}"
                )
            else:
                continue

            type_function_with_input = with_input or (
                test_data
                and (
                    type_function.startswith("copy_to_")
                    or type_function.startswith("get_")
                )
            )
            _, test_function_name, have_extern = self._GenerateTypeTestFunction(
                project_configuration,
                template_mappings,
                type_name,
                type_function,
                have_extern,
                header_file,
                test_source_file,
                output_writer,
                output_filename,
                with_input=type_function_with_input,
            )
            if type_function_with_input:
                tests_to_run_with_args.append((function_name, test_function_name))
            else:
                tests_to_run.append((function_name, test_function_name))

        del template_mappings["type_size_name"]

        self._GenerateTypeTestDefineInternalEnd(
            template_mappings, have_extern, True, output_writer, output_filename
        )
        # TODO: create generic test for get_number_of_X API functions.
        # TODO: make tests condition for type with read_data on availability of
        # data.

        self._GenerateTypeTestsMainFunction(
            project_configuration,
            template_mappings,
            type_name,
            test_options,
            tests_to_run,
            tests_to_run_with_args,
            tests_to_run_with_source,
            header_file,
            output_writer,
            output_filename,
        )
        del template_mappings["bfio_type"]

        self._SortIncludeHeaders(project_configuration, output_filename)
        self._SortVariableDeclarations(output_filename)

        return True, with_read_file_io_handle_function

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestsMainFunction(
        self,
        project_configuration,
        template_mappings,
        type_name,
        test_options,
        tests_to_run,
        tests_to_run_with_args,
        tests_to_run_with_source,
        header_file,
        output_writer,
        output_filename,
    ):
        """Generates the main function of a type tests source file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          test_options (list[tuple[str, str]]): test options.
          tests_to_run (list[tuple[str, str]]): names of the library type function
              and its corresponding test function.
          tests_to_run_with_args (list[tuple[str, str]]): names of the library type
              function and its corresponding test function with arguments.
          tests_to_run_with_source (list[tuple[str, str]]): names of the library
              type function and its corresponding test function with a source
              argument.
          header_file (LibraryHeaderFile): library header file.
          output_writer (OutputWriter): output writer.
          output_filename (str): name of the output file.
        """
        templates_path = os.path.join(self._templates_path, "yal_test_type")

        has_glob = self._HasGlob(project_configuration, type_name)
        with_offset = "offset" in [argument for _, argument in test_options]

        if tests_to_run_with_source:
            test_getopt_string = []
            test_options_variable_declarations = []
            for option, argument in test_options:
                getopt_string = option
                if argument:
                    getopt_string = f"{getopt_string:s}:"

                test_getopt_string.append(getopt_string)

                if argument == "offset":
                    test_options_variable_declarations.extend(
                        [
                            f"\tsystem_character_t *option_{argument:s} = NULL;",
                            f"\toff64_t {type_name:s}_offset = 0;",
                        ]
                    )

                else:
                    variable_declaration = (
                        f"\tsystem_character_t *option_{argument:s} = NULL;"
                    )
                    test_options_variable_declarations.append(variable_declaration)

            if has_glob:
                test_options_variable_declarations.extend(
                    [
                        "\tlibbfio_handle_t *file_io_handle = NULL;",
                        "\tsystem_character_t **filenames = NULL;",
                        "\tint filename_index = 0;",
                        "\tint number_of_filenames = 0;",
                    ]
                )

            variable_declaration = "\tsystem_character_t *source = NULL;"
            test_options_variable_declarations.append(variable_declaration)

            template_mappings["test_getopt_string"] = "".join(test_getopt_string)
            template_mappings["test_options_variable_declarations"] = "\n".join(
                sorted(test_options_variable_declarations)
            )

            template_filename = os.path.join(
                templates_path, "main-start-with_source-start.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

            del template_mappings["test_getopt_string"]
            del template_mappings["test_options_variable_declarations"]

            for option, argument in test_options:
                template_mappings["test_option"] = option
                template_mappings["test_option_argument"] = argument

                template_filename = os.path.join(
                    templates_path, "main-start-with_source-switch_case.c"
                )
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )

                del template_mappings["test_option"]
                del template_mappings["test_option_argument"]

            template_filename = os.path.join(
                templates_path, "main-start-with_source-end.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

            if with_offset:
                template_filename = os.path.join(templates_path, "main-option_offset.c")
                self._GenerateSection(
                    template_filename,
                    template_mappings,
                    output_filename,
                    access_mode="a",
                )

            template_filename = os.path.join(templates_path, "main-notify_set.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        elif tests_to_run_with_args:
            template_filename = os.path.join(
                templates_path, "main-start-with_test_data.c"
            )
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        else:
            template_filename = os.path.join(templates_path, "main-start.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        self._GenerateTypeTestsMainTestsToRun(
            project_configuration,
            template_mappings,
            type_name,
            test_options,
            tests_to_run,
            header_file,
            output_writer,
            output_filename,
        )

        if tests_to_run_with_source and has_glob:
            template_filename = "main-with_glob-start.c"
        elif tests_to_run_with_source and with_offset:
            template_filename = "main-with_offset-start.c"
        elif tests_to_run_with_source:
            template_filename = "main-with_source-start.c"
        elif tests_to_run_with_args:
            template_filename = "main-with_test_data-start.c"
        else:
            template_filename = None

        if template_filename:
            include_header_file = self._GetLibraryIncludeHeaderFile(
                project_configuration
            )

            signature_type = include_header_file.GetCheckSignatureType()

            test_data = self._ReadTestDataFile(type_name)

            template_mappings["signature_type"] = signature_type
            template_mappings["test_data_size"] = len(test_data)

            template_filename = os.path.join(templates_path, template_filename)
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

            del template_mappings["signature_type"]
            del template_mappings["test_data_size"]

        if tests_to_run_with_source:
            self._GenerateTypeTestsMainTestsToRun(
                project_configuration,
                template_mappings,
                type_name,
                test_options,
                tests_to_run_with_source,
                header_file,
                output_writer,
                output_filename,
                indentation_level=2,
                with_input=True,
            )

            if has_glob:
                open_source_arguments = ["\t\t          file_io_pool"]
            else:
                open_source_arguments = ["\t\t          file_io_handle"]
            for _, argument in test_options:
                if argument != "offset":
                    open_source_arguments.append(f"\t\t          option_{argument:s}")

            template_mappings["test_options_open_source_arguments"] = ",\n".join(
                open_source_arguments
            )

            if with_offset:
                template_filename = "main-with_source-tests_with_offset.c"
            else:
                template_filename = "main-with_source-tests.c"

            template_filename = os.path.join(templates_path, template_filename)
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

            del template_mappings["test_options_open_source_arguments"]

        if tests_to_run_with_source:
            indentation_level = 2
        else:
            indentation_level = 1

        self._GenerateTypeTestsMainTestsToRun(
            project_configuration,
            template_mappings,
            type_name,
            test_options,
            tests_to_run_with_args,
            header_file,
            output_writer,
            output_filename,
            indentation_level=indentation_level,
            with_args=True,
        )

        if tests_to_run_with_source and has_glob:
            template_filename = "main-with_glob-end.c"
        elif tests_to_run_with_source:
            template_filename = "main-with_source-end.c"
        elif tests_to_run_with_args:
            template_filename = "main-with_test_data-end.c"
        else:
            template_filename = None

        if template_filename:
            template_filename = os.path.join(templates_path, template_filename)
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )

        if tests_to_run_with_source and has_glob:
            template_filename = "main-end-with_glob.c"
        elif tests_to_run_with_source:
            template_filename = "main-end-with_source.c"
        elif tests_to_run_with_args:
            template_filename = "main-end-with_test_data.c"
        else:
            template_filename = "main-end.c"

        template_filename = os.path.join(templates_path, template_filename)
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestsMainTestsToRun(
        self,
        project_configuration,
        template_mappings,
        type_name,
        test_options,
        tests_to_run,
        header_file,
        output_writer,
        output_filename,
        indentation_level=1,
        with_args=False,
        with_input=False,
    ):
        """Generates a type tests source file.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          test_options (list[tuple[str, str]]): test options.
          tests_to_run (list[tuple[str, str]]): names of the library type function
              and its corresponding test function.
          header_file (LibraryHeaderFile): library header file.
          output_writer (OutputWriter): output writer.
          output_filename (str): name of the output file.
          indentation_level (Optional[int]): Number of tabs to indent the run
              test macros.
          with_args (Optional[bool]): True if the tests to run have arguments.
          with_input (Optional[bool]): True if the tests to run have input.
        """
        if not tests_to_run:
            return

        templates_path = os.path.join(self._templates_path, "yal_test_type")

        last_have_extern = None
        last_have_wide_character_type = False

        tests_to_run_mappings = []
        for function_name, test_function_name in tests_to_run:
            function_prototype = header_file.functions_per_name.get(function_name, None)

            if not function_prototype:
                have_wide_character_type = False
                have_extern = last_have_extern
            else:
                have_wide_character_type = function_prototype.have_wide_character_type
                have_extern = function_prototype.have_extern

            if (
                have_wide_character_type != last_have_wide_character_type
                or have_extern != last_have_extern
            ):
                if last_have_extern is None:
                    self._GenerateTypeTestDefineInternalStart(
                        template_mappings,
                        True,
                        have_extern,
                        output_writer,
                        output_filename,
                    )

                if tests_to_run_mappings:
                    template_mappings["tests_to_run"] = "\n".join(tests_to_run_mappings)
                    tests_to_run_mappings = []

                    template_filename = os.path.join(
                        templates_path, "main-tests_to_run.c"
                    )
                    self._GenerateSection(
                        template_filename,
                        template_mappings,
                        output_filename,
                        access_mode="a",
                    )

                self._GenerateTypeTestDefineWideCharacterTypeEnd(
                    template_mappings,
                    last_have_wide_character_type,
                    have_wide_character_type,
                    output_writer,
                    output_filename,
                )
                if last_have_extern is not None:
                    self._GenerateTypeTestDefineInternalEnd(
                        template_mappings,
                        last_have_extern,
                        have_extern,
                        output_writer,
                        output_filename,
                    )
                    self._GenerateTypeTestDefineInternalStart(
                        template_mappings,
                        last_have_extern,
                        have_extern,
                        output_writer,
                        output_filename,
                    )

                self._GenerateTypeTestDefineWideCharacterTypeStart(
                    template_mappings,
                    last_have_wide_character_type,
                    have_wide_character_type,
                    output_writer,
                    output_filename,
                )
                last_have_wide_character_type = have_wide_character_type
                last_have_extern = have_extern

            if tests_to_run_mappings:
                tests_to_run_mappings.append("")

            indentation = "\t" * indentation_level

            if not test_function_name:
                tests_to_run_mappings.append(
                    f"{indentation:s}/* TODO: add tests for {function_name:s} */"
                )
            else:
                library_name_suffix = project_configuration.library_name_suffix.upper()

                if with_args:
                    test_to_run_mappings = [
                        f"{indentation:s}{library_name_suffix:s}_TEST_RUN_WITH_ARGS(",
                        f'{indentation:s} "{function_name:s}",',
                        f"{indentation:s} {test_function_name:s},",
                        f"{indentation:s} {type_name:s} );",
                    ]

                elif with_input:
                    if function_name.endswith("_close") and not function_name.endswith(
                        "_open_close"
                    ):
                        test_to_run_mappings = [
                            f"{indentation:s}{library_name_suffix:s}_TEST_RUN(",
                            f'{indentation:s} "{function_name:s}",',
                            f"{indentation:s} {test_function_name:s} );",
                        ]

                    else:
                        test_to_run_mappings = [
                            (
                                f"{indentation:s}{library_name_suffix:s}"
                                "_TEST_RUN_WITH_ARGS("
                            ),
                            f'{indentation:s} "{function_name:s}",',
                            f"{indentation:s} {test_function_name:s},",
                            f"{indentation:s} source",
                        ]

                        for _, argument in test_options:
                            if argument != "offset":
                                test_to_run_mappings[-1] = (
                                    f"{test_to_run_mappings[-1]:s},"
                                )
                                test_to_run_mappings.append(
                                    f"{indentation:s} option_{argument:s}"
                                )

                        test_to_run_mappings[-1] = f"{test_to_run_mappings[-1]:s} );"

                else:
                    test_to_run_mappings = [
                        f"{indentation:s}{library_name_suffix:s}_TEST_RUN(",
                        f'{indentation:s} "{function_name:s}",',
                        f"{indentation:s} {test_function_name:s} );",
                    ]

                tests_to_run_mappings.extend(test_to_run_mappings)

        if tests_to_run_mappings:
            template_mappings["tests_to_run"] = "\n".join(tests_to_run_mappings)
            tests_to_run_mappings = []

            template_filename = os.path.join(templates_path, "main-tests_to_run.c")
            self._GenerateSection(
                template_filename, template_mappings, output_filename, access_mode="a"
            )
            self._GenerateTypeTestDefineWideCharacterTypeEnd(
                template_mappings,
                last_have_wide_character_type,
                have_wide_character_type,
                output_writer,
                output_filename,
            )

        self._GenerateTypeTestDefineInternalEnd(
            template_mappings, have_extern, True, output_writer, output_filename
        )

    # pylint: disable=too-many-arguments
    def _GenerateTypeTestWithFreeFunction(
        self,
        project_configuration,
        template_mappings,
        type_name,
        type_function,
        last_have_extern,
        header_file,
        output_writer,
        output_filename,
        function_names,
        tests_to_run,
        free_function=None,
    ):
        """Generates a test for a type function with free function.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          template_mappings (dict[str, str]): template mappings, where the key
              maps to the name of a template variable.
          type_name (str): name of type.
          type_function (str): type function.
          last_have_extern (bool): True if the previous function prototype was
              externally available.
          header_file (LibraryHeaderFile): library header file.
          output_writer (OutputWriter): output writer.
          output_filename (str): path of the output file.
          function_names (list[str]): function names.
          tests_to_run (list[tuple[str, str]]): pairs of the function name and
              corresponding test function name that need to be run.
          free_function (Optional[str]): name of the free function.

        Returns:
          bool: True if the function prototype was externally available.
        """
        function_prototype = header_file.GetTypeFunction(type_name, type_function)
        if not function_prototype:
            return last_have_extern

        have_extern = function_prototype.have_extern

        self._GenerateTypeTestDefineInternalEnd(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )

        self._GenerateTypeTestDefineInternalStart(
            template_mappings,
            last_have_extern,
            have_extern,
            output_writer,
            output_filename,
        )

        templates_path = os.path.join(self._templates_path, "yal_test_type")

        if free_function:
            value_name, _, _ = free_function.rpartition("_free_function")
            self._SetValueNameInTemplateMappings(template_mappings, value_name)

            template_filename = f"{type_function:s}_with_free_function.c"
        else:
            template_filename = f"{type_function:s}.c"

        template_filename = os.path.join(templates_path, template_filename)
        self._GenerateSection(
            template_filename, template_mappings, output_filename, access_mode="a"
        )

        function_name = self._GetFunctionName(
            project_configuration, type_name, type_function
        )
        test_function_name = self._GetTestFunctionName(
            project_configuration, type_name, type_function
        )

        tests_to_run.append((function_name, test_function_name))
        function_names.remove(function_name)

        return have_extern

    def _GetFunctionName(self, project_configuration, type_name, type_function):
        """Retrieves the function name.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          type_name (str): name of type.
          type_function (str): type function.

        Returns:
          str: function name.
        """
        return f"{project_configuration.library_name:s}_{type_name:s}_{type_function:s}"

    def _GetLibraryTypes(self, project_configuration, makefile_am_file):
        """Determines the types defined in the library sources.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          makefile_am_file (MainMakefileAMFile): project main Makefile.am file.

        Returns:
          tuple: containing:

            list[str]: type names.
            list[str]: function names.
        """
        library_path = os.path.join(
            self._projects_directory,
            project_configuration.library_name,
            project_configuration.library_name,
        )

        type_name_prefix = f"{project_configuration.library_name:s}_"
        type_name_prefix_length = len(type_name_prefix)

        include_file_prefix = f"{project_configuration.library_name:s}_lib"

        types = []
        functions = []
        for source_file_path in makefile_am_file.sources:
            if not source_file_path.endswith(".h"):
                continue

            # Skip library include header files.
            # TODO: check if library name matches local libraries.
            if source_file_path.startswith(
                include_file_prefix
            ) or source_file_path.endswith("_debug.h"):
                continue

            header_file_path = os.path.join(library_path, source_file_path)
            header_file = source_file.LibraryHeaderFile(header_file_path)
            header_file.Read(project_configuration)

            if not header_file.types:
                _, _, source_file_path = source_file_path[:-2].partition("_")
                if source_file_path not in (
                    "definitions",
                    "extern",
                    "support",
                    "unused",
                ):
                    functions.append(source_file_path)
                continue

            for type_name in header_file.types:
                if not type_name.startswith(type_name_prefix):
                    continue

                type_name = type_name[type_name_prefix_length:]
                types.append(type_name)

        # TODO: determine if the source file for functions actually contain
        # functions.
        if "codepage" in functions:
            functions.remove("codepage")

        return types, functions

    # pylint: disable=arguments-differ,arguments-renamed
    def _GetTemplateMappings(
        self,
        project_configuration,
        makefile_am_file,
    ):
        """Retrieves the template mappings.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          makefile_am_file (LibraryMakefileAMFile): library Makefile.am file.

        Returns:
          dict[str, str]: string template mappings, where the key maps to the name
              of a template variable.
        """
        manpages_tests = [f"{project_configuration.library_name:s}.3"]

        if project_configuration.HasExportTool():
            manpages_tests.append(
                f"{project_configuration.library_name_suffix:s}export.1"
            )
        if project_configuration.HasInfoTool():
            manpages_tests.append(
                f"{project_configuration.library_name_suffix:s}info.1"
            )
        if project_configuration.HasMountTool():
            manpages_tests.append(
                f"{project_configuration.library_name_suffix:s}mount.1"
            )
        if project_configuration.HasVerifyTool():
            manpages_tests.append(
                f"{project_configuration.library_name_suffix:s}verify.1"
            )

        if makefile_am_file:
            shared_libs = list(makefile_am_file.libraries)
        else:
            shared_libs = []

        if "bzip2" in shared_libs:
            shared_libs.remove("bzip2")
        if "libcrypto" in shared_libs:
            shared_libs.remove("libcrypto")
        if "libdl" in shared_libs:
            shared_libs.remove("libdl")
        if "lzma" in shared_libs:
            shared_libs.remove("lzma")
        if "pthread" in shared_libs:
            shared_libs.remove("pthread")
        if "zlib" in shared_libs:
            shared_libs.remove("zlib")

        tools_test_profiles = list(project_configuration.tests_export_tool_profiles)
        tools_test_profiles.extend(project_configuration.tests_info_tool_profiles)
        tools_test_profiles.extend(project_configuration.tests_verify_tool_profiles)

        tools_cli_test_names = []
        if tools_test_profiles:
            if project_configuration.tests_info_tool_profiles:
                tools_cli_test_names.append(
                    f"{project_configuration.library_name_suffix:s}info"
                )
            if project_configuration.tests_export_tool_profiles:
                tools_cli_test_names.append(
                    f"{project_configuration.library_name_suffix:s}export"
                )
            if project_configuration.tests_verify_tool_profiles:
                tools_cli_test_names.append(
                    f"{project_configuration.library_name_suffix:s}verify"
                )

        export_tool_option_ids = set()
        export_tool_has_log_and_target_options = False
        if project_configuration.HasExportTool():
            export_tool_name = f"{project_configuration.library_name_suffix:s}export"
            export_tool_option_ids = {
                option.identifier
                for option in self._GetExportToolOptions(
                    project_configuration, export_tool_name
                )
            }
            export_tool_has_log_and_target_options = (
                "l" in export_tool_option_ids and "t" in export_tool_option_ids
            )

        tests_data_files = project_configuration.tests_data_files or []
        tools_option_tests = self._GetToolsOptionTests(
            project_configuration,
            export_tool_option_ids,
            bool(tests_data_files and export_tool_has_log_and_target_options),
        )

        template_mappings = super()._GetTemplateMappings(project_configuration)

        template_mappings["export_tool_has_log_and_target_options"] = (
            export_tool_has_log_and_target_options
        )
        template_mappings["library_name_suffix"] = (
            project_configuration.library_name_suffix
        )
        template_mappings["library_tests"] = " ".join(
            project_configuration.library_tests
        )
        template_mappings["library_tests_with_data_input"] = " ".join(
            project_configuration.library_tests_with_data_input or []
        )
        template_mappings["library_tests_with_input"] = " ".join(
            project_configuration.library_tests_with_input
        )
        template_mappings["manpages_tests"] = " ".join(sorted(manpages_tests))

        template_mappings["python_module_tests"] = " ".join(
            project_configuration.python_module_tests
        )
        template_mappings["python_module_tests_with_input"] = " ".join(
            project_configuration.python_module_tests_with_input
        )

        template_mappings["runtest_py_tests_option_sets_py"] = ", ".join(
            [
                f'"{test_option_set:s}"'
                for test_option_set in project_configuration.tests_option_sets
            ]
        )
        template_mappings["shared_libs"] = " ".join(shared_libs)

        template_mappings["tests_data_files"] = " ".join(tests_data_files)
        template_mappings["tests_first_data_file"] = (
            tests_data_files[0] if tests_data_files else ""
        )
        template_mappings["tests_export_tool_option_sets_ps1"] = " ".join(
            project_configuration.tests_export_tool_option_sets
        )
        template_mappings["tests_export_tool_output"] = (
            project_configuration.tests_export_tool_output
        )
        template_mappings["tests_export_tool_profiles"] = (
            project_configuration.tests_export_tool_profiles
        )
        template_mappings["tests_export_tool_profiles_ps1"] = ", ".join(
            project_configuration.tests_export_tool_profiles
        )

        template_mappings["tests_info_tool_options"] = (
            project_configuration.tests_info_tool_options or ""
        )
        template_mappings["tests_info_tool_option_sets_ps1"] = " ".join(
            project_configuration.tests_info_tool_option_sets
        )
        template_mappings["tests_info_tool_profiles"] = (
            project_configuration.tests_info_tool_profiles
        )
        template_mappings["tests_info_tool_profiles_ps1"] = ", ".join(
            [
                f'"{profile:s}"'
                for profile in (project_configuration.tests_info_tool_profiles)
            ]
        )
        template_mappings["tests_option_sets_ps1"] = " ".join(
            project_configuration.tests_option_sets
        )
        template_mappings["tests_verify_tool_option_sets_ps1"] = " ".join(
            project_configuration.tests_verify_tool_option_sets
        )
        template_mappings["tests_verify_tool_profiles"] = (
            project_configuration.tests_verify_tool_profiles
        )
        template_mappings["tests_verify_tool_profiles_ps1"] = ", ".join(
            project_configuration.tests_verify_tool_profiles
        )
        template_mappings["tools_cli_test_names"] = " ".join(tools_cli_test_names)
        template_mappings["tools_names"] = project_configuration.tools_names
        template_mappings["tools_option_tests"] = tools_option_tests

        template_mappings["tools_tests"] = " ".join(
            sorted(project_configuration.tools_tests)
        )
        template_mappings["tools_tests_autotest"] = " ".join(
            [f"tools_{name:s}" for name in sorted(project_configuration.tools_tests)]
        )
        template_mappings["tools_tests_with_input"] = " ".join(
            sorted(project_configuration.tools_tests_with_input)
        )
        template_mappings["tools_tests_with_input_autotest"] = " ".join(
            [
                f"tools_{name:s}"
                for name in sorted(project_configuration.tools_tests_with_input)
            ]
        )
        template_mappings["tools_test_profiles"] = sorted(tools_test_profiles)

        template_mappings["alignment_padding"] = " " * len(
            project_configuration.library_name_suffix
        )
        return template_mappings

    def _GetTestFunctionName(self, project_configuration, type_name, type_function):
        """Retrieves the test function name.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          type_name (str): name of type.
          type_function (str): type function.

        Returns:
          str: test function name.
        """
        library_name_suffix = project_configuration.library_name_suffix
        if type_function.startswith("internal_"):
            return (
                f"{library_name_suffix:s}_test_internal_{type_name:s}_"
                f"{type_function[9:]:s}"
            )

        return f"{library_name_suffix:s}_test_{type_name:s}_{type_function:s}"

    def _GetTestOptions(self, project_configuration, type_name):
        """Retrieves the test options.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          type_name (str): name of type.

        Returns:
          list[tuple[str, str]]: test options.
        """
        # TODO: determine test_options based on function prototypes
        test_options = []

        if project_configuration.library_name == "libbde" and type_name == "volume":
            # TODO: add support for startup key option
            # TODO: add support for keys option
            test_options.append(("o", "offset"))
            test_options.append(("p", "password"))
            test_options.append(("r", "recovery_password"))

        elif project_configuration.library_name == "libfvde" and type_name == "volume":
            # TODO: add support for keys option
            test_options.append(("o", "offset"))
            test_options.append(("p", "password"))

        elif (
            project_configuration.library_name == "libfsapfs"
            and type_name == "container"
        ):
            test_options.append(("o", "offset"))
            test_options.append(("p", "password"))

        elif project_configuration.library_name == "libfsext" and type_name == "volume":
            test_options.append(("o", "offset"))

        elif project_configuration.library_name == "libfsfat" and type_name == "volume":
            test_options.append(("o", "offset"))

        elif project_configuration.library_name == "libfshfs" and type_name == "volume":
            test_options.append(("o", "offset"))

        elif (
            project_configuration.library_name == "libfsntfs" and type_name == "volume"
        ):
            test_options.append(("o", "offset"))

        elif (
            project_configuration.library_name == "libfsrefs" and type_name == "volume"
        ):
            test_options.append(("o", "offset"))

        elif (
            project_configuration.library_name == "libluksde" and type_name == "volume"
        ):
            # TODO: add support for keys option
            test_options.append(("p", "password"))

        elif project_configuration.library_name == "libqcow" and type_name == "file":
            # TODO: add support for keys option
            test_options.append(("p", "password"))

        elif (
            project_configuration.library_name == "libvshadow" and type_name == "volume"
        ):
            test_options.append(("o", "offset"))

        return test_options

    def _GetToolsOptionTests(
        self,
        project_configuration,
        export_tool_option_ids,
        has_export_log_and_target_data_test,
    ):
        """Retrieves the tool CLI option status tests.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          export_tool_option_ids (set[str]): option identifiers supported by the
              export tool.
          has_export_log_and_target_data_test (bool): True if the export tool
              log and target options are already tested with local data files.

        Returns:
          list[ToolOptionTest]: tool CLI option tests.
        """
        library_name_suffix = project_configuration.library_name_suffix
        tools_option_tests = []

        if project_configuration.tests_info_tool_profiles:
            info_tool_name = f"{library_name_suffix:s}info"
            info_profile = project_configuration.tests_info_tool_profiles[0]
            info_inputs = f"test_inputs_{info_profile:s}"
            base_options = (project_configuration.tests_info_tool_options or "").strip()

            verbose_options = f"{base_options:s} -v" if base_options else "-v"
            tools_option_tests.append(
                resources.ToolOptionTest(
                    info_tool_name, info_profile, verbose_options, 0, info_inputs
                )
            )
            if project_configuration.HasInfoToolFeatureCodepage():
                valid_cp_options = (
                    f"{base_options:s} -c windows-1252"
                    if base_options
                    else "-c windows-1252"
                )
                invalid_cp_options = (
                    f"{base_options:s} -c invalid-codepage"
                    if base_options
                    else "-c invalid-codepage"
                )
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        info_tool_name, info_profile, valid_cp_options, 0, info_inputs
                    )
                )
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        info_tool_name,
                        info_profile,
                        invalid_cp_options,
                        1,
                        info_inputs,
                    )
                )

            for options, exit_status in (
                project_configuration.tests_info_tool_option_tests or []
            ):
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        info_tool_name,
                        info_profile,
                        options,
                        exit_status,
                        info_inputs,
                    )
                )

        if project_configuration.tests_export_tool_profiles:
            export_tool_name = f"{library_name_suffix:s}export"
            export_profile = project_configuration.tests_export_tool_profiles[0]
            export_inputs = f"test_inputs_{export_profile:s}"

            tools_option_tests.append(
                resources.ToolOptionTest(
                    export_tool_name, export_profile, "-v", 0, export_inputs
                )
            )
            if project_configuration.HasExportToolFeatureCodepage():
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        export_tool_name,
                        export_profile,
                        "-c windows-1252",
                        0,
                        export_inputs,
                    )
                )
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        export_tool_name,
                        export_profile,
                        "-c invalid-codepage",
                        1,
                        export_inputs,
                    )
                )

            if (
                "l" in export_tool_option_ids
                and not has_export_log_and_target_data_test
            ):
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        export_tool_name,
                        export_profile,
                        f"-l tmp_{library_name_suffix:s}_test_tools.log",
                        0,
                        export_inputs,
                    )
                )

            for options, exit_status in (
                project_configuration.tests_export_tool_option_tests or []
            ):
                tools_option_tests.append(
                    resources.ToolOptionTest(
                        export_tool_name,
                        export_profile,
                        options,
                        exit_status,
                        export_inputs,
                    )
                )

        if project_configuration.tests_verify_tool_profiles:
            verify_tool_name = f"{library_name_suffix:s}verify"
            verify_profile = project_configuration.tests_verify_tool_profiles[0]
            verify_inputs = f"test_inputs_{verify_profile:s}"

            tools_option_tests.append(
                resources.ToolOptionTest(
                    verify_tool_name, verify_profile, "-v", 0, verify_inputs
                )
            )

        return tools_option_tests

    def _GetTypeSizeName(self, project_configuration, type_name):
        """Retrieves the test size name.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          type_name (str): name of type.

        Returns:
          str: type size name.
        """
        # TODO: determine type_size_name based on function prototypes
        # TODO: add support libfvde and libvslvm
        if type_name == "file" and project_configuration.library_name in (
            "libqcow",
            "libvhdi",
        ):
            return "media_size"

        if type_name == "handle" and project_configuration.library_name in (
            "libewf",
            "libmodi",
            "libodraw",
            "libphdi",
            "libsmraw",
            "libvmdk",
        ):
            return "media_size"

        return "size"

    def _GetValueTypeFromFunctionArgument(self, function_argument):
        """Deterines a value type based on the function argument.

        Args:
          function_argument (FunctionArgument): function argument.

        Returns:
          tuple[str, str]: value type and value name.
        """
        function_argument_string = function_argument.CopyToString()

        value_type, _, value_name = function_argument_string.partition(" ")

        value_name = value_name.lstrip("*")

        return value_type, value_name

    def _SortSources(self, output_filename):
        """Sorts the sources.

        Args:
          output_filename (str): path of the output file.
        """
        with open(output_filename, "r", encoding="utf8") as file_object:
            lines = file_object.readlines()

        sources = None
        in_sources = False

        with open(output_filename, "w", encoding="utf8") as file_object:
            for line in lines:
                stripped_line = line.strip()
                if stripped_line.endswith("_SOURCES = \\"):
                    file_object.write(line)
                    sources = []
                    in_sources = True

                elif in_sources:
                    if stripped_line:
                        if stripped_line.endswith(" \\"):
                            stripped_line = stripped_line[:-2]
                        sources.append(stripped_line)

                    else:
                        sorted_lines = " \\\n".join(
                            [f"\t{filename:s}" for filename in sorted(sources)]
                        )

                        file_object.writelines(sorted_lines)
                        file_object.write("\n")
                        file_object.write(line)
                        in_sources = False

                else:
                    file_object.write(line)

    def _ReadTestDataFile(self, type_name, sequence_number=1):
        """Reads a test data file.

        Args:
          type_name (str): name of type.
          sequence_number (int): sequence number.

        Returns:
          bytes: contents of test data file.
        """
        test_data_filename = f"{type_name:s}.{sequence_number:d}"
        test_data_file = os.path.join("tests", "data", test_data_filename)

        if not os.path.exists(test_data_file):
            return bytes()

        with open(test_data_file, "rb") as file_object:
            return file_object.read()

    def Generate(self, project_configuration, output_writer):
        """Generates tests source files.

        Args:
          project_configuration (ProjectConfiguration): project configuration.
          output_writer (OutputWriter): output writer.
        """
        # TODO: fix fcache support of maximum_cache_entries
        # TODO: compare handle fdata and cdata differences, and includes
        # TODO: weave existing test files?
        # TODO: use data files to generate test data tests/input/.data/<name>
        # TODO: add support for options in configuration file to set option sets.
        # TODO: fix creation of fwsi_test_file_entry_(item) when include header
        # file contains (item).
        # TODO: fix libwrc message-table
        # TODO: handle libfsntfs $attribute_name
        # TODO: detect internal free functions
        # TODO: handle glob, options and options sets in test scripts.

        if not self._HasTests(project_configuration):
            return

        include_header_file = self._GetLibraryIncludeHeaderFile(project_configuration)

        makefile_am_file = self._GetLibraryMakefileAM(project_configuration)

        template_mappings = self._GetTemplateMappings(
            project_configuration,
            makefile_am_file,
        )
        if include_header_file:
            api_functions, api_functions_with_input = (
                include_header_file.GetAPIFunctionTestGroups()
            )
            api_types, api_types_with_open = include_header_file.GetAPITypeTestGroups()

            api_pseudo_types = include_header_file.GetAPIPseudoTypeTestGroups()
        else:
            api_functions = []
            api_functions_with_input = []
            api_types = []
            api_types_with_open = []
            api_pseudo_types = []

        if makefile_am_file:
            types, internal_functions = self._GetLibraryTypes(
                project_configuration, makefile_am_file
            )
        else:
            types = []
            internal_functions = []

        public_functions = set(api_functions).union(set(api_functions_with_input))
        public_types = set(api_types).union(set(api_types_with_open))

        # TODO: handle types in non-matching header files.
        internal_types = []
        for type_name in types:
            if type_name in sorted(public_types):
                continue

            # Ignore internal type that are proxies by API types.
            if type_name.startswith("internal_"):
                continue

            internal_types.append(type_name)

        function_names = ", ".join(public_functions)
        logging.info(f"Found public functions: {function_names:s}")
        type_names = ", ".join(public_types)
        logging.info(f"Found public types: {type_names:s}")
        type_names = ", ".join(api_pseudo_types)
        logging.info(f"Found public pseudo types: {type_names:s}")
        function_names = ", ".join(internal_functions)
        logging.info(f"Found internal functions: {function_names:s}")
        type_names = ", ".join(internal_types)
        logging.info(f"Found internal types: {type_names:s}")

        library_tests = set(api_functions)
        library_tests = library_tests.union(set(api_types))
        library_tests = library_tests.union(set(internal_functions))
        library_tests = library_tests.union(set(internal_types))
        library_tests = sorted(library_tests)

        library_tests_with_input = set(api_types_with_open)
        library_tests_with_input = library_tests_with_input.union(
            set(api_functions_with_input)
        )
        library_tests_with_input = sorted(library_tests_with_input)

        python_module_name = project_configuration.python_module_name

        python_module_tests = []
        for function_name in self._PYTHON_FUNCTION_NAMES:
            output_filename = os.path.join(
                "tests", f"{python_module_name:s}_test_{function_name:s}.py"
            )
            if os.path.exists(output_filename):
                python_module_tests.append(function_name)

        python_module_tests_with_input = []
        for function_name in self._PYTHON_FUNCTION_WITH_INPUT_NAMES:
            output_filename = os.path.join(
                "tests", f"{python_module_name:s}_test_{function_name:s}.py"
            )
            if os.path.exists(output_filename):
                python_module_tests_with_input.append(function_name)

        library_tests_difference = set(library_tests).difference(
            set(project_configuration.library_tests)
        )
        if library_tests_difference:
            logging.info(
                f"Found additional library tests: {library_tests_difference!s}"
            )

        library_tests_with_input_difference = set(library_tests_with_input).difference(
            set(project_configuration.library_tests_with_input)
        )
        if library_tests_with_input_difference:
            logging.info(
                f"Found additional library tests with input: "
                f"{library_tests_with_input_difference!s}"
            )

        python_module_tests_difference = set(python_module_tests).difference(
            set(project_configuration.python_module_tests)
        )
        if python_module_tests_difference:
            logging.info(
                f"Found additional Python module tests: "
                f"{python_module_tests_difference!s}"
            )

        python_module_tests_with_input_difference = set(
            python_module_tests_with_input
        ).difference(set(project_configuration.python_module_tests_with_input))
        if python_module_tests_with_input_difference:
            logging.info(
                f"Found additional Python module tests with input: "
                f"{python_module_tests_with_input_difference!s}"
            )

        # TODO: handle non-template files differently.
        # TODO: yal_test_open_close.c handle file, handle, volume

        library_header = f"yal_test_{project_configuration.library_name:s}.h"

        for directory_entry in os.listdir(self._templates_path):
            if directory_entry.endswith(".yaml"):
                continue

            # Ignore yal_test_library.h in favor of yal_test_libyal.h
            if directory_entry == library_header:
                continue

            # For libcerror skip generating yal_test_error.c.
            if (
                directory_entry == "yal_test_error.c"
                and project_configuration.library_name == "libcerror"
            ):
                continue

            template_filename = os.path.join(self._templates_path, directory_entry)
            if not os.path.isfile(template_filename):
                continue

            is_script = directory_entry.endswith(".ps1") or directory_entry.endswith(
                ".sh"
            )
            library_name = project_configuration.library_name
            library_name_suffix = project_configuration.library_name_suffix

            if directory_entry == "yal_test_libyal.h":
                output_filename = f"{library_name_suffix:s}_test_{library_name:s}.h"
            elif directory_entry.startswith("yal_test_"):
                output_filename = f"{library_name_suffix:s}_{directory_entry[4:]:s}"
            elif directory_entry.startswith("pyyal_test_"):
                output_filename = f"{python_module_name:s}_{directory_entry[6:]:s}"
            elif directory_entry.startswith("test_yal") and is_script:
                output_filename = f"test_{library_name_suffix:s}{directory_entry[8:]:s}"
            elif directory_entry.startswith("test_pyyal") and is_script:
                output_filename = f"test_{python_module_name:s}{directory_entry[10:]:s}"
            else:
                output_filename = directory_entry

            if directory_entry == "test_library.ps1":
                force_create = bool(public_functions) or bool(public_types)

            elif directory_entry == "yal_test_error.c":
                force_create = "error" in api_functions

            elif directory_entry == "yal_test_i18n.c":
                force_create = "i18n" in internal_functions

            elif directory_entry == "yal_test_notify.c":
                force_create = "notify" in api_functions

            elif directory_entry in (
                "yal_test_function_hooks.c",
                "yal_test_function_hooks.h",
            ):
                force_create = project_configuration.HasTools() and (
                    "output" in (project_configuration.tools_tests or [])
                    or "signal" in (project_configuration.tools_tests or [])
                )

            elif directory_entry == "yal_test_tools_getopt.c":
                force_create = project_configuration.HasTools() and "getopt" in (
                    project_configuration.tools_tests or []
                )

            elif directory_entry == "runtests.py":
                force_create = project_configuration.HasPythonModule()

            else:
                force_create = False

            output_filename = os.path.join("tests", output_filename)
            if not force_create and not os.path.exists(output_filename):
                continue

            self._GenerateSection(template_filename, template_mappings, output_filename)

            if output_filename.endswith(".c"):
                self._SortIncludeHeaders(project_configuration, output_filename)

            # TODO: only copy generate_test_inputs.sh if tests with input
            elif output_filename.endswith(".sh"):
                # Set x-bit for a shell script (.sh).
                stat_info = os.stat(output_filename)
                os.chmod(output_filename, stat_info.st_mode | stat.S_IEXEC)

        with_offset = False

        if include_header_file:
            signature_type = include_header_file.GetCheckSignatureType()
        else:
            signature_type = None

        test_options = self._GetTestOptions(project_configuration, signature_type)
        if "offset" in [argument for _, argument in test_options]:
            with_offset = True

        self._GenerateAPISupportTests(
            project_configuration,
            template_mappings,
            include_header_file,
            test_options,
            output_writer,
        )
        if project_configuration.HasPythonModule():
            with_input = bool(api_types_with_open)

            self._GeneratePythonModuleSupportTests(
                project_configuration,
                template_mappings,
                include_header_file,
                output_writer,
                with_input=with_input,
            )

        python_module_types = []

        # Making a copy since the list is changed in the loop.
        for type_name in list(api_types):
            if (
                type_name == "error"
                and project_configuration.library_name == "libcerror"
            ):
                continue

            test_options = self._GetTestOptions(project_configuration, type_name)
            if "offset" in [argument for _, argument in test_options]:
                with_offset = True

            result, _ = self._GenerateTypeTests(
                project_configuration,
                template_mappings,
                type_name,
                test_options,
                output_writer,
            )
            if not result:
                api_types.remove(type_name)
                logging.warning(f"Unable to generate tests for API type: {type_name:s}")

            if project_configuration.HasPythonModule():
                python_module_types.append(type_name)
                self._GeneratePythonModuleTypeTests(
                    project_configuration,
                    template_mappings,
                    type_name,
                    output_writer,
                    with_offset=with_offset,
                )

        # Making a copy since the list is changed in the loop.
        for type_name in list(api_types_with_open):
            test_options = self._GetTestOptions(project_configuration, type_name)
            if "offset" in [argument for _, argument in test_options]:
                with_offset = True

            result, _ = self._GenerateTypeTests(
                project_configuration,
                template_mappings,
                type_name,
                test_options,
                output_writer,
                with_input=True,
            )
            if not result:
                api_types_with_open.remove(type_name)
                logging.warning(f"Unable to generate tests for API type: {type_name:s}")

            if project_configuration.HasPythonModule():
                python_module_types.append(type_name)
                self._GeneratePythonModuleTypeTests(
                    project_configuration,
                    template_mappings,
                    type_name,
                    output_writer,
                    with_input=True,
                    with_offset=with_offset,
                )

        # Making a copy since the list is changed in the loop.
        for type_name in list(api_pseudo_types):
            if (
                type_name == "error"
                and project_configuration.library_name == "libcerror"
            ):
                continue

            test_options = self._GetTestOptions(project_configuration, type_name)
            if "offset" in [argument for _, argument in test_options]:
                with_offset = True

            result, _ = self._GenerateTypeTests(
                project_configuration,
                template_mappings,
                type_name,
                test_options,
                output_writer,
            )
            if not result:
                api_pseudo_types.remove(type_name)
                logging.warning(
                    f"Unable to generate tests for API pseudo type: {type_name:s}"
                )

            if project_configuration.HasPythonModule():
                self._GeneratePythonModuleTypeTests(
                    project_configuration,
                    template_mappings,
                    type_name,
                    output_writer,
                    with_offset=with_offset,
                )

        # Making a copy since the list is changed in the loop.
        internal_types_with_bfio = []
        for type_name in list(internal_types):
            test_options = self._GetTestOptions(project_configuration, type_name)
            if "offset" in [argument for _, argument in test_options]:
                with_offset = True

            result, with_bfio = self._GenerateTypeTests(
                project_configuration,
                template_mappings,
                type_name,
                test_options,
                output_writer,
                is_internal=True,
            )
            if not result:
                internal_types.remove(type_name)
                logging.warning(
                    f"Unable to generate tests for internal type: {type_name:s}"
                )
            if with_bfio:
                internal_types.remove(type_name)
                internal_types_with_bfio.append(type_name)

        # TODO: generate tests for internal functions

        if project_configuration.HasInfoTool() and "info_handle" in (
            project_configuration.tools_tests or []
        ):
            self._GenerateToolsInfoHandleTests(
                project_configuration,
                template_mappings,
                output_writer,
            )

        with_input = bool(api_types_with_open)

        self._GenerateTestFunctions(
            project_configuration,
            template_mappings,
            output_writer,
            output_filename,
            with_input=with_input,
            with_offset=with_offset,
        )
        self._GenerateSectionsFromOperationsFile(
            "atlocal.in.yaml",
            "main",
            project_configuration,
            template_mappings,
            os.path.join("tests", "atlocal.in"),
        )
        self._GenerateSectionsFromOperationsFile(
            "test_macros.at.yaml",
            "main",
            project_configuration,
            template_mappings,
            os.path.join("tests", "test_macros.at"),
        )
        test_suites = ["library", "manpages"]
        if project_configuration.HasPythonModule():
            test_suites.append("python_module")
        if project_configuration.HasTools():
            test_suites.append("tools")

        for test_suite in test_suites:
            operations_file_name = os.path.join(f"test_{test_suite:s}.at.yaml")
            output_filename = os.path.join("tests", f"test_{test_suite:s}.at")

            self._GenerateSectionsFromOperationsFile(
                operations_file_name,
                "main",
                project_configuration,
                template_mappings,
                output_filename,
            )
            # TODO: add support for python_module
            if test_suite in ("library", "tools"):
                operations_file_name = os.path.join(f"test_{test_suite:s}.ps1.yaml")
                output_filename = os.path.join("tests", f"test_{test_suite:s}.ps1")

                self._GenerateSectionsFromOperationsFile(
                    operations_file_name,
                    "main",
                    project_configuration,
                    template_mappings,
                    output_filename,
                )

        self._GenerateMakefileAM(
            project_configuration,
            template_mappings,
            include_header_file,
            makefile_am_file,
            api_functions,
            api_functions_with_input,
            api_types,
            api_types_with_open,
            api_pseudo_types,
            internal_functions,
            internal_types,
            internal_types_with_bfio,
            python_module_types,
            output_writer,
        )
