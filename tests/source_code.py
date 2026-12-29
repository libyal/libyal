"""Tests for the source code classes."""

import unittest

from yaldevtools import definitions
from yaldevtools import source_code

from tests import test_lib


class EnumDeclarationTest(test_lib.BaseTestCase):
    """Tests for EnumDeclaration."""

    def testInitialize(self):
        """Tests the __init__ function."""
        enum_decl = source_code.EnumDeclaration("_FLAGS")
        self.assertEqual(enum_decl.name, "_FLAGS")
        self.assertEqual(len(enum_decl.constants), 0)


class FunctionArgumentTest(test_lib.BaseTestCase):
    """Tests for FunctionArgument."""

    def testCopyToString(self):
        """Tests AddArgumentString, string_parts, and CopyToString."""
        argument = source_code.FunctionArgument("int (*callback)( ")
        self.assertEqual(argument.string_parts, ["int (*callback)( "])
        self.assertEqual(argument.CopyToString(), "int (*callback)( ")

        argument.AddArgumentString("void *handle")
        argument.AddArgumentString("int flags )")
        self.assertEqual(
            argument.CopyToString(), "int (*callback)( void *handle, int flags )"
        )

        # pylint: disable=protected-access
        argument._strings = []
        self.assertEqual(argument.CopyToString(), "")


class FunctionPrototypeTest(test_lib.BaseTestCase):
    """Tests for FunctionPrototype."""

    def testCopyToStringAndManpage(self):
        """Tests CopyToString and CopyToManpageString."""
        proto = source_code.FunctionPrototype("libsample_item_get_value", "int")
        proto.AddArgumentString("libsample_item_t *item")
        proto.AddArgumentString("uint64_t *value")
        proto.AddArgumentString("libsample_error_t **error")

        self.assertEqual(
            proto.CopyToString(),
            "libsample_item_t *item, uint64_t *value, libsample_error_t **error",
        )
        manpage = proto.CopyToManpageString()
        self.assertIn(".Ft int", manpage)
        self.assertIn(".Fo libsample_item_get_value", manpage)
        self.assertIn('.Fa "libsample_item_t *item"', manpage)
        self.assertIn(".Fc\n.fi", manpage)

        # Test varargs and multi-part callback argument with long lines.
        callback_proto = source_code.FunctionPrototype(
            "libsample_very_long_callback_function", "int"
        )
        callback_arg = source_code.FunctionArgument("int (*callback_function)( ")
        callback_arg.AddArgumentString("libsample_extremely_long_context_type_t *ctx")
        callback_arg.AddArgumentString("uint64_t very_long_offset_argument_name")
        callback_arg.AddArgumentString("libsample_error_t **error )")
        callback_proto.AddArgument(callback_arg)
        callback_proto.AddArgumentString("...")

        cb_manpage = callback_proto.CopyToManpageString()
        self.assertIn(".Va ...", cb_manpage)
        self.assertIn(" \\\n", cb_manpage)

    def testGetValueNameAndType(self):
        """Tests GetValueName and GetValueType."""
        utf8_proto = source_code.FunctionPrototype(
            "libsample_item_get_utf8_name", "int"
        )
        utf8_proto.AddArgumentString("libsample_item_t *item")
        utf8_proto.AddArgumentString("uint8_t *utf8_string")
        utf8_proto.AddArgumentString("size_t utf8_string_size")
        utf8_proto.AddArgumentString("libsample_error_t **error")
        self.assertEqual(utf8_proto.GetValueName(), "name")
        self.assertIsNone(utf8_proto.GetValueType())

        plain_proto = source_code.FunctionPrototype("libsample_item_get_size", "int")
        plain_proto.AddArgumentString("libsample_item_t *item")
        plain_proto.AddArgumentString("size64_t *size")
        plain_proto.AddArgumentString("libsample_error_t **error")
        self.assertEqual(plain_proto.GetValueName(), "size")

        other_proto = source_code.FunctionPrototype("libsample_item_open", "int")
        self.assertIsNone(other_proto.GetValueName())
        self.assertIsNone(other_proto.GetValueType())


