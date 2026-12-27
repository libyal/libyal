"""The libyal source code auditor classes."""

import os
import re
import subprocess


class AuditFinding:
    """Source code audit finding.

    Attributes:
      category (str): finding category identifier.
      line_number (int): 1-based line number where the finding occurred.
      message (str): human-readable description of the finding.
      path (str): path of the audited file.
    """

    def __init__(self, path, line_number, category, message):
        """Initializes an audit finding.

        Args:
          path (str): path of the audited file.
          line_number (int): 1-based line number.
          category (str): finding category identifier.
          message (str): human-readable description of the finding.
        """
        super().__init__()
        self.category = category
        self.line_number = line_number
        self.message = message
        self.path = path

    def __str__(self):
        """Returns a formatted string representation of the finding.

        Returns:
          str: formatted finding string.
        """
        return self.Format()

    def AsTuple(self):
        """Returns the finding as a tuple.

        Returns:
          tuple[str, int, str, str]: path, line number, category, and message.
        """
        return (self.path, self.line_number, self.category, self.message)

    def Format(self):
        """Formats the finding for display.

        Returns:
          str: formatted finding string.
        """
        return (
            f"{self.path:s}:{self.line_number:d} "
            f"[{self.category:s}]: {self.message:s}"
        )


def _StripCommentsAndStrings(line, in_block_comment):
    """Strips C string literals and block comments from a single line.

    Args:
      line (str): source code line without line ending.
      in_block_comment (bool): True if already inside a block comment.

    Returns:
      tuple[str, bool, bool]: code with strings/comments removed, updated
          block-comment state, and True if a C++ // comment was found.
    """
    cleaned = []
    index = 0
    length = len(line)
    in_string = None
    found_cpp_comment = False

    while index < length:
        character = line[index]
        if in_block_comment:
            if character == "*" and index + 1 < length and line[index + 1] == "/":
                in_block_comment = False
                index += 2
                cleaned.append(" ")
                continue
            index += 1
            continue

        if in_string:
            if character == "\\" and index + 1 < length:
                index += 2
                continue
            if character == in_string:
                in_string = None
            index += 1
            continue

        if character in ('"', "'"):
            in_string = character
            cleaned.append('""' if character == '"' else "''")
            index += 1
            continue

        if character == "/" and index + 1 < length:
            next_char = line[index + 1]
            if next_char == "*":
                in_block_comment = True
                index += 2
                continue
            if next_char == "/":
                found_cpp_comment = True
                break

        cleaned.append(character)
        index += 1

    return "".join(cleaned), in_block_comment, found_cpp_comment


