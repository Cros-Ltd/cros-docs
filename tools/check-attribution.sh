#!/usr/bin/env bash
# Verifica a atribuição ao AuraDE em cada repo informado.
# Uso: check-attribution.sh <repo...>
# Falha se faltar LICENSE, ou se NOTICE existir sem as strings obrigatórias.
set -u

fail=0

if [ "$#" -eq 0 ]; then
  echo "uso: $0 <repo...>" >&2
  exit 1
fi

for repo in "$@"; do
  if [ ! -f "$repo/LICENSE" ]; then
    echo "FAIL: $repo sem LICENSE" >&2
    fail=1
  fi
  if [ -f "$repo/NOTICE" ]; then
    if ! grep -qF "AuraDE Contributors" "$repo/NOTICE"; then
      echo "FAIL: $repo/NOTICE sem 'AuraDE Contributors'" >&2
      fail=1
    fi
    if ! grep -qF "https://github.com/Cam396/aurade" "$repo/NOTICE"; then
      echo "FAIL: $repo/NOTICE sem 'https://github.com/Cam396/aurade'" >&2
      fail=1
    fi
  fi
done

if [ "$fail" -eq 0 ]; then
  echo "OK: atribuição válida em $*"
fi
exit "$fail"
