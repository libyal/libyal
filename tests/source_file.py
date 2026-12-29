"""Tests for the source file classes."""

import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import source_file

from tests import test_lib


def _MakeProjectConfig(library_name="libsample"):
    """Creates a minimal ProjectConfiguration."""
    project_config = configuration.ProjectConfiguration()
    project_config.library_name = library_name
    project_config.library_name_suffix = library_name[3:]
    return project_config


class DefinitionsIncludeHeaderFileTest(test_lib.BaseTestCase):
    """Tests for DefinitionsIncludeHeaderFile."""

    def testRead(self):
        """Tests the Read function."""
        content = """enum LIBSAMPLE_ACCESS_FLAGS
{
\tLIBSAMPLE_ACCESS_FLAG_READ = 0x01,
\tLIBSAMPLE_ACCESS_FLAG_WRITE = 0x02
};
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "definitions.h.in")
            with open(path, "w", encoding="utf8") as file_object:
                file_object.write(content)

            header = source_file.DefinitionsIncludeHeaderFile(path)
            header.Read(_MakeProjectConfig())

            self.assertEqual(len(header.enum_declarations), 1)
            self.assertEqual(header.enum_declarations[0].name, "_ACCESS_FLAGS")
            self.assertEqual(
                header.enum_declarations[0].constants["LIBSAMPLE_ACCESS_FLAG_READ"],
                "0x01",
            )


class LibraryHeaderFileTest(test_lib.BaseTestCase):
    """Tests for LibraryHeaderFile."""

    def testReadWithSourceAndFallback(self):
        """Tests reading header + paired source file and .h.in fallback."""
        header_content = (
            "typedef struct libsample_internal_item libsample_internal_item_t;\n\n"
            "struct libsample_internal_item\n"
            "{\n"
            "\tlibcthreads_read_write_lock_t *read_write_lock;\n"
            "};\n\n"
            "int libsample_internal_item_read_buffer(\n"
            "     libsample_internal_item_t *internal_item,\n"
            "     uint8_t *buffer,\n"
            "     size_t size,\n"
            "     libcerror_error_t **error );\n\n"
            "LIBSAMPLE_EXTERN \\\n"
            "int libsample_item_get_utf8_name(\n"
            "     libsample_item_t *item,\n"
            "     uint8_t *utf8_string,\n"
            "     size_t utf8_string_size,\n"
            "     libcerror_error_t **error );\n\n"
            "#if defined( HAVE_DEBUG_OUTPUT )\n"
            "int libsample_item_debug_print(\n"
            "     libsample_item_t *item,\n"
            "     int (*callback)(\n"
            "          void *ctx,\n"
            "          int value ),\n"
            "     libcerror_error_t **error );\n"
            "#endif\n\n"
            "#if defined( HAVE_WIDE_CHARACTER_TYPE )\n"
            "int libsample_item_seek_offset(\n"
            "     libsample_item_t *item,\n"
            "     off64_t offset,\n"
            "     libcerror_error_t **error );\n"
            "#endif\n"
        )
        source_content = """/* Reads data at the current offset into a buffer
 * Returns 1 if successful or -1 on error
 */
int libsample_internal_item_read_buffer(
     libsample_internal_item_t *internal_item,
     uint8_t *buffer,
     size_t size,
     libcerror_error_t **error )
{
\treturn( 1 );
}

/* Retrieves the UTF-8 encoded string value of the name
 * Returns 1 if successful, 0 if not available or -1 on error
 */
int libsample_item_get_utf8_name(
     libsample_item_t *item,
     uint8_t *utf8_string,
     size_t utf8_string_size,
     libcerror_error_t **error )
{
\treturn( 1 );
}

/* Retrieves a 64-bit FILETIME value containing the creation time
 * Returns NULL on error
 */
int libsample_item_debug_print(
     libsample_item_t *item,
     int (*callback)(
          void *ctx,
          int value ),
     libcerror_error_t **error )
{
\treturn( 1 );
}

/* Seeks a certain offset within the item data
 * Returns 1 if successful or -1 on error
 */
