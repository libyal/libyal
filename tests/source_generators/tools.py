"""Tests for the source file generator for tool source files."""

import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import output_writers
from yaldevtools.source_generators import tools

from tests import test_lib


class ToolSourceFileGeneratorTest(test_lib.BaseTestCase):
    """Tool source file generator tests."""

    def _CreateProjectConfig(
        self,
        library_name="libbde",
        file_system_type=None,
        mount_features=None,
    ):
        """Creates a ProjectConfiguration for tool generation."""
        project_config = configuration.ProjectConfiguration()
        project_config.project_name = library_name
        project_config.project_data_format = "Sample Format"
        project_config.project_year_of_creation = 2015
        project_config.project_authors = ["Author <a@example.com>"]
        project_config.python_module_authors = project_config.project_authors
        project_config.python_module_name = f"py{library_name[3:]:s}"
        project_config.python_module_year_of_creation = 2015
        project_config.tools_authors = project_config.project_authors
        project_config.tools_directory = f"{library_name[3:]:s}tools"
        project_config.tools_description = "Sample tools"
        project_config.tools_features = ["info_tool", "mount_tool"]
        project_config.tests_authors = project_config.project_authors
        project_config.library_name = library_name
        project_config.library_name_suffix = library_name[3:]
        project_config.library_description = "Sample library"
        project_config.info_tool_features = ["codepage"]
        project_config.info_tool_source_description = "a sample volume"
        project_config.info_tool_source_type = "volume"
        project_config.mount_tool_features = list(mount_features or [])
        project_config.mount_tool_file_entry_type = "file_entry"
        project_config.mount_tool_file_entry_type_size_value = "size"
        project_config.mount_tool_file_entry_access_time_value = "access_time"
        project_config.mount_tool_file_entry_creation_time_value = "creation_time"
        project_config.mount_tool_file_entry_inode_change_time_value = (
            "inode_change_time"
        )
        project_config.mount_tool_file_entry_modification_time_value = (
            "modification_time"
        )
        project_config.mount_tool_file_system_type = file_system_type
        project_config.mount_tool_path_prefix = library_name[3:]
        project_config.mount_tool_source_description = "a sample volume"
        project_config.mount_tool_source_description_long = "a sample volume"
        project_config.mount_tool_source_type = "volume"
        return project_config

    def testGenerateMissingToolsDir(self):
        """Tests Generate returns early when tools directory is missing."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "yaltools")
        project_config = self._CreateProjectConfig("libbde")

        with tempfile.TemporaryDirectory() as temp_dir:
            generator = tools.ToolSourceFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(temp_dir)
            generator.Generate(project_config, writer)

    def testGenerateInfoAndMountToolWithoutFileSystemType(self):
        """Tests Generate for info_tool and mount_tool without file_system_type."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "yaltools")
        project_config = self._CreateProjectConfig(
            "libbde",
            file_system_type=None,
            mount_features=[
                "codepage",
                "encrypted_root_plist",
                "extended_attributes",
                "glob",
                "keys",
                "multi_source",
                "offset",
                "password",
                "recovery_password",
                "startup_key",
                "symbolic_link",
            ],
        )
        project_config.mount_tool_file_entry_access_time_type = "filetime"
        project_config.mount_tool_file_entry_creation_time_type = "filetime"
        project_config.mount_tool_file_entry_inode_change_time_type = "filetime"
        project_config.mount_tool_file_entry_modification_time_type = "filetime"

        with tempfile.TemporaryDirectory() as temp_dir:
            proj_root = os.path.join(temp_dir, "libbde")
            tools_dir = os.path.join(proj_root, "bdetools")
            os.makedirs(tools_dir)

            for filename in (
                "bdetools_libbde.h",
                "bdetools_unused.h",
                "bdeinfo.c",
                "bdemount.c",
            ):
                with open(
                    os.path.join(tools_dir, filename), "w", encoding="utf8"
                ) as fh:
                    fh.write("")

            generator = tools.ToolSourceFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(proj_root)

            with self._ChangeDirectory(proj_root):
                generator.Generate(project_config, writer)

            for expected in (
                "info_handle.h",
                "info_handle.c",
                "bdeinfo.c",
                "mount_file_entry.h",
                "mount_file_entry.c",
                "mount_file_system.h",
                "mount_file_system.c",
                "mount_handle.h",
                "mount_handle.c",
                "mount_dokan.h",
                "mount_dokan.c",
                "mount_fuse.h",
                "mount_fuse.c",
                "bdemount.c",
            ):
                self.assertTrue(
                    os.path.exists(os.path.join(tools_dir, expected)),
                    f"Missing generated tool file: {expected:s}",
                )

    def testGenerateMountToolWithFileSystemTypeAndVariants(self):
        """Tests Generate for mount_tool with file_system_type, parent, and libewf."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "yaltools")

        for lib_name, fs_type, features in (
            ("libfsapfs", "volume", ["parent"]),
            ("libewf", None, ["parent"]),
            ("libfsext", "volume", []),
        ):
            project_config = self._CreateProjectConfig(
                lib_name,
                file_system_type=fs_type,
                mount_features=features,
            )
            if lib_name == "libfsapfs":
                project_config.mount_tool_base_type = "container"
                project_config.mount_tool_file_entry_access_time_type = (
                    "nano_posix_time"
                )
                project_config.mount_tool_file_entry_creation_time_type = (
                    "nano_posix_time"
                )
                project_config.mount_tool_file_entry_inode_change_time_type = (
                    "nano_posix_time"
                )
                project_config.mount_tool_file_entry_modification_time_type = (
                    "nano_posix_time"
                )

            with tempfile.TemporaryDirectory() as temp_dir:
                proj_root = os.path.join(temp_dir, lib_name)
                tools_dir = os.path.join(proj_root, f"{lib_name[3:]:s}tools")
                os.makedirs(tools_dir)
                with open(
                    os.path.join(tools_dir, f"{lib_name[3:]:s}mount.c"),
                    "w",
                    encoding="utf8",
                ) as fh:
                    fh.write("")

                generator = tools.ToolSourceFileGenerator(
                    temp_dir, data_directory, template_directory
                )
                writer = output_writers.FileWriter(proj_root)

                with self._ChangeDirectory(proj_root):
                    generator.Generate(project_config, writer)

                if fs_type:
                    self.assertTrue(
                        os.path.exists(os.path.join(tools_dir, "mount_path_string.h"))
                    )
                    self.assertTrue(
                        os.path.exists(os.path.join(tools_dir, "mount_path_string.c"))
                    )
                self.assertTrue(
                    os.path.exists(os.path.join(tools_dir, "mount_handle.c"))
                )

    def testGenerateOutputSourceFileWithMakefileAM(self):
        """Tests Generate for yaltools_output.c using Makefile.am dependencies."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "yaltools")
        project_config = self._CreateProjectConfig("libcreg")
        project_config.tools_authors = [
            "Omar Choudary <choudary.omar@gmail.com>",
            "Joachim Metz <joachim.metz@gmail.com>",
        ]

        with tempfile.TemporaryDirectory() as temp_dir:
            proj_root = os.path.join(temp_dir, "libcreg")
            tools_dir = os.path.join(proj_root, "cregtools")
            os.makedirs(tools_dir)

            with open(
                os.path.join(proj_root, "Makefile.am"), "w", encoding="utf8"
            ) as fh:
                fh.write(
                    "SUBDIRS = \\\n"
                    "\tinclude \\\n"
                    "\tcommon \\\n"
                    "\tlibcerror \\\n"
                    "\tlibuna \\\n"
                    "\tlibbfio \\\n"
                    "\tlibfcache \\\n"
                    "\tlibfdata \\\n"
                    "\tlibcreg \\\n"
                    "\tcregtools\n"
                )

            for filename in (
                "cregtools_libcerror.h",
                "cregtools_libuna.h",
                "cregtools_libbfio.h",
                "cregtools_libfcache.h",
                "cregtools_output.c",
            ):
                with open(
                    os.path.join(tools_dir, filename), "w", encoding="utf8"
                ) as fh:
                    fh.write("")

            generator = tools.ToolSourceFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(proj_root)

            with self._ChangeDirectory(proj_root):
                generator.Generate(project_config, writer)

            with open(
                os.path.join(tools_dir, "cregtools_output.c"), "r", encoding="utf8"
            ) as fh:
                content = fh.read()

            self.assertIn("cregtools_output_initialize(", content)
            self.assertIn("buffer_size = BUFSIZ;", content)
            self.assertIn('_( "Omar Choudary, Joachim Metz" )', content)
            self.assertIn('#include "cregtools_libbfio.h"', content)
            self.assertIn('#include "cregtools_libfcache.h"', content)
            self.assertIn('#include "cregtools_libuna.h"', content)
            self.assertNotIn('#include "cregtools_libfdata.h"', content)
            self.assertIn('", libuna %s",\n\t LIBUNA_VERSION_STRING', content)
            self.assertIn('", libbfio %s",\n\t LIBBFIO_VERSION_STRING', content)
            self.assertIn('", libfcache %s",\n\t LIBFCACHE_VERSION_STRING', content)
            self.assertNotIn("LIBFDATA_VERSION_STRING", content)
            self.assertNotIn("LIBCERROR_VERSION_STRING", content)

    def testGenerateOutputSourceFileWithoutMakefileAM(self):
        """Tests Generate for yaltools_output.c without Makefile.am."""
        data_directory = self._GetDataDirectory()
        template_directory = os.path.join(data_directory, "source", "yaltools")
        project_config = self._CreateProjectConfig("libtableau")

        with tempfile.TemporaryDirectory() as temp_dir:
            proj_root = os.path.join(temp_dir, "libtableau")
            tools_dir = os.path.join(proj_root, "tableautools")
            os.makedirs(tools_dir)

            for filename in (
                "tableautools_libcerror.h",
                "tableautools_libtableau.h",
                "tableautools_libuna.h",
                "tableautools_output.c",
            ):
                with open(
                    os.path.join(tools_dir, filename), "w", encoding="utf8"
                ) as fh:
                    fh.write("")

            generator = tools.ToolSourceFileGenerator(
                temp_dir, data_directory, template_directory
            )
            writer = output_writers.FileWriter(proj_root)

            with self._ChangeDirectory(proj_root):
                generator.Generate(project_config, writer)

            with open(
                os.path.join(tools_dir, "tableautools_output.c"), "r", encoding="utf8"
            ) as fh:
                content = fh.read()

            self.assertIn("tableautools_output_initialize(", content)
            self.assertIn('_( "Author" )', content)
            self.assertIn('#include "tableautools_libuna.h"', content)
            self.assertIn('", libuna %s",\n\t LIBUNA_VERSION_STRING', content)
            self.assertNotIn("LIBCERROR_VERSION_STRING", content)


if __name__ == "__main__":
    unittest.main()
