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
        """Tests globstar depth warnings and invalid **0/**1 rejection."""
        base_yaml = (
            "name: {name}\n"
            "doc: Test fixture.\n"
            "sources:\n"
            "- type: FILE\n"
            "  attributes:\n"
            "    paths: ['/tmp/example/{seg}']\n"
            "supported_os: [Linux]\n"
        )
        test_validator = validator.ArtifactDefinitionsValidator()
        with tempfile.TemporaryDirectory() as tmp_dir:

            def _CheckSeg(name, seg):
                p = os.path.join(tmp_dir, f"{name}.yaml")
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(base_yaml.format(name=name, seg=seg))
                return test_validator.CheckFile(p)

            with self.assertLogs(level="WARNING") as logs:
                self.assertTrue(_CheckSeg("TestBareGlobstar", "**"))
            self.assertTrue(
                any("Globstar without recursion depth" in m for m in logs.output)
            )
            self.assertFalse(_CheckSeg("TestZeroGlobstar", "**0"))
            self.assertFalse(_CheckSeg("TestOneGlobstar", "**1"))
            self.assertTrue(_CheckSeg("TestTenGlobstar", "**10"))


    def testCheckGlobstarDepthMultiOSLinuxSource(self):
        """Tests Linux-only FILE source under a [Linux, Windows] definition."""
        multi_yaml = """name: {name}
doc: Multi-OS globstar regression test.
sources:
- type: FILE
  attributes:
    paths: [/tmp/example/{seg}]
  supported_os: [Linux]
supported_os: [Linux, Windows]
"""
        test_validator = validator.ArtifactDefinitionsValidator()
        with tempfile.TemporaryDirectory() as tmp:
            def _CheckSeg(name, seg):
                p = os.path.join(tmp, f"{name}.yaml")
                with open(p, "w", encoding="utf-8") as fh:
                    fh.write(multi_yaml.format(name=name, seg=seg))
                return test_validator.CheckFile(p)

            with self.assertLogs(level="WARNING") as logs:
                self.assertTrue(_CheckSeg("TestMultiBareGlobstar", "**"))
            self.assertTrue(
                any("Globstar without recursion depth" in m for m in logs.output)
            )
            self.assertFalse(_CheckSeg("TestMultiZeroGlobstar", "**0"))
            self.assertFalse(_CheckSeg("TestMultiOneGlobstar", "**1"))
            self.assertTrue(_CheckSeg("TestMultiTenGlobstar", "**10"))


if __name__ == "__main__":
    unittest.main()
