# FAROL Computing — contexto do projeto

> **Acabou de clonar o repositório numa máquina nova?** Leia
> [HANDOFF.md](HANDOFF.md) primeiro: é o mapa de 10 minutos (onde mexer,
> as 6 regras que não se quebram, o ciclo build → testar).
>
> Leia este arquivo antes de qualquer alteração. Ele existe para que uma sessão
> nova de chat entenda o projeto em 2 minutos, sem precisar reconstruir o
> histórico. Se você é o assistente: use isto como fonte de verdade, confirme
> no código quando houver dúvida e não invente campos que não estão aqui.

---

## 1. O que é

Um **painel de curadoria de sprint**. A entrada é o CSV do Jira; a saída é uma
peça de comunicação pronta para apresentar — **figura PNG** (ou PDF vetorial)
para colar em e-mail/Teams, com HTML como alternativa.

Não é dashboard ao vivo, não é BI, não tem servidor. É um **arquivo HTML único**
(`painel-farol.html`) que roda offline e um gerador Python opcional.

O nome se divide em três camadas, e isso é proposital:

```
FAROL Computing   -> a marca (nunca muda)
VISÃO PRODUTOS    -> a lente (Produtos, Engenharia, ServiceNow, Dados)
Q4S4              -> a edição (muda a cada sprint)
```

## 2. Usar agora (sem instalar nada)

1. Duplo clique em `painel-farol.html`.
2. A tela **Preparar a entrega da sprint** abre sozinha: arraste os CSVs do
   Jira e do ServiceNow de uma vez (ou clique em **ver com dados de exemplo**).
3. Escolha a **Sprint desta edição** no recorte que aparece (anterior e próxima
   saem da ordem do arquivo).
4. Clique em **Gerar o primeiro painel →**. O painel sai calculado, não vazio:
   4 a 6 destaques, headline, subtítulo, KPIs e radar já derivados da base.
4. Confira a prévia e ajuste o que quiser nas etapas 3 a 6 (opcionais agora).
5. Etapa 7: escolha o **painel/versão** (completa, executiva, operação…) e, se
   quiser, salve um ajuste próprio daquela versão.
6. Exporte (PNG, PDF ou cards mobile).

O caminho antigo continua: o botão **▶ Preparar a entrega** no topo reabre a
tela, e *usar o motor do jeito antigo* leva direto às sete etapas.

## 3. Arquivos

```
painel-farol.html      a peça inteira (single file, html2canvas embutido)  <- abra este
CONTEXTO.md            este arquivo
LEIA-ME.md             manual operacional completo (as 7 etapas em detalhe)
entrada/               modelo-farol.csv + exemplo ficticio de Baremetal
ingestao/              massa de teste: Jira, incidentes, CHG e tarefas + gerador
dados/                 edicoes ja montadas em JSON (fonte do CLI)
saida/                 figuras aprovadas (PNG 3x, PNG 6x, PDF, HTML)
versoes/               versoes completas com data e hora (src/versionar.py)
historico/             edicoes passadas + transcricoes de chat
src/painel-src.html    fonte legivel do painel (edite aqui, nao no .html)
src/build_painel.py    rebuild: painel-src.html -> painel-farol.html
src/gerar_farol.py     CLI: JSON -> HTML (mesmo renderizador do painel)
src/render_png.py      CLI: JSON -> PNG ou PDF vetorial
src/mobile.py          CLI: JSON -> cards 1080x1350 (o painel tambem gera, botao Cards mobile)
src/backup.py          snapshot / rollback rotativo (.backup/)
src/versionar.py       versao completa com data/hora (versoes/)
src/empacotar.py       zip de transporte
src/chat_para_vscode.py  historico de chat -> VS Code
src/vendor/            html2canvas (MIT)
```

Regra: **nunca edite `painel-farol.html`** — ele é gerado. Edite
`src/painel-src.html` e rode `python3 src/build_painel.py`.

## 4. Contrato do CSV (Jira)

Só **7 colunas** são lidas. O resto do arquivo é ignorado.

| Campo do painel | Colunas reconhecidas |
|---|---|
| Chave | `Issue key`, `Key`, `Chave`, `ID` |
| Resumo | `Summary`, `Resumo`, `Título`, `Title` |
| Status | `Status`, `Situação` |
| Sprint | `Sprint` |
| Pilar | `Pilar`, `Labels`, `Etiquetas`, `Tags`, `Epic`, `Component` |
| Responsável | `Assignee`, `Responsável`, `Owner` |
| Descrição/Comentário | `Description`, `Descrição`, `Comment`, `Comentário` |

Aceita `,` `;` ou TAB (detectado), campo com vírgula entre aspas, campo
multilinha, cabeçalho em pt-BR ou inglês, arquivo UTF-8 ou Windows-1252 (com ou
sem BOM). O mapeamento manual fica na etapa 2.

### Classificação de status (regex, sem diferenciar caixa)

| Classe | Casa com |
|---|---|
| encerrado | `done`, `closed`, `conclu`, `encerrad`, `resolv`, `fechad`, `finaliz` |
| cancelado | `cancel`, `descart`, `won't`, `reprovad` |
| transbordo | `transbord`, `carried`, `rollover` |
| aberto | todo o resto |

### Pilar

**Frente (P1..P4) × fora do plano (P0).** Só quatro frentes existem. Tudo o que
não é uma delas vai para o **pilar 0** e aparece apenas em *Planejado × não
planejado* — nunca em barra de progresso, `% do plano` ou legenda de pilar.

Sinais de "fora do plano" (`plusSinal` no `rebuildCards`):
1. label `plus`/`plus+` (`PLUS_LABEL_RE`);
2. pilar com nome na lista `state.pilarFora` (padrão `DEFAULT_FORA`:
   Não planejado, Não planejadas, Não previsto, Imprevisto, Fora do plano, Fora
   do escopo, Demanda extra, Unplanned) — editável na **etapa 7**;
3. `NAO_PLANEJADO_RE` (`não planejad|unplanned|imprevisto|fora do plano`) e
   `pilar 5+`, todos resolvidos por `pillarFrom` → 0.

`ehForaDoPlano(txt)` compara por `normNome` (sem acento/caixa/pontuação) e é a
única porta: usada por `pillarFrom`, `plusSinal` e `sugerirPilares`. A lista da
etapa 7 **manda**: `sanitizarPilares()` devolve ao nome padrão qualquer frente
que estivesse usando um nome da lista, para não existir P1 chamado "Não
Planejado" com zero card.

O card PLUS+ mostra só o selo `PLUS+` (sem `PILAR n`) e o seletor de pilar da
etapa 3/4 mostra `0 · Fora do plano (PLUS+)`; escolher P1..P4 é **override
manual** daquela edição (`pilarManual`/`plusManual` no card), e a partir daí o
CSV não sobrescreve mais aquela escolha. `origemPilar` guarda o valor bruto da
coluna; `nomeOrigemPilar` limpa (`plus`, `pilar 3`, `P3`) e o que sobra é o
rótulo `no Jira: Não Planejado` exibido no bloco *Planejado × não planejado*
(painel, HTML do CLI e card mobile). `rotuloOrigem` é a versão de tela: cai
para `pilar 5+`, `label plus` ou `sem pilar` quando não há nome, alimentando a
nota `#plusInfo` da etapa 3 e os tooltips do seletor.

Vale em todo o caminho: estado do painel, `modelFromState`, CLI
(`gerar_farol.py`), mobile (`mobile.py`) e JSON salvo.

