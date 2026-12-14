#!/usr/bin/env bash
# ------------------------------------------------------------------
# FAROL — snapshot versionado antes de mexer em qualquer coisa.
#
#   bash src/backup.sh              cria um snapshot agora
#   bash src/backup.sh listar       lista os snapshots
#   bash src/backup.sh restaurar    volta o ultimo snapshot
#   bash src/backup.sh restaurar 2  volta o snapshot N da lista
#   bash src/backup.sh limpar       apaga tudo menos os 20 mais novos
#
# Snapshots ficam em .backup/<data-hora>/ e sao .tar.gz leves:
# nao copiam vendor/ nem chat.json.
# ------------------------------------------------------------------
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="$RAIZ/.backup"
ACAO="${1:-criar}"
mkdir -p "$DEST"

criar() {
  local ts dir
  ts="$(date +%Y%m%d-%H%M%S)"
  dir="$DEST/$ts"
  mkdir -p "$dir"
  # tudo que e editavel a mao (fora vendor e chat)
  for item in painel-farol.html LEIA-ME.md dados entrada saida historico; do
    [ -e "$RAIZ/$item" ] && cp -r "$RAIZ/$item" "$dir/" 2>/dev/null || true
  done
  if [ -d "$RAIZ/src" ]; then
    mkdir -p "$dir/src"
    cp -r "$RAIZ/src/." "$dir/src/" 2>/dev/null || true
    rm -rf "$dir/src/vendor"
  fi
  # manifesto
  {
    echo "criado em: $(date '+%d/%m/%Y %H:%M:%S')"
    echo "host: $(hostname)"
    echo
    ( cd "$RAIZ" && find . -maxdepth 2 \( -name vendor -o -name .backup -o -name chat.json \) -prune -o \
        -type f -printf '%10s  %p\n' | sort -k2 )
  } > "$dir/MANIFESTO.txt"
  echo "snapshot criado: .backup/$ts"
  du -sh "$dir" | awk '{print "tamanho: "$1}'
}

listar() {
  echo "Snapshots (mais novo primeiro):"
  local i=1
  for d in $(ls -1d "$DEST"/*/ 2>/dev/null | sort -r); do
    printf '  %2d) %-16s %s\n' "$i" "$(basename "$d")" "$(du -sh "$d" | cut -f1)"
    i=$((i+1))
  done
  [ "$i" = 1 ] && echo "  (nenhum ainda)"
  true
}

restaurar() {
  local n="${1:-1}"
  local alvo
  alvo="$(ls -1d "$DEST"/*/ 2>/dev/null | sort -r | sed -n "${n}p")"
  if [ -z "${alvo:-}" ]; then echo "snapshot $n nao existe"; exit 1; fi
  echo "restaurando de: $(basename "$alvo")"
  echo "ATENCAO: o estado atual sera salvo antes, em .backup/pre-restore-$(date +%Y%m%d-%H%M%S)"
  criar >/dev/null
  local guarda="$DEST/pre-restore-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$guarda"
  for item in painel-farol.html LEIA-ME.md dados entrada saida historico src; do
    [ -e "$RAIZ/$item" ] && cp -r "$RAIZ/$item" "$guarda/" 2>/dev/null || true
  done
  for item in painel-farol.html LEIA-ME.md dados entrada saida historico src; do
    if [ -e "$alvo/$item" ]; then
      rm -rf "$RAIZ/$item"
      cp -r "$alvo/$item" "$RAIZ/"
    fi
  done
  echo "restaurado. (backup do estado anterior em .backup/$(basename "$guarda"))"
}

limpar() {
  local manter="${1:-20}"
  local total
  total="$(ls -1d "$DEST"/*/ 2>/dev/null | wc -l)"
  if [ "$total" -le "$manter" ]; then echo "nada a limpar ($total snapshots)"; return; fi
  ls -1d "$DEST"/*/ | sort -r | tail -n "+$((manter+1))" | while read -r d; do
    rm -rf "$d"; echo "removido: $(basename "$d")"
  done
  echo "mantidos os $manter mais recentes"
}

case "$ACAO" in
  criar|snapshot) criar ;;
  listar|ls)      listar ;;
  restaurar|rollback) restaurar "${2:-1}" ;;
  limpar)         limpar "${2:-20}" ;;
  *) echo "uso: bash src/backup.sh [criar|listar|restaurar N|limpar N]"; exit 1 ;;
esac
