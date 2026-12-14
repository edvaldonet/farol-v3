#!/usr/bin/env python3
"""Edicao para celular: cards 1080x1350, um assunto por tela.

Por que existe: a peca normal tem 600 px de largura com corpo de texto de
10-12 px. Isso e 1,8% da largura -- no celular, a letra fica com 7 px e
qualquer zoom revela a pixelacao, porque nao ha informacao para revelar.
Aumentar a escala do PNG nao resolve: o texto continua sendo 1,8% da largura.

Aqui o texto e desenhado entre 34 e 104 px numa tela de 1080 px, ou seja,
3% a 9,6% da largura. No WhatsApp o card chega a 1350 px de altura, abaixo
do limite de recompressao, e o texto continua legivel ao ampliar.

    py src\\mobile.py dados\\dados-baremetal-q4s4.json saida\\mobile
    py src\\mobile.py dados\\x.json saida\\mobile 2        # 2160x2700, para WhatsApp
    py src\\mobile.py dados\\x.json saida\\mobile --pdf    # um PDF, um card por pagina

Gera:
    card-01-capa.png ... card-NN-....png   um PNG por tela
    farol-mobile.pdf                       (opcional) tudo num arquivo
    mobile.html                            (opcional) versao paginada para impressao
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import gerar_farol as g  # noqa: E402
import render_png as rp  # noqa: E402

LARG, ALT = 1080, 1350
PAD = 64
esc, rich, num = g.esc, g.rich, g.num

BASE_CSS = f"""
*{{box-sizing:border-box;-webkit-font-smoothing:antialiased;}}
html,body{{margin:0;padding:0;background:{g.BG};}}
.page{{width:{LARG}px;height:{ALT}px;padding:{PAD}px;background:{g.BG};
  font-family:{g.FONT};color:{g.TXT};display:flex;flex-direction:column;
  overflow:hidden;position:relative;}}
.page + .page{{page-break-before:always;}}
.topo{{display:flex;align-items:center;gap:18px;margin-bottom:44px;}}
.marca{{font-size:30px;font-weight:800;color:{g.WHITE};letter-spacing:-.3px;}}
.marca small{{display:block;font-size:19px;font-weight:600;color:{g.MUTED};
  letter-spacing:2.4px;margin-top:4px;}}
.edicao{{margin-left:auto;font-size:20px;font-weight:700;color:{g.BRAND2};
  letter-spacing:1.8px;}}
.kicker{{font-size:22px;font-weight:700;letter-spacing:3.2px;color:{g.MUTED};
  text-transform:uppercase;margin-bottom:20px;}}
.h1{{font-size:66px;line-height:1.14;font-weight:800;color:{g.WHITE};margin:0 0 26px;
  letter-spacing:-1.4px;}}
.h2{{font-size:46px;line-height:1.18;font-weight:800;color:{g.WHITE};margin:0 0 14px;
  letter-spacing:-.6px;}}
.corpo{{font-size:34px;line-height:1.42;color:{g.TXT};}}
.mini{{font-size:26px;line-height:1.4;color:{g.MUTED};}}
.chip{{display:inline-block;font-size:21px;font-weight:700;letter-spacing:1.6px;
  padding:8px 16px;border-radius:999px;text-transform:uppercase;}}
.rodape{{margin-top:auto;padding-top:28px;border-top:1px solid {g.BORDER};
  font-size:21px;color:{g.MUTED};display:flex;gap:16px;}}
.rodape b{{color:{g.TXT};font-weight:600;}}
.numero{{font-size:104px;line-height:1;font-weight:800;color:{g.WHITE};
  letter-spacing:-3px;}}
.rotulo{{font-size:25px;line-height:1.3;color:{g.MUTED};margin-top:10px;}}
"""


def pagina(conteudo: str, meta: dict, indice: int, total: int) -> str:
    edicao = f"{meta.get('sprint','')}"
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>{esc(meta.get('sprint',''))} · {indice}/{total}</title>
<style>{BASE_CSS}</style></head><body>
<div class="page">
  <div class="topo">
    <div class="marca">FAROL <small>{esc(meta.get('marcaSufixo',''))}</small></div>
    <div class="edicao">{esc(edicao)}</div>
  </div>
  {conteudo}
  <div class="rodape"><b>{esc(meta.get('marca','FAROL'))} {esc(meta.get('marcaSufixo',''))}</b>
    <span>· {esc(meta.get('visao',''))}</span>
    <span style="margin-left:auto">{indice}/{total}</span></div>
</div></body></html>"""


