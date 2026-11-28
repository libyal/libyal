"""The source code classes."""

import collections

from yaldevtools import definitions


class EnumDeclaration:
    """Enumeration type declaration.

    Attributes:
      name (str): name.
      constants (dict[str, str]): constant values per name.
    """

    def __init__(self, name):
        """Initializes an enumeration type declaration.

        Args:
          name (str): name.
        """
        super().__init__()
        self.constants = collections.OrderedDict()
        self.name = name


class FunctionArgument:
    """Function argument."""

    def __init__(self, argument_string):
        """Initializes a function argument.

        Args:
          argument_string (str): function argument.
        """
        super().__init__()
        self._strings = [argument_string]

    @property
    def string_parts(self):
        """list[str]: string parts."""
        return self._strings

    def AddArgumentString(self, argument_string):
        """Adds an argument string to the function argument.

        Args:
          argument_string (str): function argument.
        """
        self._strings.append(argument_string)

    def CopyToString(self):
        """Copies the function argument to a string.

        Returns:
          str: function argument.
        """
        number_of_strings = len(self._strings)

        if number_of_strings == 1:
            return self._strings[0]

        if number_of_strings > 1:
            return "".join([self._strings[0], ", ".join(self._strings[1:])])

        return ""


class FunctionPrototype:
    """Function prototype.

    Attributes:
      arguments (list[FunctionArgument]): function arguments.
      have_bfio (bool): True if the function prototype is defined if BFIO is
          defined.
      have_debug_output (bool): True if the function prototype is defined if
          debug output is defined.
      have_extern (bool): True if the function prototype is defined as
          externally available (API).
      have_wide_character_type (bool): True if the function prototype is
          defined if the wide character type is defined.
      name (str): name.
      return_type (str): return type.
      return_values (set[str]): return values or None if the function does not
          return values.
      value_description (str): description of the value.
    """

    def __init__(self, name, return_type):
        """Initializes a function prototype.

        Args:
          name (str): name.
          return_type (str): return type.
        """
        super().__init__()
        self._parsed_value = False
        self._value_name = None
        self._value_type = None
        self.arguments = []
        self.have_bfio = False
        self.have_debug_output = False
        self.have_extern = False
        self.have_wide_character_type = False
        self.name = name
        self.return_type = return_type
        self.return_values = None
        self.value_description = None

    def AddArgument(self, argument):
        """Adds an argument to the function prototype.

        Args:
          argument (FunctionArgument): function argument.
        """
        self.arguments.append(argument)

    def AddArgumentString(self, argument_string):
        """Adds an argument string to the function prototype.

        Args:
          argument_string (str): function argument.
        """
        function_argument = FunctionArgument(argument_string)
        self.arguments.append(function_argument)

    def CopyToManpageString(self):
        """Copies the function prototype to a string to be used in manpage.

        Returns:
          list[str]: function prototype to be used in manpage.
        """
        string_parts = [".nf\n", f".Ft {self.return_type:s}\n", f".Fo {self.name:s}"]
        line_length = len(string_parts[-1])

        last_argument_index = len(self.arguments) - 1
        for argument_index, function_argument in enumerate(self.arguments):
            last_part_index = len(function_argument.string_parts) - 1
            for part_index, argument_string_part in enumerate(
                function_argument.string_parts
            ):
                argument_string_part = argument_string_part.strip()

                if argument_string_part == "...":
                    string_parts.append("\n.Va ...")
                    line_length = 0
                    continue

                if part_index == 0:
                    string_parts.append("\n.Fa")
                    line_length = 5

                argument_string_part_length = len(argument_string_part)

                if (
                    argument_index == last_argument_index
                    and part_index == last_part_index
                ):
                    maximum_length = 80
                else:
                    maximum_length = 78

                additional_length = 2 + argument_string_part_length
                if part_index == 0:
                    additional_length += 1

                if line_length + additional_length > maximum_length:
                    string_parts.append(f" \\\n")
                    line_length = 0
                else:
                    string_parts.append(" ")
                    line_length += 1

                if part_index == 0:
                    string_parts.append('"')
                    line_length += 1

                string_parts.append(argument_string_part)
                line_length += argument_string_part_length

                if part_index == last_part_index:
                    string_parts.append('"')
                elif part_index > 0:
                    string_parts.append(",")
                line_length += 1

        string_parts.extend(["\n.Fc", "\n.fi"])
        return "".join(string_parts)

    def CopyToString(self):
        """Copies the function prototype to a string.

        Returns:
          str: function prototype.
        """
        argument_strings = []
        for function_argument in self.arguments:
            argument_string = function_argument.CopyToString()
            argument_strings.append(argument_string)

        return ", ".join(argument_strings)

    def _ParseValue(self):
        """Parses the value name and type."""
        # Strip the library name.
        _, _, function_name = self.name.partition("_")
        # Strip the library type.
        _, _, function_name = function_name.partition("_")

        value_name = None
        value_type = None

        number_of_arguments = len(self.arguments)

        if function_name.startswith("get_utf"):
            if number_of_arguments in (3, 4):
                _, _, value_name = function_name.partition("_")
                _, _, value_name = value_name.partition("_")

        elif function_name.startswith("get_"):
            # TODO: handle by_index, by_path getters
            if number_of_arguments == 3:
                _, _, value_name = function_name.partition("_")

        self._parsed_value = True
        self._value_name = value_name
        self._value_type = value_type

    def GetValueName(self):
        """Determines the value name of a getter or setter function.

        Returns:
          str: value name or None if not available.
        """
        if not self._parsed_value:
            self._ParseValue()

        return self._value_name

    def GetValueType(self):
        """Determines the value type of a getter or setter function.

        Returns:
          str: value type or None if not available.
        """
        if not self._parsed_value:
            self._ParseValue()

        return self._value_type


