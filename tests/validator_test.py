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

    def _ValidateYamlString(self, yaml_content):
        """Writes YAML content to a temporary file and validates it."""
        validator_object = validator.ArtifactDefinitionsValidator()
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", encoding="utf-8", delete=False
        ) as temp_file:
            temp_file.write(yaml_content)
            temp_path = temp_file.name
        try:
            return validator_object.CheckFile(temp_path)
        finally:
            os.unlink(temp_path)

    def testCommandSourceValidation(self):
        """Tests validation of COMMAND source definitions."""
        valid_posix = (
            "name: ValidPosixCommand\n"
            "doc: Valid absolute command.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: /bin/ps\n"
            "    args: ['-ef']\n"
            "supported_os: [Linux]\n"
        )
        self.assertTrue(self._ValidateYamlString(valid_posix))

        relative_posix = (
            "name: RelativePosixCommand\n"
            "doc: Relative command.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: ps\n"
            "    args: ['-ef']\n"
            "supported_os: [Linux]\n"
        )
        self.assertFalse(self._ValidateYamlString(relative_posix))

        traversal_posix = (
            "name: TraversalPosixCommand\n"
            "doc: Traversal command.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: /usr/bin/../bin/ps\n"
            "    args: []\n"
            "supported_os: [Linux]\n"
        )
        self.assertFalse(self._ValidateYamlString(traversal_posix))

        shell_meta = (
            "name: ShellMetaCommand\n"
            "doc: Shell metacharacters in args.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: /bin/ps\n"
            "    args: ['-ef; id']\n"
            "supported_os: [Linux]\n"
        )
        self.assertFalse(self._ValidateYamlString(shell_meta))

        shell_subst = (
            "name: ShellSubstCommand\n"
            "doc: Command substitution in args.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: /bin/echo\n"
            "    args: ['$(id)']\n"
            "supported_os: [Linux]\n"
        )
        self.assertFalse(self._ValidateYamlString(shell_subst))

        shell_interp = (
            "name: ShellInterpCommand\n"
            "doc: Shell interpreter.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: /bin/sh\n"
            "    args: ['-c', 'id']\n"
            "supported_os: [Linux]\n"
        )
        self.assertFalse(self._ValidateYamlString(shell_interp))

        win_unqualified = (
            "name: WindowsUnqualifiedCommand\n"
            "doc: Bare Windows executable warns without failing.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: netsh.exe\n"
            "    args: ['advfirewall', 'show', 'allprofiles']\n"
            "supported_os: [Windows]\n"
        )
        self.assertTrue(self._ValidateYamlString(win_unqualified))

        win_shell = (
            "name: WindowsShellCommand\n"
            "doc: Shell interpreter on Windows.\n"
            "sources:\n"
            "- type: COMMAND\n"
            "  attributes:\n"
            "    cmd: powershell.exe\n"
            "    args: ['-Command', 'Get-Process']\n"
            "supported_os: [Windows]\n"
        )
        self.assertFalse(self._ValidateYamlString(win_shell))

    # TODO: add tests that deliberately provide invalid definitions to see
    # if the validator works correctly.


if __name__ == "__main__":
    unittest.main()
