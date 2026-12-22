#!/bin/sh
# Upload zip for the QwenWork Skill.
# scripts/package_plugin.py owns the allowlist, including references/.
# This script only chooses the output path and refuses to overwrite an existing zip.
set -eu
[ "$#" -le 1 ] || { echo "usage: sh build.sh [output.zip]" >&2; exit 2; }

root=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
out=${1:-"$root/../miaoda-qwenwork.zip"}
case $out in
  /*) ;;
  *) out=$(CDPATH= cd -- "$(dirname "$out")" && pwd)/$(basename "$out") ;;
esac
if [ -e "$out" ]; then
  printf '%s\n' "output already exists: $out" >&2
  exit 1
fi

python3 "$root/scripts/package_plugin.py" "$out"
printf '%s\n' "$out"
