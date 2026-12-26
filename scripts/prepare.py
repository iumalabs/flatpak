#!/usr/bin/env python3
"""Fetch the latest release of every app in apps.json into work/<id>/src."""

import json
import os
import pathlib
import shutil
import subprocess
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Runs a script with its dependencies: "pipx run" in CI, "uv run --script" on a computer with uv.
RUNNER = ["uv", "run", "--quiet", "--script"] if shutil.which("uv") else ["pipx", "run"]


def latest_release(repository: str) -> str:
    request = urllib.request.Request(f"https://api.github.com/repos/{repository}/releases/latest")
    if token := os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["tag_name"]


def main() -> None:
    for app in json.loads((ROOT / "apps.json").read_text()):
        tag = latest_release(app["repository"])
        work = ROOT / "work" / app["id"]
        source = work / "src"
        shutil.rmtree(work, ignore_errors=True)
        work.mkdir(parents=True)
        url = f"https://github.com/{app['repository']}.git"
        subprocess.run(
            ["git", "-c", "advice.detachedHead=false", "clone", "-q", "--depth=1", "--branch", tag, url, source],
            check=True,
        )
        commit = subprocess.run(
            ["git", "-C", source, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
        ).stdout.strip()
        # Flatpak builds without a network, so every crate has to be listed first.
        if (source / "Cargo.lock").exists():
            subprocess.run(
                [*RUNNER, ROOT / "scripts/flatpak-cargo-generator.py", source / "Cargo.lock"]
                + ["-o", source / "flatpak/cargo-sources.json"],
                check=True,
            )
        (work / "release").write_text(f"{tag} {commit}\n")
        print(app["id"], tag, commit)


if __name__ == "__main__":
    main()
