#!/usr/bin/env python3
"""Gera a massa de teste de carga do FAROL: Jira, incidentes, CHG e tarefas.

    py src\\..\\ingestao\\gerar_massa.py            # massa padrão (~1.000 registros)
    py src\\..\\ingestao\\gerar_massa.py --escala 3  # 3x maior, para testar limite
    py src\\..\\ingestao\\gerar_massa.py --limpar    # apaga os CSV gerados

Os arquivos saem nesta pasta, prontos para arrastar no painel:

    jira-historias.csv          Issue key, Summary, Status, Sprint, Labels, ...
    servicenow-incidentes.csv   number, type, category, cmdb_ci, made_sla, ...
    servicenow-mudancas.csv     number, type, category, cmdb_ci, risk, ...
    servicenow-tarefas.csv      number, type, parent, category, cmdb_ci, ...

Os dados são fictícios, mas coerentes entre si: os CI's do ServiceNow são os
mesmos hosts citados nas histórias do Jira, as tarefas apontam para um CHG que
existe no arquivo de mudanças, e a janela de datas cobre as três sprints.

A semente é fixa: rodar de novo com a mesma escala produz exatamente os mesmos
arquivos, então uma medição de desempenho pode ser repetida.
"""
from __future__ import annotations

import argparse
import csv
import random
import sys
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent

# Distribuição pedida: 180 histórias no quarter, 60 na sprint da edição (Q4S4).
SPRINTS = ["Q4S1", "Q4S2", "Q4S3", "Q4S4", "Q4S5"]
POR_SPRINT = {"Q4S1": 20, "Q4S2": 10, "Q4S3": 40, "Q4S4": 60, "Q4S5": 50}
JANELA = {"Q4S1": (date(2026, 8, 20), date(2026, 9, 2)),
          "Q4S2": (date(2026, 9, 3), date(2026, 9, 16)),
          "Q4S3": (date(2026, 9, 17), date(2026, 9, 30)),
          "Q4S4": (date(2026, 10, 1), date(2026, 10, 14)),
          "Q4S5": (date(2026, 10, 15), date(2026, 10, 28))}

ESCALA = 1          # --escala N multiplica o volume de cada sprint

PESSOAS = ["rafael.moreira", "juliana.prado", "tiago.lima", "ana.clara",
           "bruno.sales", "camila.reis", "diego.moraes", "elisa.tavares",
           "felipe.nunes", "gabriela.rocha"]

PILARES = ["pilar 1", "pilar 2", "pilar 3", "pilar 4"]
FORA_DO_PLANO = ["Não Planejado", "plus"]