int libsample_item_seek_offset(
     libsample_item_t *item,
     off64_t offset,
     libcerror_error_t **error )
{
\treturn( 1 );
}
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            header_path = os.path.join(temp_dir, "libsample_item.h")
            source_path = os.path.join(temp_dir, "libsample_item.c")
            with open(header_path, "w", encoding="utf8") as file_object:
                file_object.write(header_content)
            with open(source_path, "w", encoding="utf8") as file_object:
                file_object.write(source_content)

            header = source_file.LibraryHeaderFile(header_path)
            header.Read(_MakeProjectConfig())

            self.assertTrue(header.has_read_write_lock)
            self.assertTrue(header.have_internal_functions)
            self.assertEqual(header.types, ["libsample_internal_item"])

            internal_fn = header.GetTypeFunction("item", "internal_read_buffer")
            self.assertIsNotNone(internal_fn)
            self.assertEqual(internal_fn.value_description, "data")
            self.assertEqual(internal_fn.return_values, {"1", "-1"})

            name_fn = header.GetTypeFunction("item", "get_utf8_name")
            self.assertIsNotNone(name_fn)
            self.assertTrue(name_fn.have_extern)
            self.assertEqual(name_fn.value_description, "name")
            self.assertEqual(name_fn.return_values, {"1", "0", "-1"})

            debug_fn = header.GetTypeFunction("item", "debug_print")
            self.assertTrue(debug_fn.have_debug_output)
            self.assertEqual(debug_fn.value_description, "creation time")
            self.assertEqual(debug_fn.return_values, {"NULL"})
            self.assertEqual(len(debug_fn.arguments), 3)

            seek_fn = header.GetTypeFunction("item", "seek_offset")
            self.assertTrue(seek_fn.have_wide_character_type)
            self.assertEqual(seek_fn.value_description, "item data")

            # Test .h.in fallback without paired .c file.
            in_base = os.path.join(temp_dir, "libsample_other.h")
            with open(f"{in_base:s}.in", "w", encoding="utf8") as file_object:
                file_object.write("int libsample_other_init(\n     void );\n")
            fallback_header = source_file.LibraryHeaderFile(in_base)
            fallback_header.Read(_MakeProjectConfig())
            self.assertIn("libsample_other_init", fallback_header.functions_per_name)

            # Test missing header raises OSError.
            missing = source_file.LibraryHeaderFile(os.path.join(temp_dir, "missing.h"))
            with self.assertRaises(OSError):
                missing.Read(_MakeProjectConfig())


class LibraryIncludeHeaderFileTest(test_lib.BaseTestCase):
    """Tests for LibraryIncludeHeaderFile."""

    def testReadAndAnalyzeGroups(self):
        """Tests Read and group analysis helpers."""
        sep = "/* " + "-" * 73
        sep_end = " * " + "-" * 73 + " */"
        content = f"""{sep:s}
 * Support functions
{sep_end:s}

LIBSAMPLE_EXTERN \\
const char *libsample_get_version(
     void );

LIBSAMPLE_EXTERN \\
int libsample_check_file_signature(
     const char *filename,
     libsample_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_external_var;

{sep:s}
 * Error functions
{sep_end:s}

LIBSAMPLE_EXTERN \\
void libsample_error_free(
     libsample_error_t **error );

{sep:s}
 * Notify functions
{sep_end:s}

LIBSAMPLE_EXTERN \\
void libsample_notify_set_verbose(
     int verbose );

{sep:s}
 * File (main) functions
{sep_end:s}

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

#if defined( LIBSAMPLE_HAVE_WIDE_CHARACTER_TYPE )
LIBSAMPLE_EXTERN \\
int libsample_file_open_wide(
     libsample_file_t *file,
     const wchar_t *filename,
     int access_flags,
     libsample_error_t **error );
#endif

#if defined( LIBSAMPLE_HAVE_BFIO )
LIBSAMPLE_EXTERN \\
int libsample_file_open_file_io_handle(
     libsample_file_t *file,
     libbfio_handle_t *file_io_handle,
     int access_flags,
     libsample_error_t **error );
#endif

LIBSAMPLE_DEPRECATED \\
LIBSAMPLE_EXTERN \\
int libsample_file_old(
     libsample_file_t *file );

{sep:s}
 * Record functions
{sep_end:s}

LIBSAMPLE_EXTERN \\
int libsample_record_free(
     libsample_record_t **record,
     libsample_error_t **error );

LIBSAMPLE_EXTERN \\
int libsample_record_set_cb(
     libsample_record_t *record,
     int (*cb)(
          void *ctx ),
     libsample_error_t **error );

{sep:s}
 * Sub item functions
{sep_end:s}

LIBSAMPLE_EXTERN \\
int libsample_sub_get_value(
     libsample_item_t *item,
     int *value );

{sep:s}
 * Empty section functions
{sep_end:s}
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "libsample.h.in")
            with open(path, "w", encoding="utf8") as file_object:
                file_object.write(content)

            header = source_file.LibraryIncludeHeaderFile(path)
            header.Read(_MakeProjectConfig())

            self.assertTrue(header.have_bfio)
            self.assertTrue(header.have_wide_character_type)
            self.assertNotIn("libsample_file_old", header.functions_per_name)
            self.assertTrue(header.HasFunction("get_version"))
            self.assertTrue(header.HasTypeFunction("file", "open"))
            self.assertEqual(header.GetCheckSignatureType(), "file")

            funcs, funcs_with_input = header.GetAPIFunctionTestGroups()
            self.assertIn("error", funcs)
            self.assertIn("notify", funcs)
            self.assertIn("support", funcs_with_input)

            types, types_with_open = header.GetAPITypeTestGroups()
            self.assertEqual(types, ["record"])
            self.assertEqual(types_with_open, ["file"])

            pseudo_types = header.GetAPIPseudoTypeTestGroups()
            self.assertEqual(pseudo_types, ["sub"])

            self.assertTrue(header.HasErrorArgument("file"))
            self.assertFalse(header.HasErrorArgument("notify"))
            self.assertEqual(header.GetFunctionGroup("nonexistent"), [])


class MakefileAndTestFilesTest(test_lib.BaseTestCase):
    """Tests for Makefile.am, TestSourceFile, and TypesIncludeHeaderFile."""

    def testLibraryMakefileAMFile(self):
        """Tests LibraryMakefileAMFile.Read."""
        content = """AM_CPPFLAGS = \\
