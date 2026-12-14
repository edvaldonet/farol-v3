#!/usr/bin/env python3
"""Snapshot versionado antes de mexer em qualquer coisa.

Equivalente ao backup.sh, em Python puro: roda no Windows com o Python
per-usuario (sem administrador), sem bash e sem pacotes externos.

    py src\\backup.py              cria um snapshot agora
    py src\\backup.py listar       lista os snapshots
    py src\\backup.py restaurar    volta o ultimo snapshot
    py src\\backup.py restaurar 2  volta o snapshot N da lista
    py src\\backup.py limpar       mantem so os 20 mais novos
    py src\\backup.py limpar 5     mantem so os 5 mais novos

Snapshots ficam em .backup/<data-hora>/ com um MANIFESTO.txt, sem src/vendor
e sem os exports de chat (que pesam dezenas de MB).
"""
from __future__ import annotations

import os
import shutil
import socket
import sys
import time
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DEST = RAIZ / ".backup"

ITENS = ["painel-farol.html", "CONTEXTO.md", "LEIA-ME.md",
         "dados", "entrada", "saida", "historico", "ingestao", "src"]
IGNORAR_NOMES = {"vendor", "__pycache__", ".backup"}
IGNORAR = shutil.ignore_patterns(*IGNORAR_NOMES, "*.pyc", "chat*.json")
EXCLUIR_MANIFESTO = IGNORAR_NOMES | {"chat.json"}


def humano(bytes_: int) -> str:
    for unidade in ("B", "KB", "MB", "GB"):
        if bytes_ < 1024 or unidade == "GB":
            return f"{bytes_:.0f}{unidade}" if unidade == "B" else f"{bytes_:.1f}{unidade}"
        bytes_ /= 1024
    return f"{bytes_}B"


def tamanho(caminho: Path) -> int:
    if caminho.is_file():
        return caminho.stat().st_size
    return sum(p.stat().st_size for p in caminho.rglob("*") if p.is_file())


def snapshots() -> list[Path]:
    """Só conta como snapshot a pasta que tem MANIFESTO.txt.

    O manifesto é escrito por último, então a presença dele é o sinal de que a
    cópia terminou. Necessário porque não dá para montar em pasta temporária e
    renomear: neste mount (Google Drive) o rename de diretório zera os arquivos.
    """
    if not DEST.is_dir():
        return []
    return sorted(
        (d for d in DEST.iterdir() if d.is_dir() and (d / "MANIFESTO.txt").is_file()),
        reverse=True,
    )


def manifesto(destino: Path) -> None:
    linhas = [
        f"criado em: {datetime.now():%d/%m/%Y %H:%M:%S}",
        f"host: {socket.gethostname()}",
        "",
    ]
    arquivos = []
    for item in ITENS:
        alvo = destino / item
        if alvo.is_file():
            arquivos.append(alvo)
        elif alvo.is_dir():
            arquivos.extend(p for p in alvo.rglob("*") if p.is_file())
    for arq in sorted(arquivos, key=lambda p: str(p.relative_to(destino))):
        rel = arq.relative_to(destino)
        if EXCLUIR_MANIFESTO & set(rel.parts):
            continue
        linhas.append(f"{arq.stat().st_size:10d}  {rel.as_posix()}")
    (destino / "MANIFESTO.txt").write_text("\n".join(linhas) + "\n", encoding="utf-8")


def copiar_arquivo(origem: Path, destino: Path, tentativas: int = 3) -> None:
    """copy2 preserva data de modificação, mas em mount FUSE (Google Drive) o
    copystat pode falhar com EIO; nesse caso o conteúdo é o que importa.
    O EIO também aparece em rajadas durante a sincronização, por isso repete."""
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
    """Caminhos relativos dos arquivos, ignorando vendor/pycache/exports de chat."""
    if raiz.is_file():
        return {raiz.name}
    saida = set()
    for p in raiz.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(raiz)
        if IGNORAR_NOMES & set(rel.parts) or p.suffix == ".pyc" or p.name.startswith("chat"):
            continue
        saida.add(rel.as_posix())
    return saida


