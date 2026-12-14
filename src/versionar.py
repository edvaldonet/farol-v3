#!/usr/bin/env python3
"""Gera uma versao COMPLETA do FAROL em uma pasta com data e hora.

    py src\\versionar.py                 versoes/FAROL-2026-12-12-094500/
    py src\\versionar.py --rotulo q4s5   versoes/FAROL-2026-12-12-094500-q4s5/
    py src\\versionar.py --limpar 10     mantem as 10 versoes mais novas

O snapshot e integral: painel ja construido, fontes, dados, entradas, saidas,
historico e a biblioteca do html2canvas. Serve para abrir a peca daquele
momento, comparar duas edicoes ou voltar atras sem reconstruir nada.

Cada pasta recebe um MANIFESTO.txt escrito por ultimo: enquanto ele nao
existe, a copia nao terminou e a pasta nao conta como versao. A copia usa a
mesma rotina com retentativa do backup.py, porque este projeto vive em um
mount FUSE (Google Drive) onde uma copia pode sair incompleta sem erro.

Diferenca para o backup.py: o backup guarda o estado de trabalho em .backup/
(disco local, rotacao de 20), este script publica uma versao apresentavel em
versoes/ (dentro do projeto, com o vendor junto).
"""
from __future__ import annotations

import argparse
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / "versoes"

# Ordem importa so para o manifesto ficar legivel.
ITENS = [
    "painel-farol.html",
    "CONTEXTO.md",
    "LEIA-ME.md",
    "artefatos",
    "dados",
    "entrada",
    "ingestao",
    "saida",
    "historico",
    "src",
]

IGNORAR_NOMES = {"__pycache__", ".git", ".backup", "versoes", "dist"}
IGNORAR = shutil.ignore_patterns(*IGNORAR_NOMES, "*.pyc", "*.pyo", "chat*.json")


def humano(num_bytes: int) -> str:
    valor = float(num_bytes)
    for unidade in ("B", "KB", "MB", "GB"):
        if valor < 1024 or unidade == "GB":
            return f"{valor:.0f}{unidade}" if unidade == "B" else f"{valor:.1f}{unidade}"
        valor /= 1024
    return f"{valor}B"


def tamanho(caminho: Path) -> int:
    if caminho.is_file():
        return caminho.stat().st_size
    return sum(p.stat().st_size for p in caminho.rglob("*") if p.is_file())


def copiar_arquivo(origem: Path, destino: Path, tentativas: int = 3) -> None:
    """copy2 preserva a data; no mount FUSE o copystat pode falhar com EIO.

    O EIO tambem aparece em rajadas durante a sincronizacao do Drive, por isso
    repete antes de desistir.
    """
    ultimo: OSError | None = None
    for i in range(tentativas):
        try:
            shutil.copy2(origem, destino)
            return
        except OSError as erro:
            ultimo = erro
        try:
            shutil.copyfile(origem, destino)
            return
        except OSError as erro:
            ultimo = erro
        time.sleep(0.2 * (i + 1))
    raise ultimo if ultimo else OSError(f"falha ao copiar {origem}")


def arquivos_de(raiz: Path) -> set[str]:
    saida: set[str] = set()
    for p in raiz.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(raiz)
        if IGNORAR_NOMES & set(rel.parts) or p.suffix in (".pyc", ".pyo"):
            continue
        if p.name.startswith("chat") and p.suffix == ".json":
            continue
        saida.add(rel.as_posix())
    return saida


def copiar_arvore(origem: Path, destino: Path) -> list[str]:
    """Copia e confere arquivo por arquivo; refaz o que faltou."""
    if origem.is_file():
        destino.parent.mkdir(parents=True, exist_ok=True)
        copiar_arquivo(origem, destino)
        return []

    referencia = arquivos_de(origem)
    pendentes: list[str] = []
    for _ in range(3):
        try:
            shutil.copytree(origem, destino, ignore=IGNORAR,
                            copy_function=copiar_arquivo, dirs_exist_ok=True)
        except shutil.Error:
            pass  # copia parcial: a conferencia abaixo refaz o que faltou
        copiados = arquivos_de(destino) & referencia
        pendentes = sorted(referencia - copiados)
        for rel in sorted(copiados):
            try:
                if (destino / rel).stat().st_size != (origem / rel).stat().st_size:
                    pendentes.append(rel)
            except OSError:
                pendentes.append(rel)
        if not pendentes:
            return []
        for rel in dict.fromkeys(pendentes):
            alvo = destino / rel
            alvo.parent.mkdir(parents=True, exist_ok=True)
            copiar_arquivo(origem / rel, alvo)
    return sorted(dict.fromkeys(pendentes))


