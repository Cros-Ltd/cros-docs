#!/usr/bin/env bash
# Checks AuraDE attribution in each given repo.
# Usage: check-attribution.sh <repo...>
# Fails if LICENSE is missing, or if NOTICE exists without the required strings.
set -u

fail=0

if [ "$#" -eq 0 ]; then
  echo "usage: $0 <repo...>" >&2
  exit 1
fi

for repo in "$@"; do
  if [ ! -f "$repo/LICENSE" ]; then
    echo "FAIL: $repo has no LICENSE" >&2
    fail=1
  fi
  if [ -f "$repo/NOTICE" ]; then
    if ! grep -qF "AuraDE Contributors" "$repo/NOTICE"; then
      echo "FAIL: $repo/NOTICE has no 'AuraDE Contributors'" >&2
      fail=1
    fi
    if ! grep -qF "https://github.com/Cam396/aurade" "$repo/NOTICE"; then
      echo "FAIL: $repo/NOTICE has no 'https://github.com/Cam396/aurade'" >&2
      fail=1
    fi
  fi
done

if [ "$fail" -eq 0 ]; then
  echo "OK: attribution valid in $*"
fi
exit "$fail"
