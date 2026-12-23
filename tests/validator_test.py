#!/usr/bin/env python3
"""Tests for the artifact definitions validator."""

import glob
import os
import tempfile
import unittest

from artifacts import errors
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

    # TODO: add tests that deliberately provide invalid definitions to see
    # if the validator works correctly.

    def testCheckGlobstarDepth(self):
        """Tests optional validation of globstars missing a recursion depth."""
        bare_yaml = (
            "name: TestBareGlobstar\n"
            "doc: Test fixture.\n"
            "sources:\n"
            "- type: FILE\n"
            "  attributes:\n"
            "    paths: ['/tmp/example/**']\n"
            "supported_os: [Linux]\n"
        )
        bounded_yaml = bare_yaml.replace(
            "TestBareGlobstar", "TestBoundedGlobstar"
        ).replace("/**", "/**10")
        with tempfile.TemporaryDirectory() as tmp_dir:
            bare_path = os.path.join(tmp_dir, "bare.yaml")
            bounded_path = os.path.join(tmp_dir, "bounded.yaml")
            with open(bare_path, "w", encoding="utf-8") as fh:
                fh.write(bare_yaml)
            with open(bounded_path, "w", encoding="utf-8") as fh:
                fh.write(bounded_yaml)

            default_validator = validator.ArtifactDefinitionsValidator()
            self.assertTrue(default_validator.CheckFile(bare_path))

            strict_validator = validator.ArtifactDefinitionsValidator(
                check_globstar_depth=True
            )
            self.assertFalse(strict_validator.CheckFile(bare_path))
            self.assertTrue(strict_validator.CheckFile(bounded_path))


if __name__ == "__main__":
    unittest.main()
