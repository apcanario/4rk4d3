#!/bin/sh
# The one entry for the Stop hook and for CI. Options: --base <ref>, --ci.
exec sh "$(dirname "$0")/run.sh" verify "$@"
