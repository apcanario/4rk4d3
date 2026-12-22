#!/bin/sh
# SessionStart hook: print the hand-off file. Works in Git Bash and Linux.
cat docs/NEXT.md 2>/dev/null | head -c 9000
