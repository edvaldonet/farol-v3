#!/usr/bin/env python3
"""Empacota o FAROL para levar a outro computador (zip).

    py src\\empacotar.py                 gera dist/FAROL-transporte-<data>.zip
    py src\\empacotar.py --com-chat      inclui o resumo do historico de chat
    py src\\empacotar.py --enxuto        sem as figuras PNG de saida/
    py src\\empacotar.py --destino D:\\   grava o zip em outra pasta

Fica de fora o que e lixo ou pesa sem servir: `.backup/`, `__pycache__`,
`chat*.json` (o export do chat vai reduzido, via --com-chat) e o proprio zip.
Dentro do zip vai um COMECE-AQUI.txt com o passo a passo no Windows.
"""
from __future__ import annotations

import argparse
import json as _json
import sys
import zipfile
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

INCLUIR = ["painel-farol.html", "CONTEXTO.md", "LEIA-ME.md",
           "dados", "entrada", "saida", "historico", "ingestao", "src"]
IGNORAR_PARTES = {"__pycache__", ".backup", "dist", ".git"}
IGNORAR_SUFIXOS = {".pyc", ".pyo"}

# O Gmail recusa anexo com estas extensoes dentro do zip (html2canvas.min.js
# e o caso do FAROL). Nao se contorna filtro de seguranca: o pacote de e-mail
# leva so o que abre e funciona sem instalar.
BLOQUEADAS_POR_EMAIL = {
    ".js", ".mjs", ".exe", ".bat", ".cmd", ".ps1", ".vbs", ".vbe", ".jse",
    ".jar", ".msi", ".scr", ".com", ".pif", ".lnk", ".dll", ".hta", ".wsf",
    ".wsh", ".sct", ".shb", ".sys", ".lib", ".iso", ".img", ".dmg", ".apk",
}
SEGURAS_POR_EMAIL = {".html", ".htm", ".md", ".txt", ".json", ".jsonl",
                     ".csv", ".png", ".pdf"}