class PythonTypeObjectFunctionPrototype:
    """Python type object function prototype.

    Attributes:
      arguments (list[str]): arguments.
      data_type (str): data type.
      function_type (str): function type.
      object_type (str): object type.
      return_values (set[str]): return values or None if the function does not
          return values.
      value_description (str): description of the value.
      value_type (str): value type.
    """

    def __init__(self, python_module_name, type_name, type_function):
        """Initializes a Python type object function prototype.

        Args:
          python_module_name (str): python module name.
          type_name (str): type name.
          type_function (str): type function.
        """
        super().__init__()
        self._name = None
        self._python_module_name = python_module_name
        self._type_function = type_function
        self._type_name = type_name
        self._value_name = None
        self.arguments = []
        self.data_type = definitions.DATA_TYPE_NONE
        self.function_type = None
        self.object_type = None
        self.return_values = None
        self.value_description = None
        self.value_type = None

    @property
    def name(self):
        """str: name."""
        if self._name is None:
            self._name = "_".join(
                [self._python_module_name, self._type_name, self.type_function]
            )

        return self._name

    @property
    def type_function(self):
        """str: type function."""
        # TODO: make overrides more generic.
        if self._type_function == "set_parent_file":
            return "set_parent"

        if self._type_function.startswith(
            "copy_"
        ) and not self._type_function.startswith("copy_from_"):
            type_name = self._type_function[5]
            return f"get_{type_name:s}"

        if self._type_function.startswith(
            "get_utf8_"
        ) or self._type_function.startswith("set_utf8_"):
            return "".join([self._type_function[:4], self._type_function[9:]])

        if self._type_function.startswith("get_data_as_"):
            _, _, type_function_suffix = self._type_function.partition("_data_as_")

            if type_function_suffix in (
                "16bit_integer",
                "32bit_integer",
                "64bit_integer",
            ):
                return "get_data_as_integer"

            if type_function_suffix in ("filetime", "floatingtime"):
                return "get_data_as_datetime"

            if type_function_suffix == "utf8_string":
                return "get_data_as_string"

            return self._type_function

        if self._type_function.startswith("get_"):
            type_function_prefix, _, type_function_suffix = (
                self._type_function.partition("_by_")
            )

            if type_function_suffix in ("entry", "index"):
                return type_function_prefix

            if type_function_suffix in ("utf8_name", "utf8_path"):
                return "".join([self._type_function[:-10], self._type_function[-5:]])

            if self._type_function.endswith("_utf8_string"):
                return "".join([self._type_function[:-12], self._type_function[-7:]])

            if self._type_function.endswith("_utf8_string_size"):
                return "".join([self._type_function[:-17], self._type_function[-12:]])

        return self._type_function

    @property
    def value_name(self):
        """str: value name."""
        if self._value_name is None:
            # TODO: make overrides more generic.
            if self.function_type == definitions.FUNCTION_TYPE_COPY:
                if self._type_function.startswith("copy_"):
                    self._value_name = self._type_function[5:]

            elif self.function_type == definitions.FUNCTION_TYPE_COPY_FROM:
                if self._type_function.startswith("copy_from_"):
                    self._value_name = self._type_function[10:]

            elif self.function_type == definitions.FUNCTION_TYPE_COPY_TO:
                if self._type_function.startswith("get_"):
                    self._value_name = self._type_function[4:]

            elif self.function_type in (
                definitions.FUNCTION_TYPE_GET,
                definitions.FUNCTION_TYPE_GET_BY_IDENTIFIER,
                definitions.FUNCTION_TYPE_GET_BY_INDEX,
                definitions.FUNCTION_TYPE_GET_BY_NAME,
                definitions.FUNCTION_TYPE_GET_BY_PATH,
            ):
                type_function_prefix, _, _ = self._type_function.partition("_by_")

                if type_function_prefix.startswith("get_"):
                    type_function_prefix = type_function_prefix[4:]

                if type_function_prefix.startswith("utf8_"):
                    type_function_prefix = type_function_prefix[5:]

                self._value_name = type_function_prefix

            elif self.function_type == definitions.FUNCTION_TYPE_IS:
                if self._type_function.startswith("is_"):
                    self._value_name = self._type_function[3:]

            elif self.function_type == definitions.FUNCTION_TYPE_SET:
                if self._type_function.startswith("set_utf8_"):
                    self._value_name = self._type_function[9:]

                elif self._type_function.startswith("set_"):
                    self._value_name = self._type_function[4:]

        return self._value_name

    def DataTypeIsDatetime(self):
        """Determines if the data type is a datetime type.

        Returns:
          bool: True if the data type is a datetime type.
        """
        return self.data_type in (
            definitions.DATA_TYPE_FAT_DATE_TIME,
            definitions.DATA_TYPE_FILETIME,
            definitions.DATA_TYPE_FLOATINGTIME,
            definitions.DATA_TYPE_POSIX_TIME,
        )

    def DataTypeIsFloat(self):
        """Determines if the data type is a floating-point type.

        Returns:
          bool: True if the data type is a floating-point type.
        """
        return self.data_type in (
            definitions.DATA_TYPE_FLOAT,
            definitions.DATA_TYPE_DOUBLE,
        )

    def DataTypeIsInteger(self):
        """Determines if the data type is an integer type.

        Returns:
          bool: True if the data type is an integer type.
        """
        return self.data_type in (
            definitions.DATA_TYPE_INT,
            definitions.DATA_TYPE_INT32,
            definitions.DATA_TYPE_OFF64,
            definitions.DATA_TYPE_SIZE32,
            definitions.DATA_TYPE_SIZE64,
            definitions.DATA_TYPE_UINT8,
            definitions.DATA_TYPE_UINT16,
            definitions.DATA_TYPE_UINT32,
            definitions.DATA_TYPE_UINT64,
        )

    def GetAttributeDescription(self):
        """Retrieves the fuction as attribute description.

        Returns:
          str: function as attribute description.
        """
        description = ""

        type_function = self.type_function
        value_name = self.value_name
        if value_name:
            value_name = value_name.replace("_", " ")

        if type_function == "get_ascii_codepage":
            description = (
                f"The codepage used for ASCII strings in the {self._type_name:s}."
            )

        elif type_function == "get_data_as_boolean":
            description = "The data as a boolean."

        elif type_function == "get_data_as_datetime":
            description = "The data as a datetime object."

        elif type_function == "get_data_as_integer":
            description = "The data as an integer."

        elif type_function == "get_data_as_floating_point":
            description = "The data as a floating point."

        elif type_function == "get_data_as_string":
            description = "The data as a string."

        elif self.function_type == definitions.FUNCTION_TYPE_IS:
            type_name = self._type_name
            if type_name:
                type_name = type_name.replace("_", " ")

            description = f"Indicates the {type_name:s} is {value_name:s}."

        elif self.value_description:
            description = f"The {self.value_description:s}."

        elif value_name:
            description = f"The {value_name:s}."

        return description

    def GetDataTypeDescription(self):
        """Retrieves the data type description.

        Returns:
          str: data type description.
        """
        if self.data_type == definitions.DATA_TYPE_BINARY_DATA:
            data_type_description = "Bytes"

        elif self.data_type == definitions.DATA_TYPE_BOOLEAN:
            data_type_description = "Boolean"

        elif self.DataTypeIsDatetime():
            data_type_description = "Datetime"

        elif self.data_type == definitions.DATA_TYPE_OBJECT:
            data_type_description = "Object"

        elif self.DataTypeIsFloat():
            data_type_description = "Float"

        elif self.DataTypeIsInteger():
            data_type_description = "Integer"

        elif self.data_type in (
            definitions.DATA_TYPE_GUID,
            definitions.DATA_TYPE_STRING,
            definitions.DATA_TYPE_UUID,
        ):
            data_type_description = "Unicode string"

        elif self.data_type == definitions.DATA_TYPE_NARROW_STRING:
            data_type_description = "String"

        elif self.data_type == definitions.DATA_TYPE_NONE:
            data_type_description = "None"

        else:
            data_type_description = self.data_type

        if (
            data_type_description != "None"
            and self.return_values
            and "None" in self.return_values
        ):
            data_type_description = f"{data_type_description:s} or None"

        return data_type_description

    def GetDescription(self):
        """Retrieves the description.

        Returns:
          list[str]: lines of the description.
        """
        description = [""]

        type_function = self.type_function

        type_name = self._type_name
        if type_name:
            type_name = type_name.replace("_", " ")

        value_name = self.value_name
        if value_name:
            value_name = value_name.replace("_", " ")

        if type_function == "close":
            description = [f"Closes a {type_name:s}."]

        elif type_function == "get_ascii_codepage":
            description = [
                f"Retrieves the codepage for ASCII strings used in the {type_name:s}."
            ]

        elif type_function == "get_data_as_boolean":
            description = ["Retrieves the data as a boolean."]

        elif type_function == "get_data_as_datetime":
            description = ["Retrieves the data as a datetime object."]

        elif type_function == "get_data_as_integer":
            description = ["Retrieves the data as an integer."]

        elif type_function == "get_data_as_floating_point":
            description = ["Retrieves the data as a floating point."]

        elif type_function == "get_data_as_string":
            description = ["Retrieves the data as a string."]

        elif type_function == "get_string":
            description = [f"Retrieves the {type_name:s} formatted as a string."]
        elif type_function == "open":
            description = [f"Opens a {type_name:s}."]

        elif type_function == "open_file_object":
            description = [f"Opens a {type_name:s} using a file-like object."]
        elif type_function == "read_buffer":
            if self.value_description:
                description = [f"Reads a buffer of {self.value_description:s}."]
            else:
                description = ["Reads a buffer of data."]

        elif type_function == "read_buffer_at_offset":
            if self.value_description:
                description = [
                    (
                        f"Reads a buffer of {self.value_description:s} at a specific "
                        f"offset."
                    )
                ]
            else:
                description = ["Reads a buffer of data at a specific offset."]

        elif type_function == "seek_offset":
            if self.value_description:
                description = [
                    f"Seeks an offset within the {self.value_description:s}."
                ]
            else:
                description = ["Seeks an offset within the data."]

        elif type_function == "set_ascii_codepage":
            description = [
                f"Sets the codepage for ASCII strings used in the {type_name:s}.",
                (
                    "Expects the codepage to be a string containing a Python codec "
                    "definition."
                ),
            ]

        elif type_function == "set_parent":
            description = ["Sets the parent file."]

        elif type_function == "signal_abort":
            description = [f"Signals the {type_name:s} to abort the current activity."]

        elif self.function_type == definitions.FUNCTION_TYPE_GET_BY_INDEX:
            _, _, argument_suffix = self.arguments[0].rpartition("_")
            if self.value_description:
                description = [
                    (
                        f"Retrieves the {self.value_description:s} specified by the "
                        f"{argument_suffix:s}."
                    )
                ]
            else:
                description = [
                    (
                        f"Retrieves the {value_name:s} specified by the "
                        f"{argument_suffix:s}."
                    )
                ]

        elif self.function_type in (
            definitions.FUNCTION_TYPE_GET_BY_IDENTIFIER,
            definitions.FUNCTION_TYPE_GET_BY_NAME,
            definitions.FUNCTION_TYPE_GET_BY_PATH,
        ):
            _, _, type_function_suffix = type_function.partition("_by_")
            if self.value_description:
                description = [
                    (
                        f"Retrieves the {self.value_description:s} specified by the "
                        f"{type_function_suffix:s}."
                    )
                ]
            else:
                description = [
                    (
                        f"Retrieves the {value_name:s} specified by the "
                        f"{type_function_suffix:s}."
                    )
                ]

        elif self.function_type == definitions.FUNCTION_TYPE_COPY_FROM:

            # TODO: fix value name.
            description = [f"Copies the {type_name:s} from the {value_name:s}."]

        elif self.function_type in (
            definitions.FUNCTION_TYPE_COPY,
            definitions.FUNCTION_TYPE_GET,
        ):
            if self.value_description:
                description = [f"Retrieves the {self.value_description:s}."]
            else:
                description = [f"Retrieves the {value_name:s}."]

        elif self.function_type == definitions.FUNCTION_TYPE_IS:
            description = [f"Determines if the {type_name:s} is {value_name:s}."]

        elif self.function_type == definitions.FUNCTION_TYPE_SET:
            description = [f"Sets the {value_name:s}."]

        return description

    def GetValueNameAndPrefix(self):
        """Determines the value name and its prefix.

        Returns:
          tuple[str, str]: value name and prefix.
        """
        if self.value_name:
            value_name_prefix, _, value_name = self.value_name.partition("_")
            if value_name_prefix in ("root", "sub"):
                return value_name, value_name_prefix

        return self.value_name, None
