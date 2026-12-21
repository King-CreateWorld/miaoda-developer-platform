#!/bin/sh
# Produce a ready-to-install npm archive without install scripts or network access.
set -eu
root=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
out=${1:-"$root/../dsh-plugin-miaoda.tgz"}
if [ -e "$out" ] || [ -L "$out" ]; then
  echo "output already exists: $out" >&2
  exit 1
fi
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
python3 "$root/scripts/export.py" "$stage/package" >/dev/null
(cd "$stage/package" && npm pack --offline --ignore-scripts --loglevel=error --cache "$stage/cache" --pack-destination "$stage" >/dev/null)
( set -C; cat "$stage"/*.tgz > "$out" )
printf '%s\n' "$out"