# (entrega, de, para, público, contexto) — o par de → para sempre tem número
TEMPLATES = [
    ("Conciliação automática de recebíveis", "4 h por lote", "11 min",
     "2.100 lotes/mês · backoffice",
     "Elimina a conferência manual de planilhas no fechamento contábil."),
    ("Adensamento de brownfield no DC-SP1", "64 servidores físicos", "45 servidores",
     "mesma carga · DC-SP1",
     "Libera 12 racks e reduz o consumo elétrico sem perder capacidade."),
    ("Provisionamento baremetal automatizado", "6 h de instalação manual", "35 min",
     "240 instalações/ano · 18 racks",
     "PXE + Ironic: o rack sai do zero sem ninguém tocar na máquina."),
    ("Ciclo de firmware em todo o parque", "17% do parque desatualizado", "0%",
     "1.240 servidores físicos",
     "Ciclo automatizado por Redfish, sem janela manual por rack."),
    ("Dashboard único de SLA", "planilha semanal", "painel ao vivo",
     "120 gestores",
     "Uma fonte só de SLA para operação e para a diretoria."),
    ("Inventário automático do parque", "planilha trimestral", "coleta diária",
     "100% do parque",
     "O inventário deixa de ser foto e passa a ser série histórica."),
    ("Decomissionamento de 96 servidores legados", "96 servidores ligados", "0 em produção",
     "R$ 2,3 M/ano",
     "Carga migrada para o parque novo e equipamento devolvido ao fornecedor."),
    ("Backup em fita para o cofre", "9 h de janela", "40 min",
     "80 TB/mês",
     "A janela de backup deixa de competir com o horário de pico."),
    ("Automação de reset de senha", "18 min por chamado", "40 s",
     "4.200 chamados/mês",
     "O Service Desk devolve ao time o tempo gasto em atendimento repetitivo."),
    ("Padrão único de rack", "3 padrões de rack", "1 padrão",
     "212 racks · 9 data centers",
     "Densidade e energia iguais em todo lugar: menos improviso na expansão."),
    ("Telemetria de energia por rack", "leitura manual mensal", "coleta a cada 5 min",
     "480 racks",
     "Consumo por rack visível em tempo real para o time de capacidade."),
    ("Self-service de catálogo de infra", "5 dias de espera", "40 minutos",
     "9 squads",
     "A squad pede o ambiente e recebe sem abrir ticket para a infra."),
    ("Migração do ERP para o novo DC", "janela de 8 h", "2 h",
     "31 serviços críticos",
     "A virada do ERP passa a caber em uma madrugada, com rollback ensaiado."),
    ("Fila de boletos com retry automático", "1,8% de falha", "0,2%",
     "740 mil boletos/mês",
     "A fila se recupera sozinha e o cliente não vê o erro."),
    ("Antifraude com regra em tempo real", "análise em lote noturna", "decisão em 300 ms",
     "1,2 milhão de transações/dia",
     "A fraude é barrada na hora, não no relatório do dia seguinte."),
    ("Observabilidade unificada dos serviços", "4 ferramentas separadas", "1 painel",
     "68 serviços",
     "Um incidente, um rastro: log, métrica e trace no mesmo lugar."),
]

# ~30% dos cards declaram atenção: é a proporção de uma sprint real (o resto é
# "nenhuma"), e mantém o radar com alguns itens em vez de dezenas.
ATENCOES = [
    "", "", "", "", "", "", "",
    "nenhuma",
    "janela de manutenção depende do cliente — confirmar até 18/12",
    "fornecedor não confirmou o lote de memória — decisão até 16/12 (@compras)",
    "dependência do time de rede para liberar a VLAN",
    "capacidade do storage no limite: precisa de compra aprovada",
    "homologação do cliente atrasada, risco de empurrar a virada",
]

STATUS_MIX = ([("Concluído", 55)] + [("Em Homologação", 12)] + [("Em andamento", 14)]
              + [("Bloqueado", 6)] + [("Cancelado", 5)])

CATEGORIAS = ["Hardware - Memória", "Rede e conectividade", "Acesso e senha",
              "Software - Aplicação", "Banco de dados", "Armazenamento",
              "Sistema operacional"]

CIS = ["dcrj2-esx07", "dcrj2-esx08", "dcrj2-esx11", "dcrj2-esx14",
       "dcsp1-esx03", "dcsp1-esx05", "dcrj2-san01", "dcsp1-san02",
       "brm-app-04", "brm-db-02", "brm-api-07"]

INCIDENTES = [
    "Host sem resposta após atualização", "Latência alta na API de pagamentos",
    "Falha de memória ECC no host", "Link redundante caiu no DC-RJ2",
    "Usuário sem acesso ao sistema de crédito", "Job de conciliação travado",
    "Disco acima de 90% no banco de pedidos", "Certificado expirado no gateway",
    "Timeout na integração com o core", "Fila de boletos acumulando",
    "Switch com porta em erro", "Backup noturno não concluiu",
    "Sessão derrubando em lote no internet banking", "Erro 500 no extrato",
    "Reinício inesperado do serviço de autenticação",
]

MUDANCAS = [
    "Troca de pente de memória", "Upgrade de firmware do switch",
    "Aplicar patch de segurança no SO", "Ajustar pool de conexões do banco",
    "Habilitar VLAN de produção no rack novo", "Rotacionar certificado do gateway",
    "Aumentar LUN de backup", "Reiniciar cluster de aplicação",
    "Ativar regra de firewall para o novo DC", "Atualizar agente de monitoração",
]

