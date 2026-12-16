#!/bin/sh
# Upload zip for the WorkBuddy connector.
# The zip root is the connector root. Only the files the connector loads are
# included: cli.json, connector-meta.json, icon.svg, and skills/.
set -eu

root=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
cd "$root"
out=${1:-"$root/../miaoda-connector.zip"}
case $out in
  /*) ;;
  *) out=$(CDPATH= cd -- "$(dirname "$out")" && pwd)/$(basename "$out") ;;
esac
if [ -e "$out" ]; then
  printf '%s\n' "output already exists: $out" >&2
  exit 1
fi

zip -r -q "$out" cli.json connector-meta.json icon.svg skills -x '*.DS_Store'
printf '%s\n' "$out"