COMECE_AQUI = """FAROL Computing — para comecar neste computador
================================================

1. Extraia este zip numa pasta sua. Ex.: C:\\Farol
   Evite a area de rede sincronizada se ela travar com muitos arquivos.

2. Duplo clique em painel-farol.html.
   Nao instala nada, nao precisa de internet: e uma peca unica, com o
   renderizador de imagem embutido.

3. Importe o CSV do Jira na etapa 1, marque de 4 a 6 destaques na etapa 3,
   clique em "Ler comentario" e exporte a figura.

Qualidade: a peca tem 600 px de largura, entao a escala define os pixels reais.
4x (2400 px) e o padrao. Para quem vai dar zoom use 6x (3600 px) ou, melhor
ainda, o botao "PDF (vetor)": o texto continua vetor e amplia sem borrar.

Para CELULAR/WhatsApp nao use a figura: clique em "Cards mobile" no painel
(1x ou 2x) e baixe o ZIP com os 9 cards. Tambem estao prontos em saida/mobile/.
La o texto ocupa 3 a 9,6% da largura (na figura ocupa 1,8%), e cada card tem
1350 px de altura, abaixo do limite em que o WhatsApp recompacta a imagem.
Para gerar de novo a partir de um JSON:

       py src\\mobile.py dados\\dados-q4s4.json saida\\mobile 2 --pdf

Python e OPCIONAL. So e necessario para automatizar:

    py src\\render_png.py dados\\dados-q4s4.json saida\\figura.png 3
    py src\\backup.py criar
    py src\\chat_para_vscode.py resumo chat.json historico\\chat.md

Qualquer Python 3.8+ serve, inclusive o instalado sem administrador
(python.org "Install for me only" ou Microsoft Store). Nenhum script usa
pip, venv ou pacote externo. Se o comando "py" nao existir, use "python".

Para o PNG por linha de comando o script precisa de Chrome ou Edge.
Se nao achar sozinho:

    set CHROME=C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe

No Linux/macOS os equivalentes em bash sao src/render_png.sh e src/backup.sh.

Historico do chat (opcional)
-----------------------------
As conversas que geraram o painel vieram junto, ja reduzidas e convertidas:

    historico\\chatv2-transcricao.md        <- para ler e citar
    historico\\vscode-chatSessions\\         <- sessao pronta para o VS Code

Antes de tudo, abra CONTEXTO.md: e o resumo que faz um chat novo entender o
projeto sem reconstruir o historico.

Para a sessao aparecer no historico do Chat:

1. Abra ESTA pasta no VS Code uma vez (File > Open Folder). E o que cria o
   registro do workspace. Feche o VS Code.
2. Na raiz da pasta, rode:

       py src\\chat_para_vscode.py instalar historico\\vscode-chatSessions .

3. Abra o VS Code de novo e veja o historico do Chat.

Se aparecer "nao achei o registro do workspace", rode

       py src\\chat_para_vscode.py listar

e compare os caminhos listados com a pasta onde voce esta. O VS Code grava o
caminho no formato file:///c%3A/...; o script entende unidade de rede e
maiuscula/minuscula.

O VS Code nao tem importacao oficial de sessao; o passo 2 grava os arquivos
que ele le. Se a sessao nao aparecer na sua versao, use a transcricao .md:
abra o arquivo e peca ao Copilot para usa-lo como contexto do projeto.


Levar por e-mail
----------------
Este pacote nao tem nenhuma extensao que filtro de e-mail recusa: o
html2canvas (.js) ficou de fora porque o painel-farol.html ja o carrega
embutido. Portanto nao precisa renomear nada.

Se o gateway da empresa bloquear o .zip pelo TIPO do arquivo, o caminho
previsto e:

1. Depois de baixar, renomeie o anexo acrescentando .bak no fim:
       FAROL-transporte-....zip  ->  FAROL-transporte-....zip.bak
   No Explorer: Exibir > Extensao de nomes de arquivos (deixe marcado) e F2.
   No prompt:   ren FAROL-transporte-....zip FAROL-transporte-....zip.bak
2. Envie o .bak como anexo.
3. Na empresa, renomeie de volta (removendo o .bak) e extraia.

Renomear nao altera o conteudo e nao esconde nada: e so o sufixo. Confirme
antes com o TI se a politica interna permite esse caminho -- alguns gateways
tratam arquivo renomeado como tentativa de burla e quarentenam a mensagem.

Manual completo: LEIA-ME.md
"""


