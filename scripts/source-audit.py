#!/usr/bin/env python3
# pylint: disable=invalid-name
"""Script to audit a libyal repository or source files for style deviations."""

import argparse
import os
import sys

from yaldevtools import source_auditor


def Main():
    """Entry point of console script.

    Returns:
      int: exit code that is provided to sys.exit().
    """
    argument_parser = argparse.ArgumentParser(
        description=(
            "Audits libyal repositories and source files against the libyal "
            "code style guide."
        )
    )
    argument_parser.add_argument(
        "--project",
        dest="library_name",
        action="store",
        metavar="NAME",
        default=None,
        help="library name (e.g. libfdata); inferred automatically if omitted.",
    )
    argument_parser.add_argument(
        "--category",
        dest="categories",
        action="append",
        metavar="CATEGORY",
        default=None,
        help="filter output to one or more finding categories.",
    )
    argument_parser.add_argument(
        "paths",
        nargs="*",
        metavar="PATH",
        default=["."],
        help="repository directory or source file paths to audit.",
    )
    options = argument_parser.parse_args()

    auditor = source_auditor.SourceAuditor(library_name=options.library_name)
    findings = []

    for path in options.paths:
        if not os.path.exists(path):
            print(f"No such file or directory: {path:s}")
            return 1

        if os.path.isdir(path):
            findings.extend(auditor.AuditRepository(path))
        else:
            findings.extend(
                auditor.AuditFile(
                    path,
                    relative_path=path,
                    library_name=options.library_name or "",
                )
            )

    if options.categories:
        allowed = set(options.categories)
        findings = [finding for finding in findings if finding.category in allowed]

    for finding in findings:
        print(finding.Format())

    print(f"Total findings: {len(findings):d}")

    if findings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(Main())
