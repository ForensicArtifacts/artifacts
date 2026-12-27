#!/usr/bin/env python3
"""Tests for the artifact definitions validator."""

import glob
import os
import unittest

from artifacts import definitions
from artifacts import errors
from artifacts import reader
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

    def testWriteAheadLogPaths(self):
        """Tests that a -wal path is defined for every SQLite database path."""
        artifacts_reader = reader.YamlArtifactsReader()

        for artifact_definition in artifacts_reader.ReadDirectory(self._DATA_PATH):
            for source in artifact_definition.sources:
                if source.type_indicator != definitions.TYPE_INDICATOR_FILE:
                    continue

                # Only check sources that collect write-ahead logs.
                if not any(path.endswith(".sqlite-wal") for path in source.paths):
                    continue

                for path in source.paths:
                    if path.endswith(".sqlite"):
                        self.assertIn(
                            f"{path:s}-wal",
                            source.paths,
                            msg=f"in artifact definition: {artifact_definition.name:s}",
                        )

    # TODO: add tests that deliberately provide invalid definitions to see
    # if the validator works correctly.


if __name__ == "__main__":
    unittest.main()