def card_capa(d: dict) -> str:
    m = d["meta"]
    kpis = (d.get("kpis") or [])[:4]
    celulas = "".join(
        f'<div style="flex:1 1 45%;min-width:0;">'
        f'<div class="numero" style="font-size:{88 if len(k["valor"]) < 7 else 68}px;">'
        f'{esc(k["valor"])}</div><div class="rotulo">{esc(k["rotulo"])}</div></div>'
        for k in kpis
    )
    delta = next((k.get("delta") for k in kpis if k.get("delta")), "")
    return f"""
  <div style="flex:1;display:flex;flex-direction:column;justify-content:center;">
    <div class="kicker">{esc(m.get('visao',''))} · fecha em {esc(m.get('fechamento',''))}</div>
    <div class="h1" style="margin-bottom:22px;">{rich(m.get('headline') or m.get('subtitulo',''))}</div>
    <div class="corpo" style="color:{g.MUTED};">{esc(m.get('subtitulo',''))}</div>
  </div>
  <div style="display:flex;flex-wrap:wrap;gap:36px 30px;margin-top:auto;
       padding-top:36px;border-top:1px solid {g.BORDER};">{celulas}</div>
  {'<div class="mini" style="margin-top:22px;color:' + g.GREEN + '">' + esc(delta) + '</div>' if delta else ''}
"""


def card_entregas(d: dict, entregas: list[dict]) -> str:
    pilares = {p["id"]: p for p in d.get("pilares") or []}
    blocos = []
    for e in entregas:
        # PLUS+ não entra como pilar: é sempre "fora do plano"
        pilar = None if e.get("plus") else pilares.get(e.get("pilar"))
        fora = e.get("plus") or e.get("pilar") == 0
        nome_pilar = pilar["nome"] if pilar else ("Fora do plano" if fora else "")
        cor = pilar.get("cor", g.BRAND) if pilar else (g.ORANGE if fora else g.BRAND)
        extra = ' <span class="chip" style="background:#3A2604;color:#FFB020">PLUS+</span>' \
            if e.get("plus") else ""
        blocos.append(f"""
  <div style="margin-bottom:34px;padding-bottom:30px;border-bottom:1px solid {g.BORDER};">
    <div style="margin-bottom:16px;">
      <span class="chip" style="background:{cor}22;color:{cor};">{esc(nome_pilar)}</span>{extra}
    </div>
    <div class="h2" style="font-size:40px;">{esc(e.get('titulo',''))}</div>
    <div style="margin-top:20px;">
      <div style="font-size:20px;font-weight:800;letter-spacing:2.4px;color:{g.MUTED};
           margin-bottom:2px;">ANTES</div>
      <div style="font-size:{44 if len(e.get('de','')) > 18 else 50}px;font-weight:700;
           color:{g.MUTED};text-decoration:line-through;text-decoration-thickness:3px;
           line-height:1.16;">{esc(e.get('de',''))}</div>
      <div style="font-size:20px;font-weight:800;letter-spacing:2.4px;color:{g.BRAND2};
           margin:12px 0 2px;">AGORA</div>
      <div style="font-size:{52 if len(e.get('para','')) > 18 else 62}px;font-weight:800;
           color:{g.WHITE};line-height:1.06;letter-spacing:-1px;">{esc(e.get('para',''))}</div>
    </div>
    <div class="mini" style="margin-top:16px;">{esc(e.get('publico',''))}</div>
  </div>""")
    return ('<div style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly;">'
            + "".join(blocos) + '</div>')