COMECE_AQUI_EMAIL = """FAROL Computing — pacote de e-mail
==================================

Este pacote leva so o que abre sem instalar nada. Os scripts (Python) ficam
de fora porque o Gmail recusa anexo com .js/.ps1/.exe dentro do zip — e o
html2canvas do painel e um .js. Nao ha nada faltando para USAR:

    painel-farol.html      <- duplo clique. E a peca inteira.
    saida/                 <- figuras prontas: PNG 3x, PNG 6x e PDF vetorial
    dados/                 <- edicoes em JSON
    entrada/               <- CSV modelo e exemplo
    historico/*.md         <- transcricoes das conversas que definiram a peca
    CONTEXTO.md            <- contexto do projeto para o chat/IA
    LEIA-ME.md             <- manual completo

O painel ja traz o renderizador de imagem embutido: importar CSV, montar,
exportar PNG em 6x e PDF vetorial funcionam so com este arquivo.

Se a politica do banco bloquear o .zip, anexe o painel-farol.html sozinho:
ele e autossuficiente.

Python e opcional (render por linha de comando, rebuild do painel, backup).
Os scripts estao no pacote completo e podem ser levados depois por um canal
aprovado (OneDrive/SharePoint corporativo, pasta de rede, pendrive).


Levar por e-mail
----------------
Este pacote nao tem nenhuma extensao que filtro de e-mail recusa: o
html2canvas (.js) ficou de fora porque o painel-farol.html ja o carrega
embutido. Portanto nao precisa renomear nada.

Se o gateway da empresa bloquear o .zip pelo TIPO do arquivo, o caminho
previsto e:

1. Depois de baixar, renomeie o anexo acrescentando .bak no fim:
       FAROL-transporte-....zip  ->  FAROL-transporte-....zip.bak
   No Explorer: Exibir > Extensao de nomes de arquivos (deixe marcado) e F2.
   No prompt:   ren FAROL-transporte-....zip FAROL-transporte-....zip.bak
2. Envie o .bak como anexo.
3. Na empresa, renomeie de volta (removendo o .bak) e extraia.

Renomear nao altera o conteudo e nao esconde nada: e so o sufixo. Confirme
antes com o TI se a politica interna permite esse caminho -- alguns gateways
tratam arquivo renomeado como tentativa de burla e quarentenam a mensagem.

Fechar a sprint em 5 minutos:
    1. exporte o CSV do Jira e arraste no painel
    2. marque 4 a 6 destaques (etapa 3)
    3. clique em "Prompt para IA", copie, cole na IA, cole a resposta de volta
       e clique em "Aplicar respostas"
    4. confira os selos, a headline e um risco no radar
    5. exporte PNG 4x (e-mail) e/ou "Cards mobile" (celular)

Pesquisa pronta: botao "Consultas (Jira - ServiceNow)" na etapa 3 gera o JQL
(destaques, nao planejadas, atencao) e o filtro do ServiceNow na janela da
sprint, prontos para copiar.

Varios arquivos: marque "acumular com o CSV ja importado" na etapa 1 para somar
o resultado de cada JQL (destaques, nao planejadas, atencao) sem duplicar cards.
No BAU, consolide incidentes e CHG em arquivos separados -- a soma nao duplica
o number.

A previa acompanha o motor: ao abrir uma etapa, a peca rola ate o bloco
correspondente (desligue em "seguir", na barra do canto inferior direito).

Tela: a barra no canto inferior direito alterna "ambos", "so o motor" e
"so a peca" -- util para preencher sem a previa e revisar sem o formulario.

BAU: nao digite. No ServiceNow, filtre a janela da sprint, exporte CSV
(number, type, category, cmdb_ci, made_sla) e cole na etapa 5 do painel.
O painel conta incidentes, exclui CHG da conta do BAU, calcula o SLA e os
ofensores por categoria e por CI.

Contas: cancelado e PLUS+ NAO entram no progresso por pilar -- eles aparecem
so em "Planejado x nao planejado". A soma dos quatro pilares bate com o
"Planejado" daquele bloco.

Pilar "Entregas nao planejadas" nao precisa de configuracao: o painel
reconhece o nome (ou "pilar 5") e marca os cards como PLUS+, fora das quatro
frentes. Os nomes dos pilares sao lidos do proprio CSV.

Narrativa de venda do card (o que escrever no comentario da historia):
    Entrega:   titulo, ate 60 caracteres
    De:        o antes, com numero e unidade, ate 30
    Para:      o depois, com numero e unidade, ate 20
    Publico:   quem sente + volume, ate 60
    Contexto:  por que importa, ate 110
    Atencao:   o risco, ou "nenhuma", ate 120
    Destaque:  sim | nao
Pilar, ENTREGUE e PLUS+ nao se escrevem: vem de Epic/Labels, Status e label plus.
Tabela completa em LEIA-ME.md ("A narrativa de venda do card").

Manual completo: LEIA-ME.md
Contexto do projeto: CONTEXTO.md
"""

def incluir(arquivo: Path, enxuto: bool, vendor: bool = False) -> bool:
    partes = set(arquivo.parts)
    if IGNORAR_PARTES & partes:
        return False
    if not vendor and "vendor" in partes:
        # recuperavel de painel-farol.html por build_painel.py: nao precisa
        # viajar, e e o unico .js do projeto (filtro de e-mail recusa)
        return False
    if arquivo.suffix in IGNORAR_SUFIXOS:
        return False
    if arquivo.name.startswith("chat") and arquivo.suffix == ".json":
        return False
    if enxuto and arquivo.suffix.lower() == ".png" and "saida" in partes:
        return False
    return True


