"""Tests for the source file generator for Python module source files."""

import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import definitions
from yaldevtools import output_writers
from yaldevtools import source_code
from yaldevtools.source_generators import python_module

from tests import test_lib

_SECTION_SEP = "/* " + "-" * 73
_SECTION_END = " * " + "-" * 73 + " */"

_INCLUDE_HEADER = f"""{_SECTION_SEP:s}
 * Support functions
{_SECTION_END:s}

LIBSAMPLE_EXTERN \\
const char *libsample_get_version(
     void );

LIBSAMPLE_EXTERN \\
int libsample_check_file_signature(
     const char *filename,
     libsample_error_t **error );

{_SECTION_SEP:s}
 * File functions
{_SECTION_END:s}

LIBSAMPLE_EXTERN \\
int libsample_file_initialize(
     libsample_file_t **file,
     libsample_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_free(
     libsample_file_t **file,
     libsample_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_open(
     libsample_file_t *file,
     const char *filename,
     int access_flags,
     libsample_error_t **error );

{_SECTION_SEP:s}
 * Item functions
{_SECTION_END:s}

LIBSAMPLE_EXTERN \\
int libsample_item_free(
     libsample_item_t **item,
     libsample_error_t **error );
"""

_FILE_HEADER = """LIBSAMPLE_EXTERN \\
int libsample_file_initialize(
     libsample_file_t **file,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_free(
     libsample_file_t **file,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_signal_abort(
     libsample_file_t *file,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_open(
     libsample_file_t *file,
     const char *filename,
     int access_flags,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_open_file_io_handle(
     libsample_file_t *file,
     libbfio_handle_t *file_io_handle,
     int access_flags,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_close(
     libsample_file_t *file,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_is_corrupted(
     libsample_file_t *file,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_ascii_codepage(
     libsample_file_t *file,
     int *ascii_codepage,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_set_ascii_codepage(
     libsample_file_t *file,
     int ascii_codepage,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_set_parent_file(
     libsample_file_t *file,
     libsample_file_t *parent_file,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_set_utf8_password(
     libsample_file_t *file,
     const uint8_t *utf8_string,
     size_t utf8_string_length,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
ssize_t libsample_file_read_buffer(
     libsample_file_t *file,
     void *buffer,
     size_t buffer_size,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
ssize_t libsample_file_read_buffer_at_offset(
     libsample_file_t *file,
     void *buffer,
     size_t buffer_size,
     off64_t offset,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
off64_t libsample_file_seek_offset(
     libsample_file_t *file,
     off64_t offset,
     int whence,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_size(
     libsample_file_t *file,
     size64_t *size,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_creation_time(
     libsample_file_t *file,
     uint64_t *filetime,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_utf8_name(
     libsample_file_t *file,
     uint8_t *utf8_string,
     size_t utf8_string_size,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_number_of_items(
     libsample_file_t *file,
     int *number_of_items,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_item_by_index(
     libsample_file_t *file,
     int item_index,
     libsample_item_t **item,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_item_by_utf8_name(
     libsample_file_t *file,
     const uint8_t *utf8_string,
     size_t utf8_string_length,
     libsample_item_t **item,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_guid(
     libsample_file_t *file,
     uint8_t *guid_data,
     size_t guid_data_size,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_data(
     libsample_file_t *file,
     uint8_t *data,
     size_t data_size,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_offset(
     libsample_file_t *file,
     off64_t *offset,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_file_get_count(
     libsample_file_t *file,
     uint32_t *count,
     libcerror_error_t **error );
"""

_ITEM_HEADER = """LIBSAMPLE_EXTERN \\
int libsample_item_free(
     libsample_item_t **item,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_item_get_data_as_boolean(
     libsample_item_t *item,
     uint8_t *value_boolean,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_item_get_data_as_32bit_integer(
     libsample_item_t *item,
     uint32_t *value_32bit,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_item_get_data_as_filetime(
     libsample_item_t *item,
     uint64_t *filetime,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_item_get_data_as_floating_point(
     libsample_item_t *item,
     double *value_floating_point,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_item_get_data_as_utf8_string(
     libsample_item_t *item,
     uint8_t *utf8_string,
     size_t utf8_string_size,
     libcerror_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_item_get_utf8_label(
     libsample_item_t *item,
     uint8_t *utf8_string,
     size_t utf8_string_size,
     libcerror_error_t **error );
"""


