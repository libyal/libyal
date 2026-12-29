"""Tests for the project configuration classes."""

import configparser
import os
import tempfile
import unittest

from yaldevtools import configuration
from yaldevtools import errors

from tests import test_lib

_FULL_PROJECT_INI = """[project]
name: "libsample"
status: "experimental"
year_of_creation: "2010"
data_format: "Sample Format"
authors: ["Author One <one@example.com>", "Author Two <two@example.com>"]
documentation_url: "https://example.com/docs"
downloads_url: "https://example.com/releases"
git_url: "https://example.com/libsample.git"
features: ["debug_output", "dotnet_bindings", "java_bindings", "nuget", "python_bindings", "tools"]

[dtFabric]
data_types: {"header": {"size": 16}}

[library]
build_dependencies: ["bzip2 # comment", "crypto", "lex", "yacc", "zlib"]
features: ["wide_character_type"]
public_types: ["file", "item"]
tests: ["error", "notify"]
tests_with_data_input: ["file"]
tests_with_input: ["support"]

[python_module]
year_of_creation: "2012"
tests: ["error"]
tests_with_input: ["file"]

[tools]
build_dependencies: ["fuse # fuse", "zlib"]
description: "Sample tools"
features: ["custom"]
names: ["sampleexport", "sampleinfo", "samplemount", "sampleverify"]
tests: ["getopt"]
tests_with_input: ["info_handle"]

[export_tool]
features: ["codepage"]
source_description: "a sample file"
source_type: "file"

[info_tool]
features: ["codepage"]
source_description: "a sample store"
source_type: "store"

[mount_tool]
features: [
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
    "symbolic_link"]
additional_arguments: "extra"
base_type: "volume"
file_entry_access_time_type: "filetime"
file_entry_creation_time_type: "fat_timestamp"
file_entry_inode_change_time_type: "hfs_time"
file_entry_modification_time_type: "nano_posix_time"
file_entry_example: "example.txt"
file_entry_type: "file_entry"
file_system_type: "volume"
mounted_description: "a sample volume"
source: "image.raw"
source_description: "a sample image"
source_description_long: "a sample disk image"
source_type: "image"

[verify_tool]

[test_data]
path: "custom_data"
repository: "org/repo"
files: ["test.raw"]

[tests]
data_files: ["sample.dat"]
glob_per_profile: ["*.dat"]
option_sets: ["set1"]
options_per_profile: ["-q"]
profiles: ["sampleinfo"]
export_tool_option_sets: ["exp1"]
export_tool_option_tests: [["-v", 0]]
export_tool_output: "files"
export_tool_profiles: ["sampleexport"]
info_tool_options: "-u"
info_tool_option_sets: ["info1"]
info_tool_option_tests: [["-q", 0]]
info_tool_profiles: ["sampleinfo"]
verify_tool_option_sets: ["ver1"]
verify_tool_profiles: ["sampleverify"]
example_filename1: "file1.dat"
example_filename2: "file2.dat"

[development]
features: ["glob", "pytsk3"]
item_object: "entry"
item_path: "/entry"
main_object: "file"
main_object_filename: "sample.dat"
main_object_size: "1024"
main_object_python_pre_open: "# pre"
main_object_python_post_open: "# post"
main_object_python_post_open_file_object: "# post_fo"

[troubleshooting]
example: "sampleinfo file.dat"

[cygwin]
build_dependencies: ["gcc # compiler"]
dll_dependencies: ["cygz.dll"]

[freebsd]
build_dependencies: ["pkgconf # tool"]

[gcc]
build_dependencies: ["zlib # zlib"]
static_build_dependencies: ["zlib # static"]

[mingw]
build_dependencies: ["gcc # mingw"]
dll_dependencies: ["zlib1.dll"]

[mingw_msys2]
build_dependencies: ["gcc # msys2"]

[msvscpp]
build_dependencies: ["dokan # dokan"]
dll_dependencies: ["zlib.dll"]

[dpkg]
build_dependencies: ["debhelper # deb"]

[rpm]
build_dependencies: ["rpm-build # rpm"]

[appveyor]
allow_failures: ["cygwin # flaky"]
"""


