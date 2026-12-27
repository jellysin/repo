---
hide: [navigation, toc]
---

<div class="vx-hero" markdown>

<div class="vx-hero__intro" markdown>

# JellySin Plugin Repository

Connect your [Jellyfin](https://jellyfin.org/) server to [Last.fm](https://www.last.fm/).
Add the catalog once as a Jellyfin 12 administrator, then install and update
the plugin from your dashboard.

[Install JellySin Last.fm](get-started.md){ .md-button .md-button--primary }
[Browse plugins](plugins.md){ .md-button }

</div>

<div class="vx-hero__command" markdown>

Plugin repository URL for Jellyfin 12:

```text
https://raw.githubusercontent.com/jellysin/repo/main/manifest.json
```

</div>

</div>

## Start here

<div class="vx-steps" markdown>

1. **Copy the URL.** Copy the `manifest.json` URL from the box at the top of this page.

1. **Add the repository.** In **Dashboard > Plugins**, select **Manage
   Repositories**, then **New Repository**, and paste the URL.

1. **Install a plugin.** Go back to **Plugins**, show the **Available** ones and
   install a JellySin plugin.

1. **Restart Jellyfin.** Restart the server so Jellyfin loads the installed plugin.

</div>

## Plugins

The repository currently lists **JellySin Last.fm**, which connects Jellyfin 12 music
playback with Last.fm listening, favourites, metadata, discovery and playlists. Version
0.6.1 needs Jellyfin 12.4 or later; Jellyfin 12.0 to 12.3 is offered version 0.5.0. See [Plugins](plugins.md) for links and
identifiers.

## How a plugin gets listed

The catalog updater verifies release provenance and inspects each archive before
proposing a version. Direct manifest edits go through the catalog and server checks
only. See [how plugins are checked](how-plugins-are-checked.md).

<div class="vx-figure" markdown>

![Plugin release verification flow](assets/how-it-works.light.svg#only-light)
![Plugin release verification flow](assets/how-it-works.dark.svg#only-dark)

</div>

## The name

JellySin is Jellyfin plus sin, a little temptation for your media server; said
JELLY-sin.

See [Status](status.md) for what works today and what is not promised.
