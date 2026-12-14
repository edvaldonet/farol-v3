#!/usr/bin/env python3
"""Gera a figura PNG em alta resolucao a partir do JSON, sem abrir o navegador.

Equivalente ao render_png.sh, porem em Python puro: roda no Windows com o
Python per-usuario (sem administrador) e nao precisa de bash, de pip nem de
nenhum pacote externo.

    py src\\render_png.py dados\\dados-baremetal-q4s4.json saida\\figura.png 3

Se o destino terminar em `.pdf`, gera PDF vetorial (texto selecionavel, zoom
sem perda) em vez de PNG:

    py src\\render_png.py dados\\dados-baremetal-q4s4.json saida\\farol.pdf

Argumentos:
    1  JSON da edicao       (padrao: dados/dados-q4s4.json)
    2  PNG ou PDF de saida  (padrao: saida/figura.png)
    3  escala: 2 a 6        (padrao: 3 -> 1800 px; 6 -> 3600 px, para celular)

Usa o mesmo renderizador do painel (gerar_farol.py), entao a figura sai
identica a previa. Requer Chrome ou Edge (os dois sao Chromium); a variavel
de ambiente CHROME pode apontar para o executavel.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gerar_farol  # noqa: E402  (depende do sys.path acima)

SONDA = (
    "<script>addEventListener('load',()=>{"
    "document.title='ALTO'+document.documentElement.scrollHeight});</script>"
)


def achar_navegador() -> str:
    candidatos = []
    proprio = os.environ.get("CHROME")
    if proprio:
        candidatos.append(proprio)

    if os.name == "nt":
        for base in (os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)"),
                     os.environ.get("LOCALAPPDATA")):
            if not base:
                continue
            candidatos.append(str(Path(base) / "Google/Chrome/Application/chrome.exe"))
        for base in (os.environ.get("PROGRAMFILES(X86)"), os.environ.get("PROGRAMFILES")):
            if not base:
                continue
            candidatos.append(str(Path(base) / "Microsoft/Edge/Application/msedge.exe"))
    elif sys.platform == "darwin":
        candidatos += [
            "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
            "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        ]
    else:
        for nome in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge"):
            caminho = shutil.which(nome)
            if caminho:
                candidatos.append(caminho)

    for caminho in candidatos:
        if caminho and Path(caminho).is_file():
            return caminho
    raise SystemExit(
        "erro: Chrome/Edge nao encontrado. Instale o Chrome ou aponte a variavel "
        "CHROME para o executavel (ex.: set CHROME=C:\\caminho\\chrome.exe)."
    )


def rodar(navegador: str, args: list[str]) -> str:
    """Executa o navegador headless e devolve o stdout decodificado."""
    base = [navegador, "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
            "--virtual-time-budget=4000"]
    for modo in ("--headless=new", "--headless"):
        r = subprocess.run(base + [modo] + args, capture_output=True)
        if r.returncode == 0 and r.stdout:
            return r.stdout.decode("utf-8", errors="replace")
    return ""


def medir_altura(navegador: str, html_base: str, tmp: Path) -> int:
    sonda = tmp / "sonda.html"
    sonda.write_text(html_base.replace("</body>", SONDA + "</body>"), encoding="utf-8")
    dom = rodar(navegador, ["--user-data-dir=" + str(tmp / "perfil1"),
                            "--dump-dom", sonda.as_uri()])
    achado = re.search(r"ALTO(\d+)", dom)
    altura = int(achado.group(1)) if achado else 0
    if altura < 800:
        raise SystemExit(
            f"erro: nao consegui medir a altura do documento (medido: {altura!r}). "
            "Verifique se o navegador abre em modo headless."
        )
    return altura


def gerar_pdf(navegador: str, html_base: str, destino: Path, altura: int, tmp: Path) -> None:
    """PDF vetorial: o texto continua vetor, entao o zoom nao perde nitidez."""
    fonte = tmp / "pdf.html"
    # pagina do tamanho exato da peca (600px de largura por altura real)
    fonte.write_text(
        html_base.replace(
            "</style>",
            f"@media print{{@page{{size:600px {altura}px;margin:0;}}"
            "html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact;}}}"
            "</style>",
        ),
        encoding="utf-8",
    )
    rodar(navegador, ["--user-data-dir=" + str(tmp / "perfil-pdf"),
                      "--no-pdf-header-footer",
                      "--print-to-pdf-no-header",
                      f"--print-to-pdf={destino}", fonte.as_uri()])


def main(argv: list[str]) -> int:
    origem = Path(argv[1]) if len(argv) > 1 else RAIZ / "dados" / "dados-q4s4.json"
    destino = Path(argv[2]) if len(argv) > 2 else RAIZ / "saida" / "figura.png"
    escala = int(argv[3]) if len(argv) > 3 else 3
    if escala not in (2, 3, 4, 5, 6):
        raise SystemExit("erro: a escala deve estar entre 2 e 6")
    eh_pdf = destino.suffix.lower() == ".pdf"

    navegador = achar_navegador()
    dados = json.loads(origem.read_text(encoding="utf-8"))
    gerar_farol.validate(dados)
    html_base = gerar_farol.build(dados)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        altura = medir_altura(navegador, html_base, tmp)
        print(f"documento: 600 x {altura}px")
        destino.parent.mkdir(parents=True, exist_ok=True)

        if eh_pdf:
            gerar_pdf(navegador, html_base, destino, altura, tmp)
        else:
            html = tmp / "farol.html"
            html.write_text(html_base, encoding="utf-8")
            rodar(navegador, [f"--force-device-scale-factor={escala}",
                              f"--window-size=600,{altura}",
                              "--user-data-dir=" + str(tmp / "perfil2"),
                              f"--screenshot={destino}", html.as_uri()])

    if not destino.is_file():
        raise SystemExit("erro: o navegador nao gravou a saida")

    if eh_pdf:
        print(f"pdf: {destino}  ({destino.stat().st_size / 1024:.0f} KB)")
        print("texto vetorial: o zoom nao perde nitidez")
        return 0

    largura, altura_png = struct.unpack(">II", destino.read_bytes()[16:24])
    esperado = 600 * escala
    print(f"figura: {destino}")
    print(f"resolucao: {largura}x{altura_png}px  ({destino.stat().st_size / 1024:.0f} KB)")
    if largura != esperado:
        print(f"aviso: largura {largura} diferente do esperado {esperado}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