def card_pilares(d: dict) -> str:
    entregas = d.get("entregas") or []
    linhas = []
    for p in d.get("pilares") or []:
        feito = sum(1 for e in entregas
                    if e.get("pilar") == p["id"] and not e.get("plus"))
        plano = p.get("planejado") or feito or 1
        pct = min(100, round(feito / plano * 100)) if plano else 0
        linhas.append(f"""
  <div>
    <div style="display:flex;align-items:baseline;gap:14px;margin-bottom:12px;">
      <div style="font-size:31px;font-weight:700;color:{g.WHITE};flex:1;">{esc(p['nome'])}</div>
      <div style="font-size:27px;color:{g.MUTED};">{feito}/{plano} · {pct}%</div>
    </div>
    <div style="height:16px;border-radius:8px;background:{g.BORDER};overflow:hidden;">
      <div style="width:{pct}%;height:16px;background:{p.get('cor', g.BRAND)};"></div>
    </div>
  </div>""")
    return ('<div class="kicker">Onde o plano fechou</div>'
            '<div class="h2">Progresso por pilar</div>'
            f'<div style="flex:1;display:flex;flex-direction:column;justify-content:space-evenly;'
            f'margin-top:20px;">{"".join(linhas)}</div>')


def card_fora_do_plano(d: dict) -> str:
    npd = d.get("nao_planejado") or d.get("naoPlanejado") or {}
    plus, bau = npd.get("plus") or {}, npd.get("bau") or {}
    itens = "".join(f'<div class="corpo" style="font-size:29px;margin-top:12px;">'
                    f'· {esc(i.get("nome",""))}</div>' for i in (plus.get("itens") or [])[:4])
    # origem no Jira ("Não Planejado"): é o que explica por que não há uma 5ª frente
    origens = " · ".join(
        f'{esc(o.get("nome",""))}' + (f' ({o["qtd"]})' if o.get("qtd", 0) > 1 else "")
        for o in (npd.get("origens") or [])
    )
    ofensores = " · ".join(f'{esc(o.get("nome",""))} {o.get("qtd","")}'
                           for o in (bau.get("ofensores") or [])[:3])
    return f"""
  <div class="kicker">Fora do plano</div>
  <div style="display:flex;align-items:center;gap:44px;margin-top:14px;flex:1;">
    <div style="flex:1;">
      <div class="numero" style="color:{g.ORANGE};">{plus.get('total',0)}</div>
      <div class="rotulo">PLUS+ absorvidos</div>
      {f'<div class="mini" style="margin-top:12px;">no Jira: {esc(origens)}</div>' if origens else ''}
      <div style="margin-top:16px;">{itens}</div>
    </div>
    <div style="flex:1;">
      <div class="numero" style="color:{g.BLUE};">{bau.get('atendimentos',0)}</div>
      <div class="rotulo">atendimentos BAU</div>
      <div class="mini" style="margin-top:16px;">SLA
        <b style="color:{g.WHITE}">{esc(bau.get('sla','—'))}</b></div>
      {f'<div class="mini" style="margin-top:10px;">{esc(ofensores)}</div>' if ofensores else ''}
    </div>
  </div>
  {f'<div class="mini" style="padding-top:22px;border-top:1px solid {g.BORDER};">{esc(bau.get("nota",""))}</div>' if bau.get('nota') else ''}"""


def card_atencao(d: dict, itens: list[dict]) -> str:
    blocos = []
    for a in itens:
        rotulo, cor, fundo = g.SEV.get(a.get("severidade", "risco"), g.SEV["risco"])
        blocos.append(f"""
  <div style="background:{fundo};border-left:8px solid {cor};border-radius:14px;
       padding:26px 28px;margin-bottom:26px;">
    <div style="font-size:21px;font-weight:800;letter-spacing:2.4px;color:{cor};
         margin-bottom:12px;">{rotulo}</div>
    <div style="font-size:33px;font-weight:700;color:{g.WHITE};line-height:1.26;">
      {esc(a.get('titulo',''))}</div>
    <div class="corpo" style="font-size:27px;margin-top:12px;">{esc(a.get('risco',''))}</div>
    <div class="mini" style="margin-top:14px;">{esc(a.get('dono',''))} · precisa: {esc(a.get('pedido',''))}</div>
  </div>""")
    return ('<div class="kicker">Radar de atenção</div>'
            f'<div style="margin-top:16px;">{"".join(blocos)}</div>')


def card_proxima(d: dict) -> str:
    prox = d.get("proxima") or {}
    itens = "".join(f'<div class="corpo" style="font-size:30px;margin-top:18px;padding-left:30px;'
                    f'position:relative;"><span style="position:absolute;left:0;color:{g.BRAND2};">→</span>'
                    f'{esc(i)}</div>' for i in (prox.get("itens") or []))
    return f"""
  <div class="kicker">A seguir</div>
  <div class="h1" style="font-size:58px;">{esc(prox.get('sprint',''))}</div>
  <div class="mini" style="margin-bottom:20px;">abertura em {esc(prox.get('abertura','—'))}</div>
  {itens}
"""


