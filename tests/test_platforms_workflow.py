"""Tests for installing actionlint from the Windows zip archive.

The repository bans exec(), so these tests use sys.executable to run the
Python program from the tracked .github/workflows/platforms.yml or a mutation
built by the test. The subprocess call uses an argument list, no shell, and a
30-second timeout. These constraints justify the Bandit B404 and B603 markers
and the Semgrep subprocess-audit marker on the subprocess import and call.
"""

import re
import subprocess  # nosec B404
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"

INSTALL_STEP_RE = re.compile(
    r"^(?P<indent> +)- name: Install actionlint, lefthook and GNU make\n"
    r"(?P<body>(?:(?P=indent) [^\n]*\n?)*)",
    re.MULTILINE,
)
UNZIP_COMMAND_RE = re.compile(r"(?:^|[);|&])[ \t]*(?:command[ \t]+)?unzip(?=[ \t]|$)", re.MULTILINE)
CHECKSUM_COMMAND = 'echo "$ARCHIVE_SHA256  $RUNNER_TEMP/$ARCHIVE" | $SHA256 --check'
CHECKSUM_RE = re.compile(rf"^[ \t]*{re.escape(CHECKSUM_COMMAND)}[ \t]*$", re.MULTILINE)
ZIP_EXTRACTION_RE = re.compile(
    r"^[ \t]*\*\.zip\)[ \t]+python -c '(?P<program>[^'\n]*\bzipfile\.ZipFile\(sys\.argv\[1\]\)"
    r'''\.extract\("actionlint\.exe", sys\.argv\[2\]\))' "\$RUNNER_TEMP/\$ARCHIVE" "\$RUNNER_TEMP/bin"[ \t]+;;$''',
    re.MULTILINE,
)


def validate_actionlint_install(content):
    """Return the ZIP extraction program after checking that archive verification precedes it."""
    step = INSTALL_STEP_RE.search(content)
    if not step:
        raise ValueError("Platforms workflow is missing the actionlint install step")
    body = step.group("body")
    if UNZIP_COMMAND_RE.search(body):
        raise ValueError("Actionlint install uses unzip")
    extraction = ZIP_EXTRACTION_RE.search(body)
    if not extraction:
        raise ValueError("Windows actionlint install must extract actionlint.exe with Python zipfile")
    checksum = CHECKSUM_RE.search(body)
    if not checksum or checksum.start() >= extraction.start():
        raise ValueError("Actionlint archive checksum must be checked before extraction")
    return extraction.group("program")


class PlatformsWorkflowTests(unittest.TestCase):
    """Check the live install step and reject planted regressions."""

    def setUp(self):
        """Load the Platforms workflow as text."""
        self.content = (WORKFLOWS / "platforms.yml").read_text(encoding="utf-8")

    def assert_extracts_only_actionlint(self, program):
        """Run the ZIP program and require the expected executable as its sole output."""
        expected = b"actionlint fixture"
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "actionlint.zip"
            outdir = Path(directory) / "bin"
            outdir.mkdir()
            with zipfile.ZipFile(archive, "w") as fixture:
                fixture.writestr("actionlint.exe", expected)
                fixture.writestr("README.txt", b"unrelated archive member")

            # See the module docstring.
            # nosemgrep: python.lang.security.audit.dangerous-subprocess-use-audit.dangerous-subprocess-use-audit
            subprocess.run(  # nosec B603
                [sys.executable, "-c", program, archive, outdir], timeout=30, check=True
            )

            executable = outdir / "actionlint.exe"
            self.assertEqual(list(outdir.iterdir()), [executable], "ZIP program must produce only actionlint.exe")
            self.assertEqual(executable.read_bytes(), expected)

    def test_install_checks_checksum_then_extracts_with_python(self):
        """Check command order and run the live Windows extraction program."""
        program = validate_actionlint_install(self.content)
        self.assert_extracts_only_actionlint(program)

    def test_rejects_incorrect_checksum(self):
        """Reject a different digest or archive and require checksum verification mode."""
        replacements = (
            ("$ARCHIVE_SHA256", "$SHA256_OTHER"),
            ("$RUNNER_TEMP/$ARCHIVE", "$RUNNER_TEMP/other.zip"),
            (" --check", ""),
        )
        for original, replacement in replacements:
            with self.subTest(original=original, replacement=replacement):
                command = CHECKSUM_COMMAND.replace(original, replacement, 1)
                content = self.content.replace(CHECKSUM_COMMAND, command, 1)
                with self.assertRaisesRegex(ValueError, "checksum must be checked"):
                    validate_actionlint_install(content)

    def test_rejects_missing_or_extra_zip_output(self):
        """Reject a ZIP program that leaves the output empty or extracts the extra member."""
        program = validate_actionlint_install(self.content)
        mutations = (
            program.replace("zipfile.ZipFile(", "f = lambda: zipfile.ZipFile(", 1),
            program.replace('.extract("actionlint.exe", sys.argv[2])', ".extractall(sys.argv[2])", 1),
        )
        for mutated in mutations:
            with (
                self.subTest(program=mutated),
                self.assertRaisesRegex(AssertionError, "must produce only actionlint.exe"),
            ):
                self.assert_extracts_only_actionlint(mutated)

    def test_rejects_original_unzip_command(self):
        """Reject the original Windows branch even with checksum verification."""
        old_workflow = (
            "      - name: Install actionlint, lefthook and GNU make\n"
            "        run: |\n"
            f"          {CHECKSUM_COMMAND}\n"
            '          case "$ARCHIVE" in\n'
            '            *.zip) unzip -q "$RUNNER_TEMP/$ARCHIVE" actionlint.exe -d "$RUNNER_TEMP/bin" ;;\n'
            "          esac\n"
        )
        with self.assertRaisesRegex(ValueError, "uses unzip"):
            validate_actionlint_install(old_workflow)

    def test_requires_single_file_extraction(self):
        """Reject a Windows branch that extracts the whole archive."""
        content = self.content.replace('.extract("actionlint.exe", sys.argv[2])', ".extractall(sys.argv[2])", 1)
        with self.assertRaisesRegex(ValueError, "must extract actionlint.exe"):
            validate_actionlint_install(content)

    def test_rejects_checksum_after_extraction(self):
        """Reject the install step when checksum verification follows extraction."""
        checksum = f"          {CHECKSUM_COMMAND}\n"
        content = self.content.replace(checksum, "", 1)
        content = content.replace("          esac\n", f"          esac\n{checksum}", 1)
        with self.assertRaisesRegex(ValueError, "before extraction"):
            validate_actionlint_install(content)