ESTADOS_TAREFA = ["closed_complete", "closed_complete", "work_in_progress", "open"]

GRUPOS = ["Infra Baremetal", "Rede", "Service Desk", "Sustentação Aplicações"]


def sorteia(pares):
    total = sum(p for _, p in pares)
    alvo = random.uniform(0, total)
    acc = 0.0
    for valor, peso in pares:
        acc += peso
        if alvo <= acc:
            return valor
    return pares[-1][0]


def iso(d: date) -> str:
    return d.strftime("%Y-%m-%d")


def descricao(tpl, atencao, destaque):
    entrega, de, para, publico, contexto = tpl
    linhas = [f"Entrega: {entrega}", f"De: {de}", f"Para: {para}",
              f"Público: {publico}", f"Contexto: {contexto}"]
    if atencao:
        linhas.append(f"Atenção: {atencao}")
    linhas.append(f"Destaque: {'sim' if destaque else 'não'}")
    return "\n".join(linhas)


# Comentários prontos. São 18 e nenhum repete ponto: 10% de cada sprint recebe
# um deles, então cada card comentado tem texto próprio.
COMENTARIOS = [
    ("Conciliação automática de recebíveis", "4 h por lote", "11 min",
     "2.100 lotes/mês · backoffice",
     "Elimina a conferência manual de planilhas no fechamento contábil.",
     "nenhuma"),
    ("Adensamento de brownfield no DC-SP1", "64 servidores físicos", "45 servidores",
     "mesma carga · DC-SP1",
     "Libera 12 racks e reduz o consumo elétrico sem perder capacidade.",
     "nenhuma"),
    ("Provisionamento baremetal automatizado", "6 h de instalação manual", "35 min",
     "240 instalações/ano · 18 racks",
     "PXE + Ironic: o rack sai do zero sem ninguém tocar na máquina.",
     "homologação do cliente atrasada, risco de empurrar a virada"),
    ("Ciclo de firmware em todo o parque", "17% do parque desatualizado", "0%",
     "1.240 servidores físicos",
     "Ciclo automatizado por Redfish, sem janela manual por rack.",
     "fornecedor não confirmou o lote de memória — decisão até 16/12 (@compras)"),
    ("Dashboard único de SLA", "planilha semanal", "painel ao vivo",
     "120 gestores",
     "Uma fonte só de SLA para operação e para a diretoria.",
     "nenhuma"),
    ("Inventário automático do parque", "planilha trimestral", "coleta diária",
     "100% do parque",
     "O inventário deixa de ser foto e passa a ser série histórica.",
     "capacidade do storage no limite: precisa de compra aprovada"),
    ("Decomissionamento de 96 servidores legados", "96 servidores ligados", "0 em produção",
     "R$ 2,3 M/ano",
     "Carga migrada para o parque novo e equipamento devolvido ao fornecedor.",
     "nenhuma"),
    ("Backup em fita para o cofre", "9 h de janela", "40 min",
     "80 TB/mês",
     "A janela de backup deixa de competir com o horário de pico.",
     "dependência do time de rede para liberar a VLAN"),
    ("Automação de reset de senha", "18 min por chamado", "40 s",
     "4.200 chamados/mês",
     "O Service Desk devolve ao time o tempo gasto em atendimento repetitivo.",
     "nenhuma"),
    ("Padrão único de rack", "3 padrões de rack", "1 padrão",
     "212 racks · 9 data centers",
     "Densidade e energia iguais em todo lugar: menos improviso na expansão.",
     "janela de manutenção depende do cliente — confirmar até 18/12"),
    ("Telemetria de energia por rack", "leitura manual mensal", "coleta a cada 5 min",
     "480 racks",
     "Consumo por rack visível em tempo real para o time de capacidade.",
     "nenhuma"),
    ("Self-service de catálogo de infra", "5 dias de espera", "40 minutos",
     "9 squads",
     "A squad pede o ambiente e recebe sem abrir ticket para a infra.",
     "time de segurança ainda não aprovou o fluxo de aprovação"),
    ("Migração do ERP para o novo DC", "janela de 8 h", "2 h",
     "31 serviços críticos",
     "A virada do ERP passa a caber em uma madrugada, com rollback ensaiado.",
     "nenhuma"),
    ("Fila de boletos com retry automático", "1,8% de falha", "0,2%",
     "740 mil boletos/mês",
     "A fila se recupera sozinha e o cliente não vê o erro.",
     "nenhuma"),
    ("Antifraude com regra em tempo real", "análise em lote noturna", "decisão em 300 ms",
     "1,2 milhão de transações/dia",
     "A fraude é barrada na hora, não no relatório do dia seguinte.",
     "modelo ainda em calibração: falso positivo em 3% das compras"),
    ("Observabilidade unificada dos serviços", "4 ferramentas separadas", "1 painel",
     "68 serviços",
     "Um incidente, um rastro: log, métrica e trace no mesmo lugar.",
     "nenhuma"),
    ("Contenção de superaquecimento no DC-RJ2", "40 min de indisponibilidade", "4 min",
     "31 serviços críticos",
     "Alerta por sensor de temperatura e failover automático de rack.",
     "peça de reposição do sensor com prazo de 10 dias"),
    ("Contrato de suporte 24x7 para hardware crítico", "8 h de espera por peça", "2 h",
     "1.240 servidores cobertos",
     "Cobertura formal para o parque que sustenta os serviços críticos.",
     "jurídico travado na cláusula de SLA — assinatura até 18/12"),
]


