#!/bin/sh
# CI only: put the pinned tools in <folder>. Usage: tools.sh <folder> secrets|workflows|all
# gitleaks: container image by digest. actionlint: Go module by version, checked by Go's checksum database.
# zizmor: PyPI wheel by hash.
set -eu
GITLEAKS="zricethezav/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f"
ACTIONLINT="github.com/rhysd/actionlint/cmd/actionlint@v1.7.12"
ZIZMOR="zizmor==1.33.1 --hash=sha256:49eb92a95347e7da58c3123e4d5b297dbb6fe8ecc328e9db68df14c08e25e151"
mkdir -p "$1"
bin=$(cd "$1" && pwd)
case "$2" in secrets|all)
  id=$(docker create "$GITLEAKS")
  docker cp "$id:/usr/bin/gitleaks" "$bin/gitleaks"
  docker rm "$id" >/dev/null ;;
esac
case "$2" in workflows|all)
  GOBIN="$bin" go install "$ACTIONLINT"
  python3 -m venv "$bin/venv"
  echo "$ZIZMOR" > "$bin/zizmor.txt"
  "$bin/venv/bin/pip" install -q --no-deps --require-hashes -r "$bin/zizmor.txt"
  ln -sf "$bin/venv/bin/zizmor" "$bin/zizmor" ;;
esac