Ordem de resolução (`pillarFrom`) para quem **não** é PLUS+:
1. `pilar 1..4` / `P1..P4` no texto → aquele número;
2. `pilar 5+` → **0** (fora do plano);
3. `ehForaDoPlano(txt)` → **0**;
4. nome igual a um pilar já configurado (comparação sem acento/hífen/caixa) →
   aquele pilar;
5. palavra-chave: cliente/centralidade→1, eficiência/operação→2,
   modernização/legado/plataforma→3, receita/negócio→4;
6. nada → pilar 1.

**Nomes dos pilares vêm do CSV** (`sugerirPilares`): se a coluna traz nomes em
vez de números, os quatro primeiros viram `state.pilaresNome` na ordem de
aparição; senão ficam os padrões, editáveis na etapa 7. `sugerirPilares` ignora
tokens `plus`/`plus+` e qualquer nome de `ehForaDoPlano` — eles nunca viram nome
de frente.

### Recorte de sprint: qual edição está sendo apresentada

O CSV pode trazer várias sprints (anterior, atual, próxima). `sprintsDaBase()`
lista todas na ordem do calendário; `vizinhasDe(sprint)` devolve a anterior e a
próxima. A escolha é feita **na tela de início** (`#inicioSprint`) e também na
etapa 2 (`#selAnterior`, `#selSprint`, `#selProx`), e grava:

| Campo | Papel |
|---|---|
| `meta.sprint` | a edição — todo bloco da peça é recortado por ela |
| `meta.sprintAnterior` | base da comparação dos KPIs |
| `meta.prox` | bloco "Próxima sprint" |
| `meta.sprintManual` | trava: o CSV não sobrescreve mais a escolha |

`escolherSprintEdicao` marca `sprintManual` e chama `reajustarTextoDaSprint`,
que refaz o que era derivado (headline, subtítulo, título do bloco, KPIs) e
preserva o que foi escrito à mão (`headlineManual`, `subManual`,
`destaquesTituloManual`, `kpisManual`).

### KPIs: comparação com a sprint anterior

`numerosDaSprint(nome)` conta entregues e planejados com a mesma régua do
progresso por pilar. `comparativoDaSprint()` compara a edição com
`meta.sprintAnterior` e devolve `delta` (`-12 vs Q4S5`) e `tom`
(`up`/`down`/`neutro`), que o tile transforma em `▲ / ▼ / •`.

O primeiro KPI **não repete** o número de entregas do bloco de destaques: ele dá
a direção (subiu/caiu). Sem sprint anterior, o delta fica vazio.

O título do bloco de destaques vem de `meta.destaquesTitulo` — **contagem**,
não nome de card: `N entregas em destaque`. A versão anterior usava o nome da
entrega principal e isso criava dois títulos concorrendo (a headline e um nome
de card) com significados diferentes; o leitor não sabia sobre o que era o
bloco. `atualizarTituloDestaques()` mantém a contagem; o campo da etapa 5
sobrescreve, e apagar o campo volta ao automático.

O CLI aceita as duas grafias (`destaquesTitulo` do painel e
`destaques_titulo` do JSON escrito à mão). Sem título no JSON, o renderizador
usa o padrão `N entregas no ar` — por isso os JSON de `dados/` continuam
gerando exatamente a mesma peça.

### Base da verdade × curadoria × painel

O motor tem três camadas, e a regra é não misturar:

| Camada | O que é | Onde vive |
|---|---|---|
| **Base** | o que foi importado: cards do Jira, incidentes, CHG, tarefas | `state.rows`, `state.cards`, `state.snow`, `state.base` |
| **Curadoria** | o ajuste humano em cima da base: destaque, pilar, `de/para`, headline | `state.cards[].sel/pilar/de…`, `state.meta`, `state.kpis` |
| **Painel** | o recorte que vai para a tela: blocos + texto de abertura | `state.blocos`, `state.visaoAtual`, `state.visaoAjustes` |

`contarBase()` deriva as contagens do estado a cada render — nunca há uma cópia
que possa divergir do que está importado. `state.base.arquivos` guarda só os
nomes/detalhes exibidos na tela de início.

**`prepararPrimeiroPainel()`** é o comando que sai do zero para o primeiro
painel: `lerComentarios` → `autoDestaques` → `gerarHeadline` → `autoSubtitulo` →
`autoKpis` → `lerAtencaoDosCards`. Só preenche campo vazio, então rodar de novo
não desfaz ajuste feito à mão. O resultado vai para `state.derivado`, que é o
destino do **Voltar ao automático**.

`autoDestaques` mantém o que já está marcado (`Destaque: sim`, escolha manual) e
**completa até `MIN_DESTAQUES` (4)** com os cards de maior
`pontuarDestaque` — número em `para` pesa mais, PLUS+ pesa menos, cancelado
nunca entra. `forcar` recalcula do zero com o top `MAX_DESTAQUES` (6).

### Quarter e próxima sprint

`quarterDe(sprint)` reduz `Q4S4` a `Q4`. `resumoQuarter()` acumula os cards de
todas as sprints do quarter da edição, deduplicando por chave (transbordo conta
uma vez), e devolve `{nome, sprints, faixas, cards, entregue, planejado, plus, pct}`.
O motor mostra isso na etapa 5 (`#quarterInfo`) e a peça no bloco **Quarter**
(`BLOCOS`), ligado nas visões Completa, Executiva, Produtos e Infra.

O bloco fica **logo depois da capa**, de propósito: é a primeira coisa que dá
vontade de ler o resto. O gráfico é um **donut em SVG inline** (`donutQuarter`),
uma fatia por pilar + PLUS+, com o total de cards no centro e a legenda com
quantidade e percentual. SVG inline é rasterizado pelo html2canvas (conferido no
PNG exportado), então a peça sai igual à prévia. No **CLI** o mesmo dado vira
barra empilhada (`quarter_mix`): e-mail não aceita SVG — o Outlook remove.

`proxima` no modelo ganhou `total` (cards na sprint seguinte) e
`comparativo {delta, tom}` contra a sprint desta edição. O bloco mostra o
número consolidado e **limita a lista a 6 itens**, com "e mais N" — antes
despejava todos os cards da próxima sprint, um por linha.

### Painéis/versões e ajuste por painel

Uma **visão** (`VISOES`) é um recorte de blocos — todas leem a mesma base.
`aplicarVisao(nome)` troca os blocos e aplica o ajuste salvo daquela visão
(`state.visaoAjustes[nome]`), se existir.

Regra do texto, para não apagar trabalho sem aviso:

1. a visão tem ajuste salvo → o texto dela entra (`headlineDeAjuste = true`);
2. não tem ajuste → se o texto em tela veio de outra visão, volta ao
   `state.derivado`; se foi digitado à mão, **fica como está**.

`salvarAjustesVisao()` guarda `{headline, sub, visao, blocos}` sob a visão atual;
`limparAjustesVisao()` apaga e restaura o derivado. Os ajustes ficam no rascunho
(localStorage), **não** no JSON — o JSON é a peça, não o motor.

### Consultas prontas (`montarConsultas`)

Botão **🔎 Consultas (Jira · ServiceNow)** (etapa 3) abre overlay com projeto,
sprint, início e fim (padrão: `meta.ini`/`meta.fim`, com fallback em
`fech`/`proxAbertura`) e gera: JQL base + JQL de fechados + JQL de não
planejadas + JQL de `Atenção:`, e o filtro SNOW legível e encoded. Dois botões
de copiar (JQL / filtro). Datas convertidas dd/mm/aaaa → ISO (`isoData`).

