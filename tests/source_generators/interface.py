"""Tests for the source file generator interface."""

import datetime
import os
import tempfile
import types
import unittest

from yaldevtools import configuration
from yaldevtools import resources
from yaldevtools.source_generators import interface

from tests import test_lib


class _TestSourceFileGenerator(interface.SourceFileGenerator):
    """Concrete SourceFileGenerator subclass for testing."""

    _PLACEHOLDER_VALUE_CALLBACKS = {"computed_value": "_GetComputedValue"}

    def _GetComputedValue(self, namespace):
        """Returns a computed placeholder value."""
        base_value = namespace.get("base", "")
        return f"computed:{base_value:s}"

    def Generate(self, project_configuration, output_writer):
        """No-op Generate implementation."""


class TemplateStringTest(test_lib.BaseTestCase):
    """Tests for TemplateString."""

    def testSubstitute(self):
        """Tests placeholder substitution, attribute lookup, modifiers, and errors."""
        obj = types.SimpleNamespace(name="hello_world")
        tmpl = interface.TemplateString(
            "${obj.name:camel_case}|${obj.name:upper_case}|"
            "${obj.name:lower_case}|${obj.name}|$$"
        )
        self.assertEqual(
            tmpl.substitute({"obj": obj}),
            "HelloWorld|HELLO_WORLD|hello_world|hello_world|$",
        )

        with self.assertRaises(ValueError):
            interface.TemplateString("${missing}").substitute({})

        with self.assertRaises(ValueError):
            interface.TemplateString("${obj.name:bad_mod}").substitute({"obj": obj})

        with self.assertRaises(ValueError):
            interface.TemplateString("$1invalid").substitute({})


