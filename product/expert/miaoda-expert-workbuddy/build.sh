#!/bin/sh
# Upload zip for the WorkBuddy expert.
# The zip root is the plugin root: .codebuddy-plugin, agents, and avatars.
# This README and this script are not in that list.
set -eu

root=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
cd "$root"
out=${1:-"$root/../miaoda-expert.zip"}
case $out in
  /*) ;;
  *) out=$(CDPATH= cd -- "$(dirname "$out")" && pwd)/$(basename "$out") ;;
esac
if [ -e "$out" ]; then
  printf '%s\n' "output already exists: $out" >&2
  exit 1
fi

zip -r -q "$out" .codebuddy-plugin agents avatars -x '*.DS_Store'
printf '%s\n' "$out"