def copiar_arvore(origem: Path, destino: Path) -> list[str]:
    """Copia a pasta e confere o resultado.

    Neste mount (Google Drive) a listagem de diretório é instável: uma cópia
    pode sair sem alguns arquivos. Depois de copiar, compara com a origem e
    refaz o que faltou ou saiu com tamanho diferente. Devolve o que sobrou.
    """
    if origem.is_file():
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


def criar(silencioso: bool = False) -> Path:
    """Copia tudo e escreve o MANIFESTO.txt por último.

    Se algo falhar no meio, a pasta sem manifesto é descartada, então nenhum
    `restaurar` pega um snapshot incompleto.
    """
    DEST.mkdir(parents=True, exist_ok=True)
    carimbo = datetime.now().strftime("%Y%m%d-%H%M%S")
    destino = DEST / carimbo
    while destino.exists():
        destino = DEST / (carimbo + "-" + datetime.now().strftime("%f")[:2])
    destino.mkdir(parents=True)

    try:
        falhas = []
        for item in ITENS:
            origem = RAIZ / item
            if not origem.exists():
                continue
            falhas += [f"{item}/{f}" for f in copiar_arvore(origem, destino / item)]
        if falhas:
            raise SystemExit(
                "erro: copia incompleta (mount instavel). Snapshot descartado.\n  - "
                + "\n  - ".join(falhas[:10])
            )
        manifesto(destino)
    except BaseException:
        apagar(destino)
        raise

    if not silencioso:
        print(f"snapshot criado: .backup/{destino.name}")
        print(f"tamanho: {humano(tamanho(destino))}")
    return destino


def listar() -> None:
    snaps = snapshots()
    print("Snapshots (mais novo primeiro):")
    if not snaps:
        print("  (nenhum ainda)")
        return
    for i, d in enumerate(snaps, 1):
        print(f"  {i:2d}) {d.name:<16} {humano(tamanho(d))}")


def apagar(pasta: Path) -> None:
    """Remove arquivo por arquivo, de baixo para cima, com retentativa.

    Em mounts FUSE (Google Drive) o rmtree pode falhar com "Directory not
    empty" logo depois de apagar os arquivos, porque o diretório ainda não
    sumiu da visão do sistema de arquivos.
    """
    for raiz, dirs, arquivos in os.walk(pasta, topdown=False):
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


