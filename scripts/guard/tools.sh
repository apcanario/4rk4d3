#!/bin/sh
# Put the pinned tools in <folder>. Usage: tools.sh [<folder> [secrets|workflows|all]]
# Default: all, in .git/guard/bin, where a local verify.sh looks. CI gives a folder.
# gitleaks: container image by digest; without Docker its Go module by version. actionlint: Go module by version. Go
# checks both with its checksum database. zizmor: PyPI wheel by hash (Linux x86_64).
set -eu
GITLEAKS_GO="github.com/zricethezav/gitleaks/v8@v8.30.1"
GITLEAKS="zricethezav/gitleaks:v8.30.1@sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f"
ACTIONLINT="github.com/rhysd/actionlint/cmd/actionlint@v1.7.12"
ZIZMOR="zizmor==1.33.1 --hash=sha256:49eb92a95347e7da58c3123e4d5b297dbb6fe8ecc328e9db68df14c08e25e151"
dir=${1:-$(git rev-parse --absolute-git-dir)/guard/bin}
what=${2:-all}
mkdir -p "$dir"
bin=$(cd "$dir" && pwd)
case "$what" in secrets|all)
  if docker info >/dev/null 2>&1; then
    id=$(docker create "$GITLEAKS")
    docker cp "$id:/usr/bin/gitleaks" "$bin/gitleaks"
    docker rm "$id" >/dev/null
  else
    GOBIN="$bin" go install "$GITLEAKS_GO"
  fi ;;
esac
case "$what" in workflows|all)
  GOBIN="$bin" go install "$ACTIONLINT"
  python3 -m venv "$bin/venv"
  echo "$ZIZMOR" > "$bin/zizmor.txt"
  "$bin/venv/bin/pip" install -q --no-deps --require-hashes -r "$bin/zizmor.txt"
  ln -sf "$bin/venv/bin/zizmor" "$bin/zizmor" ;;
esac
