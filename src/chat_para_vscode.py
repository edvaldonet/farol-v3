#!/usr/bin/env python3
"""Leva o historico de chat do GitHub Copilot de volta para o VS Code.

O export `chat.json` / `chatv2.json` que o proprio VS Code gera tem o mesmo
formato interno das sessoes salvas em disco (version 3, `requests[]`), mas sem
os campos de identificacao. Este script recompõe esses campos e grava a sessao
na pasta que o VS Code le.

Uso:

    py src\\chat_para_vscode.py restaurar chatv2.json "Pasta\\Do\\Workspace"
    py src\\chat_para_vscode.py resumo chatv2.json saida\\historico-chat.md

`restaurar` precisa que o workspace ja tenha sido aberto ao menos uma vez no
VS Code daquela maquina (e o que cria a pasta do workspaceStorage). Se nao
achar, o script diz o que fazer.

O script poda as partes pesadas (resultado de ferramenta, raciocinio, edicoes),
que sao 95% do tamanho e nao fazem parte da conversa: 42 MB viram alguns KB.

Aviso: o VS Code nao tem importacao oficial de sessao. Isto escreve nos arquivos
que ele le, o que funciona nas versoes que ainda trazem o session store antigo
(`<id>.json`) e o atual (`<id>.jsonl`). Grave os dois. Se a sessao nao aparecer
no historico do Chat, use `resumo` e entregue o .md como contexto.
"""
from __future__ import annotations

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote, urlparse

# campos de telemetria/resultado: nao fazem parte da conversa, viram vazio
DESCARTAR = {
    "result", "modelState", "contentReferences", "codeCitations",
    "followups", "promptTokenDetails", "editedFileEvents", "sessionCopilotCredits",
    "sessionCopilotCreditsStatus",
}
VAZIOS = {
    "result": {}, "modelState": {}, "contentReferences": [], "codeCitations": [],
    "followups": [], "promptTokenDetails": [], "editedFileEvents": [],
    "sessionCopilotCredits": 0.0, "sessionCopilotCreditsStatus": 0,
}

PRODUTOS = ("Code", "Code - Insiders", "VSCodium", "Cursor")


def texto_markdown(item: object) -> str | None:
    """Resposta em markdown no export: item sem `kind` com `value` string."""
    if not isinstance(item, dict) or item.get("kind"):
        return None
    valor = item.get("value")
    return valor if isinstance(valor, str) else None


def podar_requisicao(req: dict) -> dict:
    novo = {k: v for k, v in req.items() if k not in DESCARTAR and k != "response"}
    textos = [t for t in (texto_markdown(i) for i in req.get("response", [])) if t]
    novo["response"] = [
        {"value": t, "isTrusted": False, "supportThemeIcons": False,
         "supportHtml": False, "supportAlertSyntax": False}
        for t in textos
    ]
    for campo, vazio in VAZIOS.items():
        if campo not in novo:
            novo[campo] = vazio
    return novo


def montar_sessao(dados: dict, titulo: str | None = None) -> dict:
    # arquivo ja convertido por este script: devolve como esta
    if dados.get("version") == 3 and dados.get("sessionId") and isinstance(dados.get("requests"), list):
        return dados

    reqs = [podar_requisicao(r) for r in dados.get("requests", [])]
    if not reqs:
        raise SystemExit("erro: o arquivo nao tem nenhuma mensagem em 'requests'")

    criacao = reqs[0].get("timestamp") or int(datetime.now().timestamp() * 1000)
    if not titulo:
        primeira = reqs[0].get("message", {}).get("text") or ""
        titulo = (primeira.strip().splitlines() or ["sessao importada"])[0][:90]

    sid = dados.get("sessionId")  # o export nao traz; gera um estavel por conteudo
    if not sid:
        import hashlib
        sid = hashlib.md5(
            (str(criacao) + str(len(reqs))).encode() + json.dumps(reqs[:1], sort_keys=True)[:500].encode()
        ).hexdigest()

    return {
        "version": 3,
        "creationDate": criacao,
        "customTitle": titulo,
        "initialLocation": dados.get("initialLocation", "panel"),
        "responderUsername": dados.get("responderUsername", "GitHub Copilot"),
        "sessionId": sid,
        "hasPendingEdits": False,
        "inputState": {"attachments": [], "mode": {"id": "ask", "kind": "ask"}},
        "pendingRequests": [],
        "requests": reqs,
    }