class PythonModuleSourceFileGeneratorTest(test_lib.BaseTestCase):
    """Python module source file generator tests."""

    # pylint: disable=protected-access

    def _CreateProjectConfig(self, has_python=True):
        """Creates a ProjectConfiguration for Python module generation."""
        project_config = configuration.ProjectConfiguration()
        project_config.project_name = "libsample"
        project_config.project_data_format = "Sample"
        project_config.project_year_of_creation = 2015
        project_config.project_authors = ["Author <a@example.com>"]
        project_config.project_features = ["python_bindings"] if has_python else []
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
        return project_config

    def testHelpers(self):
        """Tests _GetSequenceName, _GetSequenceType, and _CopyFunctionToOutputFile."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "pyyal")
        generator = python_module.PythonModuleSourceFileGenerator(
            os.path.dirname(data_directory), data_directory, template_directory
        )

        self.assertEqual(generator._GetSequenceName("key"), "keys")
        self.assertEqual(generator._GetSequenceName("entry"), "entries")
        self.assertEqual(generator._GetSequenceName("branch"), "branches")
        self.assertEqual(generator._GetSequenceName("item"), "items")

        proto = source_code.PythonTypeObjectFunctionPrototype(
            "pysample", "file", "get_item_by_index"
        )
        proto.function_type = definitions.FUNCTION_TYPE_GET_BY_INDEX
        proto.arguments = ["item_index"]
        proto.data_type = definitions.DATA_TYPE_OBJECT
        proto.object_type = "item"
        self.assertEqual(generator._GetSequenceType(proto), ("item", True))

        proto.data_type = definitions.DATA_TYPE_STRING
        self.assertEqual(generator._GetSequenceType(proto), ("item", False))

        proto.data_type = definitions.DATA_TYPE_UINT32
        self.assertEqual(generator._GetSequenceType(proto), (None, None))

        proto.function_type = definitions.FUNCTION_TYPE_CLOSE
        self.assertEqual(generator._GetSequenceType(proto), (None, None))

        proto.arguments = []
        self.assertEqual(generator._GetSequenceType(proto), (None, None))

        with tempfile.TemporaryDirectory() as temp_dir:
            out_path = os.path.join(temp_dir, "out.c")
            lines = [
                "/* Comment\n",
                " * line 2\n",
                " */\n",
                "int my_func( void )\n",
                "{\n",
                "\treturn( 1 );\n",
                "}\n",
                "\n",
            ]
            self.assertTrue(
                generator._CopyFunctionToOutputFile(lines, "int my_func", out_path)
            )
            self.assertFalse(
                generator._CopyFunctionToOutputFile(lines, "int missing", out_path)
            )

    def testGenerateDisabledAndFull(self):
        """Tests Generate when disabled and on a complete mock project."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "pyyal")

        with tempfile.TemporaryDirectory() as temp_dir:
            generator = python_module.PythonModuleSourceFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(temp_dir)
            generator.Generate(self._CreateProjectConfig(has_python=False), writer)

            proj_root = os.path.join(temp_dir, "libsample")
            inc_sub = os.path.join(proj_root, "include", "libsample")
            lib_sub = os.path.join(proj_root, "libsample")
            py_sub = os.path.join(proj_root, "pysample")
            os.makedirs(inc_sub)
            os.makedirs(lib_sub)
            os.makedirs(py_sub)

            with open(
                os.path.join(proj_root, "include", "libsample.h.in"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write(_INCLUDE_HEADER)
            with open(
                os.path.join(inc_sub, "definitions.h.in"), "w", encoding="utf8"
            ) as fh:
                fh.write(
                    "enum LIBSAMPLE_ITEM_TYPES\n{\n"
                    "\tLIBSAMPLE_ITEM_TYPE_UNDEFINED = 0,\n"
                    "\tLIBSAMPLE_ITEM_TYPE_RECORD = 1\n};\n"
                )
            with open(
                os.path.join(lib_sub, "libsample_file.h"), "w", encoding="utf8"
            ) as fh:
                fh.write(_FILE_HEADER)
            with open(
                os.path.join(lib_sub, "libsample_item.h"), "w", encoding="utf8"
            ) as fh:
                fh.write(_ITEM_HEADER)

            for pre_existing in (
                "pysample_libsample.h",
                "pysample_file_object_io_handle.c",
                "pysample_python.h",
            ):
                with open(
                    os.path.join(py_sub, pre_existing), "w", encoding="utf8"
                ) as fh:
                    fh.write("")

            with self._ChangeDirectory(proj_root):
                generator.Generate(self._CreateProjectConfig(has_python=True), writer)

            for expected in (
                "pysample.h",
                "pysample.c",
                "pysample_file.h",
                "pysample_file.c",
                "pysample_item.h",
                "pysample_item.c",
                "pysample_items.h",
                "pysample_items.c",
            ):
                self.assertTrue(
                    os.path.exists(os.path.join(py_sub, expected)),
                    f"Missing generated python module file: {expected:s}",
                )


if __name__ == "__main__":
    unittest.main()
