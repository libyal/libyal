"""Tests for the generator resources."""

import unittest

from yaldevtools import resources

from tests import test_lib


class GeneratorOperationTest(test_lib.BaseTestCase):
    """Tests for the generator operation."""

    def testGetConditionExpression(self):
        """Tests the GetConditionExpression function."""
        operation = resources.GeneratorOperation(
            identifier="test_op", operation_type="template"
        )
        operation.condition = "value > 1"

        expression = operation.GetConditionExpression()
        self.assertIsNotNone(expression)
        self.assertIs(operation.GetConditionExpression(), expression)
        # pylint: disable=eval-used
        self.assertTrue(eval(expression, {"value": 2}))
        self.assertFalse(eval(expression, {"value": 1}))


class ToolOptionTest(test_lib.BaseTestCase):
    """Tests for the tool option."""

    def testLessThan(self):
        """Tests sorting of ToolOption instances."""
        options = [
            resources.ToolOption("V", "", "version"),
            resources.ToolOption("v", "", "verbose"),
            resources.ToolOption("a", "arg", "alpha"),
            resources.ToolOption("B", "body", "bodyfile"),
        ]
        sorted_ids = [option.identifier for option in sorted(options)]
        self.assertEqual(sorted_ids, ["a", "B", "v", "V"])


class ToolOptionTestResourceTest(test_lib.BaseTestCase):
    """Tests for the tool option test resource."""

    def testInitialize(self):
        """Tests the __init__ function."""
        option_test = resources.ToolOptionTest(
            "yalinfo", "yalinfo", "-v", 0, "test_inputs_yalinfo"
        )
        self.assertEqual(option_test.tool_name, "yalinfo")
        self.assertEqual(option_test.test_profile, "yalinfo")
        self.assertEqual(option_test.options, "-v")
        self.assertEqual(option_test.exit_status, 0)
        self.assertEqual(option_test.test_inputs, "test_inputs_yalinfo")


if __name__ == "__main__":
    unittest.main()