def comentario(tpl, chave, destaque):
    entrega, de, para, publico, contexto, atencao = tpl
    linhas = [f"Entrega: {entrega}", f"De: {de}", f"Para: {para}",
              f"Público: {publico}", f"Contexto: {contexto}",
              f"Atenção: {atencao}",
              f"Destaque: {'sim' if destaque else 'não'}"]
    return "\n".join(linhas)


# 6 demandas fora do plano por sprint. Existem para o bloco "Planejado x nao
# planejado" ter o que mostrar: com 1 card o desenho parecia vazio, e o usuario
# precisa ver o caso real (7 PLUS+ numa sprint de 66 cards).
DEMANDAS_FORA = {
    "Q4S1": [
        ("Contenção de varredura de portas no perímetro", "3 dias de exposição", "4 h",
         "Borda de internet · 2 DCs", "bloqueio em firewall + revisão de regra"),
        ("Reparo emergencial de link no DC-RJ2", "2 quedas na semana", "0 quedas",
         "48 serviços internos", "fornecedor trocou a placa de acesso"),
        ("Restauração de VM de homologação", "teste parado", "1 dia",
         "12 analistas", "snapshot corrompido após upgrade de host"),
        ("Ajuste de retenção de log fiscal", "35 dias", "60 dias",
         "Auditoria fiscal", "exigência chegou fora do ciclo"),
        ("Substituição de disco em SAN", "volume degradado", "RAID íntegro",
         "180 VMs", "disco falhou no fim de semana"),
        ("Abertura de ambiente para o fornecedor", "4 dias de espera", "6 h",
         "Time de integração", "pedido do fornecedor com prazo de auditoria"),
    ],
    "Q4S2": [
        ("Correção de fila travada no middleware", "1.200 mensagens paradas", "0 paradas",
         "Boleto e PIX", "fila travou após deploy de filial"),
        ("Renegociação de contrato de link metropolitano", "R$ 18 mil/mês", "R$ 15 mil/mês",
         "Orçamento de rede", "fornecedor abriu janela de renovação"),
        ("Atendimento a auditoria interna de acessos", "planilha manual", "relatório automático",
         "Segurança da informação", "pedido com prazo de 5 dias"),
        ("Patch emergencial de TLS no gateway", "1.1", "1.3",
         "320 integrações", "fornecedor desativou a versão antiga"),
        ("Troca de switch em janela noturna", "porta instável", "link estável",
         "Racks do DC-SP1", "equipamento com defeito intermitente"),
        ("Conciliação manual de recebíveis", "2 dias de atraso", "mesmo dia",
         "Financeiro", "arquivo do parceiro veio em layout novo"),
    ],
    "Q4S3": [
        ("Ajuste de limite de PIX para o agronegócio", "R$ 50 mil/dia", "R$ 200 mil/dia",
         "1.400 produtores", "pedido comercial com data de safra"),
        ("Recuperação de tabela corrompida no ERP", "sistema bloqueado", "6 h de operação",
         "Retaguarda inteira", "falha de storage na madrugada"),
        ("Correção de relatório regulatório", "entrega manual", "automática",
         "Compliance", "mudança de leiaute do regulador"),
        ("Contingência do extrato na indisponibilidade", "fora do ar", "leitura",
         "1,2 M de clientes", "requisito surgido em comitê de risco"),
        ("Migração de fila do middleware", "2 filas legadas", "4 filas novas",
         "Times de aplicação", "fim de suporte da versão"),
        ("Suporte a campanha de antecipação", "sem ambiente", "ambiente pronto",
         "Marketing e Produtos", "campanha antecipada em 3 semanas"),
    ],
    "Q4S4": [
        ("Correção da fila de boletos em produção", "fila parada", "0 paradas",
         "2.300 empresas", "registro duplicado travou o processamento"),
        ("Ajuste de firewall para a nova API", "porta fechada", "liberada",
         "12 integrações", "integração entrou fora do planejado"),
        ("Recuperação de backup do ERP", "backup falhou", "backup íntegro",
         "Retaguarda inteira", "fita com erro no cofre"),
        ("Atendimento a incidente de superaquecimento", "2 h de indisponibilidade", "20 min",
         "31 serviços críticos", "sensor do DC-RJ2 falhou"),
        ("Troca de certificado do portal", "3 dias para expirar", "renovado",
         "Clientes PJ", "certificado venceu fora do calendário"),
        ("Carga manual de cadastro para a campanha", "4 h de digitação", "40 min",
         "Time de cadastro", "arquivo do parceiro sem layout"),
    ],
    "Q4S5": [
        ("Contenção de ataque de força bruta no SSO", "900 tentativas/h", "0 bloqueios",
         "Todo o portal", "origem fora do país, sem aviso prévio"),
        ("Correção de cálculo de tarifa no extrato", "divergência de centavos", "0 divergências",
         "Clientes PF", "erro apontado pelo atendimento"),
        ("Renovação do contrato de suporte de hardware", "vence em 20/11", "renovado",
         "4 DCs", "negociação antecipada pelo fornecedor"),
        ("Ajuste de capacidade do storage", "87% usado", "61% usado",
         "180 VMs", "crescimento acima do previsto"),
        ("Recuperação de índice do banco de crédito", "consulta lenta", "consulta normal",
         "2.100 operações/dia", "índice corrompido após manutenção"),
        ("Suporte ao fechamento contábil do trimestre", "3 dias de fechamento", "1 dia",
         "Controladoria", "pedido do fechamento de dezembro"),
    ],
}


