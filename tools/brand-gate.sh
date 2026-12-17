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
# Crédito de atribuição: linha com este link é sempre permitida (idem).
credit='github.com/Cam396/au'"rade"
fail=0

for target in "$@"; do
  # Ignores: o do alvo e os de subdiretórios (um por repo, se houver).
  ignore_files=()
  if [ -d "$target" ]; then
    while IFS= read -r ig; do
      [ -n "$ig" ] && ignore_files+=("$ig")
    done < <(find "$target" -name '.brand-gate-ignore' -not -path '*/.git/*' 2>/dev/null || true)
  fi

  # Expande cada glob do ignore para caminhos absolutos.
  excluded=()
  if [ "${#ignore_files[@]}" -gt 0 ]; then
    for ig in "${ignore_files[@]}"; do
      igdir=$(dirname "$ig")
      while IFS= read -r line || [ -n "$line" ]; do
        case "$line" in ''|'#'*) continue ;; esac
        shopt -s nullglob globstar
        # Glob intencional: $line vem do arquivo de ignore.
        # shellcheck disable=SC2086
        for match in "$igdir"/$line; do
          excluded+=("$(readlink -f "$match")")
        done
        shopt -u nullglob globstar
      done < "$ig"
    done
  fi

  hits=$(grep -rnIiE "$pattern" "$target" \
    --exclude-dir='.git' \
    --exclude='NOTICE' \
    --exclude='attribution.md' \
    --exclude='TRIAGE.md' \
    --exclude='rename-map.tsv' \
    | grep -v ':[0-9][0-9]*:From: ' \
    | grep -vF "$credit" || true)
  if [ -n "$hits" ] && [ "${#excluded[@]}" -gt 0 ]; then
    kept=""
    while IFS= read -r hit; do
      f=${hit%%:*}
      skip=0
      for e in "${excluded[@]}"; do
        if [ "$(readlink -f "$f")" = "$e" ]; then
          skip=1
          break
        fi
      done
      if [ "$skip" -eq 0 ]; then
        kept="${kept}${hit}"$'\n'
      fi
    done <<< "$hits"
    hits=${kept%$'\n'}
  fi
  if [ -n "$hits" ]; then
    printf '%s\n' "$hits"
    fail=1
  fi
done

exit "$fail"