def pasta_usuario() -> Path:
    """APPDATA/Code/User no Windows, ~/.config/Code/User no Linux, etc."""
    proprio = os.environ.get("FAROL_VSCODE_USER")
    if proprio:
        return Path(proprio).expanduser()
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData/Roaming"))
    elif sys.platform == "darwin":
        base = Path.home() / "Library/Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return base / "Code" / "User"


def pastas_workspace() -> list[Path]:
    """Todas as pastas de workspaceStorage dos produtos instalados."""
    usuario = pasta_usuario()
    raizes = []
    if (usuario / "workspaceStorage").is_dir():
        raizes.append(usuario / "workspaceStorage")
    for produto in PRODUTOS:
        cand = usuario.parent / produto / "User/workspaceStorage"
        if cand.is_dir():
            raizes.append(cand)
    return raizes


def caminho_de_uri(uri: str) -> Path | None:
    """Converte o `folder` do workspace.json em caminho de verdade.

    No Windows o VS Code grava `file:///c%3A/Users/nome/OneDrive/Farol`; no
    Linux, `file:///home/nome/farol`; em share de rede, `file://servidor/share`.
    """
    if not uri:
        return None
    if not uri.lower().startswith("file:"):
        return Path(uri)  # alguns registros trazem o caminho cru
    partes = urlparse(uri)
    caminho = unquote(partes.path)
    if partes.netloc and partes.netloc.lower() != "localhost":
        return Path(f"//{partes.netloc}{caminho}")  # UNC
    # "/c:/Users/..." -> "c:/Users/..."
    if re.match(r"^/[A-Za-z]:", caminho):
        caminho = caminho[1:]
    return Path(caminho)


def chave(caminho: Path) -> str:
    """Forma comparável: sem acento percent-encoded, sem barra final e, no
    Windows, sem diferenca de maiuscula/minuscula."""
    try:
        texto = str(caminho.expanduser().resolve())
    except OSError:
        texto = str(caminho)
    return os.path.normcase(texto).rstrip("/\\")


def workspaces() -> list[tuple[Path, Path]]:
    """(pasta do workspaceStorage, caminho do projeto) de cada registro."""
    achados: list[tuple[Path, Path]] = []
    for raiz in pastas_workspace():
        for pasta in sorted(raiz.iterdir()):
            wj = pasta / "workspace.json"
            if not wj.is_file():
                continue
            try:
                bruto = json.loads(wj.read_text(encoding="utf-8")).get("folder", "")
            except (OSError, ValueError):
                continue
            caminho = caminho_de_uri(bruto)
            if caminho is not None:
                achados.append((pasta, caminho))
    return achados


def achar_pasta(alvo: Path) -> Path:
    """Acha a pasta do workspaceStorage cujo workspace.json aponta para `alvo`.

    O nome da pasta e um hash interno do VS Code (nao reproduzivel de forma
    confiavel), por isso a busca e feita pelo conteudo do workspace.json.
    """
    if not pastas_workspace():
        raise SystemExit(
            "erro: nao encontrei nenhum workspaceStorage do VS Code nesta maquina.\n"
            f"Procurei em: {pasta_usuario()}\n"
            "Abra a pasta do FAROL no VS Code uma vez (File > Open Folder) e rode de novo."
        )
    desejado = chave(alvo)
    registros = workspaces()
    for pasta, caminho in registros:
        if chave(caminho) == desejado:
            return pasta
    dica = "\n".join(f"  - {c}" for _, c in registros) or "  (nenhum workspace encontrado)"
    raise SystemExit(
        f"erro: nao achei o registro do workspace {alvo.resolve()}.\n"
        "Abra essa pasta no VS Code uma vez (File > Open Folder), feche e rode de novo.\n"
        "Workspaces conhecidos:\n" + dica
    )


def gravar(pasta_workspace: Path, sessao: dict) -> list[Path]:
    destino = pasta_workspace / "chatSessions"
    destino.mkdir(parents=True, exist_ok=True)
    sid = sessao["sessionId"]
    corpo = json.dumps(sessao, ensure_ascii=False)
    saidas = []
    for nome, conteudo in (
        (f"{sid}.json", corpo),
        (f"{sid}.jsonl", json.dumps({"kind": 0, "v": sessao}, ensure_ascii=False) + "\n"),
    ):
        arq = destino / nome
        if arq.exists() and arq.read_text(encoding="utf-8") != conteudo:
            arq.rename(arq.with_suffix(arq.suffix + ".antes"))
        arq.write_text(conteudo, encoding="utf-8")
        saidas.append(arq)
    return saidas