class SourceFileGeneratorTest(test_lib.BaseTestCase):
    """Source files generator tests."""

    # pylint: disable=protected-access

    def _CreateGenerator(self, projects_directory=None, templates_path=None):
        """Creates a concrete source file generator."""
        data_directory = self._GetDataDirectory()
        if projects_directory is None:
            projects_directory = os.path.dirname(os.path.dirname(data_directory))
        if templates_path is None:
            templates_path = os.path.join(data_directory, "source", "common")
        return _TestSourceFileGenerator(
            projects_directory, data_directory, templates_path
        )

    def _CreateProjectConfig(self, library_name="libsample"):
        """Creates a basic ProjectConfiguration."""
        project_config = configuration.ProjectConfiguration()
        project_config.project_name = library_name
        project_config.project_year_of_creation = 2015
        project_config.project_authors = ["Author <a@example.com>"]
        project_config.python_module_name = f"py{library_name[3:]:s}"
        project_config.python_module_authors = project_config.project_authors
        project_config.python_module_year_of_creation = 2015
        project_config.tools_authors = project_config.project_authors
        project_config.tools_directory = f"{library_name[3:]:s}tools"
        project_config.tools_description = "Sample tools"
        project_config.tests_authors = project_config.project_authors
        project_config.library_name = library_name
        project_config.library_name_suffix = library_name[3:]
        project_config.library_description = "Sample library"
        return project_config

    def testInitialize(self):
        """Tests the __init__ function."""
        generator = self._CreateGenerator()
        self.assertIsNotNone(generator)

    def testGenerateSectionAndSections(self):
        """Tests _GenerateSection and _GenerateSections."""
        with tempfile.TemporaryDirectory() as temp_dir:
            t1 = os.path.join(temp_dir, "t1.txt")
            t2 = os.path.join(temp_dir, "t2.txt")
            out = os.path.join(temp_dir, "out.txt")
            with open(t1, "w", encoding="utf8") as fh:
                fh.write("A=${val}\n")
            with open(t2, "w", encoding="utf8") as fh:
                fh.write("B=${val}\n")

            generator = self._CreateGenerator(templates_path=temp_dir)
            generator._GenerateSections([t1, t2], {"val": "ok"}, out)
            with open(out, "r", encoding="utf8") as fh:
                self.assertEqual(fh.read(), "A=ok\nB=ok\n")

            # Formatting error should log and not overwrite.
            out_err = os.path.join(temp_dir, "err.txt")
            generator._GenerateSection(t1, {}, out_err)
            self.assertFalse(os.path.exists(out_err))

    def testOperationsExecutionAndModifiers(self):
        """Tests group, selection, sequence, template operations and modifiers."""
        with tempfile.TemporaryDirectory() as temp_dir:
            with open(os.path.join(temp_dir, "item.txt"), "w", encoding="utf8") as fh:
                fh.write("${item}\n")
            with open(
                os.path.join(temp_dir, "fallback.txt"), "w", encoding="utf8"
            ) as fh:
                fh.write("fallback:${computed_value}\n\n\n")
            with open(os.path.join(temp_dir, "sel_a.txt"), "w", encoding="utf8") as fh:
                fh.write("selected-a\n")

            ops_yaml = """---
identifier: main
type: group
operations:
- sorted_seq
- cond_tmpl
- pick_mode
---
identifier: sorted_seq
type: sequence
input: items
placeholder: item
modifiers:
- sort_lines
operations:
- emit_item
---
identifier: emit_item
type: template
file: item.txt
placeholders:
- item
---
identifier: cond_tmpl
type: template
condition: flag == True
file: sel_a.txt
fallback: fallback.txt
modifiers:
- remove_trailing_empty_lines
placeholders:
- computed_value
---
identifier: pick_mode
type: selection
input: mode
options:
- value: a
  operation: sel_a_op
---
identifier: sel_a_op
type: template
file: sel_a.txt
"""
            with open(os.path.join(temp_dir, "ops.yaml"), "w", encoding="utf8") as fh:
                fh.write(ops_yaml)

            generator = self._CreateGenerator(templates_path=temp_dir)
            out_path = os.path.join(temp_dir, "result.txt")
            generator._GenerateSectionsFromOperationsFile(
                "ops.yaml",
                "main",
                None,
                {"items": ["b", "a"], "flag": False, "base": "x", "mode": "a"},
                out_path,
            )
            with open(out_path, "r", encoding="utf8") as fh:
                self.assertEqual(fh.read(), "a\nb\nfallback:computed:x\nselected-a\n")

            # Missing main operation produces no file.
            missing_out = os.path.join(temp_dir, "missing.txt")
            generator._GenerateSectionsFromOperationsFile(
                "ops.yaml", "no_such_main", None, {}, missing_out
            )
            self.assertFalse(os.path.exists(missing_out))

            # Unsupported operation type and modifier, plus false/error conditions.
            bad_op = resources.GeneratorOperation("bad", "unknown")
            bad_op.modifiers = ["unknown_modifier"]
            self.assertEqual(
                generator._GenerateSectionsFromGeneratorOperation(
                    "ops.yaml", bad_op, {}, {}, temp_dir
                ),
                "",
            )

            # Sequence with None input and false condition.
            seq_op = resources.GeneratorOperation("seq", "sequence")
            seq_op.input = "missing_list"
            seq_op.operations = ["emit_item"]
            seq_op.placeholder = "item"
            self.assertEqual(
                generator._GenerateSectionsFromSequenceOperation(
                    "ops.yaml", seq_op, {}, {}, temp_dir
                ),
                "",
            )
            seq_op.condition = "1 / 0"
            self.assertEqual(
                generator._GenerateSectionsFromSequenceOperation(
                    "ops.yaml", seq_op, {}, {}, temp_dir
                ),
                "",
            )

            # Selection with unknown option, missing target op, and error condition.
            sel_op = resources.GeneratorOperation("sel", "selection")
            sel_op.input = "mode"
            sel_op.options = {"a": "missing_op"}
            self.assertEqual(
                generator._GenerateSectionsFromSelectionOperation(
                    "ops.yaml", sel_op, {}, {"mode": "unknown"}, temp_dir
                ),
                "",
            )
            self.assertEqual(
                generator._GenerateSectionsFromSelectionOperation(
                    "ops.yaml", sel_op, {}, {"mode": "a"}, temp_dir
                ),
                "",
            )
            sel_op.condition = "1 / 0"
            self.assertEqual(
                generator._GenerateSectionsFromSelectionOperation(
                    "ops.yaml", sel_op, {}, {"mode": "a"}, temp_dir
                ),
                "",
            )

            # Group with missing sub-operation and error condition.
            grp_op = resources.GeneratorOperation("grp", "group")
            grp_op.operations = ["nonexistent"]
            self.assertEqual(
                generator._GenerateSectionsFromGroupOperation(
                    "ops.yaml", grp_op, {}, {}, temp_dir
                ),
                "",
            )
            grp_op.condition = "1 / 0"
            self.assertEqual(
                generator._GenerateSectionsFromGroupOperation(
                    "ops.yaml", grp_op, {}, {}, temp_dir
                ),
                "",
            )

    def testTextAndFormattingHelpers(self):
        """Tests spelling correction, sorting, and vertical alignment helpers."""
        generator = self._CreateGenerator()
        project_config = self._CreateProjectConfig()

        self.assertEqual(generator._SortLines("b\na"), "a\nb")

        with tempfile.TemporaryDirectory() as temp_dir:
            # _CorrectDescriptionSpelling
            spell_path = os.path.join(temp_dir, "spell.txt")
            with open(spell_path, "w", encoding="utf8") as fh:
                fh.write("Creates a item entry.\n")
            generator._CorrectDescriptionSpelling("item_entry", spell_path)
            with open(spell_path, "r", encoding="utf8") as fh:
                self.assertEqual(fh.read(), "Creates an item entry.\n")
            # Consonant-starting name does nothing.
            generator._CorrectDescriptionSpelling("file", spell_path)

            # _SortIncludeHeaders
            inc_path = os.path.join(temp_dir, "inc.c")
            with open(inc_path, "w", encoding="utf8") as fh:
                fh.write(
                    "#include <common.h>\n\n"
                    '#include "libsample_z.h"\n'
                    '#include "libsample_a.h"\n\n'
                    "int x = 0;\n"
                )
            generator._SortIncludeHeaders(project_config, inc_path)
            with open(inc_path, "r", encoding="utf8") as fh:
                content = fh.read()
            self.assertLess(
                content.index("libsample_a.h"), content.index("libsample_z.h")
            )

            # _SortVariableDeclarations
            decl_path = os.path.join(temp_dir, "decl.c")
            with open(decl_path, "w", encoding="utf8") as fh:
                fh.write(
                    "int fn( void )\n{\n\tint beta = 0;\n\tint alpha = 0;\n\n"
                    "\treturn( alpha );\n}\n"
                )
            generator._SortVariableDeclarations(decl_path)
            with open(decl_path, "r", encoding="utf8") as fh:
                decl_content = fh.read()
            self.assertLess(decl_content.index("alpha"), decl_content.index("beta"))

            # _VerticalAlignAssignmentStatements
            assign_path = os.path.join(temp_dir, "assign.c")
            with open(assign_path, "w", encoding="utf8") as fh:
                fh.write("\ta = 1;\n\tlonger = 2;\n\n\tsingle = 3;\n\n")
            generator._VerticalAlignAssignmentStatements(assign_path)
            with open(assign_path, "r", encoding="utf8") as fh:
                self.assertEqual(
                    fh.read(), "\ta      = 1;\n\tlonger = 2;\n\n\tsingle = 3;\n\n"
                )

            # _VerticalAlignFunctionArguments
            args_path = os.path.join(temp_dir, "args.c")
            with open(args_path, "w", encoding="utf8") as fh:
                fh.write(
                    "int f( void )\n{\n"
                    "\tresult = call(\n\targ1,\n\targ2 );\n"
                    "\tplain(\n\targ3 );\n}\n"
                )
            generator._VerticalAlignFunctionArguments(args_path)
            with open(args_path, "r", encoding="utf8") as fh:
                args_content = fh.read()
            self.assertIn("\t          arg1,\n", args_content)
            self.assertIn("\t arg3 );\n", args_content)

            # _VerticalAlignTabs
            tabs_path = os.path.join(temp_dir, "tabs.h")
            with open(tabs_path, "w", encoding="utf8") as fh:
                fh.write("#define SHORT\t1\n#define MUCH_LONGER_NAME\t2\nplain\n")
            generator._VerticalAlignTabs(tabs_path)
            with open(tabs_path, "r", encoding="utf8") as fh:
                tabs_lines = fh.read().splitlines()
            self.assertEqual(tabs_lines[0].count("\t"), 3)
            self.assertEqual(tabs_lines[1].count("\t"), 1)

    def testMappingAndToolOptionHelpers(self):
        """Tests template mappings, setters, _HasGlob, _HasTests, and tool options."""
        generator = self._CreateGenerator()
        project_config = self._CreateProjectConfig("libbde")
        project_config.export_tool_features = ["codepage"]
        project_config.info_tool_features = ["codepage"]
        project_config.mount_tool_features = [
            "codepage",
            "encrypted_root_plist",
            "keys",
            "offset",
            "password",
            "recovery_password",
            "startup_key",
        ]
        project_config.mount_tool_source_type = "volume"

        mappings = generator._GetTemplateMappings(project_config)
        self.assertEqual(mappings["library_name"], "libbde")

        # Year in future raises ValueError.
        future_config = self._CreateProjectConfig()
        future_config.project_year_of_creation = datetime.date.today().year + 1
        with self.assertRaises(ValueError):
            generator._GetTemplateMappings(future_config)

        # Tool options across libraries.
        self.assertTrue(generator._GetExportToolOptions(project_config, "bdeexport"))
        self.assertTrue(generator._GetInfoToolOptions(project_config, "bdeinfo"))
        self.assertTrue(generator._GetMountToolOptions(project_config, "bdemount"))
        self.assertTrue(generator._GetVerifyToolOptions(project_config, "bdeverify"))

        for lib_name in (
            "libcreg",
            "libewf",
            "libfsapfs",
            "libfsext",
            "libfsfat",
            "libfsntfs",
            "libfvde",
            "libluksde",
            "libnk2",
        ):
            cfg = self._CreateProjectConfig(lib_name)
            if lib_name in ("libbde", "libfvde", "libluksde", "libqcow"):
                cfg.mount_tool_features = ["keys"]
            generator._GetExportToolOptions(cfg, f"{lib_name[3:]:s}export")
            generator._GetInfoToolOptions(cfg, f"{lib_name[3:]:s}info")
            generator._GetMountToolOptions(cfg, f"{lib_name[3:]:s}mount")

        self.assertTrue(
            generator._HasGlob(self._CreateProjectConfig("libewf"), "handle")
        )
        self.assertFalse(generator._HasGlob(project_config, "volume"))

        # Setter helpers (both empty and non-empty).
        for setter, arg in (
            (generator._SetSequenceTypeNameInTemplateMappings, "file_entries"),
            (generator._SetSequenceValueNameInTemplateMappings, "sub_items"),
            (generator._SetTypeFunctionInTemplateMappings, "get_size"),
            (generator._SetTypeNameInTemplateMappings, "file_entry"),
            (generator._SetValueNameInTemplateMappings, "creation_time"),
            (generator._SetValueTypeInTemplateMappings, "uint64_t"),
        ):
            setter(mappings, "")
            setter(mappings, arg)
        self.assertEqual(mappings["value_type_description"], "uint64 t")

    def testProjectFileLoaders(self):
        """Tests header, Makefile.am, and _HasTests loaders."""
        with tempfile.TemporaryDirectory() as temp_dir:
            project_config = self._CreateProjectConfig("libsample")
            proj_dir = os.path.join(temp_dir, "libsample")
            os.makedirs(os.path.join(proj_dir, "include", "libsample"))
            os.makedirs(os.path.join(proj_dir, "libsample"))
            os.makedirs(os.path.join(proj_dir, "tests"))

            with open(
                os.path.join(proj_dir, "include", "libsample", "definitions.h.in"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write("enum LIBSAMPLE_FLAGS\n{\n\tLIBSAMPLE_FLAG_A = 1\n};\n")
            with open(
                os.path.join(proj_dir, "include", "libsample", "types.h.in"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write("typedef intptr_t libsample_file_t;\n")
            with open(
                os.path.join(proj_dir, "include", "libsample.h.in"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write("")
            with open(
                os.path.join(proj_dir, "Makefile.am"), "w", encoding="utf8"
            ) as fh:
                fh.write("SUBDIRS = \\\n\tlibcerror \\\n\tlibsample\n")
            with open(
                os.path.join(proj_dir, "libsample", "Makefile.am"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write("libsample_la_SOURCES = \\\n\tlibsample.c\n")
            with open(
                os.path.join(proj_dir, "libsample", "libsample_file.h"),
                "w",
                encoding="utf8",
            ) as fh:
                fh.write("int libsample_file_free(\n     void );\n")

            generator = self._CreateGenerator(projects_directory=temp_dir)
            self.assertIsNotNone(
                generator._GetDefinitionsIncludeHeaderFile(project_config)
            )
            self.assertIsNotNone(generator._GetLibraryIncludeHeaderFile(project_config))
            self.assertIsNotNone(generator._GetLibraryMakefileAM(project_config))
            self.assertIsNotNone(generator._GetMainMakefileAM(project_config))
            self.assertIsNotNone(generator._GetTypesIncludeHeaderFile(project_config))
            self.assertIsNotNone(
                generator._GetTypeLibraryHeaderFile(project_config, "file")
            )
            self.assertIsNone(
                generator._GetTypeLibraryHeaderFile(project_config, "missing")
            )
            self.assertTrue(generator._HasTests(project_config))


if __name__ == "__main__":
    unittest.main()
