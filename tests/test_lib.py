"""Shared test case."""

import contextlib
import os
import unittest


class BaseTestCase(unittest.TestCase):
    """The base test case."""

    _TEST_DATA_PATH = os.path.join(os.getcwd(), "test_data")

    # Show full diff results, part of TestCase so does not follow our naming
    # conventions.
    maxDiff = None

    @contextlib.contextmanager
    def _ChangeDirectory(self, path):
        """Temporarily changes the current working directory.

        Args:
          path (str): directory path to switch to.

        Yields:
          None: control returns to the caller while in path.
        """
        previous_directory = os.getcwd()
        os.chdir(path)
        try:
            yield
        finally:
            os.chdir(previous_directory)

    def _GetDataDirectory(self):
        """Retrieves the path of the repository data directory.

        Returns:
          str: path of the data directory.
        """
        repository_directory = os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))
        )
        return os.path.join(repository_directory, "data")

    def _GetTestFilePath(self, path_segments):
        """Retrieves the path of a test file in the test data directory.

        Args:
          path_segments (list[str]): path segments inside the test data directory.

        Returns:
          str: path of the test file.
        """
        # Note that we need to pass the individual path segments to os.path.join
        # and not a list.
        return os.path.join(self._TEST_DATA_PATH, *path_segments)

    def _SkipIfPathNotExists(self, path):
        """Skips the test if the path does not exist.

        Args:
          path (str): path of a test file.

        Raises:
          SkipTest: if the path does not exist and the test should be skipped.
        """
        if not os.path.exists(path):
            filename = os.path.basename(path)
            raise unittest.SkipTest(f"missing test file: {filename:s}")
