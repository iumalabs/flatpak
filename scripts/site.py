#!/usr/bin/env python3
"""Write the page, the .flatpakrepo file and one .flatpakref file per app into site/."""

import base64
import json
import os
import pathlib
import shutil
import xml.etree.ElementTree as ET
from html import escape
from string import Template

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
ADDRESS = os.environ.get("SITE_ADDRESS", "https://flatpak.iuma.dev").rstrip("/")
FLATHUB = "https://dl.flathub.org/repo/flathub.flatpakrepo"

APP = Template("""
    <article id="$id">
      <div class="about">
        <img class="icon" src="icons/$id.svg" alt="" width="64" height="64">
        <h2>$name</h2>
        <p class="version">Version $version</p>
        <p>$summary</p>
        $description
        <p class="actions"><a class="button" href="$id.flatpakref">Install</a> <a href="$homepage">Source code</a></p>
        <p>Or in a terminal:</p>
        <pre><code>flatpak install --user $address/$id.flatpakref</code></pre>
      </div>
      <div class="shots">$screenshots</div>
    </article>""")


def text(element, path: str) -> str:
    return " ".join((element.findtext(path) or "").split())


def describe(element) -> str:
    """The paragraphs and lists of a metainfo description, as HTML."""
    parts = []
    for child in element if element is not None else []:
        if child.tag == "p":
            parts.append(f"<p>{escape(' '.join(''.join(child.itertext()).split()))}</p>")
        elif child.tag in ("ul", "ol"):
            items = "".join(f"<li>{escape(' '.join(''.join(li.itertext()).split()))}</li>" for li in child)
            parts.append(f"<{child.tag}>{items}</{child.tag}>")
    return "\n        ".join(parts)


def app_html(app_id: str) -> str:
    source = ROOT / "work" / app_id / "src"
    info = ET.parse(source / "data" / f"{app_id}.metainfo.xml").getroot()
    (SITE / "icons").mkdir(exist_ok=True)
    shutil.copy(source / "data" / f"{app_id}.svg", SITE / "icons")
    screenshots = "".join(
        f'<img src="{escape(text(shot, "image"))}" alt="{escape(text(shot, "caption"))}">'
        for shot in info.iterfind("screenshots/screenshot")
    )
    return APP.substitute(
        id=app_id,
        name=escape(text(info, "name")),
        version=escape((ROOT / "work" / app_id / "release").read_text().split()[0].removeprefix("v")),
        summary=escape(text(info, "summary")),
        description=describe(info.find("description")),
        homepage=escape(text(info, "url[@type='homepage']")),
        address=escape(ADDRESS),
        screenshots=screenshots,
    )


def main() -> None:
    key = base64.b64encode((ROOT / "work/key.gpg").read_bytes()).decode()
    ids = [app["id"] for app in json.loads((ROOT / "apps.json").read_text())]

    (SITE / "iumalabs.flatpakrepo").write_text(
        f"[Flatpak Repo]\nTitle=iumalabs\nUrl={ADDRESS}/repo/\nHomepage={ADDRESS}/\n"
        f"Comment=Packages of the iumalabs projects\nDefaultBranch=stable\nGPGKey={key}\n"
    )
    for app_id in ids:
        (SITE / f"{app_id}.flatpakref").write_text(
            f"[Flatpak Ref]\nName={app_id}\nBranch=stable\nTitle={app_id} from iumalabs\nIsRuntime=false\n"
            f"Url={ADDRESS}/repo/\nSuggestRemoteName=iumalabs\nRuntimeRepo={FLATHUB}\nGPGKey={key}\n"
        )
    page = Template((ROOT / "page.html").read_text())
    (SITE / "index.html").write_text(
        page.substitute(apps="".join(app_html(app_id) for app_id in ids), address=escape(ADDRESS))
    )
    # An empty list, so that the deployment does not leave out files of the repository.
    (SITE / ".assetsignore").write_text("")
    # Same content type for a click in the browser as for the store.
    (SITE / "_headers").write_text(
        "/*.flatpakref\n  Content-Type: application/vnd.flatpak.ref\n"
        "/*.flatpakrepo\n  Content-Type: application/vnd.flatpak.repo\n"
    )


if __name__ == "__main__":
    main()
