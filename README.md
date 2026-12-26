# flatpak

Flatpak repository of the iumalabs projects: <https://flatpak.iuma.dev>

![The page with the packages](.github/screenshots/page.png)

| Package | Source |
| --- | --- |
| `io.github.iumalabs.CosmicExtAppletUps` | [cosmic-ext-applet-ups](https://github.com/iumalabs/cosmic-ext-applet-ups) |

```bash
flatpak install --user https://flatpak.iuma.dev/io.github.iumalabs.CosmicExtAppletUps.flatpakref
```

New versions come with `flatpak update`. Only `x86_64` is built.

## How it works

1. `scripts/prepare.py` fetches the latest GitHub release of every app in `apps.json` and lists its crates.
2. `scripts/build.sh` builds the apps whose latest release is not published yet, without a network. The others keep their published package.
3. `scripts/sign.sh` signs the result.
4. `scripts/site.py` writes the page and the files for the installation.
5. `cf deploy site` puts everything on Cloudflare, as a Worker without code.

The workflow `publish` does this every three hours, after a change here, and by hand:

```bash
gh workflow run publish.yml -R iumalabs/flatpak
```

GitHub turns schedules off after 60 days without a commit in the repository. It sends an e-mail before that.

## Add an app

The app needs GitHub releases and these files, named after its ID: `flatpak/<id>.json`, `data/<id>.metainfo.xml` and `data/<id>.svg`. Then add it to `apps.json`.

## Secrets

In the environment `production`:

| Name | Content |
| --- | --- |
| `FLATPAK_GPG_KEY` | The secret key that signs the packages, as text, without a passphrase |
| `CLOUDFLARE_API_TOKEN` | A token that can edit Workers and their domains |
| `CLOUDFLARE_ACCOUNT_ID` | The account |

Keep a copy of the signing key. With a new key, everyone has to add the repository again.

## Build on a computer

Needs `uv` and `org.flatpak.Builder` from Flathub:

```bash
scripts/prepare.py
flatpak run --env=FLATPAK_USER_DIR="$HOME/.local/share/flatpak" --command=bash org.flatpak.Builder scripts/build.sh
```
