#!/usr/bin/env bash
# Builds every app whose latest release is not published yet into site/repo. Nothing is signed here.
# Usage: build.sh [address of the published site]
set -euo pipefail
cd "$(dirname "$0")/.."

live=${1:-}
repo=site/repo
branch=stable
arch=$(flatpak --default-arch)
changed=false

rm -rf site
mkdir -p site
ostree init --repo="$repo" --mode=archive

# Start from the published packages: an app without a new release keeps its commit, so nobody gets an
# update without changes.
if [ -n "$live" ] && curl -fsS -o /dev/null "$live/repo/config"; then
  ostree remote add --repo="$repo" --no-gpg-verify live "$live/repo"
  for id in $(jq -r '.[].id' apps.json); do
    ostree pull --repo="$repo" --mirror --depth=0 live "app/$id/$arch/$branch" || echo "$id is not published yet"
  done
  ostree remote delete --repo="$repo" live
else
  echo "Nothing is published yet"
fi

for id in $(jq -r '.[].id' apps.json); do
  release=$(cat "work/$id/release")
  published=$(ostree log --repo="$repo" "app/$id/$arch/$branch" 2>/dev/null || true)
  if [[ $published == *"$release"* ]]; then
    echo "$id: $release is published already"
    continue
  fi
  flatpak-builder --user --force-clean --delete-build-dirs --disable-rofiles-fuse \
    --install-deps-from=flathub --default-branch="$branch" --subject="$release" \
    --state-dir=work/state --repo="$repo" "work/$id/build" "work/$id/src/flatpak/$id.json"
  # Only the app is signed and published.
  ostree refs --repo="$repo" --delete "runtime/$id.Debug" "runtime/$id.Locale"
  changed=true
done

echo "changed=$changed" | tee -a "${GITHUB_OUTPUT:-/dev/null}"