class SourceAuditor:
    """Audits libyal repositories and files against the libyal style guide."""

    _CONTROL_KEYWORDS = ("if", "while", "for", "switch")
    _CALL_KEYWORDS = ("if", "for", "while", "switch", "return", "sizeof", "defined")
    _RAW_STDLIB_FUNCTIONS = (
        "malloc",
        "calloc",
        "realloc",
        "free",
        "memset",
        "memcpy",
        "memmove",
        "memcmp",
        "strlen",
        "strcmp",
        "strncmp",
        "strcpy",
        "strncpy",
    )
    _BINARY_EXTENSIONS = (".vcproj", ".sln", ".png", ".bin", ".ico", ".gz", ".tar")
    _CRLF_ALLOWED_EXTENSIONS = (".rc", ".rc.in", ".ps1", ".bat", ".vcproj", ".sln")
    _C_EXTENSIONS = (".c", ".h", ".h.in", ".cc")

    _CAST_TYPE_PATTERN = (
        r"(?:const\s+)?(?:unsigned\s+)?(?:char|int|void|size_t|ssize_t|"
        r"uint\d+_t|int\d+_t|size64_t|off64_t|intptr_t|\w+_t)(?:\s*\*+)?"
    )

    def __init__(self, library_name=None):
        """Initializes a source auditor.

        Args:
          library_name (Optional[str]): library name such as "libfdata".
              When omitted, it is inferred from the repository layout.
        """
        super().__init__()
        self._library_name = library_name

    def _DetectLibraryName(self, root_path, relative_paths):
        """Detects the libyal library name for a repository.

        Args:
          root_path (str): root directory path.
          relative_paths (list[str]): tracked relative file paths.

        Returns:
          str: detected library name (for example "libfdata") or empty string.
        """
        if self._library_name:
            return self._library_name

        for relative_path in relative_paths:
            match = re.match(r"^include/(lib[a-z0-9_]+)\.h\.in$", relative_path)
            if match:
                return match.group(1)

        base_name = os.path.basename(os.path.abspath(root_path))
        if base_name.startswith("lib"):
            return base_name

        return ""

    def _GetTrackedFiles(self, root_path):
        """Lists tracked files in a git repository, or walks the directory.

        Args:
          root_path (str): repository or directory path.

        Returns:
          list[str]: sorted relative file paths.
        """
        try:
            output = subprocess.check_output(
                ["git", "-C", root_path, "ls-files"],
                stderr=subprocess.DEVNULL,
                text=True,
            )
            return sorted(line.strip() for line in output.splitlines() if line.strip())
        except (OSError, subprocess.CalledProcessError):
            pass

        collected = []
        for current_root, directories, filenames in os.walk(root_path):
            directories[:] = sorted(
                directory for directory in directories if not directory.startswith(".")
            )
            for filename in sorted(filenames):
                full_path = os.path.join(current_root, filename)
                collected.append(os.path.relpath(full_path, root_path))
        return sorted(collected)

    def _CheckCommonTextRules(self, path, raw_bytes, raw_lines):
        """Checks EOF newline, CRLF, and trailing whitespace.

        Args:
          path (str): file path used in findings.
          raw_bytes (bytes): raw file bytes.
          raw_lines (list[str]): file lines preserving line endings.

        Returns:
          list[AuditFinding]: findings for the file.
        """
        findings = []
        if raw_bytes and not raw_bytes.endswith(b"\n"):
            findings.append(
                AuditFinding(
                    path, len(raw_lines), "eof-newline", "Missing trailing newline"
                )
            )

        allow_crlf = path.endswith(self._CRLF_ALLOWED_EXTENSIONS)
        for line_number, raw_line in enumerate(raw_lines, start=1):
            if not allow_crlf and raw_line.endswith("\r\n"):
                findings.append(
                    AuditFinding(path, line_number, "crlf", "CRLF line ending found")
                )
            line = raw_line.rstrip("\r\n")
            if line != line.rstrip(" \t"):
                findings.append(
                    AuditFinding(
                        path, line_number, "trailing-ws", "Trailing whitespace"
                    )
                )
        return findings

    def _CheckLicenseAndGuards(self, path, text, lines, library_name):
        """Checks license headers, include guards, and direct dependency includes.

        Args:
          path (str): relative file path.
          text (str): full file content.
          lines (list[str]): file lines without line endings.
          library_name (str): library name (for example "libfdata").

        Returns:
          list[AuditFinding]: findings for the file.
        """
        findings = []
        if lines and not lines[0].startswith("/*"):
            findings.append(
                AuditFinding(
                    path, 1, "license", "File does not start with /* license header"
                )
            )
        if "http://www.gnu.org/licenses/" in text:
            findings.append(
                AuditFinding(
                    path,
                    1,
                    "license",
                    "Uses http:// instead of https:// in license header",
                )
            )
        if "Refer to AUTHORS for acknowledgements." not in text:
            findings.append(
                AuditFinding(
                    path,
                    1,
                    "license",
                    "Missing 'Refer to AUTHORS for acknowledgements.'",
                )
            )

        is_header = path.endswith((".h", ".h.in"))
        if is_header:
            findings.extend(self._CheckHeaderGuard(path, text, lines, library_name))

        wrapper_pattern = (
            r"(?:lib[a-z0-9_]+|[a-z0-9_]+_(?:test|tools)|"
            r"py[a-z0-9_]+)_lib[a-z0-9_]+\.h$"
        )
        is_wrapper = bool(re.search(wrapper_pattern, path))
        dep_include_pattern = (
            r"^#include\s+<(lib(?:cerror|cdata|cnotify|cthreads|fcache|bfio)[^>]*)>"
        )
        if not is_wrapper and not path.startswith(("common/", "include/")):
            for line_number, line in enumerate(lines, start=1):
                match = re.match(dep_include_pattern, line)
                if match:
                    findings.append(
                        AuditFinding(
                            path,
                            line_number,
                            "direct-dep-include",
                            f"Direct dependency include <{match.group(1):s}>",
                        )
                    )
        return findings

    def _CheckHeaderGuard(self, path, text, lines, library_name):
        """Checks include guard presence, naming, and closing comment.

        Args:
          path (str): relative header path.
          text (str): full file content.
          lines (list[str]): file lines without line endings.
          library_name (str): library name (for example "libfdata").

        Returns:
          list[AuditFinding]: findings for the header file.
        """
        findings = []
        guards = re.findall(r"^#if !defined\(\s*(\w+)\s*\)", text, re.MULTILINE)
        if not guards:
            findings.append(
                AuditFinding(path, 1, "guard", "No #if !defined(...) include guard")
            )
            return findings

        guard = guards[0]
        non_empty = [line.strip() for line in lines if line.strip()]
        expected_end = f"#endif /* !defined( {guard:s} ) */"
        if non_empty and non_empty[-1] != expected_end:
            findings.append(
                AuditFinding(
                    path,
                    len(lines),
                    "guard",
                    f"Closing guard mismatch: {non_empty[-1]!r} != {expected_end!r}",
                )
            )

        if library_name and not path.startswith("common/"):
            findings.extend(self._CheckGuardNaming(path, guard, library_name))
        return findings

    def _CheckGuardNaming(self, path, guard, library_name):
        """Validates include guard macro naming against Section 2.2 conventions.

        Args:
          path (str): relative header path.
          guard (str): guard macro name.
          library_name (str): library name (for example "libfdata").

        Returns:
          list[AuditFinding]: findings for guard naming.
        """
        upper_lib = library_name.upper()
        short_name = (
            library_name[3:] if library_name.startswith("lib") else library_name
        )
        short_upper = short_name.upper()
        base_name = os.path.basename(path)
        stem = re.sub(r"\.h(?:\.in)?$", "", base_name).upper()

        expected = None
        if path == f"include/{library_name:s}.h.in":
            expected = (f"_{upper_lib:s}_H",)
        elif path.startswith(f"include/{library_name:s}/"):
            expected = (f"_{upper_lib:s}_{stem:s}_H",)
        elif path.startswith(f"{library_name:s}/{library_name:s}_"):
            module = stem[len(upper_lib) + 1 :]
            expected = (
                f"_{upper_lib:s}_{module:s}_H",
                f"_{upper_lib:s}_INTERNAL_{module:s}_H",
            )
        elif path.startswith(f"tests/{short_name:s}_test_"):
            module = stem[len(short_upper) + 6 :]
            expected = (f"_{short_upper:s}_TEST_{module:s}_H",)

        if expected and guard not in expected:
            return [
                AuditFinding(
                    path,
                    1,
                    "guard-name",
                    f"Include guard {guard:s} not in {expected!r}",
                )
            ]
        return []

    def _CheckIncludeOrder(self, path, lines):
        """Checks #include grouping and alphabetical sorting.

        Args:
          path (str): relative file path.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: findings for include ordering.
        """
        findings = []
        includes = [
            (idx, line.strip())
            for idx, line in enumerate(lines, start=1)
            if line.strip().startswith("#include ")
        ]
        if (
            includes
            and not path.startswith(("common/", "include/"))
            and not path.endswith(".cc")
            and includes[0][1] != "#include <common.h>"
        ):
            findings.append(
                AuditFinding(
                    path,
                    includes[0][0],
                    "include-order",
                    f"First include is {includes[0][1]:s}, "
                    "expected #include <common.h>",
                )
            )

        local_block = []
        sys_block = []
        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            local_match = re.match(r'^#include\s+"([^"]+)"', stripped)
            sys_match = re.match(r"^#include\s+<([^>]+)>", stripped)
            if local_match:
                local_block.append((idx, local_match.group(1)))
            else:
                findings.extend(self._ValidateIncludeBlock(path, local_block, False))
                local_block = []
            if sys_match:
                sys_block.append((idx, sys_match.group(1)))
            else:
                findings.extend(self._ValidateIncludeBlock(path, sys_block, True))
                sys_block = []

        findings.extend(self._ValidateIncludeBlock(path, local_block, False))
        findings.extend(self._ValidateIncludeBlock(path, sys_block, True))
        return findings

    def _ValidateIncludeBlock(self, path, block, is_system):
        """Validates alphabetical sorting within a contiguous #include block.

        Args:
          path (str): relative file path.
          block (list[tuple[int, str]]): line numbers and included filenames.
          is_system (bool): True for angle-bracket includes.

        Returns:
          list[AuditFinding]: findings for the block.
        """
        if len(block) <= 1:
            return []

        names = [name for _, name in block]
        if is_system:
            if names[0] == "common.h":
                check_names = names[1:]
            elif all(name.startswith("lib") for name in names):
                check_names = names
            else:
                return []
        else:
            check_names = names

        if check_names != sorted(check_names):
            return [
                AuditFinding(
                    path,
                    block[0][0],
                    "include-order",
                    f"Unsorted #include group: {names!r}",
                )
            ]
        return []

    def _CheckPreprocessorAndEndif(self, path, lines):
        """Checks #if/#endif comments, blank lines, and preprocessor spacing.

        Args:
          path (str): relative file path.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: findings for preprocessor directives.
        """
        findings = []
        is_common = path.startswith("common/")
        is_header = path.endswith((".h", ".h.in"))
        if_stack = []

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            if re.match(r"^#\s*(ifdef|ifndef)\b", stripped):
                findings.append(
                    AuditFinding(
                        path,
                        idx,
                        "preproc-ifdef",
                        f"Use #if defined() / #if !defined(): {stripped:s}",
                    )
                )
            if re.match(r"^#\s*pragma\s+once\b", stripped):
                findings.append(
                    AuditFinding(
                        path, idx, "pragma-once", "Use include guards, not #pragma once"
                    )
                )
            if re.match(r"^#(?:el)?if\(", stripped):
                findings.append(
                    AuditFinding(
                        path,
                        idx,
                        "preproc-if-space",
                        f"Missing space in #if (: {stripped:s}",
                    )
                )
            for match in re.finditer(r"defined\(([^)]+)\)", stripped):
                inner = match.group(1)
                if not (inner.startswith(" ") and inner.endswith(" ")):
                    findings.append(
                        AuditFinding(
                            path,
                            idx,
                            "defined-space",
                            f"Missing spaces inside {match.group(0):s}",
                        )
                    )

            if re.match(r"^#\s*if\b", stripped):
                if_stack.append((idx, stripped))
            elif re.match(r"^#\s*endif\b", stripped):
                findings.extend(
                    self._CheckEndifLine(
                        path, idx, stripped, lines, if_stack, is_common, is_header
                    )
                )
        return findings

    def _CheckEndifLine(
        self, path, line_number, stripped, lines, if_stack, is_common, is_header
    ):
        """Checks a single #endif directive against Section 5 rules.

        Args:
          path (str): relative file path.
          line_number (int): 1-based line number.
          stripped (str): stripped #endif line.
          lines (list[str]): all file lines.
          if_stack (list[tuple[int, str]]): stack of open #if directives.
          is_common (bool): True if file is under common/.
          is_header (bool): True if file is a header.

        Returns:
          list[AuditFinding]: findings for the #endif line.
        """
        findings = []
        has_comment = "/*" in stripped

        if has_comment and not is_common and line_number < len(lines):
            next_line = lines[line_number].strip()
            if next_line and not next_line.startswith(
                ("}", "#endif", "#else", "#elif")
            ):
                findings.append(
                    AuditFinding(
                        path,
                        line_number,
                        "endif-blank-line",
                        "Commented #endif not followed by blank line "
                        f"(next: {next_line[:40]:s})",
                    )
                )

        if not if_stack:
            return findings

        start_line, start_cond = if_stack.pop()
        is_include_guard = is_header and not if_stack and start_line <= 35
        if is_common or is_include_guard:
            return findings

        enclosing_depth = len(if_stack)
        if is_header and if_stack and if_stack[0][0] <= 35:
            enclosing_depth -= 1

        span = line_number - start_line
        if span <= 5 and has_comment and enclosing_depth == 0:
            findings.append(
                AuditFinding(
                    path,
                    line_number,
                    "endif-short-comment",
                    f"Short #if ({span:d} lines, L{start_line:d}) has commented #endif",
                )
            )
        elif span >= 20 and not has_comment:
            findings.append(
                AuditFinding(
                    path,
                    line_number,
                    "endif-long-nocomment",
                    f"Long #if ({span:d} lines, L{start_line:d}: {start_cond:s}) "
                    "lacks #endif comment",
                )
            )
        return findings

    def _CheckLineSyntaxAndSpacing(self, path, lines):
        """Checks C89 comments, braces, spacing, stdlib calls, and loops.

        Args:
          path (str): relative file path.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: findings for the file.
        """
        findings = []
        is_common = path.startswith("common/")
        is_test_macros = path.endswith("_test_macros.h")
        is_test_memory = path.endswith("_test_memory.c")
        in_block_comment = False

        for idx, line in enumerate(lines, start=1):
            stripped = line.strip()
            code, in_block_comment, found_cpp = _StripCommentsAndStrings(
                line, in_block_comment
            )
            code_stripped = code.strip()

            if found_cpp:
                findings.append(
                    AuditFinding(
                        path, idx, "cpp-comment", f"C++ // comment: {stripped[:60]:s}"
                    )
                )

            if (
                not in_block_comment
                and not is_common
                and stripped.startswith("/*")
                and stripped.endswith("*/")
                and "LCOV_EXCL" not in stripped
                and "/* Sentinel */" not in stripped
                and "/* extern */" not in stripped
                and "/* parameter */" not in stripped
            ):
                findings.append(
                    AuditFinding(
                        path,
                        idx,
                        "single-line-comment",
                        f"Single-line /* ... */ comment: {stripped[:60]:s}",
                    )
                )

            if not code_stripped or code_stripped.startswith("#"):
                continue

            findings.extend(
                self._CheckCodeLineSpacing(
                    path, idx, line, code, is_common, is_test_macros
                )
            )
            if not is_common and not is_test_macros:
                findings.extend(
                    self._CheckControlFlowLine(path, idx, line, code, lines)
                )
            if not is_common and not is_test_memory:
                findings.extend(self._CheckPortableCodeLine(path, idx, line, code))

        return findings

    def _CheckCodeLineSpacing(self, path, idx, line, code, is_common, is_test_macros):
        """Checks keyword, return, sizeof, bracket, cast, and pointer spacing.

        Args:
          path (str): relative file path.
          idx (int): 1-based line number.
          line (str): raw source line.
          code (str): line with strings and comments stripped.
          is_common (bool): True if file is under common/.
          is_test_macros (bool): True if file is a test macros header.

        Returns:
          list[AuditFinding]: spacing findings for the line.
        """
        findings = []
        stripped = line.strip()

        for keyword in self._CONTROL_KEYWORDS:
            if re.search(rf"\b{keyword:s}\s+\(", code):
                findings.append(
                    AuditFinding(
                        path, idx, "kw-space", f"Space before ( in {keyword:s}"
                    )
                )
            if re.search(rf"\b{keyword:s}\([^\s)]", code):
                findings.append(
                    AuditFinding(
                        path, idx, "kw-inner-space", f"Missing space after {keyword:s}("
                    )
                )

        if re.search(r"\breturn\s+[^;\s(]", code):
            findings.append(
                AuditFinding(
                    path, idx, "return-parens", f"return without (): {stripped:s}"
                )
            )
        if re.search(r"\breturn\s+\(", code):
            findings.append(
                AuditFinding(
                    path, idx, "return-space", f"Space before return(: {stripped:s}"
                )
            )
        if re.search(r"\breturn\([^\s)]", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "return-inner-space",
                    f"Missing space after return(: {stripped:s}",
                )
            )
        if re.search(r"\bsizeof\s+\(", code) or re.search(r"\bsizeof\([^\s]", code):
            findings.append(
                AuditFinding(
                    path, idx, "sizeof-space", f"Bad sizeof spacing: {stripped:s}"
                )
            )

        if not is_common:
            findings.extend(
                self._CheckExtendedSpacing(path, idx, line, code, is_test_macros)
            )
        return findings

    def _CheckExtendedSpacing(self, path, idx, line, code, is_test_macros):
        """Checks brackets, casts, address-of, pointers, and empty parens.

        Args:
          path (str): relative file path.
          idx (int): 1-based line number.
          line (str): raw source line.
          code (str): line with strings and comments stripped.
          is_test_macros (bool): True if file is a test macros header.

        Returns:
          list[AuditFinding]: extended spacing findings.
        """
        findings = []
        stripped = line.strip()

        for match in re.finditer(r"\[([^\[\]]+)\]", code):
            inner = match.group(1)
            if not (inner.startswith(" ") and inner.endswith(" ")):
                findings.append(
                    AuditFinding(
                        path,
                        idx,
                        "bracket-space",
                        f"Missing spaces inside {match.group(0):s}",
                    )
                )

        if re.search(rf"\b{self._CAST_TYPE_PATTERN:s}\*\s+[a-zA-Z_]", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "ptr-style",
                    f"Pointer '*' attached to type: {stripped:s}",
                )
            )
        if "sizeof(" not in code and re.search(
            rf"\(\s+{self._CAST_TYPE_PATTERN:s}\s+\)", code
        ):
            findings.append(
                AuditFinding(
                    path, idx, "cast-space", f"Spaces inside cast parens: {stripped:s}"
                )
            )
        if re.search(rf"\({self._CAST_TYPE_PATTERN:s}\)[a-zA-Z_0-9(&]", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "cast-no-space",
                    f"Missing space after cast: {stripped:s}",
                )
            )
        if re.search(r"(?<!&)&\s*[a-zA-Z_]\w*(?:->|\.)[a-zA-Z_]\w*", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "addr-member",
                    f"Address of member without (): {stripped:s}",
                )
            )
        if re.search(r"(?<!&)&\s*[a-zA-Z_]\w*\[", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "addr-elem",
                    f"Address of array element without (): {stripped:s}",
                )
            )
        if re.search(r"&\(\s*[a-zA-Z_]\w*\s*\)", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "addr-plain",
                    f"Address of plain var with (): {stripped:s}",
                )
            )
        if re.search(r"\b[a-zA-Z_]\w*\(\s+\)", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "empty-parens",
                    f"Space inside empty parens: {stripped:s}",
                )
            )
        if re.match(r"^ +\t", line):
            findings.append(
                AuditFinding(path, idx, "space-then-tab", "Tab after leading spaces")
            )
        if not is_test_macros and re.search(r"(\&\&|\|\|)\s*$", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "op-eol",
                    f"Logical operator at end of line: {stripped:s}",
                )
            )
        return findings

    def _CheckControlFlowLine(self, path, idx, line, code, lines):
        """Checks Allman braces, else-while, single-line for, and bare blocks.

        Args:
          path (str): relative file path.
          idx (int): 1-based line number.
          line (str): raw source line.
          code (str): line with strings and comments stripped.
          lines (list[str]): all file lines.

        Returns:
          list[AuditFinding]: control-flow findings.
        """
        findings = []
        stripped = line.strip()

        if (
            re.search(r"\b(if|else|for|while|switch|do|struct|enum|union)\b.*\{", code)
            and not re.search(r"typedef\s+struct\s+\w+\s*\{\}", code)
            and 'extern ""' not in code
        ):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "allman-brace",
                    f"Opening brace on same line: {stripped:s}",
                )
            )
        if re.search(r"\}\s*else\b", code):
            findings.append(
                AuditFinding(
                    path, idx, "allman-else", f"}} else on same line: {stripped:s}"
                )
            )
        if re.match(r"^\t+else\s+(while|for|switch|do)\b", code):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "else-ctrl",
                    f"else followed by control stmt: {stripped:s}",
                )
            )
        if re.search(r"\bfor\([^;]*;[^;]*;[^)]*\)", code):
            findings.append(
                AuditFinding(
                    path, idx, "single-line-for", f"Single-line for loop: {stripped:s}"
                )
            )

        if path.endswith(".c") and re.match(r"^\t+\{$", line):
            prev_idx = idx - 2
            while prev_idx >= 0:
                prev = lines[prev_idx].strip()
                if not prev or prev.startswith(("/*", "*", "#")):
                    prev_idx -= 1
                    continue
                if not (
                    prev.endswith((")", ":"))
                    or prev in ("else", "do")
                    or prev.startswith(("struct ", "enum ", "union "))
                ):
                    findings.append(
                        AuditFinding(
                            path,
                            idx,
                            "bare-block",
                            f"Bare nested '{{' block after line {prev_idx + 1:d}",
                        )
                    )
                break

        return findings

    def _CheckPortableCodeLine(self, path, idx, line, code):
        """Checks raw stdlib calls, printf specifiers, and packed attributes.

        Args:
          path (str): relative file path.
          idx (int): 1-based line number.
          line (str): raw source line.
          code (str): line with strings and comments stripped.

        Returns:
          list[AuditFinding]: portability findings.
        """
        findings = []
        stripped = line.strip()

        for function_name in self._RAW_STDLIB_FUNCTIONS:
            if re.search(rf"\b{function_name:s}\s*\(", code):
                findings.append(
                    AuditFinding(
                        path, idx, "raw-stdlib", f"Raw stdlib call {function_name:s}()"
                    )
                )
        if re.search(r'"[^"]*%(zu|zd|zi|zx|lld|llu|llx|ls)', line):
            findings.append(
                AuditFinding(
                    path,
                    idx,
                    "raw-printf-fmt",
                    f"Non-portable printf format: {stripped:s}",
                )
            )
        if ("__attribute__" in code and "packed" in code) or (
            "#pragma" in code and "pack" in code
        ):
            findings.append(
                AuditFinding(
                    path, idx, "packed", f"Packed struct attribute: {stripped:s}"
                )
            )
        return findings

    def _CheckCallAndLoopAlignment(self, path, lines):
        """Checks multiline call argument alignment and for-loop alignment.

        Args:
          path (str): relative file path.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: alignment findings.
        """
        findings = []
        for idx, line in enumerate(lines, start=1):
            for_match = re.match(r"^(\t+)for\(\s+.+;\s*$", line)
            if for_match:
                tabs = for_match.group(1)
                for offset in (1, 2):
                    target = idx - 1 + offset
                    if target < len(lines):
                        fl = lines[target]
                        if not fl.startswith(tabs + "     ") or (
                            len(fl) > len(tabs) + 5 and fl[len(tabs) + 5] == " "
                        ):
                            findings.append(
                                AuditFinding(
                                    path,
                                    idx + offset,
                                    "for-align",
                                    f"Expected {len(tabs):d} tabs + 5 spaces in for()",
                                )
                            )

            call_match = re.match(
                r"^(\t+)(.*?)((?:[a-zA-Z_]\w*->)*[a-zA-Z_]\w*)\($", line
            )
            if call_match:
                findings.extend(
                    self._CheckMultilineCallArgs(path, idx, call_match, lines)
                )
        return findings

    def _CheckMultilineCallArgs(self, path, idx, call_match, lines):
        """Validates indentation and alignment of multiline call arguments.

        Args:
          path (str): relative file path.
          idx (int): 1-based line number of call opening line.
          call_match (re.Match): regex match for the call line.
          lines (list[str]): all file lines.

        Returns:
          list[AuditFinding]: call alignment findings.
        """
        tabs, before, fn_expr = call_match.groups()
        if (
            fn_expr in self._CALL_KEYWORDS
            or fn_expr.isupper()
            or "_TEST_" in fn_expr
            or before.strip().startswith(("#", "/*", "*"))
            or "(*" in before
        ):
            return []

        expected_spaces = len(before) + 1
        findings = []
        depth = 1
        line_index = idx

        while line_index < len(lines) and depth > 0:
            arg_line = lines[line_index]
            stripped = arg_line.strip()
            if stripped and not stripped.startswith("#"):
                if depth == 1:
                    if not arg_line.startswith(tabs):
                        findings.append(
                            AuditFinding(
                                path,
                                line_index + 1,
                                "call-indent",
                                f"Wrong tab indentation in {fn_expr:s}()",
                            )
                        )
                    else:
                        rest = arg_line[len(tabs) :]
                        if rest.startswith("\t"):
                            findings.append(
                                AuditFinding(
                                    path,
                                    line_index + 1,
                                    "call-tab",
                                    f"Tab used for alignment in {fn_expr:s}()",
                                )
                            )
                        elif lines[line_index - 1].strip().endswith(("(", ",")):
                            spaces = len(rest) - len(rest.lstrip(" "))
                            if spaces != expected_spaces:
                                findings.append(
                                    AuditFinding(
                                        path,
                                        line_index + 1,
                                        "call-align",
                                        f"In {fn_expr:s}(): got {spaces:d} spaces, "
                                        f"expected {expected_spaces:d}",
                                    )
                                )
            no_str = re.sub(r'"(?:\\.|[^"\\])*"', '""', arg_line)
            no_str = re.sub(r"'(?:\\.|[^'\\])*'", "''", no_str)
            depth += no_str.count("(") - no_str.count(")")
            line_index += 1

        return findings

    def _CheckDeclarations(self, path, lines):
        """Checks C89 declaration placement, ordering, initialization, and '='
        alignment.

        Args:
          path (str): relative file path.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: declaration findings.
        """
        findings = []
        in_function = False
        in_decl_zone = False
        in_conditional = False
        func_line = 0
        eq_entries = []
        saw_scalar = False
        saw_non_array = False

        for idx, line in enumerate(lines, start=1):
            if line == "{":
                in_function = True
                in_decl_zone = True
                in_conditional = False
                func_line = idx
                eq_entries = []
                saw_scalar = False
                saw_non_array = False
                continue
            if line == "}":
                findings.extend(self._CheckEqAlignment(path, func_line, eq_entries))
                in_function = False
                in_decl_zone = False
                in_conditional = False
                eq_entries = []
                continue
            if not in_function:
                continue

            stripped = line.strip()
            if in_decl_zone:
                if not stripped or stripped.startswith(("/*", "*")):
                    continue
                if stripped.startswith("#"):
                    if stripped.startswith("#if"):
                        in_conditional = True
                    continue
                decl_kind = self._ClassifyDeclLine(line, stripped)
                if decl_kind == "array":
                    if saw_non_array and not in_conditional:
                        findings.append(
                            AuditFinding(
                                path,
                                idx,
                                "decl-order",
                                f"Array declaration after non-array: {stripped:s}",
                            )
                        )
                    continue
                if decl_kind == "uninit":
                    findings.append(
                        AuditFinding(
                            path,
                            idx,
                            "uninit-var",
                            f"Uninitialized local variable: {stripped:s}",
                        )
                    )
                    continue
                if decl_kind == "init":
                    lhs = line.split("=", 1)[0]
                    eq_entries.append((idx, len(lhs.expandtabs(8))))
                    saw_non_array = True
                    if "*" in lhs:
                        if saw_scalar and not in_conditional:
                            findings.append(
                                AuditFinding(
                                    path,
                                    idx,
                                    "decl-order",
                                    f"Pointer declaration after scalar: {stripped:s}",
                                )
                            )
                    else:
                        saw_scalar = True
                    continue

                findings.extend(self._CheckEqAlignment(path, func_line, eq_entries))
                in_decl_zone = False
                eq_entries = []
            elif re.match(
                r"^\t+(?:const\s+)?(?:unsigned\s+)?(?:int|uint\d+_t|int\d+_t|"
                r"size_t|ssize_t|size64_t|off64_t|lib\w+_t)\s+\*?\w+\s*[=;]",
                line,
            ):
                findings.append(
                    AuditFinding(
                        path,
                        idx,
                        "c99-decl",
                        f"Mid-function declaration: {stripped:s}",
                    )
                )

        return findings

    def _ClassifyDeclLine(self, line, stripped):
        """Classifies a single-tab line inside a function declaration zone.

        Args:
          line (str): raw source line.
          stripped (str): stripped source line.

        Returns:
          str: one of "array", "init", "uninit", or "code".
        """
        if not (
            line.startswith("\t")
            and not line.startswith("\t\t")
            and stripped.endswith(";")
        ):
            return "code"
        if "=" not in line:
            if "[" in line or "va_list" in line:
                return "array"
            if (
                "UNREFERENCED_PARAMETER" not in line
                and not re.match(r"^\t(?:return|goto|break|continue)\b", line)
                and re.match(
                    r"^\t(?:static\s+)?(?:const\s+)?(?:unsigned\s+)?(?:signed\s+)?"
                    r"(?:int|char|uint\d+_t|int\d+_t|size_t|ssize_t|size64_t|"
                    r"off64_t|intptr_t|lib\w+_t|wchar_t|system_\w+)\s*\*?\s+\w+\s*;$",
                    line,
                )
            ):
                return "uninit"
            return "code"

        lhs = line.split("=", 1)[0]
        if "->" in lhs or "." in lhs or "[" in lhs:
            return "code"
        tokens = lhs.strip().split()
        if len(tokens) >= 2 and tokens[0] not in ("return", "goto"):
            return "init"
        return "code"

    def _CheckEqAlignment(self, path, func_line, eq_entries):
        """Checks that '=' signs in a declaration block share a single column.

        Args:
          path (str): relative file path.
          func_line (int): 1-based line of enclosing function opening brace.
          eq_entries (list[tuple[int, int]]): line numbers and '=' columns.

        Returns:
          list[AuditFinding]: alignment findings.
        """
        if len(eq_entries) <= 1:
            return []
        columns = sorted({column for _, column in eq_entries})
        if len(columns) > 1:
            return [
                AuditFinding(
                    path,
                    eq_entries[0][0],
                    "decl-align",
                    f"Misaligned '=' in declarations (cols {columns!r}, "
                    f"func L{func_line:d})",
                )
            ]
        return []

    def _CheckMemoryAndErrors(self, path, text):
        """Checks memory macros, error messages, on_error, and unused parameters.

        Args:
          path (str): relative C source path.
          text (str): full file content.

        Returns:
          list[AuditFinding]: findings for memory and error handling.
        """
        findings = []
        for match in re.finditer(r"(?m)^\t+memory_(set|copy)\s*\(", text):
            line_number = text[: match.start()].count("\n") + 1
            findings.append(
                AuditFinding(
                    path,
                    line_number,
                    "unchecked-mem",
                    f"Unchecked memory_{match.group(1):s}() return value",
                )
            )

        for match in re.finditer(r"libcerror_error_set\s*\((.*?)\);", text, re.DOTALL):
            line_number = text[: match.start()].count("\n") + 1
            literals = re.findall(r'"([^"]*)"', match.group(1))
            if literals:
                if not literals[0].startswith("%s: "):
                    findings.append(
                        AuditFinding(
                            path,
                            line_number,
                            "error-msg",
                            f"Error message missing '%s: ' prefix: {literals[0]!r}",
                        )
                    )
                if literals[-1].endswith("\\n"):
                    findings.append(
                        AuditFinding(
                            path,
                            line_number,
                            "error-msg",
                            f"Error message has trailing newline: {literals[-1]!r}",
                        )
                    )
                elif not literals[-1].endswith("."):
                    findings.append(
                        AuditFinding(
                            path,
                            line_number,
                            "error-msg",
                            f"Error message missing trailing '.': {literals[-1]!r}",
                        )
                    )

        for match in re.finditer(r"\non_error:\n(.*?)\n\}", text, re.DOTALL):
            body = match.group(1)
            base_line = text[: match.start()].count("\n") + 1
            for err_match in re.finditer(r"\berror\s*\)", body):
                snippet = body[max(0, err_match.start() - 35) : err_match.end()]
                if "&error" not in snippet and "error_free" not in snippet:
                    line_number = base_line + body[: err_match.start()].count("\n")
                    findings.append(
                        AuditFinding(
                            path,
                            line_number,
                            "onerror-error",
                            "on_error cleanup passes 'error' instead of NULL",
                        )
                    )

        findings.extend(self._CheckFunctionBodies(path, text))
        return findings

    def _CheckFunctionBodies(self, path, text):
        """Checks function name strings, *_initialize memset handling, and unused
        params.

        Args:
          path (str): relative C source path.
          text (str): full file content.

        Returns:
          list[AuditFinding]: findings for function bodies.
        """
        findings = []
        func_pattern = re.compile(
            r"^([a-zA-Z_][\w\s\*]*?\b([a-zA-Z_]\w+)\s*\(([^;]*?)\))\s*\n\{(.*?)\n\}",
            re.MULTILINE | re.DOTALL,
        )
        for match in func_pattern.finditer(text):
            function_name = match.group(2)
            params = match.group(3)
            body = match.group(4)
            line_number = text[: match.start()].count("\n") + 1

            for fn_str in re.finditer(
                r'static\s+char\s+\*function\s*=\s*"([^"]+)"\s*;', body
            ):
                if fn_str.group(1) != function_name:
                    str_line = text[: match.start(4) + fn_str.start()].count("\n") + 1
                    findings.append(
                        AuditFinding(
                            path,
                            str_line,
                            "func-name-mismatch",
                            f"function='{fn_str.group(1):s}' != '{function_name:s}'",
                        )
                    )

            if function_name.endswith("_initialize"):
                memset_match = re.search(
                    r"if\(\s*memory_set\(.*?\n\t\}", body, re.DOTALL
                )
                if memset_match and "goto on_error;" in memset_match.group(0):
                    ms_line = (
                        text[: match.start(4) + memset_match.start()].count("\n") + 1
                    )
                    findings.append(
                        AuditFinding(
                            path,
                            ms_line,
                            "init-memset-goto",
                            f"{function_name:s}: memory_set failure uses "
                            "'goto on_error;'",
                        )
                    )

            if function_name != "DllMain":
                attr_vars = set(
                    re.findall(r"\b(\w+)\s+[A-Z0-9_]+_ATTRIBUTE_UNUSED\b", params)
                )
                unref_vars = set(
                    re.findall(
                        r"[A-Z0-9_]+_UNREFERENCED_PARAMETER\(\s*(\w+)\s*\)", body
                    )
                )
                if attr_vars != unref_vars:
                    findings.append(
                        AuditFinding(
                            path,
                            line_number,
                            "unused-param",
                            f"{function_name:s}: "
                            f"ATTRIBUTE_UNUSED={sorted(attr_vars)!r} "
                            f"vs UNREFERENCED_PARAMETER={sorted(unref_vars)!r}",
                        )
                    )

        return findings

    def _CheckEnumsAndExtern(self, path, text, lines, library_name):
        """Checks enum trailing commas, enum naming, and EXTERN macro formatting.

        Args:
          path (str): relative file path.
          text (str): full file content.
          lines (list[str]): file lines without line endings.
          library_name (str): library name (for example "libfdata").

        Returns:
          list[AuditFinding]: findings for enums and extern declarations.
        """
        findings = []
        upper_lib = library_name.upper() if library_name else ""

        for match in re.finditer(r"enum\s+(\w+)\s*\n\{(.*?)\n\};", text, re.DOTALL):
            enum_name = match.group(1)
            body_lines = [
                line.strip()
                for line in match.group(2).splitlines()
                if line.strip() and not line.strip().startswith(("/*", "*", "#"))
            ]
            line_number = text[: match.start()].count("\n") + 1
            if upper_lib and not enum_name.startswith(f"{upper_lib:s}_"):
                findings.append(
                    AuditFinding(
                        path,
                        line_number,
                        "enum-name",
                        f"Enum {enum_name:s} does not start with {upper_lib:s}_",
                    )
                )
            if body_lines and body_lines[-1].endswith(","):
                findings.append(
                    AuditFinding(
                        path,
                        line_number,
                        "enum-trailing-comma",
                        f"Enum {enum_name:s} has trailing comma on last enumerator",
                    )
                )

        if upper_lib and path.endswith((".h", ".h.in")):
            extern_macro = f"{upper_lib:s}_EXTERN"
            for idx, line in enumerate(lines, start=1):
                if extern_macro in line and not line.strip().startswith("#"):
                    if line.strip() != f"{extern_macro:s} \\" and not line.startswith(
                        f"{extern_macro:s}_VARIABLE"
                    ):
                        findings.append(
                            AuditFinding(
                                path,
                                idx,
                                "extern-format",
                                f"Unexpected {extern_macro:s} format: {line.strip():s}",
                            )
                        )
        return findings

    def _CheckMakefileAm(self, path, lines):
        """Checks Makefile.am continuation tabs and DISTCLEANFILES ordering.

        Args:
          path (str): relative Makefile.am path.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: Makefile.am findings.
        """
        findings = []
        index = 0
        while index < len(lines):
            line = lines[index]
            match = re.match(r"^(\w+)\s*=\s*(.*)", line)
            if not match:
                index += 1
                continue

            variable_name = match.group(1)
            start_line = index + 1
            items = []
            first_value = match.group(2).rstrip("\\").strip()
            if first_value:
                items.append(first_value)
            continued = line.rstrip().endswith("\\")
            index += 1

            while continued and index < len(lines):
                cont_line = lines[index]
                if cont_line and not cont_line.startswith(("\t", "#", "if ", "endif")):
                    findings.append(
                        AuditFinding(
                            path,
                            index + 1,
                            "makefile-tab",
                            f"Non-tab continuation in {variable_name:s}",
                        )
                    )
                value = cont_line.rstrip("\\").strip()
                if value and not value.startswith("#"):
                    items.append(value)
                continued = cont_line.rstrip().endswith("\\")
                index += 1

            if (
                variable_name == "DISTCLEANFILES"
                and "Makefile" in items
                and "Makefile.in" in items
                and items[-2:] != ["Makefile", "Makefile.in"]
            ):
                findings.append(
                    AuditFinding(
                        path,
                        start_line,
                        "makefile-distclean",
                        "DISTCLEANFILES does not end with Makefile, Makefile.in",
                    )
                )
        return findings

    def _CheckM4File(self, path, text, lines):
        """Checks m4/ and acinclude.m4 header and macro conventions.

        Args:
          path (str): relative file path.
          text (str): full file content.
          lines (list[str]): file lines without line endings.

        Returns:
          list[AuditFinding]: M4 findings.
        """
        findings = []
        if path.startswith("m4/") or path == "acinclude.m4":
            if "dnl Version:" not in text[:300]:
                findings.append(
                    AuditFinding(
                        path, 1, "m4-header", "Missing 'dnl Version: YYYYMMDD' header"
                    )
                )
            for idx, line in enumerate(lines, start=1):
                if line.startswith("AC_DEFUN(") and idx > 1:
                    if not lines[idx - 2].startswith("dnl"):
                        findings.append(
                            AuditFinding(
                                path,
                                idx,
                                "m4-doc",
                                "AC_DEFUN not preceded by dnl summary comment",
                            )
                        )
        return findings

    def _CheckInternalTestGuards(self, root_path, relative_paths, library_name):
        """Checks that calls to non-exported library functions in tests are guarded.

        Args:
          root_path (str): repository root path.
          relative_paths (list[str]): tracked relative paths.
          library_name (str): library name (for example "libfdata").

        Returns:
          list[AuditFinding]: findings for unguarded internal test calls.
        """
        if not library_name:
            return []

        umbrella_path = os.path.join(root_path, "include", f"{library_name:s}.h.in")
        if not os.path.exists(umbrella_path):
            return []

        with open(umbrella_path, encoding="utf8", errors="replace") as file_object:
            public_text = file_object.read()
        exported = set(re.findall(rf"\b({library_name:s}_\w+)\s*\(", public_text))

        internal_functions = set()
        decl_pattern = (
            r"^(?:int|ssize_t|off64_t|void|const char \*)\s*"
            rf"({library_name:s}_\w+)\s*\("
        )
        for rel_path in relative_paths:
            if rel_path.startswith(f"{library_name:s}/") and rel_path.endswith(".h"):
                full_path = os.path.join(root_path, rel_path)
                with open(full_path, encoding="utf8", errors="replace") as file_object:
                    header_text = file_object.read()
                for match in re.finditer(decl_pattern, header_text, re.MULTILINE):
                    if match.group(1) not in exported:
                        internal_functions.add(match.group(1))

        if not internal_functions:
            return []

        dll_macro = f"{library_name.upper():s}_DLL_IMPORT"
        findings = []
        for rel_path in relative_paths:
            if not (rel_path.startswith("tests/") and rel_path.endswith(".c")):
                continue
            full_path = os.path.join(root_path, rel_path)
            with open(full_path, encoding="utf8", errors="replace") as file_object:
                lines = file_object.read().splitlines()

            guard_stack = []
            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if re.match(r"^#\s*if\b", stripped):
                    guard_stack.append("__GNUC__" in stripped and dll_macro in stripped)
                elif re.match(r"^#\s*endif\b", stripped):
                    if guard_stack:
                        guard_stack.pop()
                elif not stripped.startswith(("#", "/*", "*")):
                    for match in re.finditer(rf"\b({library_name:s}_\w+)\s*\(", line):
                        func_name = match.group(1)
                        if func_name in internal_functions and not any(guard_stack):
                            findings.append(
                                AuditFinding(
                                    rel_path,
                                    idx,
                                    "unguarded-internal-test",
                                    "Unguarded call to internal function "
                                    f"{func_name:s}()",
                                )
                            )
        return findings

    def AuditFile(self, file_path, relative_path=None, library_name=""):
        """Audits a single file against libyal style rules.

        Args:
          file_path (str): path to the file on disk.
          relative_path (Optional[str]): relative display path; defaults to
              file_path.
          library_name (Optional[str]): library name (for example "libfdata").

        Returns:
          list[AuditFinding]: findings sorted by line number.
        """
        display_path = relative_path or file_path
        if display_path.endswith(self._BINARY_EXTENSIONS):
            return []

        with open(file_path, "rb") as file_object:
            raw_bytes = file_object.read()
        text = raw_bytes.decode("utf8", errors="replace")
        raw_lines = text.splitlines(keepends=True)
        lines = text.splitlines()

        findings = self._CheckCommonTextRules(display_path, raw_bytes, raw_lines)

        if display_path.endswith(self._C_EXTENSIONS):
            findings.extend(
                self._CheckLicenseAndGuards(display_path, text, lines, library_name)
            )
            findings.extend(self._CheckIncludeOrder(display_path, lines))
            findings.extend(self._CheckPreprocessorAndEndif(display_path, lines))
            findings.extend(self._CheckLineSyntaxAndSpacing(display_path, lines))
            if not display_path.startswith("common/"):
                findings.extend(
                    self._CheckEnumsAndExtern(display_path, text, lines, library_name)
                )
            if display_path.endswith(".c") and not display_path.startswith("common/"):
                findings.extend(self._CheckCallAndLoopAlignment(display_path, lines))
                findings.extend(self._CheckDeclarations(display_path, lines))
                findings.extend(self._CheckMemoryAndErrors(display_path, text))
        elif os.path.basename(display_path) == "Makefile.am":
            findings.extend(self._CheckMakefileAm(display_path, lines))
        elif display_path.endswith((".m4", ".ac")):
            findings.extend(self._CheckM4File(display_path, text, lines))

        return sorted(findings, key=lambda item: (item.line_number, item.category))

    def AuditRepository(self, root_path):
        """Audits all tracked files in a libyal repository.

        Args:
          root_path (str): path to the repository root directory.

        Returns:
          list[AuditFinding]: findings across the repository.
        """
        relative_paths = self._GetTrackedFiles(root_path)
        library_name = self._DetectLibraryName(root_path, relative_paths)
        findings = []

        for rel_path in relative_paths:
            full_path = os.path.join(root_path, rel_path)
            if os.path.isfile(full_path):
                findings.extend(
                    self.AuditFile(
                        full_path,
                        relative_path=rel_path,
                        library_name=library_name,
                    )
                )

        findings.extend(
            self._CheckInternalTestGuards(root_path, relative_paths, library_name)
        )
        return sorted(
            findings, key=lambda item: (item.path, item.line_number, item.category)
        )
