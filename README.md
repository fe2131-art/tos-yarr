# Yarr for TOS 7 (TerraMaster App Center package)

A TOS 7 **Docker application package** for
[Yarr](https://github.com/nkanaev/yarr) — a minimalist, open-source
web feed reader: add RSS and Atom feeds, read them in a clean
three-pane view, star favourites, and import or export subscriptions
as OPML — for TerraMaster NAS devices running TOS 7.0+.

Single container. Packaged from the official Yarr Docker image on
Docker Hub, `nkanaev/yarr:v2.9` (MIT License). The server boots with
an empty database and the user adds feeds from the web UI — no CLI
step and no config file is needed. There is no login by default:
anyone who can reach the app can read and manage the feeds, so keep
it on the local network (see the listing text for details). No
default password exists upstream and none is shipped in the package.
Note: setting `YARR_AUTH` would add a login, but the login cookie is
set with the `Secure` flag, so browsers drop it over the plain-HTTP
LAN connection TOS serves — a packaged credential could not even log
in, which is why the package leaves auth unset.

## Package contents

The submitted package (`yarr-fe2131art.tar.gz`, attached to
this repository's Releases) follows the TOS 7 Application
Development Guide, Chapter 9 (Docker Development) and contains
exactly four files:

| File | Description |
|---|---|
| `config.ini` | Application metadata (JSON) |
| `yarr-fe2131art.lang` | Multilingual listing text (26 languages) |
| `yarr-fe2131art.svg` | Application icon (original artwork, drawn for this package) |
| `docker-compose.yml` | Container orchestration (Compose Spec 3.8) |

The package runs the **official upstream Docker image**
`nkanaev/yarr:v2.9` (multi-architecture: `linux/amd64` +
`linux/arm64`), pinned to a fixed version tag. The image ships no
healthcheck of its own, so the compose adds one: a wget probe of
the server's own `/` page (the image is Alpine-based and ships
busybox wget, no curl). The image's own Cmd is load-bearing
(`yarr -addr 0.0.0.0:7070 -db /data/yarr.db`) and is not
overridden: the binary defaults to loopback and to
`~/.config/yarr/storage.db`.

Web UI port: **18113** (host) → 7070 (container). The package mounts
one subdirectory of the TOS data folder: `data/` (the SQLite
database `yarr.db` — feeds, folders, items, read/star state and
settings — plus its WAL files; the app's entire state). The image
runs as root by design (no User in the image config) and the
entrypoint is the yarr binary itself, so the compose sets no `user:`
field.

## Rebuilding

`build_packages.py` rebuilds the dual-architecture packages from
`src/yarr/` (same builder the upstream packaging used):

```sh
python3 build_packages.py [--publisher "Developer Name"]
```

The build is deterministic: rebuilding the same sources reproduces
the same sha256 for both archives.

## Privacy policy

Privacy policy: this package stores all application data only in its TOS data folder on this NAS. The packager collects no personal data. Retention period: data is retained only until the user deletes it in the application or uninstalls with data deletion; nothing is retained by the packager. User rights: users can access, correct and delete all of their data at any time through the application and the NAS file manager. Deletion channel: delete the data in the application, remove the app data folder in the NAS file manager, or uninstall with data deletion. Third-party sharing: no data is shared with third parties except as stated in the third-party API disclosure below, and the data actually sent at runtime is limited to what that disclosure states. Security measures: keep the NAS and this application updated, protect the NAS account with a strong password, and use the application on a trusted network. Privacy policy URL: https://github.com/fe2131-art/tos-yarr#privacy-policy

## Licence

Upstream licence: MIT (full text in `upstream-LICENSE.txt`).
This packaging is not affiliated with or endorsed by the upstream project; all trademarks belong to their owners.

## Third-party API disclosure

Third-party API disclosure: this packaging adds no third-party API calls, analytics or telemetry of its own. Any external connections are made by the upstream application itself as part of its own features (such as integrations, notifications or update checks that the user configures or enables), sending only the data needed for those features to the destinations involved; see the upstream documentation linked above for details.