def resumo(dados: dict, origem: str) -> str:
    """Transcricao compacta: legivel por humano e por qualquer chat."""
    linhas = [f"# Historico de chat — {origem}", ""]
    for i, req in enumerate(dados.get("requests", []), 1):
        msg = req.get("message", {})
        pergunta = (msg.get("text") or "").strip()
        if not pergunta:
            pergunta = " ".join(
                p.get("text", "") for p in msg.get("parts", []) if isinstance(p, dict)
            ).strip()
        respostas = [t for t in (texto_markdown(x) for x in req.get("response", [])) if t]
        if not pergunta and not respostas:
            continue
        quando = req.get("timestamp")
        data = datetime.fromtimestamp(quando / 1000).strftime("%d/%m/%Y %H:%M") if quando else ""
        linhas += [f"## {i}. {pergunta[:120] or '(sem titulo)'}" +
                   (f" — {data}" if data else ""), ""]
        if pergunta:
            linhas += ["**Pedido:**", "", pergunta, ""]
        if respostas:
            texto = "\n\n".join(respostas)
            if len(texto) > 4000:
                texto = texto[:4000].rstrip() + "\n\n[... truncado ...]"
            linhas += ["**Resposta:**", "", texto, ""]
        linhas += ["---", ""]
    return "\n".join(linhas)


def main(argv: list[str]) -> int:
    for fluxo in (sys.stdout, sys.stderr):  # console cp1252: nao quebrar em acento
        try:
            fluxo.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if len(argv) < 2:
        raise SystemExit(__doc__)
    comando = argv[1]
    arq = Path(argv[2]) if len(argv) > 2 else None
    dados = None
    if comando in ("restaurar", "resumo", "md"):
        if arq is None:
            raise SystemExit(__doc__)
        dados = json.loads(arq.read_text(encoding="utf-8"))

    if comando == "restaurar":
        if len(argv) < 4:
            raise SystemExit("uso: py src\\chat_para_vscode.py restaurar <chat.json> <pasta do workspace>")
        sessao = montar_sessao(dados)
        pasta = achar_pasta(Path(argv[3]))
        gravados = gravar(pasta, sessao)
        print(f"sessao '{sessao['customTitle']}' gravada em {pasta.name}/chatSessions:")
        for g in gravados:
            print(f"  {g.name}  ({g.stat().st_size / 1024:.0f} KB)")
        print("Abra o VS Code nessa pasta e procure no historico do Chat.")
    elif comando in ("resumo", "md"):
        destino = Path(argv[3]) if len(argv) > 3 else arq.with_suffix(".md")
        destino.parent.mkdir(parents=True, exist_ok=True)
        texto = resumo(dados, arq.name)
        destino.write_text(texto, encoding="utf-8")
        print(f"resumo: {destino} ({destino.stat().st_size / 1024:.0f} KB)")
    elif comando == "listar":
        raizes = pastas_workspace()
        print(f"VS Code User: {pasta_usuario()}")
        if not raizes:
            print("nenhum workspaceStorage encontrado — abra a pasta no VS Code uma vez.")
            return 0
        for raiz in raizes:
            print(f"\n{raiz}")
            for pasta, caminho in workspaces():
                if pasta.parent != raiz:
                    continue
                n = len(list((pasta / "chatSessions").glob("*.*"))) if (pasta / "chatSessions").is_dir() else 0
                print(f"  {pasta.name}  {caminho}  ({n} arquivos de chat)")
    elif comando == "instalar":
        # copia sessoes ja convertidas (pasta com .json/.jsonl) para o workspace
        if len(argv) < 4:
            raise SystemExit("uso: py src\\chat_para_vscode.py instalar <pasta> <pasta do workspace>")
        origem = Path(argv[2])
        arquivos = sorted(p for p in origem.iterdir() if p.suffix in (".json", ".jsonl"))
        if not arquivos:
            raise SystemExit(f"erro: nenhum .json/.jsonl em {origem}")
        pasta = achar_pasta(Path(argv[3]))
        destino = pasta / "chatSessions"
        destino.mkdir(parents=True, exist_ok=True)
        for a in arquivos:
            alvo = destino / a.name
            if alvo.exists():
                alvo.rename(alvo.with_name(alvo.name + ".antes"))
            alvo.write_bytes(a.read_bytes())
            print(f"  {a.name}  ({a.stat().st_size / 1024:.0f} KB)")
        print(f"{len(arquivos)} arquivo(s) em {pasta.name}/chatSessions")
        print("Abra o VS Code nessa pasta e procure no historico do Chat.")
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
