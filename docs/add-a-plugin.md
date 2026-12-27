# Add a plugin

This guide is for developers adding a Jellyfin 12 plugin to
[`plugins.json`](https://github.com/jellysin/repo/blob/main/plugins.json). The
`JellySin Last.fm` descriptor is the first allowlisted plugin; no Last.fm-specific
logic exists in the updater.

## Upstream plugin requirements

Before opening a pull request here, your plugin repository must satisfy the contract
checked by [`jellysin/release-helper`](https://github.com/jellysin/release-helper):

1. **Public repository and immutable releases:** host the plugin in a public GitHub
   repository with immutable releases enabled before publishing tags.
2. **Approved signer workflow:** sign and publish release artifacts from
   `.github/workflows/release.yml` or the reusable
   `.github/workflows/build-signed.yml` that `release-helper` approves. Any other
   workflow path is refused by catalog validation.
3. **Four attested release artifacts:** emit the complete release inventory and
   GitHub-signed provenance expected by `release-helper` matching the repository,
   signer workflow, exact commit and tag.
4. **Compliant plugin ZIP and `targetAbi`:** ensure the `.zip` archive passes
   `release-helper` checks for SHA-256, Jellyfin MD5, size, member paths, file
   permissions, file allowlist and CRC, and sets a `targetAbi` offered by target
   Jellyfin 12 servers.
5. **Zero cross-repository write tokens:** your repository needs no token, deploy key
   or GitHub App for `jellysin/repo`. This repository pulls public release data with
   its own `GITHUB_TOKEN`.

## Add an allowlist entry to `plugins.json`

[`plugins.json`](https://github.com/jellysin/repo/blob/main/plugins.json) holds
`schemaVersion: 1` and at most 32 plugin entries. Each descriptor binds one unique
plugin `guid` to one `repository` and one `signerWorkflow`:

```json
{
  "schemaVersion": 1,
  "plugins": [
    {
      "repository": "jellysin/plugin-lastfm",
      "guid": "2034650d-a290-4a16-b195-89fb44cfb932",
      "signerWorkflow": ".github/workflows/build-signed.yml"
    }
  ]
}
```

Catalog validation refuses duplicate GUIDs, unapproved workflow paths, unknown keys, an
empty `plugins` list and lists larger than 32 entries.

Do not edit [`manifest.json`](https://github.com/jellysin/repo/blob/main/manifest.json)
in your allowlist pull request. Plugin catalog updates change only `manifest.json` and
are opened by the updater after your allowlist entry lands on `main`.

## Run local checks

Create a feature branch from `main`. The local gate in
[`Makefile`](https://github.com/jellysin/repo/blob/main/Makefile) requires `git`,
`actionlint`, `praetorctl` at the `PRAETOR_REF` commit pinned in
[`.github/workflows/ci.yml`][ci], and a Python interpreter on the minor version line
pinned in
[`.python-version`](https://github.com/jellysin/repo/blob/main/.python-version):

```sh
make verify-all
```

What the local scripts enforce:

- [`scripts/python_pin.py`][py-pin] runs first and refuses any Python minor line other
  than `.python-version`.
- [`scripts/release_helper.py`][rel-py] reads `.github/workflows/*.yml`, verifies that
  every workflow pins the exact same 40-character `jellysin/release-helper` commit SHA,
  fetches that commit once into `.workingdir/cache/`, and runs it so local checks match
  CI. Setting `RELEASE_HELPER=<directory>` uses an existing checkout only when it sits
  unmodified at that pinned commit.

To run the real Jellyfin Docker check locally on `manifest.json`:

```sh
make server-check
```

Running local manifest updates also requires GitHub CLI (`gh`) for signature checks and
`GITHUB_TOKEN` or `GH_TOKEN` for rate-limited GitHub API reads.

## Pull request review and trust boundary

Open a pull request against `main` with a Conventional Commit title; see
[`CONTRIBUTING.md`](https://github.com/jellysin/repo/blob/main/CONTRIBUTING.md) for
branch ruleset and merge details (`strict: true`, squash merges, signed commits).

Review `guid`, `repository` and `signerWorkflow` together before merging. Adding an
entry grants trust to distribute archives produced by that workflow to Jellyfin servers.
Review the upstream source repository and its release workflow before adding that
trust; see [`SECURITY.md`](https://github.com/jellysin/repo/blob/main/SECURITY.md).

## Publishing releases after allowlisting

Once `plugins.json` includes your plugin on `main`, publish immutable releases in your
plugin repository as normal. The scheduled updater picks up new releases automatically;
see [How plugins are checked](how-plugins-are-checked.md).

Never replace a published release archive, edit a checksum or delete an older version
to fix a mistake. Fix the issue upstream and publish a new version tag instead.

[ci]: https://github.com/jellysin/repo/blob/main/.github/workflows/ci.yml
[py-pin]: https://github.com/jellysin/repo/blob/main/scripts/python_pin.py
[rel-py]: https://github.com/jellysin/repo/blob/main/scripts/release_helper.py
