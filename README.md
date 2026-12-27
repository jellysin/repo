<!-- markdownlint-disable MD013 MD023 MD033 MD036 MD041 -->

# JellySin Plugin Repository

Add this catalog to your Jellyfin 12 server to install and update JellySin Last.fm.

[![Release](https://img.shields.io/github/v/release/jellysin/repo?label=release&color=3b82f6&style=for-the-badge&labelColor=111a35)](https://github.com/jellysin/repo/releases)
[![CI](https://img.shields.io/github/actions/workflow/status/jellysin/repo/ci.yml?branch=main&label=CI&style=for-the-badge&labelColor=111a35)](https://github.com/jellysin/repo/actions/workflows/ci.yml)
[![License: EUPL-1.2](https://img.shields.io/badge/License-EUPL--1.2-3b82f6?style=for-the-badge&labelColor=111a35)](LICENSE)

<div align="center">

<img src="docs/assets/repo-readme-banner.svg" alt="JellySin Plugin Repository: verified Jellyfin 12 plugin catalog" width="100%" />

</div>

## [Install JellySin Last.fm](https://jellysin.github.io/repo/get-started/)

Sign in to [Jellyfin](https://jellyfin.org/) as an administrator. Version 0.6.1
of the plugin needs Jellyfin 12.4 or later. Servers on 12.0 through 12.3 can
install version 0.5.0.

1. In Jellyfin, open **Dashboard > Plugins > Manage Repositories > New Repository**
   and add this address:

   ```text
   https://raw.githubusercontent.com/jellysin/repo/main/manifest.json
   ```

2. Go back to **Plugins**, choose **Available** and install **JellySin Last.fm**.
3. Restart Jellyfin.

The repository is in use and offers one plugin today:
[JellySin Last.fm](https://github.com/jellysin/plugin-lastfm)
([documentation](https://jellysin.github.io/plugin-lastfm/)). Jellyfin shows only the
versions your server can run.

**[Documentation](https://jellysin.github.io/repo/)** ·
[Install, update and remove](https://jellysin.github.io/repo/get-started/) ·
[Plugins](https://jellysin.github.io/repo/plugins/) ·
[How plugins are checked](https://jellysin.github.io/repo/how-plugins-are-checked/) ·
[Add a plugin](https://jellysin.github.io/repo/add-a-plugin/) ·
[Status](https://jellysin.github.io/repo/status/)

## Why a separate plugin repository

- **One stable URL, independent plugins:** administrators add one manifest URL while
  each plugin keeps its own repository and release cycle. The Last.fm descriptor in
  [`plugins.json`](plugins.json) is the first allowlisted plugin; no Last.fm-specific
  behavior exists in the updater.
- **Explicit signer allowlist and provenance:** `plugins.json` binds each plugin GUID
  to one public source repository and one approved signing workflow
  (`.github/workflows/release.yml` or `.github/workflows/build-signed.yml`). Pinned
  [`release-helper`](https://github.com/jellysin/release-helper) verifies the
  GitHub-signed provenance of all four release artifacts against the repository,
  workflow, commit and tag, requires immutable releases, and inspects the ZIP's
  SHA-256, Jellyfin MD5, size, member paths, permissions, file allowlist and CRC.
- **Real Jellyfin server check:** CI loads `manifest.json` into a real Jellyfin 12.4
  server and fails when an entry is withheld. Jellyfin 12.0 and 12.1 must offer every
  version they can run and leave out the newer ones.
  File-format checks alone cannot show that: a Jellyfin server silently drops any
  version whose `targetAbi` is above its own version.
- **No cross-repository write tokens and immutable history:** plugin source
  repositories have no write access here, and no release App or personal access token
  is needed. Published versions stay immutable; failed checks leave `manifest.json`
  unchanged, and broken releases are fixed by publishing a new version rather than
  editing checksums, download URLs or older entries.

## Architecture

```mermaid
%%{init: {'theme':'base','themeVariables':{'primaryColor':'#111a35','primaryTextColor':'#e2e8f0','primaryBorderColor':'#06b6d4','lineColor':'#3b82f6','secondaryColor':'#111a35','tertiaryColor':'#111a35'}}}%%
flowchart LR
    release["Immutable signed plugin release"]:::cyan
    allowlist["Allowlist (plugins.json)"]:::violet
    updater["Updater provenance + ZIP checks"]:::blue
    pr["Bot PR + CI + Jellyfin server-check"]:::violet
    manifest["Published manifest.json"]:::cyan
    server["Jellyfin 12 server"]:::blue

    release --> updater
    allowlist --> updater
    updater --> pr
    pr --> manifest
    manifest --> server

    classDef cyan fill:#111a35,stroke:#06b6d4,stroke-width:2px,color:#e2e8f0
    classDef blue fill:#111a35,stroke:#3b82f6,stroke-width:2px,color:#e2e8f0
    classDef violet fill:#111a35,stroke:#8b5cf6,stroke-width:2px,color:#e2e8f0
```

When enabled, the updater runs at minutes 17 and 47 each hour (`17,47 * * * *`) and
supports manual dispatch. It opens a pull request changing only `manifest.json` with
this repository's `GITHUB_TOKEN` and dispatches CI on its branch once per head commit
as an early signal; required checks come from the pull request's own CI and CodeQL
runs, which a maintainer may need to approve before normal review and squash merge.
Once a day, `manifest-url.yml` also verifies that the raw URL above serves `main`'s
`manifest.json` and that a real Jellyfin server offers every entry. See
[docs/how-plugins-are-checked.md](docs/how-plugins-are-checked.md).

## Guides and reference

- [Home](docs/index.md): overview, manifest URL and quick steps.
- [Get started](docs/get-started.md): requirements, installation, updates, missing-entry
  checks and repository removal.
- [Plugins](docs/plugins.md): listed plugins, documentation address, source repository,
  releases and GUID.
- [How plugins are checked](docs/how-plugins-are-checked.md): before-merge and
  post-merge verification, updater polling schedule and immutability rules.
- [Add a plugin](docs/add-a-plugin.md): `plugins.json` allowlist contract,
  `release-helper` requirements and local verification for plugin authors.
- [Status](docs/status.md): what works, what is not promised, milestones and releases.
- [JellySin Last.fm site](https://jellysin.github.io/plugin-lastfm/): documentation for
  the listed Last.fm plugin.

## Contribute

Submit a pull request with a Conventional Commit title to change repository checks,
documentation or [`plugins.json`](plugins.json). Review the plugin's GUID, source
repository and signing workflow together before adding trust to `plugins.json`. Read
[CONTRIBUTING.md](CONTRIBUTING.md) and [docs/add-a-plugin.md](docs/add-a-plugin.md) for
local gate (`make verify-all`), branch ruleset (`strict: true`) and release details.

## Support

- Repository bugs and catalog questions:
  [GitHub Issues](https://github.com/jellysin/repo/issues).
- Plugin bugs and feature requests: open an issue in the plugin's own repository (for
  Last.fm, see
  [jellysin/plugin-lastfm issues](https://github.com/jellysin/plugin-lastfm/issues)).
- Security vulnerabilities (provenance bypasses, unexpected repository writes or
  credential exposure): use GitHub's **Report a vulnerability** action per
  [SECURITY.md](SECURITY.md).

## Roadmap and releases

- Planned repository work:
  [GitHub Milestones](https://github.com/jellysin/repo/milestones).
- Repository tooling releases and signed source archives:
  [GitHub Releases](https://github.com/jellysin/repo/releases) and
  [CHANGELOG.md](CHANGELOG.md).
- Plugin releases:
  [JellySin Last.fm releases](https://github.com/jellysin/plugin-lastfm/releases).

## Name

JellySin is Jellyfin plus sin, a little temptation for your media server; said JELLY-sin.

## Upstream and licence

This repository publishes a plugin catalog in the repository format consumed by
[Jellyfin](https://jellyfin.org/) 12 servers and verifies entries with
[jellysin/release-helper](https://github.com/jellysin/release-helper).

EUPL-1.2 covers this repository's source and documentation. See [LICENSE](LICENSE) and
[CONTRIBUTING.md](CONTRIBUTING.md).

<!-- praetor:readme-governance:start -->
[![HISS Adopted][praetor-hiss-badge]][praetor-hiss-agents]

Praetor manages this repository's declared governance policy. This managed
block records adoption state; it is not a verification certificate.

**Verification**: `make verify-all` runs the repository's configured
verification cascade.

**HISS Audit**: `praetorctl audit` enforces policy, generated-surface
integrity, and the debt ratchet.

**Context Sync**: `praetorctl compile-context --verify` verifies every
generated agent context against `AGENTS.md`.

**Debt Baseline**: `.standards-baseline.json` anchors the debt ratchet at
0 recorded infractions; audit forbids growth.

[praetor-hiss-badge]: https://img.shields.io/badge/Standards-HISS%20Adopted-blue
[praetor-hiss-agents]: https://github.com/jellysin/repo/blob/HEAD/AGENTS.md
<!-- praetor:readme-governance:end -->