### Prévia sincronizada

`focarNaPeca(chave)` rola `.col-right` (ou a página, em `so-peca`) até o
`<tr id="bloco-<chave>">` do bloco correspondente e pisca um contorno. As
âncoras são injetadas por `ancora(chave, section(...))` em `buildRowList` — não
remova essa chamada ao mexer nos blocos. Mapa etapa→bloco em `PASSO_BLOCO`;
gatilhos em `toggle` de cada `<details.step>` e em `focusin` dentro de
`.col-left`. O checkbox **seguir** liga/desliga (`syncLigado`).

### Importação: uma porta para tudo, reconhecida pelo conteúdo

`receberArquivos([File])` é a **única entrada** de arquivo: recebe o que veio
do `<input multiple>` ou do drop, lê cada um e decide pelo **conteúdo**
(`tipoDeArquivo`), não pelo nome.

**A tela de início substitui a base; a etapa 1 soma.** `receberArquivos(...,
{auto:true})` (overlay) processa o primeiro arquivo do Jira com
`acumular:false` e os demais do mesmo arrasto somam entre si. Antes, o overlay
respeitava o checkbox `#acumular` da etapa 1 — que vem marcado — e importar uma
edição nova depois de abrir um exemplo **somava** as duas bases (196 cards em
vez de 180). Para somar de propósito, o caminho é a etapa 1.

| Conteúdo | Destino |
|---|---|
| `Issue key`/`Key` + `Summary`/`Status` | `processCsv` (etapas 1–3) |
| `number`/`sys_class_name`/`made_sla`/`cmdb_ci` | `importarSnow(bloco)` (etapa 5) |
| JSON com `meta` | `carregarJsonEdicao` (retoma a peça) |

`blocoSnowDe` separa incidente de CHG/tarefa lendo a coluna de tipo; arquivo
sem tipo vai para **Incidentes**.

**Jira: um arquivo basta, somar é o padrão.** Um export só
(`sprint in (anterior, atual, próxima)`) alimenta destaques, próxima sprint e
evolução — é o caminho recomendado no LEIA-ME. Vários arquivos só quando cada
JQL vem separado.

`processCsv(texto, {acumular})` soma linhas ao estado, deduplicando pela
`Issue key`. **O cabeçalho não precisa ser idêntico**: `alinharLinhas` encaixa
as colunas do arquivo novo no cabeçalho do estado pelo **nome** (exato, depois
a mesma heurística do `guessMapDe`). Foi assim que "Key,Summary,Status" passou a
somar em "Issue key,Summary,Status,Sprint…" sem perder dado. O checkbox **somar
com o que já está importado** nasce **marcado** (`id="acumular"`, `checked`):
com estado vazio o primeiro arquivo entra como substituição, então marcar não
atrapalha. Por isso existe **🧹 começar do zero** (`limparImportacao`): limpa
`rows/headers/map/cards/arquivos` e `meta.sprintManual`, mantendo
capa/KPIs/pilares/radar. `state.arquivos` conta os arquivos somados e aparece
em `#importInfo` junto das sprints.

**Ordem que importa em `processCsv`**: `aplicarSprints` **antes** de
`rebuildCards` (a sprint da edição define quais cards são pré-marcados) e
`aplicarSprints` **não** reconstrói cards — quem chama decide, senão o custo de
importar dobra.

`aplicarSprints(delim)` monta os seletores: sem escolha manual
(`meta.sprintManual`), o padrão é **penúltima sprint = esta edição** e **última
= próxima**, reaplicado a cada carga; a escolha do usuário no seletor marca
`sprintManual` e não é mais sobrescrita. `sprintPadrao()` é a mesma regra para
o `rebuildCards`, que só pré-marca como destaque card da sprint da edição —
sprint anterior importada serve à evolução, não vira card.

No BAU, `consolidarBAU(texto, acumular)` guarda `state.snowRows`/
`state.snowCabecalho` e deduplica por `number`; o cálculo fica em
`consolidarLinhas`. São dois exports (incident + CHG) e **sempre somam** — não
há checkbox na etapa 5, o **limpar** zera.

### Manual de carga (dentro do motor)

Etapa 1 → botão **📋 Manual de carga** abre o overlay `#manResult` com o passo a
passo de cada arquivo: (1) Jira CSV da sprint, (2) bloco
`Entrega:/De:/Para:` que vem na descrição, (3) export do ServiceNow (BAU) e
(4) JSON da edição — com colunas aceitas, filtros, ordem de carga e erros
comuns. É conteúdo estático no HTML; se mudar o contrato do CSV, atualize junto.

### Foco motor × peça (rolagem)

`body.so-motor` / `body.so-peca` + posicionamento explícito de coluna
(`.col-left{grid-column:1}`, `.col-right{grid-column:2}`, e `grid-column:1` no
modo único). **Não use `display:none` sem reposicionar**: com uma única coluna
visível o item cai na coluna 1 (0px) e a prévia colapsa.

`focarNaPeca(chave)` só rola quando precisa: se o topo do bloco já está na
janela (entre 8px e `altura-90px`), a tela não se mexe — o salto tirava o
contexto de quem estava lendo. Quando rola, deixa 16px de folga, para o
**título** do bloco ficar visível e não o meio dele.

### Recorte do ServiceNow pela janela da sprint

O export do ServiceNow é uma **janela** (30 dias); a peça é de **uma sprint**.
`janelaDaEdicao()` decide o período nesta ordem:

1. `meta.ini` + `meta.fim` informados (ou vindos do JSON);
2. `janelaDasColunas()` — colunas `Sprint Start`/`Sprint End` do Jira;
3. `janelaDosCards()` — mínimo e máximo da coluna `data` (etapa 2, prioridade
   `Resolved` → `Closed` → `Updated` → `Created`) **dos cards da sprint**;
4. `null` → sem recorte, e a nota avisa.

`state.janelaAuto` marca que as datas vieram da inferência: aí trocar a sprint
refaz a janela. Data digitada à mão desliga o automático
(`sugerirJanela()` não sobrescreve).

`janelaDosCards()` mede a janela nos cards de **uma sprint só**: card de
transbordo (`Q4S4, Q4S5`) carrega a data da sprint anterior e, em Q4S5, esticava
a janela para 27 dias (BAU 199 em vez de 102). Fallback: todos os cards da sprint.

### KPI: denominador explícito

`naoPlanejado` carrega `total` (cards da sprint), `plano` (sem PLUS+ e sem
cancelado) e `fora` (PLUS+). `notaDoPlano(model)` transforma isso na frase que
aparece embaixo dos KPIs:

> *37 entregues + 20 em aberto = 57 do plano. Plano = 67 da sprint, menos 7 PLUS+
> e 3 cancelados.*

Motivo: o tile dizia `67` e o KPI dizia `37 de 57` sem explicar o 57 — lia como
dado divergente. Cancelado é `total − plano − fora` (não precisa de campo
próprio). A nota só aparece quando existe `feito > 0`; JSON antigo (sem
`feito`/`plano`) não gera a linha, em vez de gerar conta errada.

A frase **começa fechando a soma** (`entregues + aberto = plano`) porque é a
primeira conta que o leitor faz ao ver o percentual; a decomposição do plano vem
depois, como consequência.

