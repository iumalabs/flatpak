#!/usr/bin/env bash
# Signs site/repo with the only secret key in the keyring and writes the public key to work/key.gpg.
set -euo pipefail
cd "$(dirname "$0")/.."

key=$(gpg --batch --list-secret-keys --with-colons | awk -F: '$1 == "fpr" { print $10; exit }')
[ -n "$key" ] || { echo "No secret key" >&2; exit 1; }
mkdir -p work
gpg --batch --yes --output work/key.gpg --export "$key"

for id in $(jq -r '.[].id' apps.json); do
  flatpak build-sign --gpg-sign="$key" site/repo "$id" stable
done
flatpak build-update-repo --gpg-sign="$key" --title=iumalabs --default-branch=stable \
  --generate-static-deltas --prune site/repo
rm -rf site/repo/tmp site/repo/.lock