def montar_cards(d: dict) -> list[tuple[str, str]]:
    """[(nome-do-arquivo, html)] na ordem de leitura."""
    g.normalizar(d)
    meta = d["meta"]
    entregas = d.get("entregas") or []
    atencao = d.get("atencao") or d.get("atencoes") or []
    cards: list[tuple[str, str]] = []

    cards.append(("capa", card_capa(d)))
    for i in range(0, len(entregas), 2):
        parte = entregas[i:i + 2]
        nome = f"destaques-{i // 2 + 1}"
        cards.append((nome, f'<div class="kicker">Destaques da sprint</div>'
                            + card_entregas(d, parte)))
    cards.append(("pilares", card_pilares(d)))
    if (d.get("nao_planejado") or d.get("naoPlanejado")):
        cards.append(("fora-do-plano", card_fora_do_plano(d)))
    for i in range(0, len(atencao), 2):
        cards.append((f"atencao-{i // 2 + 1}", card_atencao(d, atencao[i:i + 2])))
    if d.get("proxima"):
        cards.append(("proxima", card_proxima(d)))

    total = len(cards)
    return [(f"card-{i:02d}-{nome}", pagina(corpo, meta, i, total))
            for i, (nome, corpo) in enumerate(cards, 1)]


def render(navegador: str, html: str, destino: Path, escala: int, tmp: Path) -> None:
    fonte = tmp / "card.html"
    fonte.write_text(html, encoding="utf-8")
    rp.rodar(navegador, [f"--force-device-scale-factor={escala}",
                         f"--window-size={LARG},{ALT}",
                         "--user-data-dir=" + str(tmp / "perfil"),
                         f"--screenshot={destino}", fonte.as_uri()])


def gerar_pdf(navegador: str, cards: list[tuple[str, str]], destino: Path, tmp: Path) -> None:
    corpo = []
    for _, html in cards:
        interno = html.split('<div class="page">', 1)[1].rsplit("</div></body>", 1)[0]
        corpo.append(f'<div class="page">{interno}</div>')
    doc = cards[0][1].split('<div class="page">')[0] + "".join(corpo) + "</body></html>"
    doc = doc.replace("<style>", f"<style>@media print{{@page{{size:{LARG}px {ALT}px;margin:0;}}}}", 1)
    fonte = tmp / "farol-mobile.html"
    fonte.write_text(doc, encoding="utf-8")
    rp.rodar(navegador, ["--user-data-dir=" + str(tmp / "perfil-pdf"),
                         "--no-pdf-header-footer",
                         f"--print-to-pdf={destino}", fonte.as_uri()])


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        raise SystemExit(__doc__)
    origem = Path(argv[1])
    pasta = Path(argv[2])
    quer_pdf = "--pdf" in argv
    argumentos = [a for a in argv[3:] if not a.startswith("--")]
    escala = int(argumentos[0]) if argumentos else 1

    dados = json.loads(origem.read_text(encoding="utf-8"))
    g.validate(dados)
    cards = montar_cards(dados)
    navegador = rp.achar_navegador()
    pasta.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for nome, html in cards:
            destino = pasta / f"{nome}.png"
            render(navegador, html, destino, escala, tmp)
            shutil.rmtree(tmp / "perfil", ignore_errors=True)
            if not destino.is_file():
                raise SystemExit(f"erro: nao consegui renderizar {nome}")
            print(f"  {destino.name}  ({destino.stat().st_size / 1024:.0f} KB)")
        if quer_pdf:
            pdf = pasta / "farol-mobile.pdf"
            gerar_pdf(navegador, cards, pdf, tmp)
            print(f"  {pdf.name}  ({pdf.stat().st_size / 1024:.0f} KB)")

    print(f"\n{len(cards)} cards em {pasta}")
    print(f"cada card: {LARG * escala}x{ALT * escala}px (escala {escala})")
    if escala == 1:
        print("dica: use 2 para WhatsApp (2160x2700); o app reduz a ~1600 px e o texto continua legivel")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