`kpiTile` aceita `semSeta: true`: quebra de número ("37 de 57 cards") sai em
cinza, sem ▲. A seta ficou reservada para variação real (`+18 vs Q4S3`).

`kpiTile` aceita `barra: {entregue, total}`: desenha a proporção dentro do tile
(`kpiBarra()`), com legenda `37 entregues · 20 em aberto`. É tabela aninhada
(`bar()`), não `<div>` com largura — mesmo motivo do resto da peça. Sem o campo,
o tile não muda: os JSON de exemplo com KPI escrito à mão continuam idênticos.

O bloco tem **4 tiles** (entrega, %, PLUS+, em aberto) e o teto é 5: o quinto é
o BAU, que só entra quando o bloco BAU está desligado. Com 3 tiles a última linha
ficava com uma caixa de largura dupla; 4 fecham 2×2 e o quinto fecha a linha
inteira. `autoKpis()` faz `slice(0,5)` — antes era `slice(0,4)` e o tile do BAU
seria descartado em silêncio.

`contarBase()` devolve o **recorte da sprint** (`incNaSprint`, `mudNaSprint`,
`slaNaSprint`, `cardsNaSprint`, `plusNaSprint`, `pilarNaSprint`) além do total do
arquivo — as tiles da tela inicial mostram a sprint no número grande e o arquivo
no subtítulo, e `escolherSprintEdicao()` chama `atualizarInicio()` para elas
acompanharem.

O tile do Jira mostra a divisão **dentro dos pilares × fora do plano**
(`Q4S4 · 60 nos pilares P1–P4 · 7 PLUS+`), porque o total sozinho escondia que
parte da sprint está fora dos P1–P4. `pilarNaSprint = cardsNaSprint - plus`
(inclui cancelado, que continua pertencendo a um pilar).

**Ordem obrigatória em `escolherSprintEdicao`:** `recalc()` **antes** de
`autoKpis(true)`. `recalc` é quem deriva `meta.plus`/`meta.plano` dos cards
daquela sprint; invertido, o KPI 3 saía com o PLUS+ da sprint anterior (10)
enquanto o bloco logo abaixo mostrava 7.

`naJanela()` posiciona o registro por `norm.aberto` (incidente) ou
`norm.inicio` (CHG). Tarefa de mudança não tem data própria: herda a do **CHG
pai** via `indiceSnow()` (limite de 3 níveis, evita ciclo). Sem data e sem pai,
o registro fica fora e é contado como `semData`.

`consolidarBAU()` aplica o recorte **antes** de qualquer conta, então SLA,
barras, sinais e volume usam o mesmo conjunto. O corte de idade dos sinais usa
`janela.ate`, não a maior data do arquivo.

### Modelo do arquivo (ServiceNow)

`SNOW_CAMPOS` = 13 campos lógicos com sinônimos em inglês e português.
`casaColuna()` compara sem acento e aceita parcial **só com 4+ letras** (senão
`id` casaria com "priorIDade"). `state.snowMap` guarda campo → coluna; é
preenchido por `detectarModeloSnow()` e editável em **Modelo do arquivo**
(etapa 5). Cada registro guarda `norm` (campos lógicos) na importação;
`aplicarModeloSnow()` renormaliza tudo e refaz o consolidado. O modelo vai para
o rascunho.

`tipoDeArquivo()` deixou de ser lista de nomes em inglês: pontua quantos campos
lógicos cada sistema reconhece no cabeçalho e escolhe o maior (com crachás
`issue key` / `cmdb_ci` desempatando). Era o que fazia o CSV da empresa, com
cabeçalho em português, cair em "não reconheci o formato".

`guessMapDe()` testa os sinônimos **em ordem de prioridade** (não a ordem do
cabeçalho): sem isso `Created` ganhava de `Resolved` e a janela saía com um dia.

### Card do PLUS+ (`plusCard`)

O PLUS+ deixou de ser "numero grande + lista cinza". Regras do desenho, e o
motivo de cada uma:

| Elemento | Por que |
|---|---|
| `X% da sprint` no canto | com 1 card, o "1" sozinho não diz se é muito ou pouco |
| status `5 concluídas · 10 em andamento` | é a pergunta que a liderança faz: o que entrou fora do plano saiu? O lado com zero **não** aparece ("0 concluídas" é ruído) |
| origens em chips (`Demanda extra · 9`) | antes era uma linha em `#6E6E7A`, ilegível; o chip diz de qual pilar do Jira veio |
| lista em 1 coluna até 3, 2 colunas de 4 a 6 | 15 itens em uma coluna viravam 15 linhas de texto apagado |
| teto de 6 + `e mais N entregas` | a peça não pode crescer com o backlog |
| título em `C.txt` (não `C.muted`) | era o que fazia o bloco parecer "apagado" |
| `notaLeitura` no pé | explica "fora do plano" sem tooltip (Outlook/celular não têm hover) |

`concluida` vem de `c.cls==='enc'` em `modelFromState`; JSON antigo não tem o
campo, e aí o status simplesmente não aparece (sem quebrar).

**Bug corrigido junto:** `carregarJsonEdicao` não chamava `recalc()`, então
`meta.plus`/`meta.plano` ficavam zerados ao reabrir um JSON — o cabeçalho dizia
"0 fora do plano" com cards PLUS+ na lista. `recalc()` deriva os dois dos cards.

### Bloco BAU na peça (leitura positiva)

O BAU saiu da coluna do bloco *Planejado × não planejado* e virou **bloco
próprio** (`bau` em `BLOCOS`, ligado em Completa, Executiva, Operação e Infra).
Tem dois tiles (volume absorvido com a quebra `N incidentes · N CHG · N tarefas`,
e o SLA rotulado **"dentro do combinado"**), uma seção **"onde a demanda se
concentra"** com barra por categoria e a nota automática com os ativos.

Regras de comunicação (não reabrir sem pedido):

- nada de "ofensor" nem cor de alerta: atendimento alto é trabalho entregue;
- SLA aparece como aderência ao combinado, não como meta perdida;
- o número do BAU **não se repete no KPI da capa** enquanto o bloco estiver
  ligado (`autoKpis` checa `state.blocos.bau`) — repetir 320 em dois lugares
  foi o que gerou a confusão do "x entregas no ar";
- a nota automática é a **janela do arquivo** (`Janela do arquivo: dd/mm a dd/mm`),
  que dá contexto ao volume sem repetir os sinais;
- a quebra por tipo fica no delta do tile (`320 incidentes · 90 CHG · 160 tarefas`).

**Volume = tudo absorvido.** `state.meta.bau` recebe `r.total` (incidente + CHG
+ tarefa), não `r.incidentes`: antes o número grande dizia 320 enquanto a
quebra ao lado somava 570 e as barras dividiam por 570 — três réguas no mesmo
bloco. O SLA continua métrica **de incidente**.

**Sinais (`sinaisDoBAU`)**: o que foge do padrão, sempre com o número que
permite agir. Entram no bloco sob `SINAIS · O QUE FOGE DO PADRÃO` e só viram
âmbar quando há desvio:

| Sinal | De onde sai | Quando é âmbar |
|---|---|---|
| incidentes fora do combinado | `made_sla` (contagem, não %) | SLA abaixo do **combinado** (`m_slaAlvo`) |
| P1 entre os incidentes | `priority` | algum P1 fora do combinado |
| ativo que mais reincide | `cmdb_ci` | o topo passa de 10% dos atendimentos |
| incidente ainda aberto | `state` + `opened_at` | algum aberto há ≥ 5 dias |
| dia que concentra abertura | `opened_at` | pico ≥ 1,4x a média dos dias úteis |

