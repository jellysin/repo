"""Tests for installing actionlint from the Windows zip archive."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"

INSTALL_STEP_RE = re.compile(
    r"^(?P<indent> +)- name: Install actionlint, lefthook and GNU make\n"
    r"(?P<body>(?:(?P=indent) [^\n]*\n?)*)",
    re.MULTILINE,
)
UNZIP_COMMAND_RE = re.compile(r"(?:^|[);|&])[ \t]*(?:command[ \t]+)?unzip(?=[ \t]|$)", re.MULTILINE)
CHECKSUM_RE = re.compile(r"^[ \t]*echo .*\|[ \t]+\$SHA256 --check[ \t]*$", re.MULTILINE)
ZIP_EXTRACTION_RE = re.compile(
    r"^[ \t]*\*\.zip\)[ \t]+python -c '[^\n]*\bzipfile\.ZipFile\(sys\.argv\[1\]\)"
    r'''\.extract\("actionlint\.exe", sys\.argv\[2\]\)' "\$RUNNER_TEMP/\$ARCHIVE" "\$RUNNER_TEMP/bin"[ \t]+;;$''',
    re.MULTILINE,
)


def validate_actionlint_install(content):
    """Require the install step to verify the archive before extracting actionlint.exe with Python."""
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


class PlatformsWorkflowTests(unittest.TestCase):
    """Check the live install step and reject planted regressions."""

    def setUp(self):
        """Load the Platforms workflow as text."""
        self.content = (WORKFLOWS / "platforms.yml").read_text(encoding="utf-8")

    def test_install_checks_checksum_then_extracts_with_python(self):
        """Accept the live install step only when both commands are in order."""
        validate_actionlint_install(self.content)

    def test_rejects_original_unzip_command(self):
        """Reject the original Windows branch even with checksum verification."""
        old_workflow = (
            "      - name: Install actionlint, lefthook and GNU make\n"
            "        run: |\n"
            '          echo "$ARCHIVE_SHA256  $RUNNER_TEMP/$ARCHIVE" | $SHA256 --check\n'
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
        checksum = '          echo "$ARCHIVE_SHA256  $RUNNER_TEMP/$ARCHIVE" | $SHA256 --check\n'
        content = self.content.replace(checksum, "", 1)
        content = content.replace("          esac\n", f"          esac\n{checksum}", 1)
        with self.assertRaisesRegex(ValueError, "before extraction"):
            validate_actionlint_install(content)