\t-I../include -I$(top_srcdir)/include \\
\t@LIBCERROR_CPPFLAGS@ \\
\t@LIBCNOTIFY_CPPFLAGS@

libsample_la_SOURCES = \\
\tlibsample.c \\
\tlibsample_file.c libsample_file.h

libsample_la_LIBADD = \\
\t@LIBCERROR_LIBADD@ \\
\t@LIBCNOTIFY_LIBADD@
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "Makefile.am")
            with open(path, "w", encoding="utf8") as file_object:
                file_object.write(content)

            makefile = source_file.LibraryMakefileAMFile(path)
            makefile.Read(_MakeProjectConfig())

            self.assertEqual(makefile.cppflags, ["libcerror", "libcnotify"])
            self.assertEqual(makefile.libraries, ["libcerror", "libcnotify"])
            self.assertEqual(
                makefile.sources,
                ["libsample.c", "libsample_file.c", "libsample_file.h"],
            )

    def testMainMakefileAMFile(self):
        """Tests MainMakefileAMFile.Read."""
        content = """SUBDIRS = \\
\tinclude \\
\tcommon \\
\tlibcerror \\
\tlibsample \\
\tlibcsplit \\
\tsampletools \\
\ttests
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "Makefile.am")
            with open(path, "w", encoding="utf8") as file_object:
                file_object.write(content)

            makefile = source_file.MainMakefileAMFile(path)
            makefile.Read(_MakeProjectConfig())

            self.assertEqual(makefile.libraries, ["libcerror", "libcsplit"])
            self.assertEqual(makefile.library_dependencies, ["libcerror"])
            self.assertEqual(makefile.tools_dependencies, ["libcsplit"])

    def testTestSourceFile(self):
        """Tests TestSourceFile.Read."""
        content = """/* Tests the initialize function
 * Returns 1 if successful or 0 if not
 */
int sample_test_file_initialize(
     void )
{
\treturn( 1 );
}
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "sample_test_file.c")
            with open(path, "w", encoding="utf8") as file_object:
                file_object.write(content)

            test_file = source_file.TestSourceFile(path)
            test_file.Read(_MakeProjectConfig())

            self.assertIn("sample_test_file_initialize", test_file.functions)
            self.assertIn(
                "/* Tests the initialize function",
                test_file.functions["sample_test_file_initialize"],
            )

            missing = source_file.TestSourceFile(os.path.join(temp_dir, "missing.c"))
            with self.assertRaises(OSError):
                missing.Read(_MakeProjectConfig())

    def testTypesIncludeHeaderFile(self):
        """Tests TypesIncludeHeaderFile.Read."""
        content = """typedef intptr_t libsample_file_t;
typedef intptr_t libsample_item_t;
"""
        with tempfile.TemporaryDirectory() as temp_dir:
            path = os.path.join(temp_dir, "types.h.in")
            with open(path, "w", encoding="utf8") as file_object:
                file_object.write(content)

            header = source_file.TypesIncludeHeaderFile(path)
            header.Read(_MakeProjectConfig())

            self.assertEqual(header.types, ["file", "item"])


if __name__ == "__main__":
    unittest.main()