class PythonTypeObjectFunctionPrototypeTest(test_lib.BaseTestCase):
    """Tests for PythonTypeObjectFunctionPrototype."""

    def _MakeProto(
        self,
        type_function,
        function_type=None,
        data_type=definitions.DATA_TYPE_NONE,
        type_name="file_entry",
        value_description=None,
        arguments=None,
        return_values=None,
    ):
        """Creates a configured PythonTypeObjectFunctionPrototype."""
        proto = source_code.PythonTypeObjectFunctionPrototype(
            "pysample", type_name, type_function
        )
        proto.function_type = function_type
        proto.data_type = data_type
        proto.value_description = value_description
        if arguments is not None:
            proto.arguments = arguments
        proto.return_values = return_values
        return proto

    def testNameAndTypeFunction(self):
        """Tests name and type_function properties."""
        cases = [
            ("set_parent_file", "set_parent"),
            ("copy_from_byte_stream", "copy_from_byte_stream"),
            ("copy_value", "get_v"),
            ("get_utf8_name", "get_name"),
            ("set_utf8_name", "set_name"),
            ("get_data_as_16bit_integer", "get_data_as_integer"),
            ("get_data_as_32bit_integer", "get_data_as_integer"),
            ("get_data_as_64bit_integer", "get_data_as_integer"),
            ("get_data_as_filetime", "get_data_as_datetime"),
            ("get_data_as_floatingtime", "get_data_as_datetime"),
            ("get_data_as_utf8_string", "get_data_as_string"),
            ("get_data_as_boolean", "get_data_as_boolean"),
            ("get_item_by_index", "get_item"),
            ("get_item_by_entry", "get_item"),
            ("get_item_by_utf8_name", "get_item_by_name"),
            ("get_item_by_utf8_path", "get_item_by_path"),
            ("get_name_utf8_string", "get_name_string"),
            ("get_name_utf8_string_size", "get_name_string_size"),
            ("get_size", "get_size"),
            ("open", "open"),
        ]
        for raw_func, expected in cases:
            proto = self._MakeProto(raw_func, type_name="file")
            self.assertEqual(proto.type_function, expected)
            self.assertEqual(proto.name, f"pysample_file_{expected:s}")

    def testValueNameAndPrefix(self):
        """Tests value_name and GetValueNameAndPrefix."""
        cases = [
            ("copy_item", definitions.FUNCTION_TYPE_COPY, "item"),
            (
                "copy_from_byte_stream",
                definitions.FUNCTION_TYPE_COPY_FROM,
                "byte_stream",
            ),
            ("get_raw_data", definitions.FUNCTION_TYPE_COPY_TO, "raw_data"),
            ("get_utf8_sub_name", definitions.FUNCTION_TYPE_GET, "sub_name"),
            (
                "get_root_item_by_index",
                definitions.FUNCTION_TYPE_GET_BY_INDEX,
                "root_item",
            ),
            ("is_corrupted", definitions.FUNCTION_TYPE_IS, "corrupted"),
            ("set_utf8_password", definitions.FUNCTION_TYPE_SET, "password"),
            ("set_offset", definitions.FUNCTION_TYPE_SET, "offset"),
            ("close", definitions.FUNCTION_TYPE_CLOSE, None),
        ]
        for raw_func, func_type, expected_value in cases:
            proto = self._MakeProto(raw_func, function_type=func_type)
            self.assertEqual(proto.value_name, expected_value)

        sub_proto = self._MakeProto(
            "get_sub_item", function_type=definitions.FUNCTION_TYPE_GET
        )
        self.assertEqual(sub_proto.GetValueNameAndPrefix(), ("item", "sub"))

        root_proto = self._MakeProto(
            "get_root_entry", function_type=definitions.FUNCTION_TYPE_GET
        )
        self.assertEqual(root_proto.GetValueNameAndPrefix(), ("entry", "root"))

        plain_proto = self._MakeProto(
            "get_size", function_type=definitions.FUNCTION_TYPE_GET
        )
        self.assertEqual(plain_proto.GetValueNameAndPrefix(), ("size", None))

        none_proto = self._MakeProto(
            "close", function_type=definitions.FUNCTION_TYPE_CLOSE
        )
        self.assertEqual(none_proto.GetValueNameAndPrefix(), (None, None))

    def testDataTypeHelpersAndDescriptions(self):
        """Tests DataTypeIs* and GetDataTypeDescription."""
        cases = [
            (definitions.DATA_TYPE_BINARY_DATA, "Bytes"),
            (definitions.DATA_TYPE_BOOLEAN, "Boolean"),
            (definitions.DATA_TYPE_FILETIME, "Datetime"),
            (definitions.DATA_TYPE_OBJECT, "Object"),
            (definitions.DATA_TYPE_DOUBLE, "Float"),
            (definitions.DATA_TYPE_UINT64, "Integer"),
            (definitions.DATA_TYPE_STRING, "Unicode string"),
            (definitions.DATA_TYPE_GUID, "Unicode string"),
            (definitions.DATA_TYPE_NARROW_STRING, "String"),
            (definitions.DATA_TYPE_NONE, "None"),
            ("custom_type", "custom_type"),
        ]
        for data_type, expected in cases:
            proto = self._MakeProto("get_x", data_type=data_type)
            self.assertEqual(proto.GetDataTypeDescription(), expected)

        nullable = self._MakeProto(
            "get_x",
            data_type=definitions.DATA_TYPE_STRING,
            return_values={"0", "1", "None"},
        )
        self.assertEqual(nullable.GetDataTypeDescription(), "Unicode string or None")

    def testGetAttributeDescription(self):
        """Tests GetAttributeDescription across function types."""
        self.assertIn(
            "codepage",
            self._MakeProto("get_ascii_codepage").GetAttributeDescription(),
        )
        self.assertEqual(
            self._MakeProto("get_data_as_boolean").GetAttributeDescription(),
            "The data as a boolean.",
        )
        self.assertEqual(
            self._MakeProto("get_data_as_filetime").GetAttributeDescription(),
            "The data as a datetime object.",
        )
        self.assertEqual(
            self._MakeProto("get_data_as_32bit_integer").GetAttributeDescription(),
            "The data as an integer.",
        )
        self.assertEqual(
            self._MakeProto("get_data_as_floating_point").GetAttributeDescription(),
            "The data as a floating point.",
        )
        self.assertEqual(
            self._MakeProto("get_data_as_utf8_string").GetAttributeDescription(),
            "The data as a string.",
        )
        self.assertEqual(
            self._MakeProto(
                "is_locked", function_type=definitions.FUNCTION_TYPE_IS
            ).GetAttributeDescription(),
            "Indicates the file entry is locked.",
        )
        self.assertEqual(
            self._MakeProto(
                "get_size",
                function_type=definitions.FUNCTION_TYPE_GET,
                value_description="data size",
            ).GetAttributeDescription(),
            "The data size.",
        )
        self.assertEqual(
            self._MakeProto(
                "get_size", function_type=definitions.FUNCTION_TYPE_GET
            ).GetAttributeDescription(),
            "The size.",
        )
        self.assertEqual(self._MakeProto("close").GetAttributeDescription(), "")

    def testGetDescription(self):
        """Tests GetDescription across function types."""
        self.assertEqual(
            self._MakeProto("close").GetDescription(), ["Closes a file entry."]
        )
        self.assertIn(
            "codepage", self._MakeProto("get_ascii_codepage").GetDescription()[0]
        )
        self.assertEqual(
            self._MakeProto("get_data_as_boolean").GetDescription(),
            ["Retrieves the data as a boolean."],
        )
        self.assertEqual(
            self._MakeProto("get_data_as_filetime").GetDescription(),
            ["Retrieves the data as a datetime object."],
        )
        self.assertEqual(
            self._MakeProto("get_data_as_64bit_integer").GetDescription(),
            ["Retrieves the data as an integer."],
        )
        self.assertEqual(
            self._MakeProto("get_data_as_floating_point").GetDescription(),
            ["Retrieves the data as a floating point."],
        )
        self.assertEqual(
            self._MakeProto("get_data_as_utf8_string").GetDescription(),
            ["Retrieves the data as a string."],
        )
        self.assertEqual(
            self._MakeProto("get_string").GetDescription(),
            ["Retrieves the file entry formatted as a string."],
        )
        self.assertEqual(
            self._MakeProto("open").GetDescription(), ["Opens a file entry."]
        )
        self.assertEqual(
            self._MakeProto("open_file_object").GetDescription(),
            ["Opens a file entry using a file-like object."],
        )
        self.assertEqual(
            self._MakeProto("read_buffer").GetDescription(),
            ["Reads a buffer of data."],
        )
        self.assertEqual(
            self._MakeProto(
                "read_buffer", value_description="record data"
            ).GetDescription(),
            ["Reads a buffer of record data."],
        )
        self.assertEqual(
            self._MakeProto("read_buffer_at_offset").GetDescription(),
            ["Reads a buffer of data at a specific offset."],
        )
        self.assertEqual(
            self._MakeProto(
                "read_buffer_at_offset", value_description="record data"
            ).GetDescription(),
            ["Reads a buffer of record data at a specific offset."],
        )
        self.assertEqual(
            self._MakeProto("seek_offset").GetDescription(),
            ["Seeks an offset within the data."],
        )
        self.assertEqual(
            self._MakeProto(
                "seek_offset", value_description="record data"
            ).GetDescription(),
            ["Seeks an offset within the record data."],
        )
        self.assertEqual(len(self._MakeProto("set_ascii_codepage").GetDescription()), 2)
        self.assertEqual(
            self._MakeProto("set_parent_file").GetDescription(),
            ["Sets the parent file."],
        )
        self.assertEqual(
            self._MakeProto("signal_abort").GetDescription(),
            ["Signals the file entry to abort the current activity."],
        )
        self.assertEqual(
            self._MakeProto(
                "get_item_by_index",
                function_type=definitions.FUNCTION_TYPE_GET_BY_INDEX,
                arguments=["item_index"],
            ).GetDescription(),
            ["Retrieves the item specified by the index."],
        )
        self.assertEqual(
            self._MakeProto(
                "get_item_by_index",
                function_type=definitions.FUNCTION_TYPE_GET_BY_INDEX,
                arguments=["item_index"],
                value_description="sub item",
            ).GetDescription(),
            ["Retrieves the sub item specified by the index."],
        )
        self.assertEqual(
            self._MakeProto(
                "get_item_by_utf8_name",
                function_type=definitions.FUNCTION_TYPE_GET_BY_NAME,
            ).GetDescription(),
            ["Retrieves the item specified by the name."],
        )
        self.assertEqual(
            self._MakeProto(
                "get_item_by_utf8_name",
                function_type=definitions.FUNCTION_TYPE_GET_BY_NAME,
                value_description="named item",
            ).GetDescription(),
            ["Retrieves the named item specified by the name."],
        )
        self.assertEqual(
            self._MakeProto(
                "copy_from_byte_stream",
                function_type=definitions.FUNCTION_TYPE_COPY_FROM,
            ).GetDescription(),
            ["Copies the file entry from the byte stream."],
        )
        self.assertEqual(
            self._MakeProto(
                "get_size", function_type=definitions.FUNCTION_TYPE_GET
            ).GetDescription(),
            ["Retrieves the size."],
        )
        self.assertEqual(
            self._MakeProto(
                "get_size",
                function_type=definitions.FUNCTION_TYPE_GET,
                value_description="total size",
            ).GetDescription(),
            ["Retrieves the total size."],
        )
        self.assertEqual(
            self._MakeProto(
                "is_empty", function_type=definitions.FUNCTION_TYPE_IS
            ).GetDescription(),
            ["Determines if the file entry is empty."],
        )
        self.assertEqual(
            self._MakeProto(
                "set_offset", function_type=definitions.FUNCTION_TYPE_SET
            ).GetDescription(),
            ["Sets the offset."],
        )


if __name__ == "__main__":
    unittest.main()
