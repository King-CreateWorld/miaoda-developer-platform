#!/bin/sh
# Upload zip for the WorkBuddy skill.
# The archive root is miaoda-app-builder (the skill name). The source directory
# name is left unchanged. tests/, this README, this script, bytecode, and
# .DS_Store are omitted.
set -eu

root=$(CDPATH= cd -- "$(dirname "$0")" && pwd)
out=${1:-"$root/../miaoda-app-builder.zip"}
case $out in
  /*) ;;
  *) out=$(CDPATH= cd -- "$(dirname "$out")" && pwd)/$(basename "$out") ;;
esac
if [ -e "$out" ]; then
  printf '%s\n' "output already exists: $out" >&2
  exit 1
fi

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
dest=$stage/miaoda-app-builder
mkdir -p "$dest"
tar -C "$root" \
  --exclude='./tests' \
  --exclude='./README.md' \
  --exclude='./build.sh' \
  --exclude='__pycache__' \
  --exclude='*.pyc' \
  --exclude='.DS_Store' \
  -cf - . | tar -C "$dest" -xf -
(
  cd "$stage"
  zip -r -q "$out" miaoda-app-builder
)
printf '%s\n' "$out"
