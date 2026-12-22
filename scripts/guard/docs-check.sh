#!/bin/sh
# Fails when source changed and the changelog or the hand-off file did not. Option: --base <ref>.
exec sh "$(dirname "$0")/run.sh" docs-check "$@"