def manifesto(destino: Path, rotulo: str = "") -> None:
    linhas = [
        f"versao FAROL — {destino.name}",
        f"criada em: {datetime.now():%d/%m/%Y %H:%M:%S}",
        f"rotulo: {rotulo or '(nenhum)'}",
        "",
        "arquivos:",
    ]
    arquivos = [p for p in destino.rglob("*") if p.is_file()
                and p.name != "MANIFESTO.txt"]
    for arq in sorted(arquivos, key=lambda p: p.relative_to(destino).as_posix()):
        linhas.append(f"{arq.stat().st_size:10d}  {arq.relative_to(destino).as_posix()}")
    linhas += ["", f"total: {humano(tamanho(destino))} em {len(arquivos)} arquivo(s)"]
    (destino / "MANIFESTO.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def apagar(pasta: Path) -> None:
    """Remove de baixo para cima: rmtree pode falhar com 'Directory not empty'."""
    for raiz, dirs, arquivos in __import__("os").walk(pasta, topdown=False):
        for nome in arquivos:
            try:
                (Path(raiz) / nome).unlink()
            except OSError:
                pass
        for nome in dirs:
            for _ in range(3):
                try:
                    (Path(raiz) / nome).rmdir()
                    break
                except OSError:
                    time.sleep(0.2)
    for _ in range(3):
        try:
            pasta.rmdir()
            break
        except OSError:
            time.sleep(0.2)


def versoes() -> list[Path]:
    if not DEST.is_dir():
        return []
    return sorted(
        (d for d in DEST.iterdir() if d.is_dir() and (d / "MANIFESTO.txt").is_file()),
        reverse=True,
    )


def criar(rotulo: str = "", silencioso: bool = False) -> Path:
    DEST.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    nome = f"FAROL-{carimbo}" + (f"-{rotulo}" if rotulo else "")
    destino = DEST / nome
    while destino.exists():
        destino = DEST / f"{nome}-{datetime.now().strftime('%f')[:2]}"
    destino.mkdir(parents=True)

    try:
        falhas: list[str] = []
        for item in ITENS:
            origem = RAIZ / item
            if not origem.exists():
                continue
            falhas += [f"{item}/{f}" for f in copiar_arvore(origem, destino / item)]
        if falhas:
            raise SystemExit(
                "erro: copia incompleta (mount instavel). Versao descartada.\n  - "
                + "\n  - ".join(falhas[:10])
            )
        manifesto(destino, rotulo)
    except BaseException:
        apagar(destino)
        raise

    if not silencioso:
        print(f"versao criada: versoes/{destino.name}")
        print(f"tamanho: {humano(tamanho(destino))}")
    return destino


def listar() -> None:
    snaps = versoes()
    print("Versoes do FAROL (mais nova primeiro):")
    if not snaps:
        print("  (nenhuma ainda)")
        return
    for i, d in enumerate(snaps, 1):
        print(f"  {i:2d}) {d.name:<34} {humano(tamanho(d))}")


def limpar(manter: int = 10) -> None:
    if manter < 1:
        raise SystemExit("erro: mantenha ao menos 1 versao (ex.: --limpar 5)")
    snaps = versoes()
    if len(snaps) <= manter:
        print(f"nada a limpar ({len(snaps)} versoes)")
        return
    for d in snaps[manter:]:
        apagar(d)
        print(f"removido: {d.name}" if not d.exists() else f"aviso: nao consegui remover {d.name}")
    print(f"mantidas as {manter} versoes mais novas")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="gera uma versao completa do FAROL com data e hora")
    p.add_argument("--rotulo", default="", help="sufixo do nome da pasta (ex.: q4s5)")
    p.add_argument("--limpar", type=int, default=None,
                   help="remove versoes antigas, mantendo N")
    p.add_argument("--listar", action="store_true", help="lista as versoes existentes")
    a = p.parse_args(argv[1:])

    if a.listar:
        listar()
        return 0
    if a.limpar is not None:
        limpar(a.limpar)
        return 0
    criar(rotulo=a.rotulo.strip().replace(" ", "-"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