def gerar_fora_do_plano(inicio_chave):
    """Demandas que entram fora do plano: 4 concluidas + 2 em andamento por
    sprint, com dois nomes de origem ("Nao Planejado" e "Imprevisto") para o
    card mostrar os chips de onde vieram."""
    linhas = []
    chave = inicio_chave
    for sprint in SPRINTS:
        ini_spr, fim_spr = JANELA[sprint]
        for i, (titulo, de, para, publico, ctx) in enumerate(DEMANDAS_FORA[sprint]):
            chave += 1
            status = "Concluído" if i < 4 else ("Em Homologação" if i == 4 else "Em andamento")
            desc = "\n".join([
                f"Entrega: {titulo}", f"De: {de}", f"Para: {para}",
                f"Público: {publico}", f"Contexto: {ctx}", "Destaque: não",
            ])
            linhas.append({
                "Issue key": f"BRM-{chave}",
                "Summary": titulo,
                # dois nomes de origem: o card mostra "Nao Planejado · 4" e
                # "Imprevisto · 2" em chips separados
                "Labels": "Não Planejado" if i < 4 else "Imprevisto",
                "Sprint": sprint,
                "Status": status,
                "Assignee": PESSOAS[i % len(PESSOAS)],
                "Description": desc,
                "Created": ini_spr.isoformat(),
                "Resolved": (ini_spr + timedelta(
                    days=(i * 2) % max(1, (fim_spr - ini_spr).days + 1))).isoformat(),
            })
    return linhas


