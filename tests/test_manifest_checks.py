"""The manifest checks: published versions stay as they were, and every version's download answers."""

import contextlib
import copy
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import isolated_git  # noqa: E402

isolated_git.isolate()

import manifest_checks  # noqa: E402

GUID = "2034650d-a290-4a16-b195-89fb44cfb932"
URL = "https://github.com/jellysin/plugin-lastfm/releases/download/v{0}/plugin-lastfm-{0}.zip"
IDENTITY = ("-c", "user.name=test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false")


def version(number, checksum="0" * 32):
    return {"version": number + ".0", "targetAbi": "12.0.0.0", "checksum": checksum, "sourceUrl": URL.format(number)}


def manifest(*numbers):
    """Return a one-plugin manifest with a version entry per number."""
    return [{"guid": GUID, "name": "JellySin Last.fm", "versions": [version(number) for number in numbers]}]


class Versions(unittest.TestCase):
    # Positive: the same entry with a string "1.0.0.0" returns one key.
    def test_valid_string_version_returns_one_key(self):
        found = manifest_checks.versions([{"guid": GUID, "versions": [{"version": "1.0.0.0"}]}])
        self.assertEqual(len(found), 1)
        self.assertIn((GUID, "1.0.0.0"), found)

    # Negative: non-string version fields are refused.
    def test_non_string_version_is_refused(self):
        """A version value that is not a string is refused."""
        for v in (1, 1.0, None, True, ["1.0.0.0"], {"a": 1}):
            with self.subTest(v=v), self.assertRaisesRegex(
                manifest_checks.ManifestError, "has a version without a number"
            ):
                manifest_checks.versions([{"guid": GUID, "versions": [{"version": v}]}])

    # Negative: a plugin without a string GUID is refused.
    def test_non_string_guid_is_refused(self):
        """A plugin entry whose GUID is not a string is refused."""
        for guid in (123, None, ["x"]):
            with self.subTest(guid=guid), self.assertRaisesRegex(
                manifest_checks.ManifestError, "a plugin entry has no GUID"
            ):
                manifest_checks.versions([{"guid": guid, "versions": [{"version": "1.0.0.0"}]}])


class History(unittest.TestCase):
    # Positive: a new version and a new plugin keep every published version as it was.
    def test_additions_pass(self):
        head = manifest("1.1.0", "1.0.0") + [{"guid": "d0973630-1561-4f3a-b26e-664229e6043e", "versions": []}]
        self.assertEqual(manifest_checks.history_findings(manifest("1.0.0"), head), [])

    # Negative: a removed version and a rewritten checksum or download URL are each refused.
    def test_removed_or_rewritten_versions_are_refused(self):
        """A published version that is removed, or rewritten in checksum or source URL, is reported."""
        rewritten = manifest("1.0.0")
        rewritten[0]["versions"][0]["checksum"] = "1" * 32
        moved = manifest("1.0.0")
        moved[0]["versions"][0]["sourceUrl"] = URL.format("9.9.9")
        for head, word in ((manifest(), "removed"), ([], "removed"), (rewritten, "rewritten"), (moved, "rewritten")):
            with self.subTest(head=head):
                self.assertEqual(manifest_checks.history_findings(manifest("1.0.0"), head),
                                 [f"{GUID} 1.0.0.0 was published and is {word}"])

    # Boundary: an empty base publishes nothing, so any head passes; an unchanged manifest passes;
    # a duplicate version or a manifest that is no list of plugins cannot be compared.
    def test_edges(self):
        """An added version passes, an unchanged manifest passes, and a malformed base is refused."""
        self.assertEqual(manifest_checks.history_findings([], manifest("1.0.0")), [])
        self.assertEqual(manifest_checks.history_findings(manifest("1.0.0"), copy.deepcopy(manifest("1.0.0"))), [])
        for broken in (manifest("1.0.0", "1.0.0"), {}, [{"versions": []}], [{"guid": GUID}], [{"guid": GUID, "versions": [{}]}]):
            with self.subTest(broken=broken), self.assertRaises(manifest_checks.ManifestError):
                manifest_checks.history_findings(broken, [])


