# Contributing

Create a feature branch from main and open a PR with a Conventional Commit title.
Squash merges are used. The branch ruleset in `.github/rulesets/main.json` declares
required checks with `strict: true`, so a branch must be up to date with main before it merges.

CI uses SHA-pinned shared tooling to validate plugin repository structure, plugin identities,
repository allowlisting, pinned Actions and policy documents. It also runs actionlint and
the tests in `tests/`.

The job `server-check` loads `manifest.json` into a real Jellyfin 12.4 server and fails
when the server withholds an entry, for example a version whose `targetAbi` is above the
server. On Jellyfin 12.0 and 12.1 it expects exactly the versions each server can run:
`scripts/manifest_checks.py split` splits them by `targetAbi`, and the server must offer
the first group and withhold the second. The same job proves the check in both directions
with two generated files: the server must offer the `floor` fixture and must refuse the
`wrong-abi` fixture with its `does not offer` line. Keep that negative case when changing
the job.

## Local gate

```sh
make verify-all
```

The target runs the governance checks, the policy and catalog validation of
[release-helper](https://github.com/jellysin/release-helper), the tests and actionlint.
`Makefile` lists the steps. It needs git, actionlint and a Python interpreter from the
minor line that `.python-version` pins.

The first step, `scripts/python_pin.py`, refuses any other minor line before a check runs
on it. A different patch level passes and is named in the output. Renovate keeps the file
current. In CI the interpreter comes from the release-helper action, which reads its own
`.python-version`; the same step checks that both are on one minor line.

`scripts/release_helper.py` runs the helper at the one commit that all workflows pin, so
that a local run and CI execute the same code. It fetches that commit once into
`.workingdir/cache/` and prints the commit it runs. It refuses to run when the workflows
name a tag, a branch or two different commits. `RELEASE_HELPER=<directory>` selects an
existing checkout instead; the script accepts it only when it is an unmodified checkout of
the pinned commit.

```sh
make server-check
```

This runs the server check on `manifest.json`. It needs Docker and pulls the Jellyfin
image, so it is not part of `make verify-all`; CI runs it on every pull request.

Local manifest updates also require GitHub CLI
for signature verification and a GITHUB_TOKEN/GH_TOKEN for
rate-limited API reads. It downloads data but never runs code from plugin archives.

The updater opens `automation/repository` as a PR, then dispatches CI on that branch
once per head commit (a workflow with a dispatched run for that commit, running or
finished, is not dispatched again, since a second run cancels the first; a failed
dispatch fails the updater run and the next scheduled run retries it); that
dispatched run is an early signal only, because GitHub never counts
`workflow_dispatch` runs toward a pull request's required checks.
Its commit is created through the GitHub API with the repository token and is signed
as `github-actions[bot]`, because the main ruleset requires signed commits.
GitHub may also place the PR-triggered CI and CodeQL runs behind its bot-workflow
approval gate. A maintainer reviews and approves those runs; a dispatched run does
not clear the required PR checks. No extra App/PAT or synthetic check is used to
evade it. Do not write directly to main or bypass required checks. A failed update
keeps the previous manifest intact. Resolve the release or allowlist problem and
retry the updater; never replace an already published release asset.

Source releases must have immutable releases enabled before publication. The
plugin repository trusts the approved release workflow, not arbitrary self-declared JSON.
Workflow and allowlist changes require careful review of the trust boundary.

Release-please collects merged changes into version and changelog PRs. Release-please
itself creates no tag and no GitHub release: `release-please-config.json` sets
`skip-github-release: true` and the shared workflow passes the same input. It does not
control individual plugin versions; each plugin owns its own release process.

When a release PR is merged on main, `release-automation.yml` runs release-please with
`prepare-release: true`, which dispatches `prepare-release.yml`. `prepare-release.yml`
creates the exact `v<version>` tag on the merge commit and an unpublished draft release
with the changelog section, then dispatches `release.yml` at the tag.

The release workflow (`release.yml`) runs in three stages:

1. `verify`: calls `ci.yml` under a read-only token to validate the repository gate.
2. `build`: calls `build-signed.yml` to verify tag ancestry against `origin/main`, package
   the source archive via `make dist`, generate provenance and SBOM attestations, sign
   each artifact with cosign (`cosign sign-blob --bundle`), and upload the signed bundle.
3. `publish`: downloads the artifact, verifies cosign signatures and GitHub attestations,
   copies signature bundles to `dist/`, and publishes the immutable release via
   `jellysin/release-helper/actions/publish`.

Published releases carry:

- Source archive (`repo-<version>.tar.gz`)
- `release.json`
- `sbom.spdx.json`
- `checksums.txt`
- A `.sigstore.json` signature bundle per asset file

Adopters verify any downloaded asset with cosign:

```sh
cosign verify-blob \
  --bundle <asset>.sigstore.json \
  --certificate-oidc-issuer https://token.actions.githubusercontent.com \
  --certificate-identity "https://github.com/jellysin/repo/.github/workflows/build-signed.yml@refs/tags/<tag>" \
  <asset>
```

Historical releases up to `v1.0.4` carry no assets, provenance, signatures or SBOM.

A merged release PR keeps its `autorelease: pending` label until the tag `v<version>`
names its merge commit, and release-please opens no further release PR while it does.
The shared workflow moves the label to `autorelease: tagged` once that tag exists;
never move it by hand.

`release-please-config.json` sets no `last-release-sha`. Release-please finds the last
release from the tag `v<version>` that `.release-please-manifest.json` names. The key was
set from release 1.0.1, which was withdrawn without a tag, until release 1.0.4; with it set,
the release-helper check refuses every release PR, because the PR raises the manifest
version before its tag exists. Do not set it again; if a release PR repeats entries of an
earlier release, fix the missing tag instead.

## Preview the catalog guide

The [Pages workflow](.github/workflows/pages.yml) pins the Last.fm site's build
dependencies and asset checker together. Use the Python version in
[`.python-version`](.python-version) and run these commands from the repository root.

```sh
ref=$(awk '/repository: jellysin\/plugin-lastfm/{getline; print $2}' .github/workflows/pages.yml)
mkdir -p build
curl --fail --location --max-time 60 "https://raw.githubusercontent.com/jellysin/plugin-lastfm/$ref/.config/docs/requirements.txt" -o build/site-requirements.txt
python3 -m venv build/docs-venv
build/docs-venv/bin/python -m pip install --require-hashes -r build/site-requirements.txt
build/docs-venv/bin/mkdocs build --strict
```
