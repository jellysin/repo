# Status

This page records what works today in `jellysin/repo`, what is not promised, and where
planned work and releases are tracked.

## What works

- **Public Jellyfin 12 manifest:**
  [`manifest.json`](https://github.com/jellysin/repo/blob/main/manifest.json) is served
  at `https://raw.githubusercontent.com/jellysin/repo/main/manifest.json` and checked
  daily against `main` and a real Jellyfin server by
  [`.github/workflows/manifest-url.yml`][murl].
- **Listed plugin:** **JellySin Last.fm** is listed with its verified `0.x` releases
  (0.6.1 needs Jellyfin 12.4 or later, the versions up to 0.5.0 Jellyfin 12.0 or later). See [Plugins](plugins.md).
- **Provenance-verified catalog updates:**
  [`.github/workflows/update-catalog.yml`][cat] verifies allowlisted signers in
  [`plugins.json`](https://github.com/jellysin/repo/blob/main/plugins.json), immutable
  release state, GitHub-signed provenance and ZIP archive integrity via SHA-pinned
  [`jellysin/release-helper`](https://github.com/jellysin/release-helper), opening
  signed pull requests with only this repository's `GITHUB_TOKEN`.
- **Pull request and cross-platform checks:** pull requests run policy, history
  immutability, live download `HEAD` checks, real Jellyfin 12 Docker `server-check`
  (`12.0`, `12.1` and `12.4`), `gitleaks`, `trivy`, `semgrep`, CodeQL and Praetor
  governance audits. Pushes to `main` also run `make verify-all` and git hooks on
  Windows and macOS ([`.github/workflows/platforms.yml`][plat]).
- **Signed repository releases:** starting with
  `v1.0.5`, releases of `jellysin/repo` publish an immutable source archive
  (`repo-<version>.tar.gz`), `release.json`, `sbom.spdx.json`, `checksums.txt` and
  cosign `.sigstore.json` signature bundles; see
  [`CONTRIBUTING.md`](https://github.com/jellysin/repo/blob/main/CONTRIBUTING.md).
  Historical releases of `jellysin/repo` up to `v1.0.4` carry no assets, provenance,
  signatures or SBOM.

## What is not promised

- **Publication latency:** the updater cron (`17,47 * * * *`) is a polling interval,
  not a latency guarantee. GitHub Actions can delay scheduled runs, bot pull requests
  can wait for maintainer workflow approval before required checks run, and
  `raw.githubusercontent.com` caches files for a few minutes after merge.
- **Compatibility below an entry's `targetAbi`:** Jellyfin 10.11 and earlier are not
  targeted, and a Jellyfin 12 server silently drops any version whose `targetAbi` is
  above the server's own version. Servers below Jellyfin 12.4 are not offered
  JellySin Last.fm 0.6.1 or later.
- **Pre-1.0 plugin stability:** JellySin Last.fm is currently in `0.x` releases. Each
  allowlisted plugin manages its own version lifecycle independently of `jellysin/repo`.
- **Fixed turnaround dates for security fixes:** maintainers give a first response to
  vulnerability reports within 14 days, while fix timing has no promised date and
  depends on the case
  ([`SECURITY.md`](https://github.com/jellysin/repo/blob/main/SECURITY.md)).
- **Source safety from signatures alone:** signature and provenance checks prove which
  workflow built an archive, not that unreviewed source code is safe
  ([`SECURITY.md`](https://github.com/jellysin/repo/blob/main/SECURITY.md)).
- **Unverified remote platform settings:** [`.github/rulesets/main.json`][ruleset]
  declares branch rules, while remote GitHub settings that local checks cannot read are
  not claimed as verified.

## Where planned work and releases are

- **Planned work:** [GitHub Milestones](https://github.com/jellysin/repo/milestones)
  and [GitHub Issues](https://github.com/jellysin/repo/issues) track planned repository
  work and open defects.
- **Repository releases:** [GitHub Releases](https://github.com/jellysin/repo/releases)
  and [`CHANGELOG.md`](https://github.com/jellysin/repo/blob/main/CHANGELOG.md) publish
  releases of `jellysin/repo` itself.
- **Plugin releases and docs:** see
  [JellySin Last.fm releases](https://github.com/jellysin/plugin-lastfm/releases) and
  the [JellySin Last.fm documentation site](https://jellysin.github.io/plugin-lastfm/).

[murl]: https://github.com/jellysin/repo/blob/main/.github/workflows/manifest-url.yml
[cat]: https://github.com/jellysin/repo/blob/main/.github/workflows/update-catalog.yml
[plat]: https://github.com/jellysin/repo/blob/main/.github/workflows/platforms.yml
[ruleset]: https://github.com/jellysin/repo/blob/main/.github/rulesets/main.json
