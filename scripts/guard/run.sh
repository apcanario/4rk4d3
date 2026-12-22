#!/bin/sh
# Find a Python 3.11+ (Linux, Windows Git Bash) and run guard.py with the arguments. Exit 3: no Python.
here=$(dirname "$0")
for p in python3 python py; do
  if "$p" -c 'import tomllib' >/dev/null 2>&1; then
    PYTHONUTF8=1 exec "$p" "$here/guard.py" "$@"
  fi
done
echo "guard: no Python 3.11 or newer found" >&2
exit 3