class Releases(unittest.TestCase):
    # Positive: every download answers 200.
    def test_answering_downloads_pass(self):
        self.assertEqual(manifest_checks.release_findings(manifest("1.0.0", "1.1.0"), lambda url: 200), [])

    # Negative: a missing release (404), no answer, and a sourceUrl that is not https are refused.
    def test_missing_downloads_are_refused(self):
        answers = {URL.format("1.0.0"): 404, URL.format("1.1.0"): "no answer (timed out)"}
        findings = manifest_checks.release_findings(manifest("1.0.0", "1.1.0"), answers.get)
        self.assertEqual(findings, [f"{GUID} 1.0.0.0: {URL.format('1.0.0')} answers 404",
                                    f"{GUID} 1.1.0.0: {URL.format('1.1.0')} answers no answer (timed out)"])
        plain = manifest("1.0.0")
        plain[0]["versions"][0]["sourceUrl"] = "http://example.invalid/a.zip"
        self.assertEqual(len(manifest_checks.release_findings(plain, lambda url: 200)), 1)

    # Boundary: an empty manifest asks nothing.
    def test_edges(self):
        asked = []
        self.assertEqual(manifest_checks.release_findings([], asked.append), [])
        self.assertEqual(asked, [])


def targets(*abis):
    """Return a one-plugin manifest with one version per targetAbi, numbered 1.0.0.0, 2.0.0.0 and so on."""
    built = manifest(*(f"{number}.0.0" for number in range(1, len(abis) + 1)))
    for entry, abi in zip(built[0]["versions"], abis, strict=True):
        entry["targetAbi"] = abi
    return built


def target_list(part):
    """Return every targetAbi of part in order."""
    return [entry["targetAbi"] for plugin in part for entry in plugin["versions"]]


class Split(unittest.TestCase):
    """The split into versions a server can run and newer ones."""

    # Positive: the numbers are compared as numbers, in every position, and every other field stays.
    def test_versions_are_split_by_number(self):
        source = targets("12.10.0.0", "12.4.0.0", "12.0.0.0", "13.0.0.0")
        before = copy.deepcopy(source)
        runs, newer = manifest_checks.split_manifest(source, "12.4.0")
        self.assertEqual(target_list(runs), ["12.4.0.0", "12.0.0.0"])
        self.assertEqual(target_list(newer), ["12.10.0.0", "13.0.0.0"])
        self.assertEqual(runs[0]["versions"][0], before[0]["versions"][1])
        self.assertEqual(runs[0]["name"], "JellySin Last.fm")
        self.assertEqual(source, before)

    # Boundary: the server's own version runs, one patch or one revision above it does not.
    def test_boundary_at_the_servers_own_version(self):
        runs, newer = manifest_checks.split_manifest(targets("12.4.1.0", "12.4.2.0", "12.4.1.1"), "12.4.1")
        self.assertEqual(target_list(runs), ["12.4.1.0"])
        self.assertEqual(target_list(newer), ["12.4.2.0", "12.4.1.1"])

    # Boundary: a plugin appears only in the part that holds one of its versions.
    def test_a_plugin_without_versions_is_left_out(self):
        """Each part names only the plugins it holds a version of."""
        other = targets("12.4.0.0")
        other[0]["guid"] = "d0973630-1561-4f3a-b26e-664229e6043e"
        runs, newer = manifest_checks.split_manifest(targets("12.0.0.0") + other, "12.1.0")
        self.assertEqual([plugin["guid"] for plugin in runs], [GUID])
        self.assertEqual([plugin["guid"] for plugin in newer], [other[0]["guid"]])

    # Negative: a server version or a targetAbi of another form is refused, not guessed.
    def test_other_number_forms_are_refused(self):
        """A server version or targetAbi of another form raises an error that names it."""
        for server in ("12.4", "12.4.0.0", "12.4.x", "", " 12.4.0", "12.4.0\n"):
            with self.subTest(server=server), self.assertRaisesRegex(manifest_checks.ManifestError, "the server version"):
                manifest_checks.split_manifest(targets("12.0.0.0"), server)
        for abi in ("12.4.0", "12.4.0.0.0", "", None, 12):
            with self.subTest(abi=abi), self.assertRaisesRegex(manifest_checks.ManifestError, "targetAbi of"):
                manifest_checks.split_manifest(targets(abi), "12.4.0")

    # The repository's own entries, with one more that needs Jellyfin 12.4, on a 12.1 server.
    def test_repository_manifest_with_an_entry_for_a_newer_server(self):
        """The published versions stay for the 12.1 server and the added one is newer."""
        source = [plugin for plugin in json.loads((ROOT / "manifest.json").read_text(encoding="utf-8")) if plugin["guid"] == GUID]
        old = [entry for entry in source[0]["versions"] if entry["targetAbi"] == "12.0.0.0"]
        added = {**old[0], "version": "99.0.0.0", "targetAbi": "12.4.0.0"}
        runs, newer = manifest_checks.split_manifest([{**source[0], "versions": [added, *old]}], "12.1.0")
        self.assertEqual(runs[0]["versions"], old)
        self.assertEqual(newer[0]["versions"], [added])


