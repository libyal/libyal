"""Tests for the libyal source code auditor classes."""

import os
import tempfile
import unittest

from yaldevtools import source_auditor

from tests import test_lib

_VALID_LICENSE = """/*
 * Example functions
 *
 * Copyright (C) 2010-2026, Joachim Metz <joachim.metz@gmail.com>
 *
 * Refer to AUTHORS for acknowledgements.
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU Lesser General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU Lesser General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */
"""


class AuditFindingTest(test_lib.BaseTestCase):
    """Audit finding tests."""

    def testFormatAndTuple(self):
        """Tests the Format, AsTuple, and __str__ methods."""
        finding = source_auditor.AuditFinding(
            "libfoo/libfoo_item.c", 42, "cpp-comment", "C++ // comment"
        )
        self.assertEqual(
            finding.Format(),
            "libfoo/libfoo_item.c:42 [cpp-comment]: C++ // comment",
        )
        self.assertEqual(str(finding), finding.Format())
        self.assertEqual(
            finding.AsTuple(),
            ("libfoo/libfoo_item.c", 42, "cpp-comment", "C++ // comment"),
        )


class SourceAuditorTest(test_lib.BaseTestCase):
    """Libyal source code auditor tests."""

    def _AuditSnippet(self, relative_path, content, library_name="libfoo"):
        """Writes content to a temporary file and audits it.

        Args:
          relative_path (str): simulated relative path.
          content (str): file content to write.
          library_name (Optional[str]): library name to pass to AuditFile.

        Returns:
          list[AuditFinding]: findings reported for the snippet.
        """
        auditor = source_auditor.SourceAuditor(library_name=library_name)
        with tempfile.TemporaryDirectory() as temp_dir:
            full_path = os.path.join(temp_dir, relative_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "wb") as file_object:
                file_object.write(content.encode("utf8"))
            return auditor.AuditFile(
                full_path, relative_path=relative_path, library_name=library_name
            )

    def testCompliantCSource(self):
        """Tests that a compliant libyal C source produces zero findings."""
        content = _VALID_LICENSE + """
#include <common.h>
#include <memory.h>
#include <types.h>

#include "libfoo_item.h"
#include "libfoo_libcerror.h"

int libfoo_item_initialize(
     libfoo_item_t **item,
     libcerror_error_t **error )
{
	static char *function = "libfoo_item_initialize";
	int result            = 0;

	if( item == NULL )
	{
		libcerror_error_set(
		 error,
		 LIBCERROR_ERROR_DOMAIN_ARGUMENTS,
		 LIBCERROR_ARGUMENT_ERROR_INVALID_VALUE,
		 "%s: invalid item.",
		 function );

		return( -1 );
	}
	return( result );
}
"""
        findings = self._AuditSnippet("libfoo/libfoo_item.c", content)
        self.assertEqual(findings, [])

    def testHeaderGuardAndShortEndif(self):
        """Tests include guard naming and spurious short #endif comments."""
        content = _VALID_LICENSE + """
#if !defined( _LIBFOO_TYPES_H )
#define _LIBFOO_TYPES_H

#if defined( HAVE_SYS_TYPES_H )
#include <sys/types.h>
#endif /* !defined( _LIBFOO_TYPES_H ) */

#endif /* !defined( _LIBFOO_TYPES_H ) */
"""
        findings = self._AuditSnippet("include/libfoo/types.h.in", content)
        categories = [finding.category for finding in findings]
        self.assertIn("endif-short-comment", categories)

    def testAllmanElseWhileAndCallTab(self):
        """Tests detection of else-while and tab-aligned call arguments."""
        content = _VALID_LICENSE + """
#include <common.h>

int libfoo_test(
     int *value )
{
	int result = 0;

	if( value == NULL )
	{
		return( -1 );
	}
	else while( result == 0 )
	{
		result = libfoo_helper(
			  value );
	}
	return( result );
}
"""
        findings = self._AuditSnippet("libfoo/libfoo_item.c", content)
        categories = [finding.category for finding in findings]
        self.assertIn("else-ctrl", categories)
        self.assertIn("call-tab", categories)

    def testC89DeclarationsAndBareBlock(self):
        """Tests detection of bare blocks, mid-function decls, and decl ordering."""
        content = _VALID_LICENSE + """
#include <common.h>

int libfoo_test(
     void )
{
	int count = 0;
	static char *function = "libfoo_test";

	count = 1;
	{
		int extra = 2;

		count += extra;
	}
	return( count );
}
"""
        findings = self._AuditSnippet("libfoo/libfoo_item.c", content)
        categories = [finding.category for finding in findings]
        self.assertIn("decl-order", categories)
        self.assertIn("decl-align", categories)
        self.assertIn("bare-block", categories)
        self.assertIn("c99-decl", categories)

    def testMemoryAndErrorChecks(self):
        """Tests unchecked memory_set, error messages, and on_error cleanup."""
        content = _VALID_LICENSE + """
#include <common.h>
#include <memory.h>

int libfoo_item_initialize(
     void **item,
     libcerror_error_t **error )
{
	static char *function = "wrong_name";

	memory_set(
	 item,
	 0,
	 sizeof( void * ) );

	if( item == NULL )
	{
		libcerror_error_set(
		 error,
		 LIBCERROR_ERROR_DOMAIN_ARGUMENTS,
		 LIBCERROR_ARGUMENT_ERROR_INVALID_VALUE,
		 "missing prefix\\n",
		 function );

		goto on_error;
	}
	return( 1 );

on_error:
	libfoo_item_free(
	 item,
	 error );

	return( -1 );
}
"""
        findings = self._AuditSnippet("libfoo/libfoo_item.c", content)
        categories = [finding.category for finding in findings]
        self.assertIn("unchecked-mem", categories)
        self.assertIn("func-name-mismatch", categories)
        self.assertIn("error-msg", categories)
        self.assertIn("onerror-error", categories)

    def testAuditRepositoryInternalTestGuards(self):
        """Tests AuditRepository detects unguarded internal function calls."""
        with tempfile.TemporaryDirectory() as temp_dir:
            include_dir = os.path.join(temp_dir, "include")
            lib_dir = os.path.join(temp_dir, "libfoo")
            tests_dir = os.path.join(temp_dir, "tests")
            os.makedirs(include_dir)
            os.makedirs(lib_dir)
            os.makedirs(tests_dir)

            with open(
                os.path.join(include_dir, "libfoo.h.in"), "w", encoding="utf8"
            ) as file_object:
                file_object.write(
                    _VALID_LICENSE
                    + "\n#if !defined( _LIBFOO_H )\n#define _LIBFOO_H\n"
                    + "LIBFOO_EXTERN \\\nint libfoo_public(\n     void );\n"
                    + "#endif /* !defined( _LIBFOO_H ) */\n"
                )

            with open(
                os.path.join(lib_dir, "libfoo_item.h"), "w", encoding="utf8"
            ) as file_object:
                file_object.write(
                    _VALID_LICENSE
                    + "\n#if !defined( _LIBFOO_ITEM_H )\n#define _LIBFOO_ITEM_H\n"
                    + "#include <common.h>\n\n"
                    + "int libfoo_internal_helper(\n     void );\n"
                    + "#endif /* !defined( _LIBFOO_ITEM_H ) */\n"
                )

            with open(
                os.path.join(tests_dir, "foo_test_item.c"), "w", encoding="utf8"
            ) as file_object:
                file_object.write(
                    _VALID_LICENSE
                    + "\n#include <common.h>\n\n"
                    + "int main(\n     void )\n{\n"
                    + "\treturn( libfoo_internal_helper() );\n}\n"
                )

            auditor = source_auditor.SourceAuditor()
            findings = auditor.AuditRepository(temp_dir)
            categories = [finding.category for finding in findings]
            self.assertIn("unguarded-internal-test", categories)

    def testCommonTextRulesAndBinarySkip(self):
        """Tests EOF newline, CRLF, trailing whitespace, and binary file skipping."""
        findings = self._AuditSnippet(
            "libfoo/libfoo_item.c",
            _VALID_LICENSE.replace("\n", "\r\n") + "int x = 1;  ",
        )
        categories = {finding.category for finding in findings}
        self.assertIn("eof-newline", categories)
        self.assertIn("crlf", categories)
        self.assertIn("trailing-ws", categories)

        binary_findings = self._AuditSnippet("data/icon.png", "raw\r\n")
        self.assertEqual(binary_findings, [])

    def testLicenseGuardsAndIncludes(self):
        """Tests license, include guard, direct dep include, and include order."""
        bad_header = (
            "// bad start\n"
            "/* http://www.gnu.org/licenses/ */\n"
            "#pragma once\n"
            "#ifdef OLD_MACRO\n"
            "#if(defined(X))\n"
            "#include <libcerror.h>\n"
            "#endif\n"
        )
        findings = self._AuditSnippet("libfoo/libfoo_item.h", bad_header)
        categories = {finding.category for finding in findings}
        self.assertIn("license", categories)
        self.assertIn("guard", categories)
        self.assertIn("pragma-once", categories)
        self.assertIn("preproc-ifdef", categories)
        self.assertIn("preproc-if-space", categories)
        self.assertIn("defined-space", categories)
        self.assertIn("direct-dep-include", categories)
        self.assertIn("cpp-comment", categories)

        # Wrong guard name and mismatched closing guard.
        wrong_guard = (
            _VALID_LICENSE
            + "\n#if !defined( _WRONG_GUARD_H )\n#define _WRONG_GUARD_H\n"
            + "#endif /* WRONG */\n"
        )
        for rel_path in (
            "include/libfoo.h.in",
            "libfoo/libfoo_item.h",
            "tests/foo_test_item.c.h",
        ):
            g_findings = self._AuditSnippet(rel_path, wrong_guard)
            g_cats = {finding.category for finding in g_findings}
            self.assertIn("guard", g_cats)

        g_findings = self._AuditSnippet("tests/foo_test_item.h", wrong_guard)
        self.assertIn("guard-name", {finding.category for finding in g_findings})

        # Include order checks (missing common.h first, unsorted local/system).
        bad_includes = (
            _VALID_LICENSE
            + "\n#include <types.h>\n"
            + "#include <common.h>\n"
            + "#include <types.h>\n"
            + "#include <memory.h>\n\n"
            + '#include "libfoo_z.h"\n'
            + '#include "libfoo_a.h"\n'
        )
        inc_findings = self._AuditSnippet("libfoo/libfoo_item.c", bad_includes)
        self.assertEqual([f.category for f in inc_findings].count("include-order"), 2)

    def testPreprocessorEndifRules(self):
        """Tests endif-blank-line and endif-long-nocomment rules."""
        long_block = "\n".join(f"\t/* line {index:d} */" for index in range(25))
        content = (
            _VALID_LICENSE
            + "\n#include <common.h>\n\n"
            + "#if defined( HAVE_SOMETHING )\n"
            + long_block
            + "\n#endif\n"
            + "#if defined( HAVE_OTHER )\n"
            + "\tint a = 0;\n"
            + "#endif /* defined( HAVE_OTHER ) */\n"
            + "int next_line = 0;\n"
        )
        findings = self._AuditSnippet("libfoo/libfoo_item.c", content)
        categories = {finding.category for finding in findings}
        self.assertIn("endif-long-nocomment", categories)
        self.assertIn("endif-blank-line", categories)

    def testSpacingControlFlowAndPortabilityRules(self):
        """Tests spacing, Allman braces, stdlib, printf, and alignment checks."""
        content = (
            _VALID_LICENSE
            + "\n#include <common.h>\n\n"
            + "/* Single line comment */\n"
            + "int libfoo_sample(\n"
            + "     int *val LIBFOO_ATTRIBUTE_UNUSED )\n"
            + "{\n"
            + "\tint arr[10];\n"
            + "\tint uninit_val;\n"
            + "\tint a = 0;\n"
            + "\tchar buf[ 4 ];\n"
            + "\tif (a == 0) {\n"
            + "\t\treturn 1;\n"
            + "\t} else\n"
            + "\t{\n"
            + "\t\treturn (1);\n"
            + "\t}\n"
            + "\tif(a == 1)\n"
            + "\t{\n"
            + "\t\treturn(1);\n"
            + "\t}\n"
            + "\tfor( a = 0; a < 1; a++ )\n"
            + "\t{\n"
            + "\t\tvoid* ptr = ( int )malloc( sizeof (int) );\n"
            + "\t\tptr = (int)ptr;\n"
            + '\t\tprintf( "%zu", sizeof(int) );\n'
            + "\t\tfunc( &obj->field, &buf[ 0 ], &( a ), empty( ) );\n"
            + "  \ta = 1 &&\n"
            + "\t\t    2;\n"
            + "\t}\n"
            + "\tfor( a = 0;\n"
            + "\t  a < 2;\n"
            + "\t      a++ )\n"
            + "\t{\n"
            + "\t\tlibfoo_call(\n"
            + "\t\t   a,\n"
            + "        a );\n"
            + "\t}\n"
            + "\tstruct __attribute__((packed)) s;\n"
            + "}\n"
        )
        findings = self._AuditSnippet("libfoo/libfoo_item.c", content)
        categories = {finding.category for finding in findings}
        for expected in (
            "single-line-comment",
            "kw-space",
            "kw-inner-space",
            "return-parens",
            "return-space",
            "return-inner-space",
            "sizeof-space",
            "bracket-space",
            "ptr-style",
            "cast-space",
            "cast-no-space",
            "addr-member",
            "addr-elem",
            "addr-plain",
            "empty-parens",
            "space-then-tab",
            "op-eol",
            "allman-brace",
            "allman-else",
            "single-line-for",
            "raw-stdlib",
            "raw-printf-fmt",
            "packed",
            "for-align",
            "call-align",
            "call-indent",
            "uninit-var",
            "decl-order",
            "unused-param",
        ):
            self.assertIn(expected, categories)

    def testEnumsExternMakefileAndM4(self):
        """Tests enum, extern, init-memset-goto, Makefile.am, and M4 rules."""
        header = (
            _VALID_LICENSE
            + "\n#if !defined( _LIBFOO_ITEM_H )\n#define _LIBFOO_ITEM_H\n"
            + "enum BAD_ENUM\n{\n\tVAL_ONE = 1,\n};\n"
            + "LIBFOO_EXTERN int libfoo_bad_extern( void );\n"
            + "#endif /* !defined( _LIBFOO_ITEM_H ) */\n"
        )
        h_cats = {
            f.category for f in self._AuditSnippet("libfoo/libfoo_item.h", header)
        }
        self.assertIn("enum-name", h_cats)
        self.assertIn("enum-trailing-comma", h_cats)
        self.assertIn("extern-format", h_cats)

        init_src = (
            _VALID_LICENSE
            + "\n#include <common.h>\n\n"
            + "int libfoo_obj_initialize(\n     void **obj,\n"
            + "     libcerror_error_t **error )\n{\n"
            + "\tif( memory_set( obj, 0, sizeof( void * ) ) == NULL )\n\t{\n"
            + "\t\tlibcerror_error_set(\n\t\t error,\n"
            + "\t\t LIBCERROR_ERROR_DOMAIN_MEMORY,\n"
            + "\t\t LIBCERROR_MEMORY_ERROR_SET_FAILED,\n"
            + '\t\t "%s: missing period",\n'
            + "\t\t function );\n"
            + "\t\tgoto on_error;\n\t}\n\treturn( 1 );\n}\n"
        )
        i_cats = {
            f.category for f in self._AuditSnippet("libfoo/libfoo_obj.c", init_src)
        }
        self.assertIn("init-memset-goto", i_cats)
        self.assertIn("error-msg", i_cats)

        makefile = (
            "DISTCLEANFILES = \\\n    bad_indent \\\n"
            "\tMakefile \\\n\tMakefile.in \\\n\textra\n"
        )
        m_cats = {f.category for f in self._AuditSnippet("Makefile.am", makefile)}
        self.assertIn("makefile-tab", m_cats)
        self.assertIn("makefile-distclean", m_cats)

        m4_content = "dnl No version\n\nAC_DEFUN([AX_TEST], [])\n"
        m4_cats = {f.category for f in self._AuditSnippet("m4/test.m4", m4_content)}
        self.assertIn("m4-header", m4_cats)
        self.assertIn("m4-doc", m4_cats)

    def testDetectLibraryNameFallbacks(self):
        """Tests _DetectLibraryName from directory name and empty fallback."""
        # pylint: disable=protected-access
        auditor = source_auditor.SourceAuditor()
        self.assertEqual(auditor._DetectLibraryName("/tmp/libsample", []), "libsample")
        self.assertEqual(auditor._DetectLibraryName("/tmp/other", []), "")
        self.assertEqual(
            source_auditor.SourceAuditor(library_name="libcustom")._DetectLibraryName(
                "/tmp/other", []
            ),
            "libcustom",
        )


if __name__ == "__main__":
    unittest.main()