def gerar_jira(_quantidade: int = 0):
    """Uma linha por história, na distribuição de POR_SPRINT.

    Só 10% dos cards de cada sprint recebem o bloco de comentário — e cada um
    recebe um texto diferente (18 comentários para 18 cards comentados).
    O resto entra sem descrição, que é o caso real de card mal preenchido.
    """
    linhas = []
    chave = 1000
    usados = COMENTARIOS[:]
    random.shuffle(usados)

    for sprint in SPRINTS:
        total = POR_SPRINT[sprint] * ESCALA
        quantos = max(1, round(total * 0.10))
        indices = random.sample(range(total), quantos)

        for i in range(total):
            chave += random.randint(1, 4)
            status = sorteia(STATUS_MIX) if sprint != SPRINTS[-1] else \
                     sorteia([("Aberto", 50), ("Em andamento", 30), ("Concluído", 20)])
            pilar = PILARES[i % len(PILARES)]
            if random.random() < 0.05:
                pilar = random.choice(FORA_DO_PLANO)
            # transbordo: card que não fechou e foi carregado para a sprint seguinte
            spr = sprint
            if status == "Transbordo" or (i in indices and random.random() < 0.15):
                nxt = SPRINTS.index(sprint) + 1
                if nxt < len(SPRINTS):
                    spr = f"{sprint}, {SPRINTS[nxt]}"

            desc = ""
            resumo = TEMPLATES[i % len(TEMPLATES)][0]
            if i in indices:
                tpl = usados.pop()
                resumo = tpl[0]
                comentado = sprint == "Q4S4"      # na edição todos fecham
                if comentado:
                    status = "Concluído"
                desc = comentario(tpl, f"BRM-{chave}", comentado)

            ini_spr, fim_spr = JANELA[spr.split(",")[0].strip()]
            linhas.append({
                "Issue key": f"BRM-{chave}",
                "Summary": resumo,
                "Status": status,
                "Sprint": spr,
                "Labels": pilar,
                "Assignee": random.choice(PESSOAS),
                "Description": desc,
                # datas reais: é delas que o motor tira a janela da sprint
                # quando o usuário não informa início/fim no painel
                "Created": ini_spr.isoformat(),
                "Resolved": (ini_spr + timedelta(
                    days=random.randint(0, max(0, (fim_spr - ini_spr).days)))).isoformat(),
            })
    return linhas


def gerar_incidentes(quantidade: int):
    linhas = []
    for i in range(1, quantidade + 1):
        sprint = random.choice(SPRINTS)
        ini, fim = JANELA[sprint]
        abertura = ini + timedelta(days=random.randint(0, max(0, (fim - ini).days)))
        desc = random.choice(INCIDENTES)
        linhas.append({
            "number": f"INC{10000 + i:05d}",
            "type": "Incident",
            "category": random.choice(CATEGORIAS),
            "cmdb_ci": random.choice(CIS),
            "made_sla": "true" if random.random() < 0.91 else "false",
            "short_description": desc,
            "opened_at": iso(abertura),
            # estado real do ServiceNow: é o que permite ver o que está PARADO
            # (aberto e antigo), sinal que a data de abertura sozinha não dá
            "state": "resolved",
            "priority": str(random.randint(1, 4)),
            "assignment_group": random.choice(GRUPOS),
        })
    return linhas


