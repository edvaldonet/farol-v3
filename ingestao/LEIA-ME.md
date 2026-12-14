# Massa de teste do FAROL — ingestão

Dados fictícios, mas coerentes entre si, para testar o motor do zero ao painel:
**210 histórias do Jira**, **320 incidentes**, **90 mudanças (CHG)** e
**160 tarefas de mudança**, com os CI's do ServiceNow iguais aos hosts citados
nas histórias.

| Arquivo | O que é | Onde entra no painel |
|---|---|---|
| `jira-historias.csv` | **210** histórias em 5 sprints, **incluindo 30 demandas fora do plano** (6 por sprint) | etapa 1 → base do painel |
| `servicenow-incidentes.csv` | 320 incidentes com `made_sla`, `priority` e `state` — **70 dias**, de propósito, para o recorte ter o que cortar | etapa 5 · bloco **Incidentes** |
| `servicenow-mudancas.csv` | 90 CHG com `risk` e `start_date` | etapa 5 · bloco **CHG e tarefas** |
| `servicenow-tarefas.csv` | 160 tarefas, cada uma apontando para um CHG que existe | etapa 5 · bloco **CHG e tarefas** |

Os arquivos vêm em **UTF-8 com BOM** (o Excel em pt-BR abre o acento certo; o
painel descarta o BOM na leitura). Separador `,`, descrição com quebra de linha
entre aspas — o caso mais chato de ler, de propósito.

---

## Passo a passo do teste de carga

### 1. Abra o painel
Duplo clique em `painel-farol.html` (na raiz do projeto). A tela
**Iniciar as vendas do time** abre sozinha.

### 2. Alimente a base
Clique na área **Solte os arquivos aqui** e selecione **os quatro CSV desta
pasta** de uma vez (`Ctrl`+clique), ou arraste a pasta `ingestao` inteira.

Não importa a ordem: o painel reconhece cada arquivo pelo conteúdo.

**Confira nos três cartões:**

| Cartão | Deve mostrar |
|---|---|
| Jira | **67** · `Q4S4 · 60 nos pilares P1–P4 · 7 PLUS+` |
| ServiceNow · incidentes | **62** · `de 320 no arquivo · SLA 89% na sprint · 90% no arquivo` |
| ServiceNow · CHG e tarefas | **45** · `de 250 no arquivo · 90 CHG · 160 tarefa(s)` |

Os números grandes são **desta sprint**; o total do arquivo vai no subtítulo.
Trocar a sprint no recorte muda os três na hora.

O recorte abre em **Q4S4** (penúltima sprint), com **Q4S3** na comparação e
**Q4S5** como próxima.

### 3. Gere o primeiro painel
Clique em **Gerar o primeiro painel →**. A tela fecha sozinha e o painel sai
calculado.

### 4. Confira o que foi derivado

| Onde | Esperado nesta massa |
|---|---|
| Etapa 3 · cards no CSV | **210** |
| Etapa 3 · destaques marcados | **6** (os 6 cards de Q4S4 que têm comentário) |
| Etapa 5 · headline | frase com números da entrega principal |
| Etapa 5 · subtítulo | `Q4S4 · 4 de 4 pilares ativados` |
| Etapa 5 · KPI 1 | **37** entregas no plano, com comparativo `vs Q4S3` |
| Etapa 5 · KPI 2 | **65%** do plano (37 de 57 cards) com barra `37 entregues · 20 em aberto` |
| Etapa 5 · KPI da capa | 4 tiles: **37**, **65%**, **7 PLUS+** e **20 seguem em aberto** (o BAU não repete aqui: tem bloco próprio) |
| Etapa 5 · nota do KPI | `37 entregues + 20 em aberto = 57 do plano. Plano = 67 da sprint, menos 7 PLUS+ e 3 cancelados.` |
| Etapa 5 · janela do ServiceNow | **01/10/2026 a 14/10/2026** (inferida das datas dos cards) |
| Peça · bloco BAU | **122** absorvidos (65 incidentes + 21 CHG + 36 tarefas) · **89%** · 4 barras · 5 sinais |
| Peça · nota do BAU | `Recorte da sprint: 01/10/2026 a 14/10/2026 (datas dos cards) · 122 de 570 registros · 448 fora da janela` |
| Etapa 6 · radar | **3** itens (Q4S4), **3 marcados** — só cards da sprint da edição |
| Etapa 5 · quarter | Q4 · **210** cards · 84 de 163 · **52%** · 39 PLUS+ · rosca com 4 pilares + PLUS+ |
| Etapa 5 · próxima sprint | Q4S5 · **56** cards · comparativo `-11 vs Q4S4` |

### Os três tiles da tela inicial, por sprint

O número grande é o da sprint escolhida e o subtítulo separa **dentro dos
pilares** de **fora do plano** — é a divisão que o bloco *Planejado × não
planejado* usa depois:

| Sprint | Total | Nos pilares P1–P4 | PLUS+ |
|---|---|---|---|
| Q4S1 | 26 | 19 | 7 |
| Q4S2 | 17 | 11 | 6 |
| Q4S3 | 46 | 37 | 9 |
| **Q4S4** | **67** | **60** | **7** |
| Q4S5 | 56 | 46 | 10 |

O bloco *Planejado × não planejado* deve mostrar o plano da sprint e os PLUS+
dela (o card PLUS+ ocupa a largura toda). Blocos que só existem nesta versão do
motor: **Resumo do quarter** (com a rosca), **BAU · Service Now** (com os
sinais) e o consolidado da **próxima sprint**.

