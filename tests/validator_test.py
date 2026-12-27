#!/usr/bin/env python3
"""Tests for the artifact definitions validator."""

import glob
import os
import unittest

from artifacts import artifact
from artifacts import errors
from artifacts import source_type
from artifacts.scripts import validator

from tests import test_lib


class ArtifactDefinitionsValidatorTest(test_lib.BaseTestCase):
    """Class to test the validator."""

    def testArtifactDefinitionsValidator(self):
        """Runs the validator over all the YAML artifact definitions files."""
        validator_object = validator.ArtifactDefinitionsValidator()

        data_files_glob = os.path.join(self._DATA_PATH, "*.yaml")
        for definitions_file in glob.glob(data_files_glob):
            result = validator_object.CheckFile(definitions_file)
            self.assertTrue(result, msg=f"in definitions file: {definitions_file:s}")

        undefined_artifacts = validator_object.GetUndefinedArtifacts()
        if undefined_artifacts:
            undefined_artifacts = ", ".join(undefined_artifacts)
            raise errors.MissingDependencyError(
                (
                    f"Artifacts group referencing undefined artifacts: "
                    f"{undefined_artifacts:s}"
                )
            )

    def testCheckSQLiteSideFilePaths(self):
        """Tests the _CheckSQLiteSideFilePaths function."""
        # pylint: disable=protected-access
        validator_object = validator.ArtifactDefinitionsValidator()
        artifact_definition = artifact.ArtifactDefinition("Test")

        # Databases with and without an extension, with all side files defined.
        paths = [
            "/a/Cookies",
            "/a/Cookies-journal",
            "/a/cookies.sqlite",
            "/a/cookies.sqlite-wal",
            "/a/entities.db",
            "/b/Cookies",
            "/b/Cookies-journal",
        ]
        source = source_type.FileSourceType(paths=paths)
        result = validator_object._CheckSQLiteSideFilePaths(
            "test.yaml", artifact_definition, source
        )
        self.assertTrue(result)

        # Side file missing for a second database with the same name, "-journal"
        # only results in a warning.
        for name, suffix, expected_result in (
            ("Cookies", "-journal", True),
            ("cookies.sqlite", "-wal", False),
            ("entities.db", "-shm", False),
        ):
            paths = [f"C:\\a\\{name}", f"C:\\a\\{name}{suffix}", f"C:\\b\\{name}"]
            source = source_type.FileSourceType(paths=paths, separator="\\")
            with self.assertLogs(level="WARNING"):
                result = validator_object._CheckSQLiteSideFilePaths(
                    "test.yaml", artifact_definition, source
                )
            self.assertEqual(result, expected_result)

        # Side file without a database.
        for path, expected_result in (
            ("/a/entities.db-journal", True),
            ("/a/entities.db-wal", False),
        ):
            source = source_type.FileSourceType(paths=[path])
            with self.assertLogs(level="WARNING"):
                result = validator_object._CheckSQLiteSideFilePaths(
                    "test.yaml", artifact_definition, source
                )
            self.assertEqual(result, expected_result)

    # TODO: add tests that deliberately provide invalid definitions to see
    # if the validator works correctly.


if __name__ == "__main__":
    unittest.main()
