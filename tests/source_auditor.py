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


if __name__ == "__main__":
    unittest.main()