class Main(unittest.TestCase):
    """The command line against a git repository holding a published manifest."""

    def setUp(self):
        """Create a temporary git repository with a committed one-version manifest."""
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.errors = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        self.write(manifest("1.0.0"))
        for arguments in (("init", "--quiet"), ("add", "manifest.json"), (*IDENTITY, "commit", "--quiet", "-m", "base")):
            subprocess.run(["git", "-C", str(self.root), *arguments], check=True, timeout=20, capture_output=True)

    def write(self, value):
        (self.root / "manifest.json").write_text(json.dumps(value), encoding="utf-8")

    def test_history_passes_an_addition_and_refuses_a_removal(self):
        self.write(manifest("1.1.0", "1.0.0"))
        self.assertEqual(manifest_checks.main(["history", "HEAD"], root=self.root), 0)
        self.write(manifest())
        self.assertEqual(manifest_checks.main(["history", "HEAD"], root=self.root), 1)
        self.assertIn("was published and is removed", self.errors.getvalue())

    def test_releases_reports_each_missing_download(self):
        self.assertEqual(manifest_checks.main(["releases"], root=self.root, answer=lambda url: 404), 1)
        self.assertEqual(manifest_checks.main(["releases"], root=self.root, answer=lambda url: 200), 0)

    def test_unreadable_input_and_bad_usage_return_two(self):
        self.assertEqual(manifest_checks.main(["history", "no-such-ref"], root=self.root), 2)
        self.assertEqual(manifest_checks.main(["unknown"], root=self.root), 2)
        self.assertEqual(manifest_checks.main(["releases", "extra"], root=self.root), 2)
        (self.root / "manifest.json").write_text("{", encoding="utf-8")
        self.assertEqual(manifest_checks.main(["releases"], root=self.root), 2)
        self.assertIn("is not JSON", self.errors.getvalue())

    # Negative: a head manifest with a non-string version makes main return 2.
    def test_head_manifest_with_non_string_version_returns_two(self):
        self.write([{"guid": GUID, "versions": [{"version": 1}]}])
        self.assertEqual(manifest_checks.main(["releases"], root=self.root), 2)
        self.assertEqual(manifest_checks.main(["history", "HEAD"], root=self.root), 2)
        self.assertIn("has a version without a number", self.errors.getvalue())

    def test_split_writes_two_new_files(self):
        self.write(targets("12.4.0.0", "12.0.0.0"))
        runs, newer = str(self.root / "runs.json"), str(self.root / "newer.json")
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(manifest_checks.main(["split", "12.1.0", runs, newer], root=self.root), 0)
        self.assertIn("can run 1 versions, 1 are newer", output.getvalue())
        self.assertEqual(target_list(json.loads(Path(runs).read_text(encoding="utf-8"))), ["12.0.0.0"])
        self.assertEqual(target_list(json.loads(Path(newer).read_text(encoding="utf-8"))), ["12.4.0.0"])

    # Negative: a server that can run nothing is a finding; bad input and an existing file cannot run.
    def test_split_refusals(self):
        """Exit status 1 tells that no version runs; 2 tells that the check could not run."""
        self.write(targets("12.4.0.0"))
        paths = [str(self.root / name) for name in ("runs.json", "newer.json")]
        self.assertEqual(manifest_checks.main(["split", "12.1", *paths], root=self.root), 2)
        self.assertEqual(manifest_checks.main(["split", "12.1.0", paths[0]], root=self.root), 2)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(manifest_checks.main(["split", "12.1.0", *paths], root=self.root), 1)
        self.assertIn("Jellyfin 12.1.0 can run no version", self.errors.getvalue())
        self.assertEqual(manifest_checks.main(["split", "12.4.0", *paths], root=self.root), 2)

    def test_repository_manifest_keeps_its_published_versions(self):
        self.assertEqual(manifest_checks.main(["history", "HEAD"], root=ROOT), 0)


if __name__ == "__main__":
    unittest.main()
