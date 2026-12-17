#!/usr/bin/env bash
# Gate de marca: lista ocorrências de termos proibidos e sai com 1.
# Uso: brand-gate.sh <path...>
set -u

if [ "$#" -eq 0 ]; then
  echo "uso: $0 <path...>" >&2
  exit 1
fi

# Montado por concatenação para o script não acusar a si mesmo.
pattern='aura'"de"'|pacm'"an"'|archlin'"ux"'|chromium'"os-ash"
fail=0

for target in "$@"; do
  hits=$(grep -rnIiE "$pattern" "$target" \
    --exclude='NOTICE' \
    --exclude='attribution.md' \
    --exclude='TRIAGE.md' \
    --exclude='rename-map.tsv' \
    | grep -v ':[0-9][0-9]*:From: ' || true)
  if [ -n "$hits" ]; then
    printf '%s\n' "$hits"
    fail=1
  fi
done

exit "$fail"