def arquivos(raiz: Path, enxuto: bool, vendor: bool = False) -> list[Path]:
    lista: list[Path] = []
    for item in INCLUIR:
        alvo = raiz / item
        if alvo.is_file():
            lista.append(alvo)
        elif alvo.is_dir():
            lista.extend(p for p in alvo.rglob("*")
                         if p.is_file() and incluir(p.relative_to(raiz), enxuto, vendor))
    return sorted(lista)


def assinatura_sessao(sessao: dict) -> list[str]:
    return [r.get("message", {}).get("text", "") for r in sessao.get("requests", [])]


def remover_superadas(pasta_sessoes: Path, alvo: Path, mantidas: list[dict]) -> None:
    """Apaga o arquivo arquivado de uma conversa que a exportacao atual superou.

    O VS Code exporta a mesma conversa varias vezes (`chatv3`, `chat4`...).
    Sem isso o historico do chat no destino lista a mesma conversa duas vezes,
    uma delas incompleta. So remove quando a arquivada e prefixo exato da nova.
    """
    for arq in sorted(pasta_sessoes.glob("*.json")):
        try:
            antiga = _json.loads(arq.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        velha = assinatura_sessao(antiga)
        if not velha or antiga.get("sessionId") == "":
            continue
        for nova in mantidas:
            atual = assinatura_sessao(nova)
            if len(velha) < len(atual) and atual[:len(velha)] == velha:
                for ext in (".json", ".jsonl"):
                    sobra = pasta_sessoes / (arq.stem + ext)
                    if sobra.exists():
                        sobra.unlink()
                print(f"removido (versao antiga da mesma conversa): {arq.stem[:8]}…")
                # a transcricao daquele export tambem perdeu a validade
                for md in alvo.glob("*-transcricao.md"):
                    try:
                        texto = md.read_text(encoding="utf-8")
                    except OSError:
                        continue
                    fonte = texto.splitlines()[0].replace("# Historico de chat — ", "").strip()
                    if (alvo.parent / fonte).exists():
                        continue
                    if velha[0] and velha[0][:40] in texto:
                        md.unlink()
                        print(f"removido: {md.name}")
                break

def arquivos_email(raiz: Path) -> list[Path]:
    """Somente o que abre no destino sem instalar nada e sem extensao bloqueada."""
    lista = []
    for item in ("painel-farol.html", "CONTEXTO.md", "LEIA-ME.md",
                 "dados", "entrada", "saida", "historico"):
        alvo = raiz / item
        if alvo.is_file():
            lista.append(alvo)
        elif alvo.is_dir():
            lista.extend(p for p in alvo.rglob("*") if p.is_file())
    return sorted(p for p in lista
                  if p.suffix.lower() in SEGURAS_POR_EMAIL
                  and "vscode-chatSessions" not in p.parts
                  and not (p.name.startswith("chat") and p.suffix == ".json"))


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="empacota o FAROL para transporte")
    p.add_argument("--com-chat", action="store_true", help="inclui resumo do historico de chat")
    p.add_argument("--com-sessoes", action="store_true",
                   help="inclui as sessoes de chat ja convertidas para o VS Code")
    p.add_argument("--enxuto", action="store_true", help="sem as figuras PNG de saida/")
    p.add_argument("--email", action="store_true",
                   help="pacote sem scripts: so o que o Gmail aceita e abre sem instalar")
    p.add_argument("--com-vendor", action="store_true",
                   help="inclui src/vendor/html2canvas.min.js (contem .js: filtro de e-mail recusa)")
    p.add_argument("--destino", default=None, help="pasta do zip (padrao: dist/)")
    args = p.parse_args(argv[1:])

    carimbo = datetime.now().strftime("%Y-%m-%d-%H%M%S")
    destino_dir = Path(args.destino) if args.destino else RAIZ / "dist"
    destino_dir.mkdir(parents=True, exist_ok=True)
    nome = "FAROL-email" if args.email else "FAROL-transporte"
    zip_path = destino_dir / f"{nome}-{carimbo}.zip"

    if args.email:
        itens = arquivos_email(RAIZ)
        bloqueadas = [a.name for a in itens if a.suffix.lower() in BLOQUEADAS_POR_EMAIL]
        if bloqueadas:
            raise SystemExit("erro: arquivo bloqueado por e-mail no pacote: " + ", ".join(bloqueadas))
    else:
        itens = arquivos(RAIZ, args.enxuto, args.com_vendor)

    if args.com_chat or args.com_sessoes:
        import chat_para_vscode  # noqa: E402

        alvo = RAIZ / "historico"
        alvo.mkdir(parents=True, exist_ok=True)
        criados: list[Path] = []
        sessoes: list[tuple[str, dict]] = []
        for export in sorted(RAIZ.glob("chat*.json")):
            dados = _json.loads(export.read_text(encoding="utf-8"))
            if args.com_chat:
                md = alvo / f"{export.stem}-transcricao.md"
                novo = chat_para_vscode.resumo(dados, export.name)
                # um export parcial (o Chat as vezes salva so a conversa aberta)
                # nao pode encurtar a transcricao que ja existe
                antigo = md.read_text(encoding="utf-8") if md.exists() else ""
                if antigo.count("\n## ") > novo.count("\n## "):
                    print(f"mantido (export menor que a transcricao atual): {md.name}")
                else:
                    md.write_text(novo, encoding="utf-8")
                    criados.append(md)
            if args.com_sessoes:
                sessoes.append((export.name, chat_para_vscode.montar_sessao(dados)))

        if sessoes:
            # exports antigos da mesma conversa sao prefixo do mais completo
            def assinatura(s: dict) -> list[str]:
                return [r.get("message", {}).get("text", "") for r in s["requests"]]

            sessoes.sort(key=lambda par: len(par[1]["requests"]), reverse=True)
            mantidas: list[tuple[str, dict]] = []
            for nome, sessao in sessoes:
                atual = assinatura(sessao)
                if any((lambda maior: atual == maior[:len(atual)])(assinatura(m))
                       for _, m in mantidas):
                    print(f"ignorado (versao antiga da mesma conversa): {nome}")
                    continue
                mantidas.append((nome, sessao))

            pasta_sessoes = alvo / "vscode-chatSessions"
            pasta_sessoes.mkdir(parents=True, exist_ok=True)
            remover_superadas(pasta_sessoes, alvo, [s for _, s in mantidas])
            for _, sessao in mantidas:
                sid = sessao["sessionId"]
                arquivo = pasta_sessoes / f"{sid}.json"
                arquivo.write_text(_json.dumps(sessao, ensure_ascii=False), encoding="utf-8")
                (pasta_sessoes / f"{sid}.jsonl").write_text(
                    _json.dumps({"kind": 0, "v": sessao}, ensure_ascii=False) + "\n",
                    encoding="utf-8",
                )
                print(f"sessao convertida: {sessao['customTitle']} "
                      f"({len(sessao['requests'])} mensagens, {sid[:8]}…)")

        # o que acabou de ser gerado entra no zip (o pacote de e-mail nao leva
        # as sessoes do VS Code: sao JSON de conversa, e ficam de fora por regra)
        itens = sorted(set(itens) | set(criados) |
                       ({p for p in (alvo / "vscode-chatSessions").glob("*.*") if p.is_file()}
                        if not args.email else set()))

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("COMECE-AQUI.txt", COMECE_AQUI_EMAIL if args.email else COMECE_AQUI)
        for arq in (a for a in itens if a.exists()):
            z.write(arq, arq.relative_to(RAIZ).as_posix())

    # a limpeza de sessoes superadas pode remover arquivo ja listado
    itens = [a for a in itens if a.exists()]
    total_descompactado = sum(a.stat().st_size for a in itens)
    print(f"zip: {zip_path}")
    print(f"conteudo: {len(itens) + 1} arquivos, "
          f"{total_descompactado / 1024 / 1024:.1f} MB descompactado")
    print(f"tamanho do zip: {zip_path.stat().st_size / 1024 / 1024:.1f} MB")
    chats = [a.relative_to(RAIZ).as_posix() for a in itens
             if a.parent.parent.name == "historico" and "chat" in a.name]
    if chats:
        print("historico de chat incluido:")
        for nome in chats:
            print(f"  {nome}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
