"""Tests for the source file generator for man page files."""

import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import output_writers
from yaldevtools.source_generators import manpage

from tests import test_lib


class ManPageGeneratorsTest(test_lib.BaseTestCase):
    """Tests for all man page generators."""

    def _CreateProjectConfig(self):
        """Creates a ProjectConfiguration with all tools enabled."""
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
        project_config.tools_features = [
            "export_tool",
            "info_tool",
            "mount_tool",
            "verify_tool",
        ]
        project_config.tests_authors = project_config.project_authors
        project_config.library_name = "libsample"
        project_config.library_name_suffix = "sample"
        project_config.library_description = "Library to access sample format"
        project_config.export_tool_features = ["codepage"]
        project_config.export_tool_source_description = "a sample file"
        project_config.export_tool_source_type = "file"
        project_config.info_tool_features = ["codepage"]
        project_config.info_tool_source_description = "a sample file"
        project_config.info_tool_source_type = "file"
        project_config.mount_tool_features = ["codepage"]
        project_config.mount_tool_source_description_long = "a sample image"
        project_config.mount_tool_source_type = "image"
        project_config.tests_example_filename1 = "sample.img"
        project_config.verify_tool_source_description = "a sample file"
        project_config.verify_tool_source_type = "file"
        return project_config

    def testLibraryAndToolManPageGenerators(self):
        """Tests Library, Export, Info, Mount, and Verify man page generators."""
        data_directory = self._GetDataDirectory()
        manuals_templates = os.path.join(data_directory, "source", "manuals")
        project_config = self._CreateProjectConfig()

        with tempfile.TemporaryDirectory() as temp_dir:
            proj_root = os.path.join(temp_dir, "libsample")
            inc_dir = os.path.join(proj_root, "include")
            manuals_dir = os.path.join(proj_root, "manuals")
            os.makedirs(inc_dir)
            os.makedirs(manuals_dir)

            with open(
                os.path.join(inc_dir, "libsample.h.in"), "w", encoding="utf8"
            ) as fh:
                fh.write(
                    "/* " + "-" * 73 + "\n"
                    " * Support functions\n"
                    " * " + "-" * 73 + " */\n"
                    "LIBSAMPLE_EXTERN \\\n"
                    "const char *libsample_get_version(\n     void );\n"
                    "#if defined( LIBSAMPLE_HAVE_WIDE_CHARACTER_TYPE )\n"
                    "LIBSAMPLE_EXTERN \\\n"
                    "int libsample_check_wide(\n     const wchar_t *filename );\n"
                    "#endif\n"
                    "#if defined( LIBSAMPLE_HAVE_BFIO )\n"
                    "LIBSAMPLE_EXTERN \\\n"
                    "int libsample_check_bfio(\n     libbfio_handle_t *handle );\n"
                    "#endif\n"
                    "/* " + "-" * 73 + "\n"
                    " * Empty section\n"
                    " * " + "-" * 73 + " */\n"
                )

            existing_man = (
                ".Dd January  1, 2020\n"
                ".Sh EXAMPLES\n"
                "Example command.\n"
                ".Sh DIAGNOSTICS\n"
            )
            for filename in (
                "libsample.3",
                "sampleexport.1",
                "sampleinfo.1",
                "samplemount.1",
                "sampleverify.1",
            ):
                with open(
                    os.path.join(manuals_dir, filename), "w", encoding="utf8"
                ) as fh:
                    fh.write(existing_man)

            writer = output_writers.FileWriter(proj_root)
            generators = [
                ("libyal.3", manpage.LibraryManPageGenerator, "libsample.3"),
                ("yalexport.1", manpage.ExportToolManPageGenerator, "sampleexport.1"),
                ("yalinfo.1", manpage.InfoToolManPageGenerator, "sampleinfo.1"),
                ("yalmount.1", manpage.MountToolManPageGenerator, "samplemount.1"),
                ("yalverify.1", manpage.VerifyToolManPageGenerator, "sampleverify.1"),
            ]

            with self._ChangeDirectory(proj_root):
                for template_sub, generator_cls, out_name in generators:
                    gen = generator_cls(
                        temp_dir,
                        data_directory,
                        os.path.join(manuals_templates, template_sub),
                    )
                    gen.Generate(project_config, writer)
                    # Run a second time to exercise the unchanged-backup restore path.
                    gen.Generate(project_config, writer)

                    with open(
                        os.path.join(manuals_dir, out_name), "r", encoding="utf8"
                    ) as fh:
                        content = fh.read()
                    self.assertIn(".Sh NAME", content)

            with open(
                os.path.join(manuals_dir, "libsample.3"), "r", encoding="utf8"
            ) as fh:
                lib_man = fh.read()
            self.assertIn("libsample_get_version", lib_man)
            self.assertIn("wide character string support", lib_man)
            self.assertIn("libbfio support", lib_man)

            with open(
                os.path.join(manuals_dir, "sampleinfo.1"), "r", encoding="utf8"
            ) as fh:
                info_man = fh.read()
            self.assertIn("Example command.", info_man)
            self.assertIn(".Xr sampleexport 1", info_man)


if __name__ == "__main__":
    unittest.main()
