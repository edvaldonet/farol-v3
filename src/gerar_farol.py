#!/usr/bin/env python3
"""Gera o "Farol de Entregas" em HTML de e-mail (dark premium, Outlook-safe).

Uso:
    python3 gerar_farol.py dados-q4s4.json [saida.html]

Regras de renderizacao (nao quebrar):
  - largura fixa de 600px, layout 100% em <table> com CSS inline
  - sem JS, sem SVG, sem imagem externa, sem flex/grid
  - cores sempre declaradas em par (bgcolor no td + background-color no style)
    para sobreviver ao dark mode de Gmail/Outlook mobile
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path

# --- icone do cabecalho (opcional) -----------------------------------------
_ICONE_ARQ = Path(__file__).with_name("icone-farol.b64")
ICONE = ("data:image/png;base64," + _ICONE_ARQ.read_text(encoding="utf-8").strip()
         if _ICONE_ARQ.exists() else "")

# --- design tokens ---------------------------------------------------------
FONT = "'Farol Sans','Segoe UI',Roboto,Helvetica,Arial,sans-serif"
BG = "#0B0B0F"
BAND = "#14141A"
CARD = "#1E1E26"
CARD2 = "#17171E"
BORDER = "#2A2A34"
WHITE = "#FFFFFF"
TXT = "#C9C9D1"
MUTED = "#8A8A96"
BRAND = "#CC092F"
BRAND2 = "#EE2E6B"
GREEN = "#12B76A"
AMBER = "#F79009"
RED = "#F04438"
ORANGE = "#FF7A1A"
BLUE = "#2E90FA"
NEUTRAL_BAR = "#3A3A46"

W = 600
PAD = 32
INNER = W - 2 * PAD
GAP = 16
COL = (INNER - GAP) // 2
COL_W = "48.5%"   # 260px em 536 — percentual para nao vazar no mobile
GAP_W = "3%"

SEV = {
    "bloqueia": ("BLOQUEIA", "#FF7B72", "#3A1210"),
    "risco": ("RISCO", "#FFB020", "#3A2604"),
    "observacao": ("OBSERVAÇÃO", "#6CB8FF", "#0D2A47"),
}


# --- helpers ---------------------------------------------------------------
def esc(value) -> str:
    return html.escape(str(value), quote=True)


def rich(text) -> str:
    """Escapa e transforma *trecho* em destaque de marca."""
    parts = str(text).split("*")
    out = []
    for i, part in enumerate(parts):
        chunk = esc(part)
        out.append(f'<span style="color:{BRAND2};">{chunk}</span>' if i % 2 else chunk)
    return "".join(out)


def num(value: float) -> str:
    """100.0 -> '100', 66.666 -> '66,7' (pt-BR, 1 decimal quando precisa)."""
    if abs(value - round(value)) < 0.05:
        return str(int(round(value)))
    return f"{value:.1f}".replace(".", ",")


def chip(text, bg, fg=WHITE, size=10, tracking=1.0, cls=""):
    klass = f' class="{cls}"' if cls else ""
    return (
        f'<td{klass} bgcolor="{bg}" style="padding:3px 8px;font-family:{FONT};font-size:{size}px;'
        f'line-height:13px;font-weight:700;letter-spacing:{tracking}px;color:{fg};white-space:nowrap;">'
        f"{esc(text)}</td>"
    )


def chips_row(items, gap=6):
    cells = []
    for i, item in enumerate(items):
        if i:
            cells.append(f'<td width="{gap}" style="font-size:0;line-height:0;">&nbsp;</td>')
        text, bg = item[0], item[1]
        fg = item[2] if len(item) > 2 else WHITE
        cls = item[3] if len(item) > 3 else ""
        cells.append(chip(text, bg, fg, cls=cls))
    return (
        '<table role="presentation" cellpadding="0" cellspacing="0" border="0">'
        f'<tr>{"".join(cells)}</tr></table>'
    )


def data_br(iso):
    """ISO (2026-10-01T...) -> dd/mm/aaaa. Vazio vira traco."""
    texto = str(iso or "")
    if len(texto) < 10:
        return "—"
    return f"{texto[8:10]}/{texto[5:7]}/{texto[0:4]}"


def plural(n, sing, plur=None):
    """'1 card' / '12 cards' — sem isso o texto sai '1 cards'."""
    return f"{n} {sing if n == 1 else (plur or sing + 's')}"


def plus_card(plus, origens, plano, fora):
    """Card do PLUS+: o que foi entregue sem estar no plano da sprint.

    Mesmo desenho do painel: fatia da sprint no cabecalho, status de entrega,
    origem em chips e lista em duas colunas com teto de 6.
    """
    itens = plus.get("itens") or []
    total = plus.get("total") or len(itens)
    base = (plano or 0) + (fora or 0)
    pct = (total / base * 100) if base else 0

    tem_status = any("concluida" in i for i in itens)
    feitas = sum(1 for i in itens if i.get("concluida"))
    abertas = len(itens) - feitas

    usadas = [o for o in (origens or []) if o.get("qtd", 0) > 0]
    chips_origem = ""
    if usadas:
        pares = []
        for o in usadas:
            nome = f'{o["nome"]} · {o["qtd"]}' if o.get("qtd", 0) > 1 else o["nome"]
            pares.append((nome, "#2A1A0A", ORANGE))
        chips_origem = (
            f'<div style="padding-top:13px;font-family:{FONT};font-size:9.5px;line-height:12px;'
            f'font-weight:700;letter-spacing:1.4px;color:{MUTED};">NO JIRA, VEIO DE</div>'
            f'<div style="padding-top:7px;">{chips_row(pares)}</div>'
        )

    def item(i):
        return (
            f'<div style="padding-top:8px;font-family:{FONT};font-size:11px;line-height:15px;">'
            f'<span style="color:{ORANGE};">&#9642;</span> '
            f'<span style="color:{TXT};">{esc(i.get("nome", ""))}</span></div>'
        )

    limite = 6
    vis = itens[:limite]
    resto = len(itens) - len(vis)
    if len(vis) > 3:
        meio = (len(vis) + 1) // 2
        lista = (
            '<div style="padding-top:2px;"><table role="presentation" width="100%" '
            'cellpadding="0" cellspacing="0" border="0" style="width:100%;"><tr>'
            f'<td width="{COL_W}" valign="top" style="padding:0;font-size:0;">'
            f'{"".join(item(i) for i in vis[:meio])}</td>'
            f'<td width="{GAP_W}" style="font-size:0;line-height:0;">&nbsp;</td>'
            f'<td valign="top" style="padding:0;font-size:0;">'
            f'{"".join(item(i) for i in vis[meio:])}</td>'
            "</tr></table></div>"
        )
    else:
        lista = "".join(item(i) for i in vis)

    rodape = (
        f'<div style="padding-top:10px;font-family:{FONT};font-size:10px;line-height:14px;'
        f'color:{MUTED};">e mais {plural(resto, "entrega", "entregas")} fora do plano</div>'
        if resto > 0 else ""
    )

    status = ""
    if tem_status:
        status = '<div style="padding-top:7px;font-size:11px;line-height:15px;">'
        # "0 concluidas" e ruido: so mostra o lado que existe
        if feitas:
            status += (
                f'<span style="color:{GREEN};font-weight:700;">{feitas}</span> '
                f'<span style="color:{TXT};">'
                f'{"concluída" if feitas == 1 else "concluídas"}</span>'
            )
        if feitas and abertas:
            status += f'<span style="color:{MUTED};"> &middot; </span>'
        if abertas:
            status += (
                f'<span style="color:{AMBER};font-weight:700;">{abertas}</span> '
                f'<span style="color:{TXT};">em andamento</span>'
            )
        status += "</div>"

    return (
        f'<td width="100%" valign="top" bgcolor="{CARD2}" style="background-color:{CARD2};'
        f'border:1px solid {BORDER};border-left:3px solid {ORANGE};">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;"><tr><td style="padding:14px 15px 16px 15px;font-family:{FONT};">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        'style="width:100%;"><tr>'
        f'<td valign="middle" style="padding:0;">{chips_row([("PLUS+", "#3A1D02", ORANGE)])}</td>'
        f'<td valign="middle" align="right" style="padding:0;font-size:11px;line-height:14px;'
        f'color:{MUTED};white-space:nowrap;"><span style="color:{WHITE};font-weight:700;'
        f'font-size:13px;">{num(pct)}%</span> da sprint</td>'
        "</tr></table>"
        f'<div style="padding-top:9px;font-size:30px;line-height:32px;font-weight:700;'
        f'color:{WHITE};letter-spacing:-0.5px;">{total}</div>'
        f'<div style="padding-top:1px;font-size:12px;line-height:16px;color:{TXT};">'
        f'{"entrega fora do plano" if total == 1 else "entregas fora do plano"}</div>'
        f"{status}{chips_origem}{lista}{rodape}"
        '<div style="padding-top:12px;font-size:9.5px;line-height:13px;color:#6E6E7A;">'
        "Fora do plano = card que está na sprint mas não estava planejado nela: não entra no % "
        "do plano nem nas frentes P1&ndash;P4.</div>"
        "</td></tr></table></td>"
    )


def nota_do_plano(plano, fora, total, feito):
    """De onde vem cada denominador do KPI (46 - 9 PLUS+ - 2 cancelados = 35).

    Sem isso, "19 de 35 cards" ao lado do total da sprint parece divergencia.
    A nota comeca fechando a soma (entregue + aberto = plano), que e a primeira
    conta que o leitor faz ao ver o percentual.
    """
    if not plano or not feito:
        return ""
    fora = fora or 0
    total = total or (plano + fora)
    canc = max(0, total - plano - fora)
    abertos = max(0, plano - feito)
    partes = []
    if fora:
        partes.append(f"{fora} PLUS+")
    if canc:
        partes.append(f"{canc} cancelado" + ("" if canc == 1 else "s"))
    de = (f"{total} da sprint, menos " + " e ".join(partes)) if partes else f"{total} da sprint"
    if abertos:
        conta = f"{feito} entregues + {plural(abertos, 'em aberto', 'em aberto')} = {plano} do plano"
    else:
        conta = f"{feito} entregues = {plano} do plano (nada em aberto)"
    return f"{conta}. Plano = {de}."


def nota_leitura(texto, cor="#6E6E7A"):
    """Nota de leitura: explica o numero logo abaixo dele.

    Nao e tooltip: Outlook remove `title=` e no celular nao existe hover. Entao
    e texto visivel, 9.5px, cinza, uma linha no fim do bloco.
    """
    if not texto:
        return ""
    return (
        f'<tr><td style="padding:10px 0 0 0;font-family:{FONT};font-size:9.5px;'
        f'line-height:13px;color:{cor};">{esc(texto)}</td></tr>'
    )


def spacer(height):
    return f'<tr><td height="{height}" style="height:{height}px;line-height:{height}px;font-size:0;">&nbsp;</td></tr>'


def _stack(rows):
    """Cada linha vira uma tabela propria.

    Linhas de uma mesma <table> compartilham a largura das colunas: uma linha de
    coluna unica dentro de uma tabela que tem linhas de 2 colunas fica espremida
    na largura da coluna 0. Isolar cada linha evita isso em qualquer cliente.
    """
    out = []
    for row in rows:
        body = row[4:-5] if row.startswith("<tr>") and row.endswith("</tr>") else row
        out.append(
            '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            'border="0" style="width:100%;border-collapse:collapse;">'
            f"<tr>{body}</tr></table>"
        )
    return "".join(out)


def section(rows, bg=BG, pad=f"28px {PAD}px"):
    return (
        f'<tr><td class="px" bgcolor="{bg}" style="padding:{pad};background-color:{bg};">'
        f"{_stack(rows)}</td></tr>"
    )


def divider(color=BORDER):
    return (
        f'<tr><td bgcolor="{color}" height="1" '
        f'style="height:1px;line-height:1px;font-size:0;">&nbsp;</td></tr>'
    )


def sec_head(kicker, titulo, sub=""):
    rows = [
        f'<tr><td style="padding:0;font-family:{FONT};font-size:10px;line-height:12px;font-weight:700;'
        f'letter-spacing:2.4px;color:{BRAND2};">{esc(kicker.upper())}</td></tr>',
        f'<tr><td style="padding:6px 0 0 0;font-family:{FONT};font-size:20px;line-height:26px;'
        f'font-weight:700;color:{WHITE};">{esc(titulo)}</td></tr>',
    ]
    if sub:
        rows.append(
            f'<tr><td style="padding:4px 0 0 0;font-family:{FONT};font-size:13px;'
            f'line-height:19px;color:{MUTED};">{esc(sub)}</td></tr>'
        )
    return rows


def legend(items):
    cells = []
    for i, (label, color) in enumerate(items):
        if i:
            cells.append('<td width="16" style="font-size:0;line-height:0;">&nbsp;</td>')
        cells.append(
            f'<td width="10" height="10" bgcolor="{color}" '
            f'style="width:10px;height:10px;font-size:0;line-height:0;">&nbsp;</td>'
        )
        cells.append(
            f'<td style="padding-left:6px;font-family:{FONT};font-size:11px;line-height:14px;'
            f'color:{TXT};">{esc(label)}</td>'
        )
    return (
        '<table role="presentation" cellpadding="0" cellspacing="0" border="0">'
        f'<tr>{"".join(cells)}</tr></table>'
    )


def bar(filled_pct, color, height=10, track=BORDER):
    """Barra proporcional em tabela aninhada (funciona no Outlook)."""
    pct = max(0.0, min(100.0, filled_pct))
    rest = max(0.0, 100.0 - pct)
    inner = (
        f'<td width="{pct:.2f}%" height="{height}" bgcolor="{color}" '
        f'style="height:{height}px;line-height:{height}px;font-size:0;">&nbsp;</td>'
        f'<td width="{rest:.2f}%" height="{height}" '
        f'style="height:{height}px;line-height:{height}px;font-size:0;">&nbsp;</td>'
    )
    return (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;background-color:{track};">'
        f'<tr><td bgcolor="{track}" style="padding:0;">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        'style="width:100%;">'
        f"<tr>{inner}</tr></table></td></tr></table>"
    )


def quarter_mix(faixas, total, height=12):
    """Composicao do quarter por pilar.

    No e-mail nao ha donut: SVG e removido pelo Outlook e canvas nao roda.
    A leitura e a mesma da peca (fatia -> segmento proporcional) numa barra
    empilhada, que sobrevive em qualquer cliente.
    """
    usadas = [f for f in faixas if f.get("qtd")]
    if not usadas or not total:
        return ""
    cels = []
    for i, f in enumerate(usadas):
        pct = f["qtd"] / total * 100
        cels.append(
            f'<td width="{pct:.2f}%" height="{height}" bgcolor="{f["cor"]}" '
            f'style="height:{height}px;line-height:{height}px;font-size:0;">&nbsp;</td>'
        )
    barra = (
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;background-color:{NEUTRAL_BAR};">'
        f'<tr><td style="padding:0;"><table role="presentation" width="100%" cellpadding="0" '
        f'cellspacing="0" border="0" style="width:100%;"><tr>{"".join(cels)}</tr></table>'
        "</td></tr></table>"
    )
    linhas = []
    for f in usadas:
        pct = round(f["qtd"] / total * 100)
        linhas.append(
            f'<tr><td width="11" valign="middle" style="padding:4px 0;">'
            f'<div style="width:9px;height:9px;line-height:9px;font-size:0;'
            f'background-color:{f["cor"]};">&nbsp;</div></td>'
            f'<td valign="middle" style="padding:4px 0 4px 8px;font-family:{FONT};'
            f'font-size:12px;line-height:16px;color:{TXT};">{esc(f["nome"])}</td>'
            f'<td align="right" valign="middle" style="padding:4px 0 4px 8px;font-family:{FONT};'
            f'font-size:12px;line-height:16px;color:{WHITE};font-weight:700;white-space:nowrap;">'
            f'{f["qtd"]}<span style="color:{MUTED};font-weight:400;"> &middot; {pct}%</span></td></tr>'
        )
    return (
        barra
        + '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;"><tr><td style="padding:10px 0 0 0;">'
        f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;">{"".join(linhas)}</table></td></tr></table>'
    )


# --- blocos ----------------------------------------------------------------
def kpi_barra(barra):
    """Barra entregue/aberto de um tile. Ausente no JSON = tile sem barra."""
    if not barra:
        return ""
    total = int(barra.get("total") or 0)
    if not total:
        return ""
    ent = max(0, min(total, int(barra.get("entregue") or 0)))
    ab = max(0, total - ent)
    pct = int(ent / total * 100 + 0.5)  # mesmo arredondamento do painel (Math.round)
    return (
        f'<div style="padding-top:9px;">{bar(pct, GREEN, 8)}</div>'
        f'<div style="padding-top:6px;font-size:10px;line-height:13px;color:{MUTED};">'
        f'<span style="color:{GREEN};">&#9632;</span> {esc(plural(ent, "entregue", "entregues"))}'
        f'<span style="padding:0 5px;color:{NEUTRAL_BAR};">&middot;</span>'
        f'<span style="color:{NEUTRAL_BAR};">&#9632;</span> {esc(plural(ab, "em aberto", "em aberto"))}'
        f"</div>"
    )


def kpi_tile(kpi):
    tom = kpi.get("tom", "neutro")
    # `semSeta`: o texto e a QUEBRA do numero ("37 de 57 cards"), nao uma
    # variacao — com seta lê como "aumentou 37"
    sem_seta = bool(kpi.get("semSeta") or kpi.get("sem_seta"))
    color = MUTED if (sem_seta or tom == "neutro") else (GREEN if tom == "up" else RED)
    arrow = "" if sem_seta else ("▲" if tom == "up" else "▼" if tom == "down" else "•")
    linha = " ".join(x for x in (arrow, kpi.get("delta", "")) if x)
    extra = kpi_barra(kpi.get("barra"))
    return (
        f'<td width="{COL_W}" valign="top" class="col" bgcolor="{CARD}" style="'
        f'background-color:{CARD};border:1px solid {BORDER};">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        'style="width:100%;">'
        f'<tr><td style="padding:13px 15px 15px 15px;font-family:{FONT};">'
        f'<div style="font-size:10px;line-height:12px;font-weight:700;letter-spacing:0.8px;'
        f'color:{color};">{esc(linha)}</div>'
        f'<div class="kpi" style="padding-top:6px;font-size:32px;line-height:36px;font-weight:700;'
        f'color:{WHITE};letter-spacing:-0.6px;">{esc(kpi["valor"])}</div>'
        f'<div style="padding-top:2px;font-size:12px;line-height:16px;color:{TXT};">'
        f'{esc(kpi["rotulo"])}</div>'
        f"{extra}"
        "</td></tr></table></td>"
    )


def kpi_rows(kpis):
    rows = []
    for i in range(0, len(kpis), 2):
        pair = kpis[i : i + 2]
        cells = kpi_tile(pair[0])
        if len(pair) > 1:
            cells += f'<td width="{GAP_W}" style="font-size:0;line-height:0;">&nbsp;</td>'
            cells += kpi_tile(pair[1])
        else:
            # KPI sozinho na ultima linha ocupa a largura toda (sem buraco ao lado)
            cells = cells.replace(f'width="{COL_W}"', 'width="100%"')
        rows.append(f"<tr>{cells}</tr>")
        rows.append(spacer(12))
    return rows[:-1] if rows else rows


FORA_DO_PLANO = {"id": 0, "nome": "Fora do plano", "cor": ORANGE}


def entrega_card(entrega, pilar):
    # pilar 0 = card de "entregas nao planejadas": nao tem frente estrategica,
    # entao o selo que o identifica e o PLUS+
    badges = []
    if pilar["id"] and not entrega.get("plus"):
        badges.append((f"PILAR {pilar['id']}", pilar["cor"], WHITE))
    if entrega.get("plus"):
        badges.append(("PLUS+", "#3A1D02", ORANGE))
    badges.append((entrega.get("status", "ENTREGUE"), "#0C2C1D", GREEN, "hide-sm"))

    partes = [
        f'<td width="{COL_W}" valign="top" class="col" bgcolor="{CARD}" style="'
        f'background-color:{CARD};border:1px solid {BORDER};border-top:3px solid {pilar["cor"]};">',
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        'style="width:100%;">',
        f'<tr><td style="padding:14px 15px 16px 15px;font-family:{FONT};">',
        chips_row(badges, gap=5),
        f'<div style="padding-top:10px;font-size:15px;line-height:21px;font-weight:700;'
        f'color:{WHITE};">{esc(entrega["titulo"])}</div>',
    ]
    if entrega.get("de"):
        partes.append(
            f'<div style="padding-top:10px;font-size:11px;line-height:15px;color:{MUTED};">'
            f'de {esc(entrega["de"])}</div>'
        )
    if entrega.get("para"):
        partes.append(
            f'<div style="padding-top:{1 if entrega.get("de") else 10}px;font-size:19px;'
            f'line-height:24px;font-weight:700;color:{WHITE};'
            f'"><span style="color:{pilar["cor"]};">→</span> {esc(entrega["para"])}</div>'
        )
    if entrega.get("publico"):
        partes.append(
            f'<div style="padding-top:6px;font-size:11px;line-height:15px;font-weight:700;'
            f'letter-spacing:0.4px;color:{TXT};">{esc(entrega["publico"])}</div>'
        )
    if entrega.get("contexto"):
        partes.append(
            f'<div style="padding-top:8px;font-size:12px;line-height:17px;color:{MUTED};">'
            f'{esc(entrega["contexto"])}</div>'
        )
    partes.append("</td></tr></table></td>")
    return "".join(partes)


def cards_grid(entregas, pilares):
    por_id = {p["id"]: p for p in pilares}
    # PLUS+ não ocupa pilar: mesmo que o JSON traga um pilar no card, ele é fora do plano
    cells = [
        entrega_card(e, FORA_DO_PLANO if e.get("plus") else por_id.get(e["pilar"], FORA_DO_PLANO))
        for e in entregas
    ]
    rows = []
    for i in range(0, len(cells), 2):
        pair = cells[i : i + 2]
        row = pair[0]
        if len(pair) > 1:
            row += f'<td width="{GAP_W}" style="font-size:0;line-height:0;">&nbsp;</td>' + pair[1]
        else:
            row += f'<td width="{COL_W}"></td>'
        rows.append(f"<tr>{row}</tr>")
        if i + 2 < len(cells):
            rows.append(spacer(12))
    return rows


def pilar_rows(pilares, entregas):
    # card fora do plano (PLUS+) nao entra nas frentes P1..P4
    counts = {}
    for e in entregas:
        if e.get("plus") or not e.get("pilar"):
            continue
        counts[e["pilar"]] = counts.get(e["pilar"], 0) + 1

    rows = []
    for i, pilar in enumerate(pilares):
        # o painel exporta "feito"; o JSON escrito a mao nao tem esse campo
        feito = pilar.get("feito")
        if feito is None:
            feito = counts.get(pilar["id"], 0)
        plano = pilar["planejado"]
        pct = (feito / plano * 100) if plano else 0.0
        completo = feito >= plano
        rows.append(
            f'<tr><td style="padding:0;font-family:{FONT};">'
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">'
            "<tr>"
            f'<td style="font-size:12px;line-height:16px;font-weight:700;color:{WHITE};">'
            f'<span style="color:{pilar["cor"]};">■</span>&nbsp; P{pilar["id"]} '
            f'{esc(pilar["nome"])}</td>'
            f'<td align="right" style="font-size:12px;line-height:16px;color:{TXT};white-space:nowrap;">'
            f'{feito}/{plano} · <span style="color:{WHITE};font-weight:700;">{num(pct)}%</span></td>'
            "</tr></table></td></tr>"
        )
        rows.append(
            f'<tr><td style="padding:7px 0 0 0;">{bar(pct, pilar["cor"] if completo else AMBER)}</td></tr>'
        )
        if pilar.get("nota"):
            rows.append(
                f'<tr><td style="padding:6px 0 0 0;font-family:{FONT};font-size:11px;'
                f'line-height:15px;color:{MUTED};">↳ {esc(pilar["nota"])}</td></tr>'
            )
        if i < len(pilares) - 1:
            rows.append(spacer(14))
    return rows


def sprint_chart(sprints, height=84):
    maximo = max(max(s["planejado"], s["entregue"]) for s in sprints) or 1
    colw = f"{100 / len(sprints):.2f}%"
    plot = []
    labels = []
    for idx, s in enumerate(sprints):
        atual = idx == len(sprints) - 1
        hp = max(3, round(s["planejado"] / maximo * height))
        hd = max(3, round(s["entregue"] / maximo * height))

        def col(h, color):
            topo = height - h
            return (
                '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="26">'
                f'<tr><td height="{topo}" style="height:{topo}px;line-height:{topo}px;'
                'font-size:0;">&nbsp;</td></tr>'
                f'<tr><td height="{h}" bgcolor="{color}" style="height:{h}px;line-height:{h}px;'
                'font-size:0;">&nbsp;</td></tr></table>'
            )

        plot.append(
            f'<td width="{colw}" height="{height}" valign="bottom" align="center" class="col" '
            f'style="height:{height}px;padding:0;">'
            '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="62">'
            f'<tr><td valign="bottom" style="padding:0;">{col(hp, NEUTRAL_BAR)}</td>'
            '<td width="10" style="font-size:0;line-height:0;">&nbsp;</td>'
            f'<td valign="bottom" style="padding:0;">{col(hd, GREEN)}</td></tr></table></td>'
        )
        cor_nome = WHITE if atual else TXT
        labels.append(
            f'<td width="{colw}" align="center" class="col" style="padding:10px 0 0 0;'
            f'font-family:{FONT};font-size:11px;line-height:15px;font-weight:700;'
            f'color:{cor_nome};">{esc(s["nome"])}<br>'
            f'<span style="font-weight:400;color:{MUTED};font-size:10px;">'
            f'{s["planejado"]} / {s["entregue"]}</span></td>'
        )
    return [
        f'<tr>{"".join(plot)}</tr>',
        f'<tr><td bgcolor="{BORDER}" height="1" '
        f'style="height:1px;line-height:1px;font-size:0;">&nbsp;</td></tr>',
        f'<tr>{"".join(labels)}</tr>',
    ]


def stacked_bar(itens, height=16):
    total = sum(i["qtd"] for i in itens) or 1
    cells = []
    for i in itens:
        pct = i["qtd"] / total * 100
        cells.append(
            f'<td width="{pct:.2f}%" height="{height}" bgcolor="{i["cor"]}" '
            f'style="height:{height}px;line-height:{height}px;font-size:0;'
            f'border-right:2px solid {BG};">&nbsp;</td>'
        )
    return (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;background-color:{BG};">'
        f'<tr>{"".join(cells)}</tr></table>'
    )


def backlog_legend(itens):
    total = sum(i["qtd"] for i in itens) or 1
    cells = []
    for item in itens:
        pct = item["qtd"] / total * 100
        cells.append(
            f'<td width="50%" valign="top" class="col" style="padding:0 8px 10px 0;'
            f'font-family:{FONT};">'
            f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr>'
            f'<td width="10" height="10" bgcolor="{item["cor"]}" '
            'style="width:10px;height:10px;font-size:0;line-height:0;">&nbsp;</td>'
            f'<td style="padding-left:7px;font-size:11px;line-height:15px;color:{TXT};">'
            f'{esc(item["nome"])} '
            f'<span style="color:{WHITE};font-weight:700;font-size:13px;">{item["qtd"]}</span> '
            f'<span style="color:{MUTED};">({num(pct)}%)</span></td>'
            "</tr></table></td>"
        )
    rows = []
    for i in range(0, len(cells), 2):
        pair = cells[i : i + 2]
        row = pair[0] + (pair[1] if len(pair) > 1 else '<td width="50%"></td>')
        rows.append(f"<tr>{row}</tr>")
    return rows


def atencao_card(item):
    rotulo, cor, fundo = SEV.get(item["severidade"], SEV["observacao"])
    return (
        f'<tr><td style="padding:0 0 10px 0;">'
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" '
        f'style="width:100%;background-color:{CARD};border:1px solid {BORDER};">'
        "<tr>"
        f'<td width="5" bgcolor="{cor}" style="width:5px;font-size:0;line-height:0;">&nbsp;</td>'
        f'<td style="padding:13px 15px 14px 15px;font-family:{FONT};background-color:{CARD};">'
        f"{chips_row([(rotulo, fundo, cor), (item['dono'], '#26262F', TXT)], gap=5)}"
        f'<div style="padding-top:9px;font-size:14px;line-height:19px;font-weight:700;'
        f'color:{WHITE};">{esc(item["titulo"])}</div>'
        f'<div style="padding-top:5px;font-size:12px;line-height:17px;color:{TXT};">'
        f'{esc(item["risco"])}</div>'
        f'<div style="padding-top:8px;font-size:12px;line-height:17px;color:{cor};'
        f'font-weight:700;">Preciso de: <span style="color:{WHITE};">{esc(item["pedido"])}</span>'
        "</div></td></tr></table></td></tr>"
    )


def glossario_rows(itens):
    cells = []
    for item in itens:
        cells.append(
            f'<td width="50%" valign="top" class="col" style="padding:0 10px 10px 0;'
            f'font-family:{FONT};font-size:11px;line-height:15px;">'
            f'<span style="color:{WHITE};font-weight:700;">{esc(item["termo"])}</span> '
            f'<span style="color:{MUTED};">— {esc(item["def"])}</span></td>'
        )
    rows = []
    for i in range(0, len(cells), 2):
        pair = cells[i : i + 2]
        row = pair[0] + (pair[1] if len(pair) > 1 else '<td width="50%"></td>')
        rows.append(f"<tr>{row}</tr>")
    return rows


# --- montagem --------------------------------------------------------------
def build(data):
    normalizar(data)
    meta = data["meta"]
    vis = data.get("vis") or {}

    def on(bloco):
        """Respeita as visoes montadas no painel (bloco desligado nao sai)."""
        return vis.get(bloco, True) is not False

    pilares = data.get("pilares") or []
    entregas = data.get("entregas") or []
    sprint = meta.get("sprint", "")
    nao_plan = data.get("nao_planejado") or {}
    plus = nao_plan.get("plus") or {}
    bau = nao_plan.get("bau") or {}

    # pilar sem "planejado" explicito usa o que foi entregue no plano (nao inventa meta)
    for p in pilares:
        p.setdefault("planejado", sum(
            1 for e in entregas if e.get("pilar") == p["id"] and not e.get("plus")))

    plano_total = sum(p["planejado"] for p in pilares)
    fora_do_plano = plus.get("total", 0)
    # "planejado" do bloco e o que estava combinado; PLUS+ entra como fora do plano.
    # Somar os pilares daria planejado + fora, por isso o bloco usa o campo proprio.
    plano_bloco = nao_plan.get("plano")
    if not isinstance(plano_bloco, int) or plano_bloco < 0:
        plano_bloco = plano_total
    base = plano_bloco + fora_do_plano or 1
    pct_plano = plano_bloco / base * 100
    pct_fora = fora_do_plano / base * 100

    rows = []

    # B0 · preheader oculto
    if meta.get("preheader"):
        rows.append(
            '<tr><td style="display:none;font-size:1px;line-height:1px;max-height:0;'
            'max-width:0;opacity:0;overflow:hidden;mso-hide:all;color:#0B0B0F;">'
            f'{esc(meta["preheader"])}'
            + "&#847;&zwnj;&nbsp;" * 12
            + "</td></tr>"
        )

    # barra de marca
    rows.append(
        f'<tr><td height="5" bgcolor="{BRAND}" style="height:5px;line-height:5px;font-size:0;'
        f'background-color:{BRAND};background-image:linear-gradient(90deg,{BRAND},{BRAND2});">'
        "&nbsp;</td></tr>"
    )

    # B1 · masthead + hero + KPIs
    marca = meta.get("marca", "FAROL")
    sufixo = meta.get("marcaSufixo") or meta.get("marca_sufixo") or ""
    visao = meta.get("visao") or meta.get("assinatura") or ""

    icone = ""
    if ICONE and meta.get("icone", True) is not False:
        icone = (
            f'<td width="34" valign="top" style="width:34px;">'
            f'<img src="{ICONE}" width="34" height="34" alt="" '
            f'style="display:block;width:34px;height:34px;border:0;border-radius:17px;'
            f'background-color:{BRAND};"></td>'
            '<td width="11" style="font-size:0;line-height:0;">&nbsp;</td>'
        )
    complemento = (
        f'<span style="font-weight:300;letter-spacing:.3px;font-size:14px;color:{TXT};">'
        f"&nbsp;{esc(sufixo)}</span>" if sufixo else ""
    )
    masthead = (
        '<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
        + icone
        + '<td align="left" valign="top">'
        f'<div style="font-family:{FONT};font-size:15px;line-height:17px;font-weight:700;'
        f'letter-spacing:3.4px;color:{WHITE};">{esc(marca)}{complemento}</div>'
        f'<div style="padding-top:5px;font-family:{FONT};font-size:9px;line-height:12px;'
        f'font-weight:700;letter-spacing:1.9px;color:{BRAND2};">{esc(visao.upper())}</div>'
        "</td>"
        f'<td align="right" valign="top" style="font-family:{FONT};font-size:10px;line-height:14px;'
        f'color:{MUTED};">fechada em<br>{esc(meta.get("fechamento", ""))}</td>'
        "</tr></table>"
    )
    selos = [(sprint, BRAND)]
    if meta.get("edicao"):
        selos.append((f'EDIÇÃO #{meta["edicao"]}', "#26262F", TXT))
    if meta.get("periodo"):
        selos.append((meta["periodo"], "#26262F", TXT))

    hero = [
        f"<tr><td>{masthead}</td></tr>",
        spacer(16),
        f"<tr><td>{chips_row(selos)}</td></tr>",
        spacer(18),
        f'<tr><td class="h1" style="font-family:{FONT};font-size:30px;line-height:37px;'
        f'font-weight:700;color:{WHITE};letter-spacing:-0.8px;">{rich(meta["headline"])}</td></tr>',
    ]
    if meta.get("subtitulo"):
        hero += [
            spacer(10),
            f'<tr><td style="font-family:{FONT};font-size:13px;line-height:19px;color:{TXT};">'
            f'{esc(meta["subtitulo"])}</td></tr>',
        ]
    if data.get("kpis"):
        hero += [spacer(22), *kpi_rows(data["kpis"])]
        hero.append(nota_leitura(nota_do_plano(
            plano_bloco, fora_do_plano,
            nao_plan.get("total") or (plano_bloco + fora_do_plano),
            sum(p.get("feito", 0) for p in pilares),
        )))
    rows.append(section(hero, pad=f"26px {PAD}px 28px {PAD}px"))

    rows.append(divider())

    # B1.5 · resumo do quarter (acumulado das sprints do mesmo quarter)
    quarter = data.get("quarter") or {}
    if quarter and on("quarter"):
        tiles = [
            {"valor": str(quarter.get("cards", 0)), "rotulo": "cards no quarter",
             "delta": f"{len(quarter.get('sprints') or [])} sprint(s)", "tom": "neutro"},
            {"valor": f"{quarter.get('pct', 0)}%", "rotulo": "do plano entregue",
             "delta": f"{quarter.get('entregue', 0)} de {quarter.get('planejado', 0)} cards",
             "tom": "up"},
        ]
        if quarter.get("plus"):
            tiles.append({"valor": str(quarter["plus"]), "rotulo": "PLUS+ no quarter",
                          "delta": "fora do plano", "tom": "neutro"})
        q_block = [
            *sec_head(
                "Quarter",
                f"{quarter.get('nome', '')} · {len(quarter.get('sprints') or [])} "
                + ("sprint" if len(quarter.get("sprints") or []) == 1 else "sprints"),
                "Sprints: " + " · ".join(quarter.get("sprints") or [])
                if quarter.get("sprints")
                else "O acumulado do quarter até esta edição.",
            ),
            spacer(16),
            f'<tr><td style="padding:0;font-size:0;">'
            f'{quarter_mix(quarter.get("faixas") or [], quarter.get("cards", 0))}</td></tr>',
            spacer(16),
            *kpi_rows([t for t in tiles if t["rotulo"] != "cards no quarter"]),
            nota_leitura("Acumulado das sprints do quarter; card que aparece em duas "
                         "sprints conta uma vez."),
        ]
        rows.append(section(q_block))
        rows.append(divider())

    # B2 · destaques
    if entregas and on("destaques"):
        sub = meta.get("destaques_sub") or (
            "Cada card tem antes, depois e um numero. Sem adjetivo, com unidade."
        )
        destaques = sec_head(
            "Destaques da sprint",
            meta.get("destaques_titulo") or f"{len(entregas)} entregas no ar",
            sub,
        )
        destaques.append(spacer(18))
        destaques += cards_grid(entregas, pilares)
        rows.append(section(destaques))

    # B3 · planejado x nao planejado
    if (plano_total or fora_do_plano) and on("npd"):
        proporcao = (
            '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">'
            '<tr><td width="100%" bgcolor="#1E1E26" style="padding:0;">'
            '<table role="presentation" cellpadding="0" cellspacing="0" border="0" width="100%">'
            "<tr>"
            f'<td width="{pct_plano:.2f}%" height="16" bgcolor="{GREEN}" '
            f'style="height:16px;line-height:16px;font-size:0;border-right:2px solid {BAND};">&nbsp;</td>'
            f'<td width="{pct_fora:.2f}%" height="16" bgcolor="{ORANGE}" '
            f'style="height:16px;line-height:16px;font-size:0;">&nbsp;</td>'
            "</tr></table></td></tr></table>"
        )
        bloco_np = [
            *sec_head(
                "Planejado × não planejado",
                meta.get("nao_planejado_titulo")
                # numero da DIVISAO da sprint (planejado x fora), nao do quanto do
                # plano foi entregue: esse e o KPI
                or f"{num(pct_plano)}% da sprint estava no plano · "
                f"{num(pct_fora)}% fora dele",
                meta.get("nao_planejado_sub")
                or "O time levou o imprevisto nas costas sem largar o que estava combinado.",
            ),
            spacer(16),
            f"<tr><td>{proporcao}</td></tr>",
            spacer(10),
            '<tr><td style="font-family:{f};font-size:11px;line-height:15px;">{leg}</td></tr>'.format(
                f=FONT,
                leg=legend(
                    [
                        (f"Planejado · {plural(plano_bloco, 'card', 'cards')}", GREEN),
                        (f"Fora do plano · {plural(fora_do_plano, 'card', 'cards')}", ORANGE),
                    ]
                ),
            ),
        ]

        if plus:
            # o BAU virou bloco próprio, então o card do PLUS+ ocupa a largura toda
            bloco_np += [
                spacer(18),
                '<tr><td><table role="presentation" width="100%" cellpadding="0" '
                "cellspacing=\"0\" border=\"0\" style=\"width:100%;\">"
                f"<tr>{plus_card(plus, nao_plan.get('origens', []), plano_bloco, fora_do_plano)}</tr>"
                "</table></td></tr>",
            ]

        rows.append(section(bloco_np, bg=BAND))

    # B3.5 · BAU: volume absorvido e onde a demanda se concentra.
    # Leitura positiva de proposito: atendimento alto e trabalho entregue,
    # nao falha do time. Por isso nao ha "ofensor" nem cor de alerta.
    # o bloco nao some em silencio: se a janela do recorte nao pegou ninguem,
    # ele aparece dizendo isso (sumir fazia o BAU "desaparecer" da peca)
    janela_bau = bau.get("janela") if bau else None
    bau_vazio = bool(janela_bau and janela_bau.get("total") and not janela_bau.get("dentro"))
    if bau and bau_vazio and not (bau.get("atendimentos") or bau.get("ofensores")) and on("bau"):
        # recorte sem nenhum registro: mostra o motivo em vez de sumir
        j = janela_bau
        rows.append(section([
            *sec_head(
                "BAU · Service Now",
                "Nenhum atendimento na janela desta sprint",
                f"Recorte de {data_br(j.get('de'))} a {data_br(j.get('ate'))} "
                f"({j.get('origem','')}): {j.get('fora',0)} de {j.get('total',0)} "
                "registros ficaram fora. Confira as datas em Capa e texto de abertura > "
                "Recorte do ServiceNow.",
            ),
            spacer(14),
            f'<tr><td style="padding:0;font-family:{FONT};font-size:11px;line-height:16px;'
            f'color:{TXT};">Ou a sprint não teve atendimento no ServiceNow, ou as datas do '
            'recorte estão erradas — o motor não inventa número.</td></tr>',
        ]))
        rows.append(divider())
    elif bau and (bau.get("atendimentos") or bau.get("ofensores")) and on("bau"):
        total_bau = bau.get("atendimentos") or 0
        ofs = list(bau.get("ofensores") or [])[:4]
        maior = max([o.get("qtd", 0) for o in ofs] or [1]) or 1
        tiles = [
            {"valor": str(total_bau), "rotulo": "atendimentos absorvidos",
             "delta": bau.get("detalhe") or "incidentes, CHG e tarefas",
             "tom": "neutro"}
        ]
        if bau.get("sla"):
            tiles.append({"valor": bau["sla"], "rotulo": "dentro do combinado",
                          "delta": "acordo de nível de serviço", "tom": "up"})

        def barra_demanda(o):
            pct = round(o["qtd"] / total_bau * 100) if total_bau else 0
            larg = min(94, max(6, round(o["qtd"] / maior * 100)))  # a maior nao encosta na borda
            resto = max(0.0, 100.0 - larg)
            return (
                '<tr><td style="padding:9px 0 0 0;font-family:%s;">'
                '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" '
                'border="0" style="width:100%%;"><tr>'
                '<td style="font-size:11px;line-height:14px;color:%s;">%s</td>'
                '<td align="right" style="font-size:11px;line-height:14px;color:%s;'
                'font-weight:700;white-space:nowrap;">%s<span style="color:%s;font-weight:400;"> '
                '&middot; %s%%</span></td></tr></table>'
                '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" '
                'border="0" style="width:100%%;background-color:%s;margin-top:5px;">'
                '<tr><td bgcolor="%s" style="padding:0;font-size:0;line-height:0;">'
                '<table role="presentation" width="100%%" cellpadding="0" cellspacing="0" '
                'border="0" style="width:100%%;"><tr>'
                '<td width="%.2f%%" height="6" bgcolor="%s" '
                'style="height:6px;line-height:6px;font-size:0;">&nbsp;</td>'
                '<td height="6" style="height:6px;line-height:6px;font-size:0;">&nbsp;</td>'
                "</tr></table></td></tr></table></td></tr>"
            ) % (FONT, TXT, esc(o["nome"]), WHITE, o["qtd"], MUTED, pct,
                 NEUTRAL_BAR, NEUTRAL_BAR, larg, BLUE)

        bloco_bau = [
            *sec_head(
                "BAU · Service Now",
                f"{total_bau or '—'} atendimentos absorvidos sem parar a sprint",
                "Incidentes, mudanças e tarefas de mudança: o que roda por baixo do "
                "plano, todos os dias.",
            ),
            spacer(18),
            *kpi_rows(tiles),
        ]
        if ofs:
            bloco_bau += [
                spacer(6),
                f'<tr><td style="padding:0;font-family:{FONT};font-size:10px;line-height:12px;'
                f'font-weight:700;letter-spacing:1.6px;color:{MUTED};">ONDE A DEMANDA SE '
                "CONCENTRA</td></tr>",
                '<tr><td style="padding:0;"><table role="presentation" width="100%" '
                'cellpadding="0" cellspacing="0" border="0" style="width:100%;">'
                f'{"".join(barra_demanda(o) for o in ofs)}</table></td></tr>',
            ]
        sinais = bau.get("sinais") or []
        if sinais:
            linhas_sinal = []
            for s in sinais:
                cor = AMBER if s.get("tom") == "atencao" else BLUE
                linhas_sinal.append(
                    '<tr><td width="10" valign="top" style="width:10px;padding:5px 0 0 0;">'
                    f'<div style="width:7px;height:7px;line-height:7px;font-size:0;'
                    f'background-color:{cor};">&nbsp;</div></td>'
                    '<td valign="top" style="padding:0 0 0 10px;">'
                    f'<div style="font-family:{FONT};font-size:11px;line-height:15px;color:{TXT};">'
                    f'{esc(s.get("rotulo",""))} '
                    f'<span style="color:{WHITE};font-weight:700;">{esc(s.get("valor",""))}</span>'
                    f'</div><div style="font-family:{FONT};font-size:10px;line-height:14px;'
                    f'color:{MUTED};">{esc(s.get("leitura",""))}</div>'
                    "</td></tr>"
                )
            bloco_bau += [
                spacer(10),
                f'<tr><td style="padding:0;font-family:{FONT};font-size:10px;line-height:12px;'
                f'font-weight:700;letter-spacing:1.6px;color:{MUTED};">SINAIS &middot; O QUE FOGE '
                "DO PADRÃO</td></tr>",
                '<tr><td style="padding:0;"><table role="presentation" width="100%" '
                'cellpadding="0" cellspacing="0" border="0" style="width:100%;">'
                f'{"".join(linhas_sinal)}</table></td></tr>',
            ]
        if bau.get("nota"):
            bloco_bau.append(
                f'<tr><td style="padding:12px 0 0 0;font-family:{FONT};font-size:10px;'
                f'line-height:14px;color:#6E6E7A;">{esc(bau["nota"])}</td></tr>'
            )
        bloco_bau.append(nota_leitura(
            "SLA = % dos chamados que o ServiceNow marcou como dentro do combinado, "
            "nesta janela. Volume = incidentes + CHG + tarefas da janela da sprint."
        ))
        rows.append(section(bloco_bau))   # fundo alternado em relacao ao npd
        rows.append(divider())

    # B4 · pilares
    if pilares and on("pilares"):
        pilares_bloco = [
            *sec_head(
                "Progresso por pilar",
                meta.get("pilares_titulo") or "Onde o plano fechou e onde ficou aberto",
                meta.get("pilares_sub")
                or f"Entregue sobre planejado, no {sprint}. Pilar incompleto vem com o motivo.",
            ),
            spacer(18),
            *pilar_rows(pilares, entregas),
            nota_leitura("% = entregues ÷ planejados do pilar. PLUS+ e cancelados não "
                         "entram na conta."),
        ]
        rows.append(section(pilares_bloco))
        rows.append(divider())

    # B5 · evolucao por sprint (so com 2+ sprints de historico)
    sprints = data.get("sprints") or []
    if len(sprints) >= 2 and on("evolucao"):
        evolucao = [
            *sec_head(
                "Evolução por sprint",
                meta.get("evolucao_titulo")
                or f"Planejado × entregue nas últimas {len(sprints)} sprints",
                meta.get("evolucao_sub")
                or "A curva importa mais que a foto: mostra se o ritmo está de pé.",
            ),
            spacer(14),
            f"<tr><td>{legend([('Planejado', NEUTRAL_BAR), ('Entregue', GREEN)])}</td></tr>",
            spacer(16),
            *sprint_chart(sprints),
        ]
        rows.append(section(evolucao))
    # B6 · saude do backlog
    backlog = data.get("backlog") or []
    if backlog and on("backlog"):
        total_backlog = sum(i["qtd"] for i in backlog)
        saude = [
            *sec_head(
                "Saúde do backlog",
                meta.get("backlog_titulo") or f"{total_backlog} cards no radar do {sprint}",
                meta.get("backlog_sub")
                or f"Fechamento do {sprint}: o que saiu, o que segue aberto, "
                "o que escorregou e o que morreu.",
            ),
            spacer(18),
            f"<tr><td>{stacked_bar(backlog)}</td></tr>",
            spacer(14),
            *backlog_legend(backlog),
        ]
        rows.append(section(saude, bg=BAND))

    # B7 · radar de atencao
    atencao = data.get("atencao") or []
    if atencao and on("radar"):
        radar = [
            *sec_head(
                "Radar de atenção",
                meta.get("atencao_titulo") or f"{len(atencao)} pontos que precisam de você",
                meta.get("atencao_sub")
                or "Lido do campo de atenção de cada card. Todo item tem dono e pedido — "
                "sem isso, vira reclamação.",
            ),
            spacer(16),
            *[atencao_card(item) for item in atencao],
        ]
        if data.get("atencao_rodape"):
            radar.append(
                f'<tr><td style="font-family:{FONT};font-size:11px;line-height:15px;'
                f'color:{MUTED};">{esc(data["atencao_rodape"])}</td></tr>'
            )
        rows.append(section(radar))

    # B8 · proxima sprint + CTA
    proxima = data.get("proxima") or {}
    if (proxima.get("itens") or proxima.get("sprint")) and on("proxima"):
        prox = [
            *sec_head(
                "Próxima sprint",
                meta.get("proxima_titulo")
                or f"{proxima.get('sprint', '')} abre em {proxima.get('abertura', '')}".strip(),
                meta.get("proxima_sub")
                or "O que está na mesa do time — e o que depende de decisão de fora.",
            ),
            spacer(16),
        ]
        # consolidado: total de cards da proxima sprint e comparacao com a edicao
        max_lista = 6
        itens = proxima.get("itens", [])
        if proxima.get("total"):
            prox.append(
                "<tr>"
                + kpi_tile({
                    "valor": str(proxima.get("total")),
                    "rotulo": "cards planejados",
                    "delta": (proxima.get("comparativo") or {}).get("delta", ""),
                    "tom": (proxima.get("comparativo") or {}).get("tom", "neutro"),
                })
                .replace(f'width="{COL_W}"', 'width="100%"')
                + "</tr>"   # card sozinho ocupa a largura toda
            )
            prox.append(spacer(16))
        resto = (
            f'<div style="padding:0;font-family:{FONT};font-size:11px;line-height:15px;'
            f'color:{MUTED};">e mais {len(itens) - max_lista} card(s) na sprint.</div>'
            if len(itens) > max_lista
            else ""
        )
        prox.append(
            "<tr><td>"
            + "".join(
                f'<div style="padding:0 0 8px 0;font-family:{FONT};font-size:12px;line-height:17px;'
                f'color:{TXT};"><span style="color:{BRAND2};">▸</span> {esc(item)}</div>'
                for item in itens[:max_lista]
            )
            + resto
            + "</td></tr>"
        )
        # sem botao: quem recebe no Outlook/celular nao clica. No lugar do CTA,
        # uma nota de leitura que explica a lista.
        prox.append(nota_leitura(
            "Cards já planejados para a próxima sprint, comparados com esta edição."
        ))
        rows.append(section(prox, bg=CARD2))

    # B9 · rodape
    rodape = []
    if data.get("glossario") and on("glossario"):
        rodape += [
            "<tr><td>"
            f'<div style="font-family:{FONT};font-size:10px;line-height:14px;letter-spacing:1.6px;'
            f'font-weight:700;color:{BRAND2};">GLOSSÁRIO</div>'
            "</td></tr>",
            spacer(10),
            f'<tr><td><table role="presentation" width="100%" cellpadding="0" cellspacing="0" '
            f'border="0">{"".join(glossario_rows(data["glossario"]))}</table></td></tr>',
            spacer(10),
        ]
    if meta.get("fontes") and on("glossario"):
        rodape.append(
            f'<tr><td style="font-family:{FONT};font-size:10px;line-height:15px;color:#6E6E7A;">'
            f'Fonte: {esc(meta["fontes"])}. Uso interno — não circular fora da diretoria de '
            "tecnologia.</td></tr>"
        )
    if meta.get("demo"):
        rodape.append(
            f'<tr><td style="padding-top:6px;font-family:{FONT};font-size:10px;line-height:15px;'
            f'color:{AMBER};">Demonstração de layout: todos os dados desta edição são fictícios.'
            "</td></tr>"
        )
    if rodape:
        rows.append(section(rodape, bg="#07070A", pad=f"22px {PAD}px 26px {PAD}px"))

    style = """
    body,table,td,a{-webkit-text-size-adjust:100%;-ms-text-size-adjust:100%;}
    table,td{mso-table-lspace:0pt;mso-table-rspace:0pt;}
    img{-ms-interpolation-mode:bicubic;border:0;height:auto;line-height:100%;outline:none;text-decoration:none;}
    body{margin:0!important;padding:0!important;width:100%!important;background-color:#0B0B0F;}
    a{color:#EE2E6B;}
    :root{color-scheme:light dark;supported-color-schemes:light dark;}
    @media screen and (max-width:480px){
      .wrap{width:100%!important;max-width:100%!important;}
      .px{padding-left:18px!important;padding-right:18px!important;}
      /* sem display:block em <td>: no motor de tabelas do navegador/cliente
         a coluna colapsa para shrink-to-fit e vaza a largura. Larguras
         percentuais mantem o e-mail fluido em qualquer tela. */
      .kpi{font-size:26px!important;line-height:30px!important;}
      .h1{font-size:25px!important;line-height:31px!important;}
      .hide-sm{display:none!important;font-size:0!important;line-height:0!important;}
    }
    """

    doc = f"""<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office" lang="pt-BR">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<meta name="x-apple-disable-message-reformatting" />
<meta name="color-scheme" content="light dark" />
<meta name="supported-color-schemes" content="light dark" />
<title>{esc(meta["assunto"])}</title>
<!--[if mso]>
<noscript><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript>
<![endif]-->
<style>{style}</style>
</head>
<body style="margin:0;padding:0;background-color:{BG};">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{BG};">
<tr><td align="center" style="padding:0;">
<table role="presentation" class="wrap" width="{W}" cellpadding="0" cellspacing="0" border="0" style="width:{W}px;max-width:{W}px;background-color:{BG};">
{"".join(rows)}
</table>
</td></tr>
</table>
</body>
</html>"""
    return doc


def normalizar(data):
    """Aceita tanto o JSON escrito a mao (snake_case) quanto o exportado
    pelo painel (camelCase). Sem isso o painel geraria um JSON que o CLI
    recusaria."""
    meta = data.setdefault("meta", {})
    if "nao_planejado" not in data and "naoPlanejado" in data:
        data["nao_planejado"] = data["naoPlanejado"]
    if "atencao" not in data and "atencoes" in data:
        data["atencao"] = data["atencoes"]
    if "atencao_rodape" not in data and "atencaoRodape" in data:
        data["atencao_rodape"] = data["atencaoRodape"]
    if not meta.get("preheader") and data.get("preheader"):
        meta["preheader"] = data["preheader"]
    if not meta.get("assunto") and data.get("assunto"):
        meta["assunto"] = data["assunto"]
    if not meta.get("assunto"):
        meta["assunto"] = f"{meta.get('marca','FAROL')} {meta.get('marcaSufixo','')}".strip()
    if not meta.get("subtitulo") and meta.get("sub"):
        meta["subtitulo"] = meta["sub"]
    # titulos de bloco editaveis no painel (camelCase) -> snake_case do CLI
    for camel, snake in (("destaquesTitulo", "destaques_titulo"),
                         ("destaquesSub", "destaques_sub"),
                         ("npTitulo", "np_titulo"),
                         ("npSub", "np_sub")):
        if not meta.get(snake) and meta.get(camel):
            meta[snake] = meta[camel]
    if not meta.get("fechamento") and meta.get("fech"):
        meta["fechamento"] = meta["fech"]
    return data


def validate(data):
    normalizar(data)
    """Falha cedo quando os numeros contam historias diferentes."""
    problemas = []
    entregas = data.get("entregas") or []
    pilares = data.get("pilares") or []
    ids = {p["id"] for p in pilares}

    for e in entregas:
        # 0 = "entregas nao planejadas", fora das quatro frentes
        if pilares and e.get("pilar") not in ids and e.get("pilar") != 0:
            problemas.append(f"card '{e.get('titulo')}' aponta para pilar inexistente: {e.get('pilar')}")
        for campo in ("titulo", "de", "para"):
            if not e.get(campo):
                problemas.append(f"card sem '{campo}': {e.get('titulo') or e}")

    for p in pilares:
        feito = p.get("feito")
        if feito is None:
            feito = sum(1 for e in entregas if e.get("pilar") == p["id"])
        if feito > p["planejado"]:
            problemas.append(
                f"pilar {p['id']} tem {feito} entregues para {p['planejado']} planejados"
            )

    sprints = data.get("sprints") or []
    if sprints:
        ultima = sprints[-1]
        total_pilares = sum(p["planejado"] for p in pilares)
        nao_plan = data.get("nao_planejado") or {}
        # cards de destaque sao um recorte do que foi entregue, nao o total
        if pilares and ultima["entregue"] < len(entregas):
            problemas.append(
                f"ultima sprint diz {ultima['entregue']} entregues, mas ha "
                f"{len(entregas)} cards de destaque"
            )
        if pilares and nao_plan and ("plano" in nao_plan or "fora" in nao_plan):
            # O painel grava `plano` já sem os PLUS+ (eles nao entram no
            # progresso por pilar): total_pilares == plano.
            # JSON escrito a mao pode trazer o PLUS+ dentro de p.planejado,
            # e ai a soma bate com plano + fora. As duas formas sao validas.
            plano = nao_plan.get("plano") or 0
            fora = nao_plan.get("fora") or 0
            if total_pilares not in (plano, plano + fora):
                problemas.append(
                    f"planejado por pilar soma {total_pilares}, mas o bloco "
                    f"planejado x nao planejado diz {plano} no plano"
                    + (f" e {fora} fora dele" if fora else "")
                )
        elif pilares and ultima["planejado"] != total_pilares:
            problemas.append(
                f"ultima sprint diz {ultima['planejado']} planejados, pilares somam {total_pilares}"
            )

    if not data.get("meta", {}).get("headline"):
        problemas.append("meta.headline vazio — o hero e o primeiro impacto da peca")

    if problemas:
        raise SystemExit("Dados inconsistentes:\n - " + "\n - ".join(problemas))


def main(argv):
    if len(argv) < 2:
        raise SystemExit("uso: python3 gerar_farol.py <dados.json> [saida.html]")
    origem = Path(argv[1])
    destino = Path(argv[2]) if len(argv) > 2 else origem.with_name("farol.html")
    data = json.loads(origem.read_text(encoding="utf-8"))
    validate(data)
    destino.write_text(build(data), encoding="utf-8")
    print(f"ok: {destino} ({destino.stat().st_size} bytes)")


if __name__ == "__main__":
    main(sys.argv)