`state` é o único campo que pode não existir no export: sem ele o sinal de
"ainda aberto" **não aparece** — não se deduz "parado" a partir da data de
abertura. O corte de idade é a **maior data do próprio arquivo**, não o relógio
do navegador: o número não muda conforme o dia em que o painel é aberto.
O `SLA combinado (%)` é opcional e existe só para transformar o percentual em
comparação (`SLA em 90% contra 95% combinados — 5 p.p. abaixo`).

### BAU (ServiceNow): dois blocos, cada um com vários arquivos

Não se digita: etapa 5 tem **dois blocos** — `SNOW_BLOCOS` → **Incidentes** e
**CHG e tarefas de mudança** — cada um com a sua caixa, o seu botão e o seu
`limpar`. O estado é `state.snow = {incidentes:[], mudancas:[]}`; cada registro
é `{chave, numero, campos, arquivo}`.

**Por que dois blocos**: `incident`, `change_request` e `change_task` exportam
com colunas diferentes. A versão anterior exigia cabeçalho idêntico e recusava
"trocar de tabela" no meio — misturar incidente, CHG e tarefa simplesmente não
funcionava. Agora a comparação é **dentro do bloco**, e ali arquivos com
colunas diferentes somam pelo `number`.

- `lerSnow(texto)` → `{cabecalho, iNum, corpo}`. Registro sem `number` recebe
  chave sintética `l:<bloco>:<n>` e nunca colide.
- `importarSnow(bloco, texto)` deduplica por `number`, conta `somados` e
  `repetidos` e devolve o consolidado.
- `consolidarBAU()` junta os dois blocos. **Contagens**: `incidentes` = bloco de
  incidentes; `mudancas` e `tarefas` saem da coluna de tipo do bloco de
  mudanças (`classeTipo`: `incident` / `change` / `change_task`). Bloco de
  mudanças **sem** tipo declarado conta tudo como CHG — é o caso do export
  antigo, e mantém o comportamento anterior.
- `sla` = `% made_sla` **só entre incidentes`; `ofensores` = top 4 categorias;
  `nota` = `n incidentes · n CHG · n tarefas · SLA x% · top CIs`.
- `aplicarConsolidado` escreve `meta.bau`, `meta.sla`, `ofensores`,
  `meta.bauNota`. A peça **não muda**: CHG e tarefas entram na mesma nota.

O que não existe no arquivo não é calculado.

### Narrativa de venda: o bloco do comentário

O que é **relacionamento** não se escreve: `PILAR` vem de Epic/Labels/Component,
`ENTREGUE` do Status, `PLUS+` da label `plus`, sprint do campo Sprint, dono do
Assignee.

O que é **texto** vai num bloco único no comentário da história:

```
Entrega: Conciliação automática de recebíveis
De: 4 h por lote
Para: 11 min
Público: 2.100 lotes/mês · backoffice
Contexto: Elimina a conferência manual de planilhas no fechamento contábil.
Atenção: nenhuma
Destaque: sim
```

| Campo | Card | Teto | Ideal |
|---|---|---|---|
| `Entrega:` | título | 60 | 45 |
| `De:` | "de …" riscado | 30 | 20 |
| `Para:` | "→ …" grande | 20 | 12 |
| `Público:` | quem sente + volume | 60 | 40 |
| `Contexto:` | parágrafo final | 110 | 90 |
| `Atenção:` | radar | 120 | 90 |
| `Destaque:` | liga/desliga o card | — | — |

Limites medidos no card de 260 px (título de 61 chars = 2 linhas; `Para:` de 27
= 1 linha; `Contexto:` de 139 = 3 linhas). O painel mostra `usado/teto` em cada
campo. Regras: número e unidade nos dois lados do par; `Público:` responde
"quem sente e quanto"; `Contexto:` é consequência, não feature;
`Atenção: nenhuma` é declaração, vazio é ausência de registro.

Rótulos alternativos aceitos: `O que entregamos:`/`Resultado:` (entrega),
`Antes:`/`Depois:` ou `Impacto: a -> b | público`, `Quem sente:`/
`Beneficiários:` (público), `Por que:` (contexto), `Risco:` (atenção).

### Cabeçalho do painel

`exemplo · baremetal|banco|sprint completa` são **dados fictícios** (com
descrição numa faixa abaixo do header, `#exemploHint`). Depois: Baixar JSON
(entrada do CLI), Baixar HTML, escala + Exportar PNG, PDF vetorial, escala +
Cards mobile. O prompt para IA fica na etapa 3.

### Fluxo do produto

**Caminho principal (0 → primeiro painel):** abrir o painel → **▶ Iniciar as
vendas** → arrastar os arquivos → **Gerar o primeiro painel** → exportar.
Dois cliques depois do arrasto; o resto é ajuste.

**Refino opcional:** etapa 3 (trocar destaques) → etapa 4 (narrativa) →
**🤖 Prompt para IA** → colar a resposta → **Aplicar** → etapa 7 (versão).

O painel monta o prompt com os cards reais (título do Jira, responsável, texto
atual) e o parser aceita blocos `### CHAVE` com `Entrega/De/Para/Público/
Contexto/Atenção/Destaque`. `[confirmar]` na resposta é pergunta ao humano; a
IA nunca inventa número. O painel **não escreve no Jira**.

### Imutável x editável

`card.jira` (Summary) e `card.plus` (pilar 0 ou label `plus`) são **somente
leitura** na etapa 3 — `PLUS+` é selo, não checkbox. Divergir do Jira na peça
seria mentira.

### Tabela da curadoria (etapa 3)

Duas colunas de título: **História no Jira** (Summary original, somente
leitura, mantido em `card.jira`) e **Entrega (título da venda)** (editável,
vem de `Entrega:`). Permite conferir se a narrativa ainda corresponde ao card.

**Coluna Sprint** (`c.sprintRaw`) existe para conferir se só os cards da sprint
vendida estão marcados: card da edição sai em cor normal, card de outra sprint
em cinza e — se estiver **marcado** — em **âmbar** (`td.spr.alerta`), porque ele
não vira card da peça. A tabela tem `min-width` e rola na horizontal em tela
estreita em vez de esmagar os campos.

**★ (card do título)** é exclusivo: um só card por edição, guardado em
`card.principal`. É o assunto da headline (`cardDoTitulo` → `gerarHeadline`).
Aparece nas duas etapas — coluna na curadoria e botão no cabeçalho de cada
formulário da etapa 4 — e some sozinho se o card for desmarcado
(`renderCards` normaliza). Escolher o ★ marca o card como destaque.

### Estrela (★) e tema da headline: ordem importa

O ★ escolhe **o card do título**: é dele que saem `de`, `para` e o assunto da
frase (`definirPrincipal` → `gerarHeadline`). O tema escolhe **o esqueleto** da
frase. Trocar o ★ não muda o esqueleto — por isso, com o tema "Brownfield /
adensamento", a frase continuava igual e só o número mudava: parecia que o ★ não
fazia nada.

Duas correções (as duas foram bug relatado):

1. `gerarHeadline()` chama `garantirTemaValido()` **antes** de montar a frase.
   Antes o `renderTemas` derrubava o tema inválido para `auto` *depois* de a
   frase já ter sido gerada, e ninguém refazia — a headline ficava com o texto
   do tema antigo. `renderTemas` também refaz a frase quando é ele quem derruba.
