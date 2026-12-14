#!/usr/bin/env bash
# ------------------------------------------------------------------
# FAROL — gera a figura PNG em alta resolucao a partir do JSON,
# sem abrir o navegador na mao.
#
#   bash src/render_png.sh dados/dados-baremetal-q4s4.json saida/figura.png 3
#
# Argumentos:
#   $1  JSON da edicao            (padrao: dados/dados-q4s4.json)
#   $2  PNG de saida              (padrao: saida/figura.png)
#   $3  escala (2, 3 ou 4)        (padrao: 3  -> 1800 px de largura)
#
# Requer google-chrome/chromium e python3. Usa o mesmo renderizador do
# painel (src/gerar_farol.py), entao a figura sai igualzinha a previa.
# ------------------------------------------------------------------
set -euo pipefail

RAIZ="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
JSON="${1:-$RAIZ/dados/dados-q4s4.json}"
PNG="${2:-$RAIZ/saida/figura.png}"
ESCALA="${3:-3}"

CHROME="$(command -v google-chrome || command -v chromium || command -v chromium-browser || true)"
[ -z "$CHROME" ] && { echo "erro: google-chrome/chromium nao encontrado"; exit 1; }

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$(dirname "$PNG")"

# 1) JSON -> HTML (mesmo renderizador do painel)
python3 "$RAIZ/src/gerar_farol.py" "$JSON" "$TMP/farol.html" >/dev/null

# 2) descobre a altura real do documento
python3 - "$TMP/farol.html" <<'PY'
import pathlib, sys
p = pathlib.Path(sys.argv[1])
html = p.read_text(encoding='utf-8')
sonda = "<script>addEventListener('load',()=>{document.title='ALTO'+document.documentElement.scrollHeight});</script>"
p.write_text(html.replace('</body>', sonda + '</body>'), encoding='utf-8')
PY

ALTURA="$("$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --virtual-time-budget=4000 --user-data-dir="$TMP/perfil" \
  --dump-dom "file://$TMP/farol.html" 2>/dev/null \
  | grep -o 'ALTO[0-9]*' | head -1 | tr -dc '0-9')"

if [ -z "${ALTURA:-}" ] || [ "$ALTURA" -lt 800 ]; then
  echo "erro: nao consegui medir a altura do documento (medido: '${ALTURA:-}')"; exit 1
fi
echo "documento: 600 x ${ALTURA}px"

# 3) captura na escala pedida
"$CHROME" --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --force-device-scale-factor="$ESCALA" \
  --window-size="600,$ALTURA" \
  --virtual-time-budget=4000 --user-data-dir="$TMP/perfil2" \
  --screenshot="$PNG" "file://$TMP/farol.html" 2>/dev/null

LARG=$((600*ESCALA))
echo "figura: $PNG"
python3 - "$PNG" "$LARG" <<'PY'
import struct, sys, pathlib
p = pathlib.Path(sys.argv[1])
d = p.read_bytes()[:33]
w, h = struct.unpack('>II', d[16:24])
print(f"resolucao: {w}x{h}px  ({p.stat().st_size/1024:.0f} KB)")
if w != int(sys.argv[2]):
    print(f"aviso: largura {w} diferente do esperado {sys.argv[2]}")
PY