class DTFabricConfigurationTest(test_lib.BaseTestCase):
    """Tests for the dtFabric configuration."""

    def testReadConfiguration(self):
        """Tests the ReadConfiguration function."""
        config_parser = configparser.ConfigParser(interpolation=None)
        config_parser.read_string('[dtFabric]\ndata_types: {"a": 1}\n')

        dtfabric_config = configuration.DTFabricConfiguration()
        self.assertEqual(dtfabric_config.data_types, {})

        dtfabric_config.ReadConfiguration(config_parser)
        self.assertEqual(dtfabric_config.data_types, {"a": 1})

        empty_parser = configparser.ConfigParser(interpolation=None)
        dtfabric_config.ReadConfiguration(empty_parser)
        self.assertEqual(dtfabric_config.data_types, {})


class ProjectConfigurationTest(test_lib.BaseTestCase):
    """Tests for the project configuration."""

    def _ParseConfigString(self, config_text):
        """Parses an INI string into a ConfigParser.

        Args:
          config_text (str): INI content.

        Returns:
          ConfigParser: parsed configuration.
        """
        config_parser = configparser.ConfigParser(interpolation=None)
        config_parser.read_string(config_text)
        return config_parser

    def testReadFromFileFull(self):
        """Tests ReadFromFile with a full configuration and directory checks."""
        with tempfile.TemporaryDirectory() as temp_dir:
            ini_path = os.path.join(temp_dir, "libsample.ini")
            with open(ini_path, "w", encoding="utf8") as file_object:
                file_object.write(_FULL_PROJECT_INI)

            os.makedirs(os.path.join(temp_dir, "dpkg"))
            os.makedirs(os.path.join(temp_dir, "tests"))
            with open(
                os.path.join(temp_dir, "libsample.spec.in"), "w", encoding="utf8"
            ) as file_object:
                file_object.write("")

            project_config = configuration.ProjectConfiguration()
            project_config.ReadFromFile(ini_path)

            self.assertEqual(project_config.project_name, "libsample")
            self.assertEqual(project_config.project_year_of_creation, 2010)
            self.assertEqual(project_config.python_module_year_of_creation, 2012)
            self.assertEqual(project_config.library_name_suffix, "sample")
            self.assertEqual(project_config.python_module_name, "pysample")
            self.assertEqual(project_config.dotnet_bindings_name, "sample.net")
            self.assertEqual(project_config.java_bindings_name, "jsample")
            self.assertEqual(
                project_config.library_build_dependencies,
                ["bzip2", "crypto", "lex", "yacc", "zlib"],
            )
            self.assertEqual(project_config.cygwin_build_dependencies, ["gcc"])
            self.assertEqual(project_config.cygwin_dll_filename, "cygsample-0.dll")
            self.assertEqual(project_config.mingw_dll_filename, "libsample-1.dll")
            self.assertEqual(project_config.dpkg_build_dependencies, ["debhelper"])
            self.assertEqual(project_config.freebsd_build_dependencies, ["pkgconf"])
            self.assertEqual(project_config.gcc_build_dependencies, ["zlib"])
            self.assertEqual(project_config.gcc_static_build_dependencies, ["zlib"])
            self.assertEqual(project_config.mingw_build_dependencies, ["gcc"])
            self.assertEqual(project_config.mingw_msys2_build_dependencies, ["gcc"])
            self.assertEqual(project_config.msvscpp_build_dependencies, ["dokan"])
            self.assertEqual(project_config.rpm_build_dependencies, ["rpm-build"])
            self.assertEqual(project_config.appveyor_allow_failures, ["cygwin"])
            self.assertEqual(
                project_config.dtfabric_configuration.data_types,
                {"header": {"size": 16}},
            )
            self.assertTrue(project_config.development_glob)
            self.assertTrue(project_config.development_pytsk3)
            self.assertEqual(
                project_config.troubleshooting_example, "sampleinfo file.dat"
            )

            self.assertTrue(project_config.HasDebugOutput())
            self.assertTrue(project_config.HasDependencyBzip2())
            self.assertTrue(project_config.HasDependencyCrypto())
            self.assertTrue(project_config.HasDependencyDokan())
            self.assertTrue(project_config.HasDependencyFuse())
            self.assertTrue(project_config.HasDependencyLex())
            self.assertTrue(project_config.HasDependencyYacc())
            self.assertTrue(project_config.HasDependencyZlib())
            self.assertTrue(project_config.HasDpkg())
            self.assertTrue(project_config.HasDotNetBindings())
            self.assertTrue(project_config.HasExportTool())
            self.assertTrue(project_config.HasExportToolFeatureCodepage())
            self.assertTrue(project_config.HasInfoTool())
            self.assertTrue(project_config.HasInfoToolFeatureCodepage())
            self.assertTrue(project_config.HasJavaBindings())
            self.assertTrue(project_config.HasMountTool())
            self.assertTrue(project_config.HasMountToolFeatureCodepage())
            self.assertTrue(project_config.HasMountToolsFeatureEncryptedRootPlist())
            self.assertTrue(project_config.HasMountToolsFeatureExtendedAttributes())
            self.assertTrue(project_config.HasMountToolsFeatureGlob())
            self.assertTrue(project_config.HasMountToolsFeatureKeys())
            self.assertTrue(project_config.HasMountToolsFeatureMultiSource())
            self.assertTrue(project_config.HasMountToolsFeatureOffset())
            self.assertFalse(project_config.HasMountToolsFeatureParent())
            self.assertTrue(project_config.HasMountToolsFeaturePassword())
            self.assertTrue(project_config.HasMountToolsFeatureRecoveryPassword())
            self.assertTrue(project_config.HasMountToolsFeatureStartupKey())
            self.assertTrue(project_config.HasMountToolsFeatureSymbolicLink())
            self.assertTrue(project_config.HasMountToolsFeatureUnlock())
            self.assertTrue(project_config.HasPythonModule())
            self.assertTrue(project_config.HasRpm())
            self.assertTrue(project_config.HasTests())
            self.assertTrue(project_config.HasTools())
            self.assertTrue(project_config.HasVerifyTool())

    def testReadFromFileMinimal(self):
        """Tests ReadFromFile with minimal configuration and default values."""
        minimal_ini = (
            '[project]\nname: "libmin"\nstatus: "alpha"\nyear_of_creation: "2020"\n'
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            ini_path = os.path.join(temp_dir, "libmin.ini")
            with open(ini_path, "w", encoding="utf8") as file_object:
                file_object.write(minimal_ini)

            project_config = configuration.ProjectConfiguration()
            project_config.ReadFromFile(ini_path)

            self.assertEqual(project_config.project_name, "libmin")
            self.assertEqual(project_config.python_module_year_of_creation, 2020)
            self.assertFalse(project_config.HasDebugOutput())
            self.assertFalse(project_config.HasDpkg())
            self.assertFalse(project_config.HasRpm())
            self.assertFalse(project_config.HasTests())
            self.assertFalse(project_config.HasMountToolsFeatureUnlock())

    def testConfigurationValidationErrors(self):
        """Tests validation errors for invalid configuration values."""
        # pylint: disable=protected-access
        project_config = configuration.ProjectConfiguration()

        parser = self._ParseConfigString(
            '[project]\nname: "libx"\nstatus: "alpha"\nyear_of_creation: "bad"\n'
        )
        with self.assertRaises(errors.ConfigurationError):
            project_config._ReadProjectConfiguration(parser)

        project_config.library_name_suffix = "x"
        project_config.project_year_of_creation = 2020
        parser = self._ParseConfigString('[python_module]\nyear_of_creation: "bad"\n')
        with self.assertRaises(errors.ConfigurationError):
            project_config._ReadPythonModuleConfiguration(parser)

        parser = self._ParseConfigString('[export_tool]\nsource_type: "invalid"\n')
        with self.assertRaises(errors.ConfigurationError):
            project_config._ReadExportToolConfiguration(parser)

        parser = self._ParseConfigString('[info_tool]\nsource_type: "invalid"\n')
        with self.assertRaises(errors.ConfigurationError):
            project_config._ReadInfoToolConfiguration(parser)

        invalid_mount_configs = [
            '[mount_tool]\nfeatures: ["offset", "parent"]\n',
            '[mount_tool]\nfile_entry_access_time_type: "bad"\n',
            '[mount_tool]\nfile_entry_creation_time_type: "bad"\n',
            '[mount_tool]\nfile_entry_inode_change_time_type: "bad"\n',
            '[mount_tool]\nfile_entry_modification_time_type: "bad"\n',
            '[mount_tool]\nsource_type: "bad"\n',
        ]
        for config_text in invalid_mount_configs:
            parser = self._ParseConfigString(config_text)
            with self.assertRaises(errors.ConfigurationError):
                project_config._ReadMountToolConfiguration(parser)


if __name__ == "__main__":
    unittest.main()
