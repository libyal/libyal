"""Tests for the libyal source formatter classes."""

import unittest

from yaldevtools import source_formatter

from tests import test_lib


class VariableTest(test_lib.BaseTestCase):
    """Tests for the Variable class."""

    def testCompareAndRichComparisons(self):
        """Tests Variable parsing and comparison operators."""
        ptr_var = source_formatter.Variable("\tlibsample_item_t *item = NULL;")
        size_var = source_formatter.Variable("\tsize_t count = 0;")
        int_a = source_formatter.Variable("\tint alpha = 0;")
        int_b = source_formatter.Variable("\tint beta = 0;")
        int_a_dup = source_formatter.Variable("\tint alpha = 1;")
        custom_a = source_formatter.Variable("\talpha_custom_t first = 0;")
        custom_b = source_formatter.Variable("\tbeta_custom_t second = 0;")

        self.assertTrue(ptr_var.is_pointer)
        self.assertEqual(ptr_var.name, "item")
        self.assertEqual(ptr_var.type, "libsample_item_t")

        # Pointers rank before non-pointers.
        self.assertLess(ptr_var, int_a)
        self.assertGreater(int_a, ptr_var)
        self.assertLessEqual(ptr_var, int_a)
        self.assertGreaterEqual(int_a, ptr_var)
        self.assertNotEqual(ptr_var, int_a)

        # Ranked primitive types: size_t before int, custom (rank 0) before size_t.
        self.assertLess(custom_a, size_var)
        self.assertLess(size_var, int_a)
        self.assertGreater(int_a, size_var)

        # Unranked custom types sort alphabetically without '_t'.
        self.assertLess(custom_a, custom_b)
        self.assertGreater(custom_b, custom_a)

        # Equal types sort by variable name.
        self.assertLess(int_a, int_b)
        self.assertEqual(int_a, int_a_dup)
        self.assertLessEqual(int_a, int_a_dup)
        self.assertGreaterEqual(int_a, int_a_dup)


class SourceFormatterTest(test_lib.BaseTestCase):
    """Libyal C source formatter tests."""

    def testFormatLineIndentation(self):
        """Tests the FormatLineIndentation function."""
        test_formatter = source_formatter.SourceFormatter()

        self.assertEqual(
            test_formatter.FormatLineIndentation("                return( -1 );", 2),
            "\t\treturn( -1 );",
        )
        self.assertEqual(
            test_formatter.FormatLineIndentation("   \tvalue = 1;", 1),
            "\tvalue = 1;",
        )
        self.assertEqual(
            test_formatter.FormatLineIndentation("\t\t argument );", 1),
            "\t         argument );",
        )
        self.assertEqual(
            test_formatter.FormatLineIndentation("  plain", 2),
            "  plain",
        )

    def testFormatSource(self):
        """Tests the FormatSource function."""
        test_formatter = source_formatter.SourceFormatter()

        expected_lines = """
int myfunction(
     int *argument )
{
\tint first  = 0;
\tint second = 0;

\tif( argument == NULL )
\t{
\t\treturn( -1 );
\t}
\tfirst = anotherfunction(
\t         argument );

\treturn( first );
}
"""

        lines = """
int myfunction(
     int *argument )
{
\tint first = 0;
\tint second = 0;

\tif( argument == NULL )
\t{
                return( -1 );
\t}
\tfirst = anotherfunction(
\t\t argument );

\treturn( first );
}
"""

        lines = test_formatter.FormatSource(lines.split("\n"))
        lines = "\n".join(lines)

        self.assertEqual(lines, expected_lines)

    def testFormatSourceWithSwitchAndComments(self):
        """Tests FormatSource with switch/case blocks and comment in declarations."""
        test_formatter = source_formatter.SourceFormatter()

        lines = [
            "int sample(",
            "     int mode )",
            "{",
            "\t/* Comment */",
            "\tint beta = 0;",
            "\tint alpha = 0;",
            "",
            "\tswitch( mode )",
            "\t{",
            "\t\tcase 1:",
            "                        alpha = 1;",
            "\t\t\tbreak;",
            "",
            "\t\tdefault:",
            "                        alpha = 2;",
            "\t\t\tbreak;",
            "\t}",
            "\treturn( alpha );",
            "}",
        ]
        formatted = test_formatter.FormatSource(lines)
        self.assertIn("\tint alpha = 0;", formatted)
        self.assertIn("\tint beta  = 0;", formatted)
        self.assertIn("\t\t\talpha = 1;", formatted)
        self.assertIn("\t\t\talpha = 2;", formatted)

    def testFormatSourceOld(self):
        """Tests the FormatSourceOld function."""
        test_formatter = source_formatter.SourceFormatter()

        lines = [
            "\t/* Comment */",
            "\tint beta = 0;",
            "\tint alpha = 0;",
            "",
            "\tuint8_t data[ 2 ] = {",
            "\t\t0x01, 0x02 };",
            "\tsize_t count = 0;",
        ]
        formatted = test_formatter.FormatSourceOld(lines)
        self.assertEqual(formatted[1], "\tint alpha    = 0;")
        self.assertEqual(formatted[2], "\tint beta     = 0;")
        self.assertEqual(formatted[-1], "\tsize_t count = 0;")

    def testVerticalAlignEqualSigns(self):
        """Tests the VerticalAlignEqualSigns function."""
        test_formatter = source_formatter.SourceFormatter()

        expected_lines = ["int first  = NULL;", "int second = NULL;", ""]

        lines = ["int first = NULL;", "int second = NULL;", ""]

        lines = test_formatter.VerticalAlignEqualSigns(lines, 11)
        self.assertEqual(lines, expected_lines)

    def testVerticalAlignEqualSignsDetermineOffset(self):
        """Tests the VerticalAlignEqualSignsDetermineOffset function."""
        test_formatter = source_formatter.SourceFormatter()

        lines = ["int first = NULL;", "int second = NULL;", ""]

        offset = test_formatter.VerticalAlignEqualSignsDetermineOffset(lines)
        self.assertEqual(offset, 11)

        self.assertIsNone(
            test_formatter.VerticalAlignEqualSignsDetermineOffset(
                ["int data[] = {", "};"]
            )
        )


if __name__ == "__main__":
    unittest.main()