2. Tema que anuncia ganho exige **ganho real**: `valorDoGanho(card, 'numero')`
   devolve `para` (ou `publico`) com número > 0; `'dinheiro'` devolve só o
   trecho com `R$`. Sem isso a peça publicava *"que liberou 0 em produção"* —
   afirmação sem resultado. Card com `para = 0 em produção` deixa os temas de
   ganho **indisponíveis** (`avaliarTema` explica o motivo no select) e a
   headline cai no automático (`De X para Y: título`), que é honesta.

`definirPrincipal` dá feedback por `toast`: com headline automática mostra o
card que passou a ser o título; com `headlineManual` avisa que a frase está
travada à mão e que o ★ não a substitui.

### Carimbo de build

`build_painel.py` troca `<!--BUILD-->` pela data/hora (`2026-12-12 21:21`) no
cabeçalho do motor. É o que evita o "não mudou nada" — se o carimbo estiver
velho, o navegador está com arquivo antigo (Ctrl+Shift+R). Nunca remover o
marcador; sem ele o build avisa e o carimbo fica vazio.

### Tema da headline e o que a peça pode afirmar

Os temas (`TEMAS`) são frases prontas. Nenhuma delas pode afirmar algo que o
card não sustenta: `avaliarTema(id)` libera o tema só quando o **card do título**
(`cardDoTitulo`) prova a frase, e o que não prova aparece como
*indisponível: motivo* no seletor.

| Tema | Só aparece se |
|---|---|
| Da entrega principal | existe um destaque |
| Capacidade e footprint | o par/texto fala de servidor, rack, footprint, kW |
| Automação / tempo | `de` ou `para` mede tempo (s, min, h, dia) |
| Operação / BAU | existe BAU importado |
| Custo evitado | o dado fala de R$, custo, orçamento ou economia |
| Impacto no cliente | o card tem `publico` |
| Brownfield / adensamento | o texto do card cita brownfield/adensamento |

`renderTemaPreview` mostra **a frase que vai para a peça** e de qual card ela
saiu, com quantos dos 4 campos têm dado. É o que impede publicar "brownfield"
numa entrega que não foi de brownfield.

### Sugestões do card (etapa 4)

`sugestoesDoCard(c)` lê **o próprio card** — o bloco `Entrega/De/Para/Público/
Contexto` e o texto livre — e propõe só o que existe:

- campo rotulado no comentário que ainda não está aplicado;
- par numérico no texto (`de 64 para 45`, `1,8% → 0,2%`);
- volume solto (`2.100 lotes/mês`, `80 TB/mês`).

Sem número e sem rótulo, aparece o aviso de que o card não traz dado — **nunca
um exemplo de outra realidade**. Não há mais a lista `DIMENSOES` de exemplos
fictícios. A reescrita de verdade continua no **🤖 Prompt para IA**.

### Acordeão do motor

Um bloco por vez: abrir um `details.step` fecha o que estava aberto
(`ligarAcordeao`). O bloco 1 é o único que nasce aberto. As exceções são
programáticas: `renderMapping` abre a etapa 2 se o mapeamento falhou e
`gerarPrimeiroPainelDaBase` deixa só a etapa 1 aberta.

### Radar de atenção

Três fontes: itens manuais (etapa 6), importação `Atenção:` dos cards
(`lerAtencaoDosCards`, deduplicado pela chave do card) e — por item — um
checkbox que mostra/oculta sem apagar (`atencoe.vis`). O bloco inteiro também
desliga pelos chips de bloco.

**O radar é limpo quando a base é trocada**: `processCsv` com `acumular:false`,
`limparImportacao` e `novaEdicao` zeram `state.atencoes`. Sem isso, itens do
exemplo/da edição anterior continuavam na lista — o sintoma era "card que não
está no CSV" no radar.

**Nada é escondido por padrão**: todo card que declara `Atenção:` entra na
lista **marcado**, e quem decide o que sai da peça é o usuário, desmarcando.
A versão anterior limitava a peça a 6 itens e deixava o resto desmarcado — o
usuário pedia justamente o contrário. O contador do bloco mostra
`N de M na peça` (`atualizarInfoAtencao`).

**Critério de entrada (o que o motor considera):**

1. o card está na **sprint da edição** (`cardsDaEdicao()` — a mesma régua do
   resto da peça; transbordo conta nas duas sprints em que aparece);
2. o card tem `Atenção:` no comentário (ou a coluna mapeada para `nota`) com
   conteúdo de verdade — `Atenção: nenhuma` é ausência de risco, não um item;
3. o card não é cancelado.

O item 1 já foi bug: `lerAtencaoDosCards` varria a **base inteira**, então uma
edição Q4S4 trazia o risco de um card de Q4S1 (`RM-1019`) e o radar virava a
lista de riscos do quarter. Hoje `lerAtencaoDosCards` só lê `cardsDaEdicao()`,
`atencaoDaEdicao()` filtra na hora de montar o modelo e
`podarAtencoesDeOutraSprint()` limpa o que sobrou de outro recorte — inclusive
ao **trocar a sprint** depois da carga (`escolherSprintEdicao`) e no
`renderAtencoes`, para a lista do motor nunca divergir da peça. Item digitado
à mão (sem `de`) nunca é podado.

## 5. Regras de negócio (as que já causaram bug)

- **Transbordo** (card em duas sprints) conta na sprint em que fechou; cards da
  próxima sprint **não** entram no backlog.
- **Planejado** = cards da sprint que não são cancelados nem PLUS+.
- **PLUS+** = entrega feita fora do plano. Vem de três sinais, nesta ordem:
  label `plus`/`plus+`, pilar com nome na lista "fora do plano" (`state.pilarFora`,
  editável na etapa 7) ou `pilar 5+`. O card **sempre** vai para o `pilar 0` e
  nunca ocupa P1..P4 — a escolha de P1..P4 na etapa 3 é override manual
  (`pilarManual`/`plusManual`) e vale só para aquela edição.
- **Progresso por pilar** = entregues ÷ planejados do pilar, na **sprint
  inteira**, não só nos destaques. **Cancelado e PLUS+ ficam fora**: eles vivem
  em *Planejado × não planejado*, e por isso `sum(p.planejado) ==
  nao_planejado.plano` (o validador do CLI depende disso).
- O painel guarda rascunho no **navegador** (localStorage), não no arquivo.
- O CLI **aborta** com lista de inconsistências em vez de gerar peça errada
  (`validate()` em `gerar_farol.py`): card sem `de`/`para`, pilar inexistente,
  pilar com mais entregues que planejados, números que não fecham.

## 6. Modelo de dados (JSON)

Topo: `meta`, `kpis[]`, `entregas[]`, `pilares[]`, `nao_planejado{plus,bau}`,
`sprints[]`, `backlog[]`, `atencao[]`, `proxima{sprint,abertura,itens[]}`,
`glossario[]`, `vis{}`.

`entregas[]` = `{pilar, titulo, de, para, publico, contexto, status, plus}`.
`sprints[]` sai de `serieSprints()`: uma entrada `{nome, planejado, entregue}`
por sprint presente nos cards (≥2 sprints no CSV ⇒ bloco *Evolução por sprint*);
com uma só, cai na sprint da edição.
`nao_planejado` = `{plano, fora, plus{total,itens[]}, bau{...}, origens[]}` — `origens`
é opcional e lista `{nome, qtd}` do pilar do Jira que gerou os PLUS+
("Não Planejado"): o painel e o CLI mostram como `no Jira: …` no bloco
*Planejado × não planejado*.
`pilares[]` = `{id, nome, cor, planejado, nota}`.
`meta` = `{sprint, fechamento, assunto, preheader, headline, subtitulo, fontes,
marca, marcaSufixo, visao, icone, periodo}`.

