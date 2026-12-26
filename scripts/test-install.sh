#!/usr/bin/env bash
# Serves site/ on this computer and installs every app from it, with the signatures checked.
set -euo pipefail
cd "$(dirname "$0")/.."

python3 -m http.server 8080 --bind 127.0.0.1 --directory site > /dev/null 2>&1 &
server=$!
trap 'kill "$server"' EXIT
until curl -fsS -o /dev/null http://127.0.0.1:8080/; do sleep 0.2; done

for id in $(jq -r '.[].id' apps.json); do
  flatpak install --user --noninteractive --from "http://127.0.0.1:8080/$id.flatpakref"
  flatpak info --user "$id"
done
