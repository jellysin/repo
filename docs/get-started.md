# Get started

Add the JellySin Plugin Repository to your Jellyfin 12 server to install and update
JellySin plugins from the web dashboard.

## Requirements

- A running **Jellyfin 12** server.
- Administrator access to the Jellyfin web dashboard.
- Outbound HTTPS access from the Jellyfin server to `raw.githubusercontent.com` (to
  read `manifest.json`), `github.com` and `release-assets.githubusercontent.com`
  (to download plugin release archives).
- A server version at or above the plugin version's `targetAbi`. Each entry in
  [`manifest.json`](https://github.com/jellysin/repo/blob/main/manifest.json) states
  its own `targetAbi`. JellySin Last.fm needs Jellyfin 12.4 or later from version 0.6.1
  on; its versions up to 0.5.0 run on Jellyfin 12.0 and later.

## Add the repository

Copy this repository URL:

<div class="ds-hero__code" markdown>

```text
https://raw.githubusercontent.com/jellysin/repo/main/manifest.json
```

</div>

<div class="vx-steps" markdown>

1. **Open plugin settings.** Sign in as an administrator and go to **Dashboard**.

1. **Open repositories.** Select **Plugins**, then **Manage Repositories**.

1. **Add the URL.** Select **New Repository**, name it `JellySin`, paste the URL
   above and save. Jellyfin asks you to confirm that you trust the source.

</div>

Installing any Jellyfin plugin runs its code inside your server. For updater-generated entries, provenance checks
confirm that the allowlisted workflow built the release, while source review remains
separate; see [How plugins are checked](how-plugins-are-checked.md).

## Install a plugin

1. In **Dashboard > Plugins**, show the **Available** plugins.
2. Select the plugin you want to install. See [Plugins](plugins.md) for what is listed
   here and where each plugin's own documentation lives.
3. Choose an offered version and select **Install**.
4. Restart your Jellyfin server service or container so Jellyfin loads the plugin.
5. Open **Dashboard > Plugins** to configure the plugin.

## Updates

Published versions stay in `manifest.json` permanently. When a plugin publishes a new
verified release, the updater adds the new entry without removing older versions.

If the new entry's `targetAbi` is at or below your Jellyfin server version, Jellyfin
offers the update. If automatic updates are off, install the offered version in
**Dashboard > Plugins**. Once installation finishes, restart Jellyfin to load the
new version.

New upstream releases do not appear here immediately. The repository updater polls on a
twice-hourly schedule, and its pull request must pass CI and merge to `main` before the
public URL serves the new entry.

## What to check when a plugin is not offered

If a plugin or its newest release is missing from the **Available** plugins, check
these items first:

- **Server version and `targetAbi`:** A Jellyfin server silently drops any manifest
  entry whose `targetAbi` is higher than the server's own version. JellySin Last.fm
  0.6.1 needs Jellyfin 12.4, so a Jellyfin 12.0, 12.1, 12.2 or 12.3 server shows 0.5.0
  as its newest version. Upgrade Jellyfin to get the newer one.
- **Exact URL:** Confirm that the URL in **Manage Repositories** matches
  `https://raw.githubusercontent.com/jellysin/repo/main/manifest.json` with `https://`
  and no extra path characters.
- **Updater and CDN delay:** After an upstream release is published on GitHub, it
  enters `manifest.json` only after the scheduled updater runs, required pull request
  checks pass and the pull request merges. After merge, `raw.githubusercontent.com` can
  cache the previous file for a few minutes.
- **Outbound HTTPS from the server:** Check the Jellyfin server log for connection or
  TLS errors to `raw.githubusercontent.com`, `github.com` or
  `release-assets.githubusercontent.com`.

## Remove the repository

1. Open **Dashboard > Plugins** and select **Manage Repositories**.
2. Delete the `JellySin` repository entry.

Removing the repository URL stops Jellyfin from reading future catalog entries from
this manifest. Any plugin already installed on your server remains installed until you
uninstall it under **Dashboard > Plugins** and restart Jellyfin.
