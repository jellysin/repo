# How plugins are checked

Every change to [`manifest.json`][manifest] goes through the catalog checks and
real Jellyfin server tests. The updater also checks release provenance and inspects
the archive. A direct manifest edit does not run those two updater checks.

<div class="vx-figure" markdown>

![Plugin release verification flow](assets/how-it-works.light.svg#only-light)
![Plugin release verification flow](assets/how-it-works.dark.svg#only-dark)

</div>

Provenance verification proves that the approved GitHub Actions workflow produced the
release artifact from the tagged source commit. As noted in
[`SECURITY.md`](https://github.com/jellysin/repo/blob/main/SECURITY.md), a signature
does not replace reviewing the plugin's source code.

## Before an entry is listed

Versions proposed by the updater go through both stages below. Direct manifest
changes go through the second stage.

### 1. Updater provenance and archive checks

The updater workflow ([`.github/workflows/update-catalog.yml`][cat]) runs SHA-pinned
[`jellysin/release-helper`](https://github.com/jellysin/release-helper) against the
entries in [`plugins.json`](https://github.com/jellysin/repo/blob/main/plugins.json):

- **Allowlist match:** binds each plugin GUID to one public source repository and one
  approved signing workflow: `.github/workflows/release.yml` or the reusable
  `.github/workflows/build-signed.yml`.
- **Immutable release:** requires the upstream GitHub release to be immutable.
- **Signed provenance:** verifies the GitHub-signed provenance of all four release
  artifacts against the source repository, signer workflow, commit and tag.
- **ZIP archive inspection:** checks the archive's SHA-256 digest, Jellyfin MD5
  checksum, byte size, member paths, file permissions, file allowlist and CRC before
  changing any repository file. The updater downloads data only and never executes code
  from plugin archives.

If any check fails, `manifest.json` is left unchanged.

When a new verified version is found, the updater opens or updates pull request branch
`automation/repository` changing only `manifest.json`. It uses only this repository's
`GITHUB_TOKEN`, creates a commit signed via the GitHub API as `github-actions[bot]`,
and dispatches `ci.yml` once per head commit as an early signal. Plugin source
repositories have no write access here, and no cross-repository token or release App is
used.

### 2. Pull request and real-server checks

GitHub never counts `workflow_dispatch` runs toward required pull request checks, and
it may hold pull-request workflows on a bot branch until a maintainer approves them.
Before merging to `main`, the pull request's own runs in
[`.github/workflows/ci.yml`][ci] and [`.github/workflows/codeql.yml`][codeql] must
pass:

- **Policy, workflow and allowlist validation (`CI`):** runs `release-helper` policy
  and catalog validation (including planted negative allowlist fixtures up to the
  32-plugin limit), `actionlint`, the `.python-version` interpreter check and unit
  tests.
- **History and download verification ([`scripts/manifest_checks.py`][mchecks]):**
  `history` compares `manifest.json` with `origin/main` and fails if any published
  version was removed or modified; `releases` sends an HTTPS `HEAD` request to every
  listed `sourceUrl` and fails unless it answers HTTP `200`.
- **Real Jellyfin server check (`server-check`):** loads `manifest.json` into a real
  Jellyfin 12.4 server in Docker and fails if the server withholds an entry.
  Digest-pinned Jellyfin 12.0 and 12.1 images must offer every version they can run and
  leave out the newer ones. JSON schema validation alone cannot
  catch ABI incompatibilities because a Jellyfin server silently drops any version
  whose `targetAbi` is above the server version. The job proves this check in both
  directions with a `floor` fixture that must be offered and `wrong-abi` and
  patch-above-server fixtures that must be refused.
- **Scanners and governance (`scanners`, `governance (praetor)`, `CodeQL`):** runs
  `gitleaks`, `trivy`, `semgrep`, CodeQL (`python` and `actions`) and `praetorctl`
  audits.

## Timing of the updater

When enabled, [`.github/workflows/update-catalog.yml`][cat] is scheduled for minutes
`17` and `47` of every hour (`17,47 * * * *`) and also supports manual
`workflow_dispatch` on `main`.

GitHub scheduled runs can be delayed. Bot pull requests can also wait for maintainer
workflow approval and required checks before merging, and `raw.githubusercontent.com`
caches files for a few minutes after a merge. The cron expression is a polling
interval, not a publication latency guarantee.

## After an entry is listed

Verification continues after a pull request merges:

- **Daily published URL check ([`.github/workflows/manifest-url.yml`][murl]):**
  once a day (`23 5 * * *` UTC) and on manual dispatch, CI fetches the exact raw URL
  published in `README.md`
  (`https://raw.githubusercontent.com/jellysin/repo/main/manifest.json`), retrying up
  to six times one minute apart for raw-host caching. It verifies that the live
  response matches `main`'s `manifest.json` and runs `server-check` on the downloaded
  file in a real Jellyfin server.
- **Every later pull request:** re-runs `manifest_checks.py releases` and
  `server-check` across the entire `manifest.json`, catching any broken or removed
  upstream download URL.

## Immutability

Existing entries in `manifest.json` are immutable plugin repository history:

- Published checksums, `sourceUrl` download links, `targetAbi` fields and older
  compatible versions are never edited or deleted to repair an upload.
- Both the updater and `scripts/manifest_checks.py history` block any pull request that
  rewrites or drops a `(guid, version)` pair already present on `main`, hand-edited
  changes included.
- If a published plugin release is faulty, the plugin author leaves the old release in
  place and publishes a new version number.

[manifest]: https://github.com/jellysin/repo/blob/main/manifest.json
[cat]: https://github.com/jellysin/repo/blob/main/.github/workflows/update-catalog.yml
[ci]: https://github.com/jellysin/repo/blob/main/.github/workflows/ci.yml
[codeql]: https://github.com/jellysin/repo/blob/main/.github/workflows/codeql.yml
[mchecks]: https://github.com/jellysin/repo/blob/main/scripts/manifest_checks.py
[murl]: https://github.com/jellysin/repo/blob/main/.github/workflows/manifest-url.yml
