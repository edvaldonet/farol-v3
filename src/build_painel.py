#!/usr/bin/env python3
"""Gera ../painel-farol.html (arquivo unico) embutindo o html2canvas.

Edite painel-src.html e rode:  python3 src/build_painel.py

A biblioteca vem de src/vendor/html2canvas.min.js quando existe. Se nao
existir (o pacote de transporte nao leva .js, porque filtro de e-mail recusa),
o proprio painel-farol.html anterior serve de fonte: ele ja tem a biblioteca
embutida. Assim o projeto continua reconstruivel sem o vendor.
"""
import pathlib
import re
from datetime import datetime

raiz = pathlib.Path(__file__).resolve().parent          # .../FAROL/src
projeto = raiz.parent                                   # .../FAROL
src = (raiz / "painel-src.html").read_text(encoding="utf-8")

if "<!--HTML2CANVAS-->" not in src:
    raise SystemExit("marcador <!--HTML2CANVAS--> nao encontrado em painel-src.html")

vendor = raiz / "vendor" / "html2canvas.min.js"
saida = projeto / "painel-farol.html"


def do_vendor():
    if vendor.exists():
        print(f"biblioteca: {vendor.relative_to(projeto)}")
        return vendor.read_text(encoding="utf-8")
    return None


def do_painel_atual():
    """Recupera o html2canvas de dentro do painel ja construido."""
    if not saida.exists():
        return None
    html = saida.read_text(encoding="utf-8")
    for bloco in re.findall(r"<script(?![^>]*src=)[^>]*>(.*?)</script>", html, re.S):
        if "html2canvas" in bloco:
            print("biblioteca: recuperada de painel-farol.html (sem vendor)")
            return bloco
    return None


lib = do_vendor() or do_painel_atual()
if not lib:
    raise SystemExit(
        f"faltando {vendor} e nao consegui recuperar a biblioteca de {saida}.\n"
        "Restaure src/vendor/html2canvas.min.js ou um painel-farol.html valido."
    )

# carimbo do build: quem abriu um arquivo antigo vê a data aqui e sabe que
# precisa recarregar. Serve também para o relato de bug dizer a versão.
carimbo = datetime.now().strftime("%Y-%m-%d %H:%M")
html = src.replace("<!--BUILD-->", carimbo)
if "<!--BUILD-->" not in src:
    print("aviso: marcador <!--BUILD--> ausente; o carimbo nao foi aplicado")
saida.write_text(html.replace("<!--HTML2CANVAS-->", f"<script>{lib}</script>"), encoding="utf-8")
print(f"ok: {saida} ({saida.stat().st_size/1024:.0f} KB)")