O gerador normaliza camelCase (export do painel) e snake_case (JSON escrito à
mão): `naoPlanejado/nao_planejado`, `atencao/atencoes`, `assunto` fora do meta.

## 7. Decisões já tomadas (não reabrir sem motivo novo)

| Decisão | Por quê |
|---|---|
| **PNG é a saída principal**, HTML é alternativa | Outlook usa renderizador de Word: quebra flex/grid/radius e bloqueia imagem externa |
| **PDF vetorial** quando precisa de zoom | texto continua vetor: nitidez infinita, 108 KB em vez de 2,7 MB |
| Pilar e headline são **curadoria humana** | é o que transforma lista de tarefas em argumento de valor |
| Comentário único no Jira (`Entrega/Impacto/Atenção`) | evita preencher o mesmo dado em dois sistemas |
| IIS + ARR + Windows Auth (app interno de review) | nginx no Windows é beta e sem autenticação de domínio |
| `de → para` com número é obrigatório no destaque | sem número o card não vende |
| **Importação por conteúdo**, não por nome de arquivo | o usuário arrasta a pasta da sprint inteira; exigir escolher destino era o atrito |
| **ServiceNow em dois blocos** (incidentes / CHG+tarefas) | cada tabela exporta com colunas próprias; exigir cabeçalho igual entre tabelas diferentes recusava arquivo válido |
| CHG e tarefas contam **na mesma nota** do BAU | não muda a matriz visual da peça e ainda dá o número que o diretor pede |
| `versionar.py` publica versão completa em `versoes/` | pedido de ter uma cópia datada e abrível dentro do projeto; o `backup.py` continua sendo o rollback rotativo |
| `refresh` reescreve só o `<body>` da prévia e é debounced | recarregar o iframe inteiro custava ~1,2 s por tecla em sprint grande |
| `renderCards` casa a linha pela chave e só reescreve o que mudou | 600 cards = ~100 ms por tecla se a tabela inteira fosse recriada |
| `renderFillCards` só redesenha quando o conjunto de destaques muda | digitar dentro de um campo já atualiza contador e selo localmente |
| **Tela de início** (`#inicio`) é a porta padrão | sair do zero exigia entender sete etapas antes de ver qualquer coisa |
| **Painel derivado antes da curadoria** (`prepararPrimeiroPainel`) | a curadoria é ajuste, não pré-requisito; só preenche campo vazio |
| **Ajuste por visão** em `state.visaoAjustes` (localStorage) | cada painel pode ter texto próprio sem virar uma segunda base |
| Trocar de visão não apaga texto digitado à mão | perder o que foi escrito ao clicar numa aba é o tipo de fricção que afasta o usuário |
| **★ card do título** é uma flag exclusiva na curadoria | "de onde sai a headline" precisa ser explícito, não o primeiro da lista |
| **Coluna Sprint** na curadoria | conferir se o destaque é da sprint vendida era conferência de olho em outro lugar |
| **Tema só aparece se o card provar** | não vender o que não foi entregue: "brownfield/custo" é afirmação, não enfeite |
| **Sugestão lê o card, não um exemplo** | dado de outro domínio no card do usuário é convite a publicar número errado |
| **Acordeão** (um bloco aberto) | sete blocos abertos escondem onde se está mexendo |
| **Visão `E-mail`** = capa + destaques + BAU | é o recorte de 1:3,4 que cabe no corpo do Outlook; a peça completa é 1:8,3 (~6 telas) e ninguém rola isso dentro de uma mensagem |
| **Imagem no corpo, nunca HTML no corpo** | Outlook desktop renderiza com o motor do Word (sem `flex`/`grid`, fios brancos entre células quando `border-collapse` não é honrado) e não mostra `<img src="data:...">` — o logo some |
| Logo em **data-URI** custa 20,8 KB e não aparece | o `data:` não é renderizado por Outlook nem por Gmail: peso pago, imagem quebrada. Mantido por causa da prévia/PNG; no e-mail, corte |
| HTML da sprint real passa de **102 KB** | é o limite de corte do Gmail: a peça do Q4S4 com BAU e radar dá 107 KB, o demo sem eles dá 84 KB |
| **`.sect`** separa assunto dentro do bloco | capa, KPIs e BAU no mesmo bloco viram um formulário só |
| **Botão "Preparar a entrega"** (era "Iniciar as vendas") | linguagem de vendas não descreve o trabalho de TI |
| **Escolher a sprint na importação** | é o recorte que alimenta todos os blocos; adivinhar a penúltima era frágil |
| **KPI 1 comparativo com a sprint anterior** | o número absoluto já é o título do bloco de destaques |
| **Título do bloco = contagem, nunca nome de card** | nome de entrega no título do bloco parecia um segundo headline e confundia o que o bloco apresenta |
| **Radar: todos marcados, sem teto** | esconder risco por padrão é decisão do humano, não do motor |
| **Tela de início substitui a base** | somar ali contaminava a edição com o exemplo/anterior sem o usuário ver |
| **Radar zerado ao trocar a base** | risco de outra edição no radar é pior que perder a lista |
| **Bloco Quarter** | liderança pede o acumulado, não só a sprint |
| **Próxima sprint consolidada** | lista completa de 50 cards não comunica; número + comparação, sim |
| **Import manual do ServiceNow recolhido** | o arrasto da etapa 1 já resolve; a caixa ficava parecendo obrigatória |
| **PLUS+ só com o título do card** | a nota entre parênteses poluía a lista; o detalhe vive no card |
| **Derivados acompanham a seleção** (`sincronizarDerivados`) | headline de contagem e título do bloco ficavam velhos quando se marcava mais um card |

## 8. Qualidade da figura

- A peça é desenhada em **600 px de largura** com corpo de texto de 10–12 px.
- A escala multiplica os pixels reais: 3x = 1800 px, 4x = 2400, **6x = 3600**.
- 3x lido no celular fica ruim ao ampliar; **6x tem o dobro de detalhe real**
  (medido: nitidez de borda 21,0 contra 10,6 do 3x ampliado).
- Acima de ~70 megapixels um canvas único estoura a memória do navegador, por
  isso a exportação do painel é feita **em fatias** (verificado: idêntico ao
  render inteiro, diferença máxima 0 pixel).
- Para leitura em celular, PDF vetorial é melhor que qualquer PNG.
- Para **celular e WhatsApp** existe a **edição em cards**: botão
  **📱 Cards mobile** no painel (gera os PNGs e monta o ZIP no navegador) ou
  `src/mobile.py`. São telas 1080×1350 com texto de 34–104 px (3–9,6% da
  largura); a figura tem 1,8%, o que dá ~7 px de letra no celular. A altura
  1350 fica abaixo do limite em que o WhatsApp recompacta a imagem.

## 9. Comandos