def marcar_estados(linhas):
    """Uma parte dos incidentes fica em aberto, misturando recentes e antigos —
    é o que dá sentido ao sinal "aberto há mais de 5 dias" (chamado esquecido na
    fila). Determinístico: mesma massa, mesmos abertos."""
    for i, d in enumerate(linhas):
        if i % 17 == 0:
            d["state"] = "in_progress"
    return linhas


def gerar_mudancas(quantidade: int):
    linhas = []
    for i in range(1, quantidade + 1):
        sprint = random.choice(SPRINTS)
        ini, fim = JANELA[sprint]
        abertura = ini + timedelta(days=random.randint(0, max(0, (fim - ini).days)))
        linhas.append({
            "number": f"CHG{30000 + i:07d}",
            "type": "Change",
            "category": random.choice(CATEGORIAS),
            "cmdb_ci": random.choice(CIS),
            "risk": random.choice(["low", "moderate", "moderate", "high"]),
            "short_description": random.choice(MUDANCAS),
            "start_date": iso(abertura),
            "state": random.choice(["closed", "closed", "scheduled"]),
        })
    return linhas


def gerar_tarefas(quantidade: int, mudancas: list[dict]):
    linhas = []
    for i in range(1, quantidade + 1):
        # toda tarefa aponta para um CHG que existe no arquivo de mudanças
        pai = random.choice(mudancas)["number"] if mudancas else ""
        linhas.append({
            "number": f"CTASK{40000 + i:06d}",
            "type": "Change Task",
            "parent": pai,
            "category": random.choice(CATEGORIAS),
            "cmdb_ci": random.choice(CIS),
            "short_description": random.choice([
                "Validar slot antes da troca", "Agendar janela com o cliente",
                "Executar backup pré-mudança", "Conferir rollback",
                "Testar serviço após a mudança", "Comunicar usuários afetados"]),
            "state": random.choice(ESTADOS_TAREFA),
            "assignment_group": random.choice(GRUPOS),
        })
    return linhas


def escrever(nome: str, linhas: list[dict]):
    destino = AQUI / nome
    # utf-8-sig: o Excel em pt-BR abre acento corretamente, e o painel descarta o BOM
    with destino.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(linhas[0].keys()))
        w.writeheader()
        w.writerows(linhas)
    print(f"  {nome:<28} {len(linhas):>6} linha(s)  {destino.stat().st_size/1024:>7.0f} KB")
    return destino


def limpar() -> None:
    for nome in ("jira-historias.csv", "servicenow-incidentes.csv",
                 "servicenow-mudancas.csv", "servicenow-tarefas.csv"):
        alvo = AQUI / nome
        if alvo.exists():
            alvo.unlink()
            print(f"  removido {nome}")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="gera a massa de teste do FAROL")
    p.add_argument("--escala", type=int, default=1,
                   help="multiplica o volume (1 = padrão, 3 = teste de limite)")
    p.add_argument("--limpar", action="store_true", help="apaga os CSV gerados")
    a = p.parse_args(argv[1:])

    if a.limpar:
        limpar()
        return 0
    if a.escala < 1:
        raise SystemExit("erro: --escala precisa ser 1 ou mais")

    random.seed(42)                     # mesma escala -> mesmos arquivos
    e = a.escala
    print(f"gerando massa (escala {e}) em {AQUI}")

    global ESCALA
    ESCALA = e
    jira = gerar_jira()
    # 6 demandas fora do plano por sprint, com chave depois da ultima do Jira
    ultima = max(int(l["Issue key"].split("-")[1]) for l in jira) if jira else 1000
    jira += gerar_fora_do_plano(ultima)
    incidentes = marcar_estados(gerar_incidentes(320 * e))
    mudancas = gerar_mudancas(90 * e)
    tarefas = gerar_tarefas(160 * e, mudancas)

    escrever("jira-historias.csv", jira)
    escrever("servicenow-incidentes.csv", incidentes)
    escrever("servicenow-mudancas.csv", mudancas)
    escrever("servicenow-tarefas.csv", tarefas)

    total = len(jira) + len(incidentes) + len(mudancas) + len(tarefas)
    print(f"total: {total} registro(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