**O BAU é recortado pela janela da sprint:** o ServiceNow tem 570 registros
espalhados por 5 sprints; a edição em Q4S4 usa só os **122** de 01/10 a 14/10
(448 ficam fora). A janela vem das colunas `Created`/`Resolved` do CSV do Jira
— se você apagar as datas no painel, o número volta a 570 e a nota avisa que
está somando o arquivo inteiro. Experimente: é o teste do recorte.

**O radar é da sprint, não da base:** o CSV tem **9** cards com `Atenção:`
preenchida (Q4S1 1, Q4S3 4, Q4S4 3, Q4S5 2 — um card está em duas sprints),
mas a edição em Q4S4 mostra **3**. Trocar a sprint na etapa 1 deve mudar a
lista na hora — é a prova de que o recorte funciona. Os outros 9 cards do CSV
têm `Atenção: nenhuma`, que **não** entra no radar.

### 5. Teste as versões
Na etapa 7, clique em **Executiva**, **Operação**, **Impacto**… A base é a
mesma; muda o recorte de blocos. Digite uma headline diferente e clique em
**Salvar ajuste desta visão** — troque de versão e volte: o texto daquela
versão reaparece.

### 6. Exporte
**⬇ Exportar figura (PNG)** em 4x. Nesta massa a figura sai com cerca de
2400 × 16.000 px. O **PDF (vetor)** é a melhor opção para leitura em tela.

### 7. Comece de novo
**▶ Iniciar as vendas** → *começar uma edição nova* (na barra da base, etapa 1)
zera Jira e ServiceNow e devolve a tela de início.

---

## O que foi medido (Chrome, máquina de desenvolvimento)

Fluxo completo: 4 arquivos arrastados → base consolidada → painel gerado.

| Medida | Padrão (1x) | `--escala 3` |
|---|---|---|
| Tempo do clique até a peça na tela | **~44 ms** | **~50 ms** |
| Cards importados | 210 | 630 |
| Registros do ServiceNow | 570 (320 + 90 + 160) | 1.710 (960 + 270 + 480) |
| Nós no DOM do motor | ~7.100 | ~19.000 |
| HTML da peça | ~105 KB · **4.893 px** | ~140 KB · ~6.000 px |
| `renderCards` (linhas em cache) | ~1 ms | ~3 ms |
| 20 teclas seguidas na etapa 4 | ~1 s | ~1 s |

Os 5.466 px incluem o bloco **BAU** novo; a rosca do quarter é SVG de ~1 KB, não
imagem.

A peça não cresce na mesma proporção: o recorte da edição e o teto de 6
destaques mantêm o desenho do mesmo tamanho. O que cresce de verdade é a
tabela da etapa 3 — e ela já é reconciliada por linha.

Nada disso é limite: para medir o teto, gere uma massa maior (abaixo) e repita
o passo 2 em diante.

---

## Gerar outra massa

O script é reproduzível: mesma escala → mesmos arquivos.

```bash
python3 ingestao/gerar_massa.py              # padrão: 1.020 registros
python3 ingestao/gerar_massa.py --escala 3   # 3.060 registros (teste de limite)
python3 ingestao/gerar_massa.py --limpar     # apaga os CSV gerados
```

```bat
py ingestao\gerar_massa.py --escala 3
```

`--escala 3` gera 1.350 histórias, 960 incidentes, 270 CHG e 480 tarefas.
Vale rodar uma vez para sentir onde o navegador começa a pesar e comparar com a
tabela acima.

---

## Teste negativo (deve recusar, não quebrar)

| Ação | Resposta esperada |
|---|---|
| Arrastar só `servicenow-incidentes.csv` | a tela de início não libera o botão: falta o Jira |
| Arrastar um `.pdf` ou imagem | aviso `não reconheci o formato`, o resto segue |
| Importar o mesmo `jira-historias.csv` duas vezes | `Todos os cards deste arquivo já estavam importados` |
| Reimportar os incidentes | `0 registro(s)` somados, contagem não dobra |
| Abrir sem nenhum arquivo | tela de início, com *ver com dados de exemplo* disponível |

---

## Por que os dados são assim

- **Cinco sprints no mesmo quarter**: é o que faz aparecer o bloco *Evolução
  por sprint*, o *Resumo do quarter* e a *Próxima sprint*. A edição abre na
  penúltima (Q4S4) e você pode trocar no recorte.
- **Comentário em 10% dos cards, todos diferentes**: são 18 blocos
  `Entrega/De/Para/Público/Contexto/Atenção`, nenhum repetido. Os outros 90%
  entram **sem descrição** — é o caso real de card mal preenchido, e serve para
  ver o painel dizer "o card não traz número" em vez de inventar.
- **`Destaque: sim` nos 6 cards comentados de Q4S4**: é o que uma pessoa marca
  na etapa 3. Mais que isso o painel poda para 6 (o layout foi desenhado para
  4–6).
- **~5% de cards fora do plano** (`Não Planejado` / `plus`): vira PLUS+ no
  pilar 0 e aparece só em *Planejado × não planejado*.
- **`Atenção:` em ~30% dos cards**: alimenta o radar. Todo card com atenção
  entra na etapa 6 **marcado**; desmarcar tira da peça sem apagar o item.
- **`change_task` com `parent`**: prova que o bloco de mudanças separa CHG de
  tarefa e que a deduplicação por `number` funciona com tabelas diferentes.
