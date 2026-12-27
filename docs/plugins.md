# Plugins

## JellySin Last.fm

Track what you play in [Jellyfin](https://jellyfin.org/) on
[Last.fm](https://www.last.fm/) and explore favourites, discovery and playlists.

[Install the plugin](get-started.md) ·
[Connect your account](https://jellysin.github.io/plugin-lastfm/get-started/) ·
[Source code](https://github.com/jellysin/plugin-lastfm)

The [allowlist](https://github.com/jellysin/repo/blob/main/plugins.json) and
[public catalog](https://github.com/jellysin/repo/blob/main/manifest.json) identify
this plugin by its GUID, `2034650d-a290-4a16-b195-89fb44cfb932`.

## Releases and Jellyfin compatibility

Available plugin versions, release notes and signed assets are published on
[JellySin Last.fm releases](https://github.com/jellysin/plugin-lastfm/releases).

Each version entry in
[`manifest.json`](https://github.com/jellysin/repo/blob/main/manifest.json) declares
its own `targetAbi`:

- **JellySin Last.fm** requires **Jellyfin 12.4 or later** from version 0.6.1 on. Its
  versions up to 0.5.0 run on Jellyfin 12.0 and later.
- A Jellyfin server silently drops any entry whose `targetAbi` is above the server's
  own version, while still offering older listed entries that match its version.

To install a listed plugin, follow [Get started](get-started.md). To learn how each
release is verified before listing, read
[How plugins are checked](how-plugins-are-checked.md). Plugin authors can follow
[Add a plugin](add-a-plugin.md).