```bash
python3 src/build_painel.py                                   # painel-src -> painel-farol
python3 src/gerar_farol.py dados/x.json saida/farol.html      # JSON -> HTML
python3 src/render_png.py dados/x.json saida/f.png 6          # JSON -> PNG 6x (3600 px)
python3 src/render_png.py dados/x.json saida/f.pdf            # JSON -> PDF vetorial
python3 src/mobile.py dados/x.json saida/mobile 2 --pdf       # JSON -> cards 2160x2700 + PDF
python3 src/gerar_farol.py dados/x.json saida/f.html          # JSON -> HTML
python3 src/backup.py criar|listar|verificar|restaurar N|limpar N
python3 src/versionar.py [--rotulo q4s5] [--listar] [--limpar 10]
python3 ingestao/gerar_massa.py [--escala 3] [--limpar]
python3 src/empacotar.py --com-chat --com-sessoes
python3 src/chat_para_vscode.py listar|instalar <pasta> <workspace>|restaurar <chat.json> <workspace>
```

No Windows troque `python3` por `py` (ou `python`) e as barras por `\`.
Nenhum script usa `pip`, venv ou pacote externo. Python 3.8+ basta, inclusive
instalação per-usuário sem administrador.

## 10. Armadilhas conhecidas

1. **Pasta no Google Drive (mount FUSE)**: leitura pode falhar com EIO em
   rajadas, `rename` de diretório zera arquivos e `rmtree` pode esvaziar pasta.
   Por isso `backup.py` copia com retentativa, confere arquivo por arquivo e só
   publica o snapshot depois do `MANIFESTO.txt`.
2. **Windows**: o VS Code grava workspace como `file:///c%3A/...`; URI com
   `%3A` e espaço precisa de conversão de verdade, não `replace`.
3. **`#` e `%` no CSS**: `build_painel.py` injeta o html2canvas por marcador
   `<!--HTML2CANVAS-->`; não use `str.format` nesse arquivo.
4. **Rascunho não viaja** com o arquivo: para levar entre máquinas use
   `Baixar JSON`.
5. **Evolução por sprint só aparece com 2+ sprints** — um export com anterior,
   atual e próxima já basta. O bloco é omitido em
   vez de inventado.
6. **Pilar sem vocabulário reconhecido cai no pilar 1** silenciosamente.
7. **Prévia (`#pv`) é um iframe**: recarregar `srcdoc` recria o documento e
   custa ~1,2 s em sprint grande. `pintarPrevia` troca só o `<body>` no mesmo
   documento. Se o frame for recarregado por fora, `pvVivo` precisa voltar a
   `false`.
8. **`renderCards` depende de `tr.__chave`/`tr.__assinatura`**: qualquer linha
   criada à mão precisa das duas, senão o card é reconstruído a cada render.
9. **Cortar chamadas de render**: `aplicarSprints` não reconstrói cards;
   `renderFillCards()` sem `true` **não** redesenha. Quem muda dados por fora
   (exemplo, JSON, resposta da IA, "ler comentário") chama `renderFillCards(true)`.
10. **`prepararPrimeiroPainel` só preenche vazio**: se um campo já tem valor,
    ele não sobrescreve. É o que permite rodar de novo sem perder ajuste — não
    troque isso por "recalcular tudo".
11. **`aplicarVisao` mexe em `meta.headline/sub`**: as flags
    `headlineDeAjuste`/`subDeAjuste` dizem se o texto veio de um ajuste salvo.
    Sem elas, trocar de painel apagaria texto digitado à mão.
12. **`state.headlineManual`** é ligado quando a pessoa digita na headline.
    Enquanto estiver ligado, `gerarHeadline` não roda sozinho — só pelo botão
    ou pelo "voltar ao automático".
13. **`avaliarTema` depende do card do título**: se o ★ mudar, a
    disponibilidade dos temas muda. `rebuildCards` e `definirPrincipal` chamam
    `renderTemas` justamente por isso.
14. **Tema indisponível não pode ficar salvo**: `renderTemas` devolve ao
    `auto` qualquer `meta.tema` que deixou de ser verdadeiro para os dados.
15. **O card do título precisa ser da edição**: `naEdicao(c)` filtra `sprint`.
    Sem isso, trocar a sprint deixaria a headline apontando para um card de
    outra sprint.
16. **A tela de início não gera sozinha**: `receberArquivos(..., {auto:true})`
    só atualiza a base e foca o seletor de sprint. Quem fecha é o
    **Gerar o primeiro painel** — é ali que a pessoa confirma o recorte.
17. **`destaquesTitulo` no CLI**: o painel exporta camelCase; `normalizar()`
    em `gerar_farol.py` mapeia para `destaques_titulo` (idem `destaquesSub`,
    `npTitulo`, `npSub`). Sem isso o CLI ignora o título do bloco.
18. **Título do bloco não pode virar nome de card**: `atualizarTituloDestaques`
    escreve a contagem e `destaquesTituloManual` protege a edição. Rascunhos da
    versão antiga (que gravava o nome do card) são limpos na leitura.
19. **`sincronizarDerivados` é obrigatório ao mudar a seleção**: checkbox,
    "marcar todos", auto-preencher, ler comentário e resposta da IA precisam
    chamá-lo, senão a headline de contagem e o título do bloco ficam velhos.
20. **`plano` no JSON do painel não inclui PLUS+**: `sum(pilares.planejado) ==
    plano`. O validador do CLI aceita também `plano + fora` (JSON antigo escrito
    à mão trazia o PLUS+ dentro de `p.planejado`). Não "conserte" um sem olhar o
    outro.
21. **Novo bloco em `BLOCOS` precisa de três coisas**: entrada na lista, chave
    em cada `VISOES` (senão o draft antigo mostra escondido) e o `if(on(...))`
    no `buildRowList` **e** no `gerar_farol.py`.

### Trocar a base não pode herdar curadoria

`rebuildCards` reaproveita o card de mesma **chave** para preservar título,
nota, `de/para` e marcações — certo ao *somar* arquivos da mesma sprint. Ao
**substituir** a base, a mesma chave pode ser outro card, e o texto antigo
vazava: o radar mostrou "Decomissionamento de 96 servidores legados" com o
risco de `BRM-1152` (Provisionamento baremetal). `processCsv` com
`acumular:false` chama `resetarCuradoriaDaBase()`, que zera cards, atenções,
KPIs e os textos derivados antes de reconstruir.

## 11. Pendências abertas

- **CSV novo do Jira**: a soma por nome de coluna já aceita cabeçalhos
  diferentes (`alinharLinhas`), mas `MAP_GUESS` ainda pode precisar de nomes
  novos. Falta o cabeçalho + 2 linhas do export real para confirmar.
- **Vocabulário de pilar** no CSV real (ex.: `SQUAD-BAREMETAL`, nome do épico)
  precisa virar `pilar 1..4` ou nome de pilar.
- **`de → para` e "quem sente" não existem no Jira** fora do comentário
  padronizado — é o único preenchimento manual e o mais importante.
- Pilares por squad já são editáveis no painel (etapa 7), mas não ficam salvos
  por squad no JSON.

## 12. Como pedir coisas neste projeto

Exemplos que funcionam bem:

- "Leia CONTEXTO.md e ajuste o mapeamento do CSV para as colunas X, Y, Z."
- "O status vem como 'Em Homologação'; ele deve contar como aberto?"
- "Gere a figura em 6x e o PDF para o Q4S5."
- "Compare `saida/figura-baremetal-q4s4-3x.png` com a 6x e me diga se o texto
  fica legível em 390 px de largura."

Regra de trabalho: mudou `src/painel-src.html`? rode `build_painel.py`. Mudou
dados? valide com o CLI antes de publicar.