def copiar_estado(destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    falhas = []
    for item in ITENS:
        origem = RAIZ / item
        if not origem.exists():
            continue
        falhas += [f"{item}/{f}" for f in copiar_arvore(origem, destino / item)]
    if falhas:
        print("aviso: copia do estado atual incompleta: " + ", ".join(falhas[:5]))
    # o manifesto tambem aqui: e o que faz a pasta contar como snapshot,
    # ou seja, o que permite desfazer uma restauracao errada com `restaurar 1`
    manifesto(destino)


def restaurar(n: int = 1) -> None:
    snaps = snapshots()
    if not snaps or n < 1 or n > len(snaps):
        raise SystemExit(f"snapshot {n} nao existe")
    alvo = snaps[n - 1]
    print(f"restaurando de: {alvo.name}")

    guarda = DEST / f"pre-restore-{datetime.now():%Y%m%d-%H%M%S}"
    print(f"ATENCAO: o estado atual sera salvo antes, em .backup/{guarda.name}")
    copiar_estado(guarda)

    # copia por cima em vez de apagar e recriar: apagar diretorio neste mount
    # (Google Drive) pode zerar o conteudo dos arquivos.
    falhas = []
    for item in ITENS:
        origem = alvo / item
        if not origem.exists():
            continue
        falhas += [f"{item}/{f}" for f in copiar_arvore(origem, RAIZ / item)]

    extras = []
    for item in ITENS:
        origem, atual = alvo / item, RAIZ / item
        if not (origem.is_dir() and atual.is_dir()):
            continue
        antes = {p.relative_to(origem).as_posix() for p in origem.rglob("*") if p.is_file()}
        agora = {p.relative_to(atual).as_posix() for p in atual.rglob("*") if p.is_file()}
        for novo in sorted(agora - antes):
            if not (set(novo.split("/")) & EXCLUIR_MANIFESTO):
                extras.append(f"{item}/{novo}")

    print(f"restaurado. (backup do estado anterior em .backup/{guarda.name})")
    if falhas:
        print(f"aviso: {len(falhas)} arquivo(s) nao voltaram do snapshot:")
        for f in falhas[:10]:
            print(f"  - {f}")
    if extras:
        print(f"aviso: {len(extras)} arquivo(s) criados depois do snapshot foram "
              f"mantidos — apague a mao se nao quiser:")
        for e in extras[:10]:
            print(f"  - {e}")
        if len(extras) > 10:
            print(f"  ... e mais {len(extras) - 10}")


def limpar(manter: int = 20) -> None:
    if manter < 1:
        raise SystemExit("erro: mantenha ao menos 1 snapshot (ex.: limpar 5)")
    snaps = snapshots()
    if len(snaps) <= manter:
        print(f"nada a limpar ({len(snaps)} snapshots)")
        return
    for d in snaps[manter:]:
        apagar(d)
        print(f"removido: {d.name}" if not d.exists() else f"aviso: nao consegui remover {d.name}")
    print(f"mantidos os {manter} mais recentes")


def verificar(n: int = 1) -> None:
    """Compara o projeto com um snapshot: denuncia arquivo que sumiu.

    Neste mount (Google Drive) um arquivo pode desaparecer sem erro nenhum.
    Rodar `verificar` depois de editar pega isso antes de virar prejuizo.
    """
    snaps = snapshots()
    if not snaps or n < 1 or n > len(snaps):
        raise SystemExit(f"snapshot {n} nao existe")
    ref = snaps[n - 1]
    print(f"comparando com: {ref.name}")

    faltando, vazios, diferentes = [], [], []
    for rel in sorted(arquivos_de(ref) - {"MANIFESTO.txt"}):
        atual = RAIZ / rel
        if not atual.is_file():
            faltando.append(rel)
            continue
        esperado = (ref / rel).stat().st_size
        obtido = atual.stat().st_size
        if obtido == 0:
            vazios.append(rel)
        elif obtido != esperado:
            diferentes.append(f"{rel} ({esperado} -> {obtido} bytes)")
    novos = sorted(arquivos_de(RAIZ) - arquivos_de(ref))

    if faltando:
        print(f"FALTANDO ({len(faltando)}) — recupere com 'restaurar {n}':")
        for f in faltando:
            print(f"  - {f}")
    if vazios:
        print(f"VAZIOS ({len(vazios)}): " + ", ".join(vazios))
    if diferentes:
        print(f"DIFERENTES ({len(diferentes)}) — edicao normal ou corrupcao:")
        for d in diferentes[:10]:
            print(f"  - {d}")
    if novos:
        print(f"novos desde o snapshot ({len(novos)}): " + ", ".join(novos[:8]))
    if not (faltando or vazios):
        print("integro: nenhum arquivo sumiu ou ficou vazio")
        return
    raise SystemExit(1)


def main(argv: list[str]) -> int:
    acao = (argv[1] if len(argv) > 1 else "criar").lower()
    valor = argv[2] if len(argv) > 2 else None
    if acao in ("criar", "snapshot"):
        criar()
    elif acao in ("listar", "ls"):
        listar()
    elif acao in ("restaurar", "rollback"):
        restaurar(int(valor) if valor else 1)
    elif acao in ("verificar", "check"):
        verificar(int(valor) if valor else 1)
    elif acao == "limpar":
        limpar(int(valor) if valor else 20)
    else:
        raise SystemExit("uso: py src\\backup.py [criar|listar|restaurar N|limpar N]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
