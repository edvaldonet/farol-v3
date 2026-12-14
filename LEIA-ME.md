# FAROL Computing · Visão Produtos

Farol de entregas de sprint — painel de curadoria que transforma o CSV do Jira
em uma peça de comunicação pronta para apresentar.

**A saída principal é uma figura PNG em alta resolução** (1800 px de largura),
porque HTML de e-mail quebra no Outlook. O HTML existe como alternativa.

---

## Comece por aqui

Abra **`painel-farol.html`** com duplo clique. Não instala nada, não precisa de
internet: o arquivo é único e traz tudo embutido.

Python é **opcional** — só para gerar a figura por linha de comando, reconstruir
o painel ou rodar o backup. Qualquer Python 3.8+ serve, inclusive a instalação
per-usuário (sem administrador): nenhum script usa `pip` ou pacote externo.

Para ver o formato pronto antes de usar seus dados, escolha **exemplo · baremetal**
no topo e clique em **Carregar**.

---

## O fluxo: primeiro o painel, depois o ajuste

O motor parte da **base da verdade** e entrega o painel já montado. A curadoria
deixa de ser pré-requisito e vira ajuste.

```
▶ Preparar a entrega
   └── arraste Jira + ServiceNow (tudo de uma vez)
        └── escolha a sprint desta edição (anterior e próxima vêm da ordem do arquivo)
             └── [ Gerar o primeiro painel ]
                  └── painel pronto: destaques, headline, KPIs, radar
                       └── ajuste o que quiser · escolha a versão · exporte
```

| Passo | O que você faz | Tempo |
|---|---|---|
| 1 | **▶ Preparar a entrega** e arrastar os arquivos | 10 s |
| 2 | Escolher a **sprint desta edição** no recorte | 2 s |
| 3 | **Gerar o primeiro painel** | 1 clique |
| 4 | Conferir a prévia e ajustar destaques/texto | 3–8 min |
| 5 | Escolher a versão (**E-mail**, completa, executiva, operação…) | 5 s |
| 6 | Exportar PNG, PDF ou cards mobile | 10 s |

**Do zero ao primeiro painel em dois passos.** As sete etapas continuam
existindo para o ajuste fino — só não são mais obrigatórias para ver a peça.

> **Um bloco por vez.** Abrir uma etapa fecha a anterior, e cada etapa tem
> divisórias de assunto (Capa, KPIs, Números, BAU…). A ideia é que você nunca
> precise rolar uma pilha de blocos abertos para achar onde estava mexendo.

### O que o "Gerar o primeiro painel" faz

Tudo derivado da base, nada inventado:

- lê o bloco `Entrega:/De:/Para:` do comentário de cada card do Jira;
- marca **4 a 6 destaques** (quem tem número em `Para:` primeiro; PLUS+ e
  cancelado ficam de fora);
- escolhe o **card do título** (★) e escreve a **headline** a partir dele;
- escreve o **subtítulo** com o alcance da edição (pilares ativados, atenções);
- monta os **KPIs da capa** — entrega, % do plano (com barra), PLUS+ e em
  aberto —, o primeiro **comparando com a sprint anterior**;
- põe no bloco de destaques a **contagem** (`6 entregas em destaque`);
- cria itens de **radar** a partir do `Atenção:` dos cards;
- consolida o **BAU** (incidentes, CHG, tarefas, SLA, ofensores).

Rode de novo quando quiser: ele só preenche o que está vazio, então não desfaz
o que você ajustou.

### ★ Estrela x tema: quem manda em quê

São duas coisas diferentes, e é fácil achar que o ★ não funciona:

- **★ (estrela, etapa 3)** escolhe o **card do título** — o card que fornece o
  `de → para` e o assunto da frase.
- **Tema da headline (etapa 5)** escolhe o **esqueleto** da frase:
  "Da entrega principal (de → para)", "Capacidade e footprint",
  "Brownfield / adensamento"…

Com tema automático, trocar a estrela troca a frase inteira. Com um tema
fechado, o esqueleto é o mesmo e **só o número muda** — ex.: *"O adensamento de
brownfield que liberou 45 servidores no parque físico"* → *"...que liberou 62
servidores"*. Para a frase seguir o card, use o tema automático.

Ao clicar na estrela, o motor avisa no canto qual card passou a ser o título. Se
a headline foi **editada à mão**, o motor avisa que ela está travada e que o ★
não a substitui — use **Gerar da entrega principal** para aplicar.

O motor também **recusa tema que não se sustenta** no card do título. Card com
`Para: 0 em produção` não aceita os temas de ganho (a frase diria *"liberou 0"*);
o select mostra `— indisponível: o "para" deste card é 0` e a frase volta ao
automático, que é honesta: *"De 96 servidores ligados para 0 em produção:
Decomissionamento de 96 servidores legados."*

### A conta do KPI (por que 67 no tile e 57 no KPI)

Não são dados divergentes: são **conjuntos diferentes**, e a peça agora mostra a
conta embaixo dos KPIs.

```
67 cards na sprint          (tile da tela inicial)
 −7 PLUS+                   (fora do plano, bloco próprio)
 −3 cancelados              (não contam como plano)
 =57 plano da sprint        (denominador do %)
  37 entregues
  20 seguem em aberto
```

Na peça sai assim, em letra pequena depois dos tiles:

> *37 entregues + 20 em aberto = 57 do plano. Plano = 67 da sprint, menos 7 PLUS+
> e 3 cancelados.*

A nota começa fechando a soma porque é a primeira conta que o leitor faz ao ver
o 65%. E o bloco tem **quatro tiles**, não três — o quarto é justamente o
`20 seguem em aberto`, que antes só existia dentro da nota:

| Tile | Valor | Leitura |
|---|---|---|
| 1 | `37` | entregas no plano, com `▲ +18 vs Q4S3` (variação, não quebra) |
| 2 | `65%` | do plano entregue, `37 de 57 cards` **com barra** verde/cinza |
| 3 | `7` | PLUS+ absorvidos (fora do plano) |
| 4 | `20` | seguem em aberto, `57 − 37` |

A barra dentro do tile do percentual mostra a proporção entregue/aberto sem
mais uma linha de texto — é tabela aninhada, sobrevive a Outlook e Gmail.

Conferido nas cinco sprints da massa (sempre fecha):

| Sprint | Sprint | − PLUS+ | − cancel. | = Plano | entregues | em aberto |
|---|---|---|---|---|---|---|
| Q4S1 | 26 | 7 | 2 | 17 | 9 | 8 |
| Q4S2 | 17 | 6 | 1 | 10 | 5 | 5 |
| Q4S3 | 46 | 9 | 2 | 35 | 19 | 16 |
| **Q4S4** | **67** | **7** | **3** | **57** | **37** | **20** |
| Q4S5 | 56 | 10 | 0 | 46 | 14 | 32 |

E o **`37 de 57 cards`** não leva mais a seta ▲: seta é para variação
(`+18 vs Q4S3`), não para quebra de número — ler "▲ 37 de 57 cards" parecia
"aumentou 37".

### Os KPIs não repetem o que o bloco já diz

Cada número aparece **uma vez** na peça:

| Onde | O que mostra |
|---|---|
| Headline | a entrega que vende, com de → para |
| Subtítulo | o alcance: `Q4S6 · 4 de 4 pilares ativados` |
| KPI 1 | `135 entregas no plano` com **`-12 vs Q4S5`** — a direção, não o retrato |
| KPI 2 | `57% do plano` com barra entregue/aberto e `135 de 235 cards` |
| KPI 3 | `PLUS+ absorvidos` |
| KPI 4 | `seguem em aberto` — fecha a conta na tela (`entregues + abertos = plano`) |
| KPI 5 | `atendimentos no BAU` — **só quando o bloco BAU está desligado** na peça |
| Bloco de destaques | a **contagem** (`6 entregas em destaque`) e os cards |

O teto é 5 tiles: três ou quatro sempre fecham a linha de baixo, e um quinto
(BAU) a fecha inteiro — nunca sobra meia caixa vazia ao lado.

Sem sprint anterior escolhida, o KPI 1 fica sem a comparação (só o número).

**Título do bloco de destaques** é editável na etapa 5 (campo próprio). Vazio
volta ao automático: `N entregas em destaque`. Ele nunca usa o nome de um card —
antes usava, e o bloco parecia ser sobre aquela entrega (dois títulos
competindo com a headline).

### Cada versão é um painel da mesma base

Na etapa 7, **Painéis (versões)**: E-mail, Completa, Executiva, Produtos,
Operação, Infra e Impacto. Todas leem os mesmos dados — muda o recorte de blocos
e, se você quiser, o texto de abertura:

- **Salvar ajuste desta visão** guarda headline, subtítulo e blocos daquela
  versão (a visão ganha um `·`);
- **Voltar ao automático** descarta o ajuste e volta ao texto calculado;
- trocar de versão **não apaga** texto digitado à mão: só entra o texto da
  outra versão quando ela tem ajuste salvo.

---

## Etapa 1 — Importar os arquivos

> **Um arquivo do Jira basta.** Exporte `sprint in (anterior, atual, próxima)`
> de uma vez e deixe marcado **somar com o que já está importado** (já vem
> marcado): o mesmo `Issue key` não duplica e 1 arquivo com 3 sprints ou 3
> arquivos dão no mesmo. Detalhe em
> [Quantos CSVs?](#quantos-csvs-na-prática-um-só).

A caixa aceita **vários arquivos de uma vez** — inclusive de tipos diferentes.
O que entra é reconhecido pelo **conteúdo**, não pelo nome:

| O arquivo é | Vai para |
|---|---|
| CSV do Jira (`Issue key`, `Summary`, `Status`…) | etapa 1/2/3, somando pela `Issue key` |
| export do ServiceNow (`number`, `sys_class_name`, `made_sla`…) | bloco de **Incidentes** ou de **CHG e tarefas** da etapa 5, conforme o tipo declarado |
| JSON da edição (o que sai de **Baixar JSON**) | retoma a peça inteira, sem passar pelo rascunho |

Arraste a pasta da sprint inteira e o painel distribui. Também dá para usar as
caixas de colar: o CSV do Jira na etapa 1 e cada tabela do ServiceNow no seu
bloco da etapa 5.

Aceita:
- separador `,` `;` ou TAB (detectado sozinho)
- campo com vírgula entre aspas
- campo com quebra de linha (a descrição multilinha do Jira)
- cabeçalho em português ou inglês
- arquivo em UTF-8 ou Windows-1252 (o padrão do Excel/Jira em pt-BR) e com BOM

Colunas reconhecidas automaticamente:

| Campo | Nomes aceitos |
|---|---|
| Chave | `Issue key`, `Key`, `Chave` |
| Resumo | `Summary`, `Resumo`, `Título` |
| Status | `Status`, `Situação` |
| Sprint | `Sprint` |
| Pilar | `Labels`, `Etiquetas`, `Epic`, `Component`, `Pilar` |
| Responsável | `Assignee`, `Responsável` |
| Descrição | `Description`, `Descrição`, comentário |

Se o nome da sua coluna for diferente, troque no seletor da etapa 2.
O mapeamento fica salvo no rascunho.

> **Não sabe qual arquivo vai onde?** Clique em **📋 Manual de carga** (etapa 1):
> passo a passo de cada entrada — CSV do Jira, bloco `Entrega:/De:/Para:` do
> card, export do ServiceNow e JSON da edição — com colunas aceitas, filtros,
> ordem de carga e erros comuns.

**Pilar**: o painel procura `pilar 1`..`pilar 4`, `P1`..`P4` ou o nome do pilar.
Sem match, cai em `pilar 1`. Ajuste manual na tabela da etapa 3. Label
`plus`/`plus+` e pilar de fora do plano não são frentes: viram **PLUS+** no
pilar 0.

---

---

## Etapa 2 — o que é cada campo

**Você normalmente não precisa mexer aqui.** Esta etapa só diz **qual coluna do
seu CSV alimenta cada parte do card** — o painel adivinha pelo nome do
cabeçalho e, quando acerta tudo, ela **se recolhe sozinha** com o aviso
`✓ tudo reconhecido — nada a mudar`.

Ela abre automaticamente quando algum campo fica sem coluna, com o aviso
`⚠ ajustar: …` no cabeçalho. Aí você troca o seletor daquele campo e pronto.

| Campo | Coluna do Jira | O que ele alimenta |
|---|---|---|
| **Chave** | `Issue key` | identifica o card. Sem ela, ao somar arquivos o mesmo card duplica. |
| **Resumo** | `Summary` | título original → coluna “História no Jira” (somente leitura). |
| **Status** | `Status` | entregue / aberto / transbordo / cancelado nas contas da peça. |
| **Sprint** | `Sprint` | de onde saem as sprints da edição, a próxima e a evolução. |
| **Pilar / Labels** | `Labels`, `Etiquetas`, `Epic`, `Component` | selo `PILAR 1–4`. “Entregas não planejadas” aqui vira **PLUS+**. |
| **Responsável** | `Assignee` | dono do card → vira `@dono` no radar. |
| **Data do card** | `Resolved`, `Resolution Date`, `Closed`, `Created`, `Data de Resolução` | é dela que sai a **janela da sprint** quando você não informa as datas — e é a janela que recorta o ServiceNow. |
| **Descrição / Comentário** | `Description`, `Comment` | onde está o bloco `Entrega / De / Para / Público / Contexto / Atenção`. |

O texto pequeno à direita de cada rótulo mostra **quantos valores distintos**
aquela coluna tem e um exemplo — é o jeito rápido de ver se o mapeamento
“pegou” (ex.: `7 valor(es) · ex.: Concluído` em Status).

### Arquivo da empresa ≠ arquivo daqui

O motor **não** depende de nome de coluna fixo. Ele compara o cabeçalho sem
acento e sem pontuação, aceita nome parcial e conhece os sinônimos em inglês e
em português (`Categoria`, `category`, `Subcategoria`, `Situação`, `Status`,
`Assigned to`…). O separador também é detectado (`,` `;` ou tab).

Quando um campo não é reconhecido, a etapa 2 abre com `⚠ ajustar: …` e você
aponta a coluna **uma vez**. O mapeamento fica salvo no rascunho: no próximo
arquivo do mesmo sistema ele já entra certo.

### Levar o mapa de colunas de uma máquina para outra

O mapa fica no rascunho do navegador — que é de **uma** máquina. Para não
remapear no notebook da empresa, ele viaja como arquivo:

- **Salvar modelo (.json)** (etapa 5 → Modelo do arquivo) gera
  `farol-modelo-AAAA-MM-DD.json` com as colunas do **Jira e do ServiceNow**,
  guardadas por **nome** (índice não serve: a ordem do CSV muda de export para
  export);
- **Carregar modelo** aplica esse arquivo — ou simplesmente arraste o `.json`
  junto com os CSVs na tela de início.

Como se comporta em cada caso:

| Situação | Resultado |
|---|---|
| mesmo formato, outra máquina | `18 coluna(s) reconhecidas — nada a remapear` |
| formato diferente do modelo | a detecção por sinônimo cobre o resto e o aviso lista só o que **de fato** falta |
| coluna que não existe no arquivo | não derruba nada; o campo volta para a lista de ajuste da etapa 2 |

Por isso o retrabalho é de **um clique** por sistema, não por arquivo.

O mesmo vale para o ServiceNow, com um detalhe: lá são **13 campos lógicos**
(número, tipo, categoria, ativo, SLA, descrição, data, prioridade, estado,
grupo, risco, início, CHG pai). Eles aparecem em **Modelo do arquivo do
ServiceNow**, na etapa 5, com `N de 13 campos reconhecidos`.

> Se a classificação do arquivo errar (Jira × ServiceNow), é porque os dois
> pontuaram igual: o motor mostra o que leu e você importa pela caixa certa.

### Os dois seletores de sprint

Não são colunas: são **recortes** do que você importou.

- **Sprint desta edição** — a sprint que fechou; é o que vira peça.
- **Próxima sprint** — alimenta o bloco “Próxima sprint”.

Um card que aparece nas duas (transbordo) conta na sprint em que fechou.

---

## Etapa 2 — Sprint desta edição × próxima

Dois seletores. O painel já sugere:
- **desta edição**: a penúltima sprint encontrada no CSV
- **próxima**: a última

Card que aparece nas duas sprints (transbordo) é contado na sprint em que fechou.
Cards da próxima sprint **não entram** na conta do backlog.

---

## Etapa 3 — Curadoria

A tabela tem três colunas que ajudam a conferir antes de exportar:

| Coluna | Para quê |
|---|---|
| **Sprint** | mostra a sprint do card no Jira. Card de outra sprint fica em cinza; **se você marcar um, ele fica âmbar** — sinal de que ele não vai virar card da peça |
| **★** | escolhe **o card que vira o título/headline**. É exclusivo: marcar um desmarca o outro |
| **História no Jira** | o Summary original, só leitura, para comparar com o título que você escreveu |

O ★ também aparece no cabeçalho de cada formulário da etapa 4 — é o mesmo
botão, nas duas pontas. Ele some sozinho se o card for desmarcado.

> A tabela rola na horizontal em tela estreita. No botão **◧ só o motor**
> (canto inferior direito) ela ocupa a tela inteira.



Só o que você marcar vira card na peça. O resto continua contando para:
backlog, progresso por pilar, PLUS+ e os números do rodapé.

Botões úteis:

| Botão | O que faz |
|---|---|
| **Auto-preencher destaques** | marca os encerrados, no máximo 6 |
| **Ler comentário** | extrai `Entrega:` / `Impacto:` / `Atenção:` da descrição |
| **Recalcular números** | refaz encerrados/abertos/transbordados/PLUS+ do CSV |
| **Marcar/desmarcar todos** | para começar do zero |

---

## Etapa 4 — Preencher (o jeito mais rápido)

Cada card marcado aparece como um bloco com três perguntas:

1. **Como era (de)** → `6 h de instalação manual`
2. **Como ficou (para)** → `35 min`
3. **Quem sente** → `240 instalações/ano · 18 racks`

O selo ao lado diz o estado:
- `✓ com número` — o card está pronto
- `sem número` — tem texto mas falta o número (a peça perde força)
- `falta o par de → para` — ainda não vende nada

**Sugerir do card.** Embaixo de cada formulário aparecem as sugestões lidas
**daquele card**: o bloco `Entrega:/De:/Para:/Público:/Contexto:` do comentário,
um par numérico solto no texto (`de 64 para 45`, `1,8% → 0,2%`) e um volume
(`2.100 lotes/mês`). Clique numa sugestão ou em **aplicar tudo do card**.

Se o card não trouxer número nem rótulo, o painel **diz isso** em vez de propor
um exemplo de outra realidade — preencher com número inventado é o caminho mais
curto para uma peça em que ninguém confia. Para reescrever com IA use
**🤖 Prompt para IA** (etapa 3).

> Regra: `de → para` com número é o que faz o card vender. Sem número,
> o card vira descrição de tarefa.

---

## Etapa 5 — Headline

A headline é **uma frase**: verbo + resultado + número, no máximo 12 palavras.
`*asteriscos*` viram destaque em vermelho.

Duas formas de definir:

**a) Escolher um tema e deixar o painel montar**
Selecione o tema e clique em **Gerar da entrega principal**. O painel usa o
**card do título** (o marcado com ★ na etapa 3) e escreve a frase.

> **Tema não é sugestão solta.** Cada tema só fica disponível se o card do
> título sustentar a frase: "Custo evitado" exige R$/custo no card,
> "Brownfield" exige o texto falando de brownfield, "Impacto no cliente" exige
> `quem sente`. O que não tem dado aparece como
> `— indisponível: o par não mede custo` e não pode ser escolhido.
>
> Logo abaixo do seletor, **Vai para a peça** mostra a frase exata e de qual
> card ela saiu — confira ali antes de exportar.

**b) Escrever à mão** — o campo é livre. Depois de gerar, edite.

Exemplos reais:

| Tema | Headline |
|---|---|
| Brownfield | O adensamento de brownfield que liberou \*30%\* dos nossos servidores físicos. |
| Automação | O que levava \*6 h\* agora sai em \*35 min\*, sem mão na máquina. |
| Capacidade | Menos hardware, mesma operação: \*45 servidores\* no parque físico. |
| Custo | A sprint que devolveu \*R$ 2,3 M/ano\* ao orçamento de infraestrutura. |
| Operação | \*8\* entregas no plano e o BAU absorvido sem parar o time. |

Proibido na headline: "sinergia", "robusto", "excelência", "transformador",
"jornada". Se a frase não tem número nem público, ela não está pronta.

---

## Resumo do quarter e próxima sprint

Dois blocos novos na peça, alimentados pela mesma base:

**Resumo do quarter** — acumulado de todas as sprints do quarter da edição
(`Q4S4` → `Q4`). Fica **logo depois da capa**: é o bloco que dá curiosidade para
ler o resto. Traz um **gráfico de rosca** com uma fatia por pilar (+ PLUS+), o
total de cards no centro e a legenda com quantidade e percentual; abaixo, o % do
plano entregue e os PLUS+ do quarter. O transbordo conta uma vez. Você
liga/desliga na etapa 7 junto com os outros blocos.

> No **HTML de e-mail** (CLI) a mesma informação sai como **barra empilhada**:
> cliente de e-mail remove SVG, então rosca ali viraria espaço vazio.

**Próxima sprint** — deixou de ser uma lista crua de cards: agora tem o
**total de cards** e a **comparação com a sprint desta edição**
(`52 cards · ▼ -8 vs Q4S4`), e a lista mostra no máximo 6 itens com
"e mais N".

> Trocar a sprint depois da carga: na etapa 1, na barra da base, clique em
> **trocar sprint**. Também vale reabrir **▶ Preparar a entrega** e mudar no
> recorte. Tudo o que é derivado (headline, subtítulo, KPIs, quarter e próxima)
> acompanha.

---

> **Conferindo se o arquivo é o certo:** o cabeçalho do motor mostra o carimbo
> do build (`BUILD 2026-12-12 21:21`). Se estiver com data antiga, o navegador
> abriu uma cópia em cache — recarregue com **Ctrl+Shift+R**.

## Etapa 6 — Radar de atenção

Cada item tem: severidade (bloqueia / risco / observação), título, consequência,
dono e **"Preciso de: … até …"**.

**Critério:** o card precisa (1) estar na **sprint desta edição**, (2) ter
`Atenção:` no comentário (ou na coluna mapeada para a nota) e (3) não ser
cancelado. Card de outra sprint **não entra** — um card de Q4S1 não aparece no
radar de uma edição Q4S4. Transbordo (card em duas sprints) entra nas duas,
porque ele está nas duas. Trocar a sprint depois da carga refaz a lista.

**Todo card que declara `Atenção:` no comentário entra aqui — e entra marcado.**
O motor não escolhe o que esconder: a lista chega completa e você desmarca o
que não deve ir para a peça. Desmarcar não apaga o item, ele continua na lista
com a caixa vazia.

O contador no cabeçalho mostra **`N de M na peça`** — quanto está visível de
quanto existe. **Relê atenção dos cards** traz de novo os que porventura
tenham saído da lista, sem duplicar.

Um risco honesto por edição aumenta a credibilidade de todo o resto.
Peça sem risco é lida como marketing, não como gestão.

---

## Etapa 7 — Visões, blocos e pilares

### Visões prontas (clique e muda na hora)

| Visão | Blocos |
|---|---|
| **E-mail** | capa + destaques + BAU — o recorte que cabe no corpo da mensagem |
| **Completa** | tudo |
| **Executiva** | sem evolução por sprint e sem saúde do backlog |
| **Produtos** | sem planejado × não planejado |
| **Operação** | foco em BAU, backlog e evolução; sem destaques e sem pilares |
| **Infra** | destaques + infra, sem próxima sprint |
| **Impacto** | só capa e destaques (uma página) |

### Mesclar

Uma visão é só um atalho. Depois de escolher, **marque e desmarque blocos
individuais**: o rótulo passa a dizer `personalizada (mescla sua)`.
É assim que você monta a combinação que interessa para aquele público.

### Pilares

Os quatro pilares são editáveis por nome. Para a Squad de Baremetal, por exemplo:

```
P1 Eficiência de infra        P3 Modernização de plataforma
P2 Automação e self-service   P4 Sustentação e ciclo de vida
```

Trocar o nome muda em **todo** o documento: chips dos cards, barras de
progresso e legenda. A cor de cada pilar é fixa na ordem 1→4
(vermelho, azul, verde, rosa).

---

## Exportar

No topo do painel:

| Botão | Saída | Quando usar |
|---|---|---|
| **⬇ Exportar figura (PNG)** | 600 px × escala: 3x = 1800, **4x = 2400** (padrão), 6x = 3600 | e-mail, Teams, PowerPoint |
| **⬇ PDF (vetor)** | página única do tamanho da peça | quando alguém vai **ampliar** — texto vetorial, zoom sem perda |
| **Baixar HTML** | e-mail HTML completo | para abrir no **navegador** ou anexar; no Outlook desktop o motor é o do Word e o logo (data-URI) não aparece |
| **Baixar JSON** | dados da edição | para reprocessar depois ou versionar |

### Mandar por e-mail: escolha a visão **E-mail** antes de exportar

O que decide a leitura no corpo da mensagem não é a resolução, é a **proporção**:

| Visão | Peça a 600 px | Proporção | No corpo do Outlook |
|---|---|---|---|
| Completa | 600 × 4.984 px | 1:8,3 | ~6 telas — ninguém rola |
| **E-mail** | **600 × 2.031 px** | **1:3,4** | ~2 telas; ~1,6 tela no celular |
| Impacto | 600 × 1.404 px | 1:2,3 | ~1,7 tela (só capa e destaques) |

Para colar no corpo: visão **E-mail** → PNG **2x ou 3x** → no Outlook, colar
**como imagem embutida** (não vinculada, senão aparece a tarja "baixar imagens")
e ajustar a largura de exibição para **600 px** — o arquivo tem 1200/1800 px para
ficar nítido em tela retina, e exibido no tamanho natural estoura a coluna.

O que ficou de fora (pilares, quarter, evolução, radar, próxima sprint) vai no
**PDF** como anexo, para quem pedir o farol inteiro.

A peça é desenhada em 600 px de largura com corpo de texto de 10–12 px, então a
escala define quantos pixels reais existem por letra:

| Escala | Largura | Uso |
|---|---|---|
| 3x | 1800 px | e-mail, leitura no monitor |
| **4x** | **2400 px** | padrão: bom no monitor e aceitável no celular |
| 6x | 3600 px | celular, projeção, quem vai dar zoom |

Medido: o 6x tem **o dobro de detalhe real** do 3x ampliado (nitidez de borda
21,0 contra 10,6). A exportação é feita em fatias para não estourar a memória do
navegador em 6x — o resultado é idêntico ao render inteiro (diferença máxima de
0 pixel).

> **Para celular, prefira o PDF.** O PNG é raster: quando o zoom passa da
> escala escolhida, ele borra. No PDF o texto continua vetor e amplia para
> qualquer tamanho.

A figura também aparece na tela com a instrução "botão direito → Salvar imagem
como", caso o download seja bloqueado.

---

## Rascunho automático

Tudo que você digita é salvo no navegador. A gravação é agrupada: enquanto
você digita, o painel espera a pausa e grava uma vez; ao fechar a aba, grava o
último estado. Se fechar sem querer, ao reabrir o painel o rascunho volta e um
aviso aparece.
O rascunho é **por navegador e por pasta**: não vai para o Drive junto com o
arquivo. Para preservar uma edição, use **Baixar JSON** e guarde em `historico/`.

> Atenção: uma vez restaurado, use **Carregar exemplo** ou importe o CSV de novo
> para começar outra edição com dados limpos.

---

## Levar para outro computador

Tudo é arquivo: não há banco, serviço nem instalação. Há dois pacotes:

```bash
python3 src/empacotar.py --com-chat --com-sessoes   # completo, 6,5 MB (painel + scripts)
python3 src/empacotar.py --email                    # só o que abre sem instalar, 6,4 MB
```

```bat
py src\empacotar.py --com-chat --com-sessoes
py src\empacotar.py --email
```

| Pacote | Leva | Use quando |
|---|---|---|
| `FAROL-transporte` | painel, docs, dados, saídas, `src/` completo | canal aprovado: Teams, OneDrive, pasta de rede, pendrive |
| `FAROL-email` | painel, docs, dados, saídas e transcrições `.md` | anexo de e-mail (sem scripts) |

**Nenhum dos dois contém extensão bloqueada por filtro de e-mail.** O
`src/vendor/html2canvas.min.js` não viaja: o `painel-farol.html` já traz a
biblioteca embutida, e o `build_painel.py` a recupera de lá quando o vendor não
existe (rebuild verificado byte a byte idêntico). Se quiser o vendor junto:

```bash
python3 src/empacotar.py --com-vendor   # volta a conter .js
```

### Pelo e-mail (e o `.bak`, se o gateway bloquear)

1. Anexe `FAROL-transporte-....zip` — já passa no filtro por extensão.
2. Se o gateway bloquear **pelo tipo do arquivo**, renomeie o anexo para
   `....zip.bak`, envie, e na empresa renomeie de volta e extraia.
   No Explorer: `Exibir > Extensão de nomes de arquivos` (deixe marcado) e F2.
   No prompt: `ren FAROL-transporte-....zip FAROL-transporte-....zip.bak`
3. Se nem isso passar, anexe **apenas `painel-farol.html`**: é autossuficiente.

> Renomear não altera o conteúdo. Confirme com o TI se a política interna
> permite esse caminho — alguns gateways tratam arquivo renomeado como
> tentativa de burla e quarentenam a mensagem.

**Não compacte a pasta inteira à mão**: `chat.json`, `chatv2.json` e `chat4.json`
somam dezenas de MB e não servem no destino. O `--com-sessoes` converte os
exports em ~47–91 KB por conversa.

### Histórico do chat no VS Code

O export do chat tem o formato interno das sessões do VS Code (version 3,
`requests[]`), mas sem os campos de identificação. O script recompõe e instala:

```bash
# no computador de destino, com a pasta já aberta uma vez no VS Code
py src\chat_para_vscode.py instalar historico\vscode-chatSessions .
```

```bash
# ou, a partir do export bruto
python3 src/chat_para_vscode.py restaurar chatv2.json "pasta do workspace"
python3 src/chat_para_vscode.py resumo chatv2.json historico\chat.md
```

O `restaurar`/`instalar` grava `<id>.json` **e** `<id>.jsonl` dentro de
`workspaceStorage/<hash>/chatSessions/`, procurando a pasta certa pelo
`workspace.json` (o nome é um hash interno do VS Code, não reproduzível).

No Windows o registro vem como `file:///c%3A/Users/...`; o script converte a
URI, aceita unidade de rede (`\\servidor\share`) e compara sem diferenciar
maiúsculas. Para ver o que ele encontrou na máquina:

```bat
py src\chat_para_vscode.py listar
```

> O VS Code não tem importação oficial de sessão. Isso usa os arquivos que ele
> lê e funciona enquanto o formato não mudar — por isso o zip leva também a
> transcrição em `.md`, que serve como contexto para qualquer chat.

---

## Massa de teste (ingestão)

Para ver o motor trabalhando com volume — e para testar sem tocar em dado real —
existe `ingestao/`, com 450 histórias do Jira, 320 incidentes, 90 CHG e 160
tarefas já gerados:

```bash
python3 ingestao/gerar_massa.py              # repõe a massa padrão
python3 ingestao/gerar_massa.py --escala 3   # 1.350 histórias, teste de limite
python3 ingestao/gerar_massa.py --limpar     # apaga os CSV
```

O passo a passo do teste de carga, com os números esperados em cada etapa, está
em `ingestao/LEIA-ME.md`.

---

## Versão completa com data e hora

Antes de fechar uma edição (ou antes de mexer no motor), gere uma versão
inteira em uma pasta do projeto:

```bash
python3 src/versionar.py                  # versoes/FAROL-2026-12-12-094500/
python3 src/versionar.py --rotulo q4s5    # .../FAROL-2026-12-12-094500-q4s5/
python3 src/versionar.py --listar         # o que já existe
python3 src/versionar.py --limpar 10      # mantém as 10 mais novas
```

```bat
py src\versionar.py --rotulo q4s5
```

A pasta leva **tudo**: `painel-farol.html` já construído, `src/` com o vendor
do html2canvas, `dados/`, `entrada/`, `saida/`, `historico/` e a documentação.
Serve para abrir a peça daquele momento sem reconstruir nada, comparar duas
edições ou voltar atrás.

Cada versão recebe um `MANIFESTO.txt` escrito por último: enquanto ele não
existe, a cópia não terminou e a pasta não conta como versão. É a mesma
proteção do backup contra a pasta do Drive entregar cópia incompleta.

| Ferramenta | Onde | Para quê |
|---|---|---|
| `versionar.py` | `versoes/` | versão apresentável, com data/hora, para arquivar e comparar |
| `backup.py` | `.backup/` | estado de trabalho, rotativo, para desfazer uma alteração |

---

## Backup e rollback

```bash
bash src/backup.sh criar       # snapshot agora
bash src/backup.sh listar      # lista os snapshots
bash src/backup.sh restaurar   # volta o mais recente
bash src/backup.sh restaurar 3 # volta o 3º da lista
bash src/backup.sh limpar 20   # mantém só os 20 mais novos
```

No Windows (sem bash):

```bat
py src\backup.py criar
py src\backup.py listar
py src\backup.py restaurar 3
py src\backup.py limpar 20
```

Snapshots ficam em `.backup/<data-hora>/` e incluem um `MANIFESTO.txt` com
data, host e a lista de arquivos. A restauração **salva o estado atual antes**
de sobrescrever, então um rollback errado também é reversível.

---

## Gerar a figura pela linha de comando

Útil quando o JSON já existe (edição recorrente, automação, CI):

```bash
bash src/render_png.sh dados/dados-baremetal-q4s4.json saida/figura.png 3
```

> **Salve sempre em `saida/`.** É a pasta de artefatos versionada; PNG exportado
> solto na raiz (`farol-*.png`) é ignorado pelo Git de propósito — são 2 a 3 MB
> por arquivo e o `git add -A` levava junto sem avisar.

No Windows, com o Python per-usuário (não precisa de administrador, de pip nem
de bash) — o script procura Chrome ou Edge sozinho:

```bat
py src\render_png.py dados\dados-baremetal-q4s4.json saida\figura.png 6
py src\render_png.py dados\dados-baremetal-q4s4.json saida\farol.pdf
```

A escala vai de 2 a 6. Se o arquivo de saída terminar em `.pdf`, o script gera
**PDF vetorial** com a página do tamanho exato da peça (450 × 2529 pt no Q4S4,
108 KB), em vez de PNG.

Se o navegador não for encontrado, aponte a variável `CHROME`:

```bat
set CHROME=C:\Program Files\Google\Chrome\Application\chrome.exe
```

Os dois scripts usam o mesmo renderizador do painel, medem a altura real do
documento e capturam em 3x com o navegador headless. Requer `google-chrome`
ou `chromium` (Linux/macOS) ou Chrome/Edge (Windows).

Pipeline completo a partir do JSON:

```bash
python3 src/gerar_farol.py dados/dados-baremetal-q4s4.json saida/farol.html
```

---

---

## Edição para celular (cards)

A figura normal tem 600 px de largura, e o corpo de texto ocupa **1,8% da
largura**. No celular isso dá ~7 px por letra: nenhuma escala de exportação
resolve, porque não há detalhe para revelar — e o WhatsApp ainda reduz a
imagem para ~1600 px e recomprime, o que anula o ganho do 6x.

Para celular existe uma **edição em cards**: 1080 × 1350 px (4:5), um assunto
por tela, com texto entre 34 e 104 px — **3% a 9,6% da largura**.

```bash
**Direto do painel:** escolha a escala ao lado do botão (`cards 1x · 1080×1350`
ou `cards 2x · 2160×2700`), clique em **📱 Cards mobile** e depois em
**Baixar os cards (ZIP)**. A galeria mostra cada card antes de baixar, e cada
miniatura tem link próprio para baixar avulso.

O ZIP é montado no próprio navegador (sem biblioteca extra, sem servidor) e
leva `card-01-capa.png` … `card-09-proxima.png`, prontos para arrastar no
WhatsApp ou colar no corpo do e-mail.

**Pela linha de comando** (mesmo layout, para lote ou automação):

```bash
python3 src/mobile.py dados/dados-baremetal-q4s4.json saida/mobile      # 1080×1350
python3 src/mobile.py dados/dados-baremetal-q4s4.json saida/mobile 2    # 2160×2700
python3 src/mobile.py dados/dados-baremetal-q4s4.json saida/mobile --pdf
```

```bat
py src\mobile.py dados\dados-baremetal-q4s4.json saida\mobile 2 --pdf
```

O CLI também gera `farol-mobile.pdf` (um card por página).

| Card | Conteúdo |
|---|---|
| capa | marca, sprint, headline, 4 KPIs |
| destaques (1 por card, 2 entregas) | pilar, título, ANTES → AGORA, público |
| pilares | barras de progresso por pilar |
| fora do plano | PLUS+ (largura toda) |
| BAU | volume absorvido, SLA e onde a demanda se concentra |
| atenção | 2 riscos por card, com dono e prazo |
| próxima | o que entra na sprint seguinte |

Cada card tem 1350 px de altura — **abaixo do limite de recompressão do
WhatsApp**, então chega com os pixels do desenho.

| Formato | Texto na tela (390 pt) | Zoom até borrar |
|---|---|---|
| figura 3x (1800 px) | 7,2 px | 4,6x |
| figura 6x (3600 px) | 7,2 px | 9,2x (mas o WhatsApp reduz antes) |
| **card mobile (1080 px)** | **12,3 px** | 2,8x |

Para **colar no corpo do e-mail**, os cards também servem: são PNG comuns. Se a
mensagem for uma peça única, use a figura 4x/6x ou o PDF.

---

---

---

## Consultas prontas: Jira e ServiceNow

O botão **🔎 Consultas (Jira · ServiceNow)**, ao lado do prompt de IA (etapa 3),
abre uma janela com quatro campos — projeto, sprint, início e fim — e devolve,
pronto para copiar:

- **JQL** com quatro consultas: base da sprint, só o que fechou (destaques),
  entregas não planejadas (PLUS+) e cards com `Atenção:` no comentário;
- **filtro do ServiceNow** na janela da sprint, nas duas formas: legível e
  encoded (para colar na barra de filtro);
- **o que o painel faz** com cada retorno (quais colunas exportar e como cada
  uma é usada).

Os campos de data vêm preenchidos com a **janela da sprint** da etapa 5
(`Sprint início` / `Sprint fim`). Mudou o campo, a consulta é recalculada.

---

---

## A prévia acompanha o que você está editando

Ao abrir uma etapa (ou clicar num campo), a prévia **rola até o bloco**
correspondente e pisca um contorno no ponto:

| Etapa | Leva a prévia para |
|---|---|
| 1 Importar, 2 Mapear, 3 Curadoria, 4 Preencher | Destaques da sprint |
| 5 Capa, headline e KPIs | Capa |
| 6 Radar de atenção | Radar de atenção |
| 7 Visões e blocos | Progresso por pilar |

O controle **seguir** na barra do canto inferior direito liga e desliga isso —
útil quando você quer rolar a peça por conta própria.

---

## Quantos CSVs? Na prática, **um só**

A pergunta que mais aparece. A resposta curta: **um arquivo do Jira resolve a
edição inteira**, desde que ele traga a sprint anterior, a atual e a próxima.

```
project = FAROL AND sprint in ("Q4S4", "Q4S5", "Q4S6")
ORDER BY sprint DESC, status ASC, key ASC
```

Esse export único alimenta tudo:

| O que sai dele | De onde |
|---|---|
| **Sprint desta edição** e **próxima sprint** | as sprints distintas da coluna `Sprint` (a penúltima é a que fechou, a última é a próxima) |
| **Destaques** e contas (encerrados/abertos/transbordo) | cards da sprint desta edição |
| **Próxima sprint — itens** | cards que estão na sprint seguinte |
| **Evolução por sprint** | todas as sprints com data no arquivo (por isso a anterior vale a pena) |

Só os cards da sprint que fechou entram pré-marcados como destaque: a sprint
anterior serve ao gráfico de evolução, não vira card da peça.

### Quando usar mais de um arquivo

Só quando os dados vierem de **JQLs separados** (base + não planejadas +
atenção) ou de recortes com colunas diferentes. Aí o botão
**somar com o que já está importado** existe — e já vem **marcado**:

- cards com a mesma `Issue key` **não duplicam** (o primeiro vence);
- os arquivos podem ter **colunas diferentes**: cada um é encaixado no
  cabeçalho já importado pelo **nome** da coluna (`Key` cai em `Issue key`,
  `Resumo` em `Summary`). Coluna que o arquivo novo não traz fica vazia;
- os dados já preenchidos de um card são preservados quando ele reaparece;
- a etapa 1 mostra **“n arquivo(s) · linhas · sprints”** para você conferir o
  que está somado.

Como a soma é o padrão, começar uma edição nova com o CSV da sprint seguinte
**somaria** ao anterior. Para isso existe **🧹 começar do zero** (etapa 1):
descarta os CSVs e os cards, mantém capa, KPIs, pilares e radar.

### BAU: dois blocos, cada um com vários arquivos

O BAU fica na etapa 5, em **dois blocos** — e **sempre soma**, sem duplicar o
`number`:

```
Bloco "Incidentes"                 Bloco "CHG e tarefas de mudança"
incidentes-semana1.csv             change_request.csv
incidentes-semana2.csv             change_task.csv
        ↓                                  ↓
3 incidentes, SLA 67%              1 CHG + 1 tarefa
        └──────────── nota do BAU ─────────┘
   3 incidentes · 1 CHG · 1 tarefa · SLA 67% · dcrj2-esx08 3
```

Por que dois blocos: cada tabela do ServiceNow exporta com as **suas** colunas
(`incident` tem `made_sla`; `change_request` tem `risk`; `change_task` tem
`parent`). Comparar cabeçalho entre blocos diferentes só daria erro. Dentro de
um bloco, **arquivos com colunas diferentes são aceitos** — o que precisa ser
igual é a tabela.

- **Importar incidentes** / **Importar CHG**: somam ao bloco sem repetir o
  `number` e limpam a caixa para não reimportar por engano.
- **limpar**: zera só aquele bloco. **limpar tudo**: zera os dois.
- Incidente vira atendimento; `made_sla` vira SLA; `category` vira
  "onde a demanda se concentra" e `cmdb_ci` vira a nota dos ativos. CHG e
  tarefas entram **somados no mesmo número** do BAU.
- Na peça o BAU tem **bloco próprio** (`BAU · Service Now`): volume com a
  quebra por tipo, SLA como *dentro do combinado*, barras por categoria e a
  nota. Nada de "ofensor" nem de cor de alerta — atendimento alto é trabalho
  entregue, não falha do time.
- O **volume é tudo absorvido** (incidente + CHG + tarefa): o número grande
  tem de bater com a quebra ao lado.

### Recorte do ServiceNow: a janela da sprint

O export do ServiceNow costuma trazer **30 dias**; a peça é de **uma sprint**.
Sem recorte, o BAU soma chamado de outras sprints e o número deixa de ser
comparável. O motor recorta pela janela, nesta ordem de prioridade:

1. **Sprint início / Sprint fim** preenchidos na etapa 5 (você digitou);
2. colunas `Sprint Start` / `Sprint End` do Jira, se o export trouxer;
3. **datas dos cards daquela sprint** (coluna “Data do card”, etapa 2) —
   é o automático: importou o Jira e as datas aparecem sozinhas;
4. nada → o motor **avisa** que está somando o arquivo inteiro.

O recorte vale para o **BAU e só para ele** — cards, radar e destaques já são
da sprint pelo campo `Sprint`. Não há recorte de ServiceNow por sprint porque
o export não traz a sprint: ele traz data, e data é o que se usa.

| Situação | O que o bloco mostra |
|---|---|
| janela definida | `Recorte da sprint: 01/10/2026 a 14/10/2026 (datas dos cards) · 122 de 570 registros · 448 fora da janela` |
| sem janela | `Sem janela definida: o BAU soma o arquivo inteiro. Informe o início e o fim da sprint (etapa 5).` |

Botões na etapa 5: **Usar as datas dos cards** (força a inferência) e
**Sem recorte** (para conferir o export inteiro). Digitar uma data à mão assume
a janela: o motor para de sobrescrevê-la.

### Como ter certeza de que o BAU é desta sprint

O painel **Recorte do ServiceNow** é feito para ser conferido, não para ser
acreditado. Ele mostra quatro provas:

| Prova | Exemplo |
|---|---|
| de onde saiu a janela | `coluna Resolved, cards de Q4S4` |
| quantos entraram | `122 de 570 registros contados · 448 fora da janela` |
| a faixa de datas do que foi contado | `datas do que foi contado: 01/10/2026 a 14/10/2026` |
| quais ficaram fora | `INC10001 19/09/2026 · INC10002 23/09/2026 · …` |

Com isso você bate dois números do export do ServiceNow contra a lista de
"fora" e sabe se o recorte está certo. Duas armadilhas têm aviso próprio:

- **datas digitadas que não cruzam os cards da sprint** → âmbar:
  *"as datas informadas não cruzam as datas dos cards desta sprint (01/10 a 14/10)"*;
- **janela que não pega ninguém** → vermelho: *"nenhum registro na janela — as
  datas estão erradas; use «Usar as datas dos cards»"*. Sem esse aviso, um erro
  de digitação zeraria o BAU em silêncio.

### Notas de leitura (o "disclaimer" de cada número)

Quem recebe a peça lê no celular ou no Outlook. **Tooltip não funciona nesses
lugares**: o Outlook remove o atributo `title=` e no celular não existe hover.
Por isso a explicação é **texto visível**, 9.5px, uma linha no pé do bloco:

| Bloco | Nota |
|---|---|
| BAU | *SLA = % dos chamados que o ServiceNow marcou como dentro do combinado, nesta janela. Volume = incidentes + CHG + tarefas da janela da sprint.* |
| Progresso por pilar | *% = entregues ÷ planejados do pilar. PLUS+ e cancelados não entram na conta.* |
| Resumo do quarter | *Acumulado das sprints do quarter; card que aparece em duas sprints conta uma vez.* |
| Próxima sprint | *Cards já planejados para a próxima sprint, comparados com esta edição.* |

A nota é o que permite o número ser curto no card e, ainda assim, não gerar
dúvida de interpretação em quem só tem 3 segundos de leitura.

**Sem botão na peça.** O CTA "Ver o farol completo" foi removido: ninguém clica
em botão de e-mail no celular. No lugar dele ficou a nota que explica a lista —
a peça tem de se explicar sozinha, sem segundo clique.

### "O BAU sumiu do painel" — três causas, 10 segundos para identificar

**Causa mais comum, e já corrigida na raiz:** as datas da sprint ficavam
herdadas da base anterior (o exemplo usa 27/11 a 10/12). Ao importar um CSV de
outra janela, o recorte zerava tudo. **Base nova agora zera `Sprint início/fim`**
e a janela é inferida das datas dos cards novos.

| Sintoma | Causa | O que fazer |
|---|---|---|
| Etapa 5 mostra `0 de N registros contados` em vermelho | datas do recorte não cobrem a sprint | **Usar as datas dos cards** (ou limpar as datas) |
| E a peça mostra *"Nenhum atendimento na janela desta sprint"* | é o caso acima, agora **com explicação** — o bloco não sumia antes, some hoje só quando não há ServiceNow importado | idem |
| Etapa 5 mostra `122 de 570` normal, mas o bloco não está na peça | bloco desligado na etapa 7, ou a visão é **Impacto** (que por desenho não tem BAU) | religar o bloco, ou voltar para Completa/Operação |
| Nenhum registro importado | ServiceNow não entrou na base | importar o export na etapa 1 |

### Os três tiles da tela inicial são DESTA sprint

O número grande responde *"quantos dados eu tenho para a sprint que estou
escolhendo"* — trocar Q4S3 → Q4S4 no recorte muda os três na hora:

| Sprint | Jira (total) | …nos pilares | …PLUS+ | Incidentes | CHG + tarefas |
|---|---|---|---|---|---|
| Q4S3 | 46 | 37 | 9 | — | — |
| Q4S4 | **67** | **60** | **7** | 62 · SLA 89% | 45 |
| Q4S5 | 56 | 46 | 10 | — | — |

O tile do Jira mostra a divisão **dentro dos pilares × fora do plano**
(`Q4S4 · 60 nos pilares P1–P4 · 7 PLUS+`): é o mesmo corte que o bloco
*Planejado × não planejado* detalha depois.

O **total do arquivo** fica no subtítulo (`de 320 no arquivo`, `210 linhas no
arquivo · 5 sprint(s)`), para não confundir o que foi importado com o que entra
na peça. Se o número grande for 0 com arquivo cheio, o problema é a janela.

**Detalhe da inferência:** card de **transbordo** (`Q4S4, Q4S5`) tem a data de
fechamento na sprint anterior e puxaria a janela para trás — em Q4S5 a janela
saía com 27 dias e o BAU dobrava (199 em vez de 102). Por isso a janela é medida
nos cards de **uma sprint só**; só se não houver nenhum ela usa os de transbordo.

Conferência independente (feita no CSV, fora do painel) desta massa: 65
incidentes + 21 CHG + 36 tarefas = **122**; SLA **89%**; **19** P1, **7** fora do
combinado; ativo que mais reincide `dcsp1-esx03` com **16**. Bate com o que a
peça mostra.

Detalhes que evitam número errado:

- registro **fora** da janela não entra em número nenhum — nem no SLA, nem nas
  barras, nem nos sinais;
- tarefa de mudança **não tem data** no export padrão: ela herda a data do
  **CHG pai** (coluna `parent`);
- registro sem data e sem pai é contado à parte (`N sem data`) — não se deduz
  período;
- o "corte" dos sinais (chamado aberto há X dias) passa a ser o **fim da
  janela**, não o fim do arquivo.

### Sinais do BAU: o que foge do padrão

Abaixo das barras, o bloco mostra até cinco sinais. O ponto fica **âmbar** só
quando há desvio; quando está tudo dentro do esperado, o sinal diz isso com
todas as letras (não inventa alerta).

| Sinal | O que responde |
|---|---|
| incidentes fora do combinado | `33 de 320` — o SLA de 90% em número de chamados |
| P1 entre os incidentes | quantos críticos, e quantos furaram o combinado |
| ativo que mais reincide | o mesmo CI voltando (sintoma, não azar) |
| incidente ainda aberto | `18 de 19 · mais antigo com 68 dias` — chamado esquecido na fila |
| dia que concentra abertura | `terça · 19%` / `2,1x a média` — padrão de processo |

Dois campos do motor mudam a leitura:

- **SLA combinado (%)** (etapa 5, opcional) — preencha `95` e o primeiro sinal
  passa a comparar: *"SLA em 90% contra 95% combinados — 5 p.p. abaixo"*.
  Vazio, ele mostra só a contagem de fora.
- **`state`** no export de incidente — sem essa coluna o sinal de "ainda
  aberto" simplesmente não aparece. Não se deduz chamado parado a partir da
  data de abertura.

O corte de idade é a **maior data do arquivo** (mostrada embaixo do bloco como
*"corte em 28/10/2026"*), então o número não muda conforme o dia em que você
abre o painel.
- Se o export já vier com os dois tipos no mesmo arquivo (`sys_class_name`),
  basta um; o painel separa pela coluna de tipo.

Os dois blocos são independentes do **começar do zero** dos CSVs do Jira.

---

## Foco: motor × peça

No canto inferior direito há uma barra discreta com quatro modos:

| Botão | O que faz |
|---|---|
| **◧◨ ambos** | layout normal: etapas à esquerda, prévia à direita |
| **◧ só o motor** | esconde a prévia; as sete etapas ocupam a tela toda |
| **◨ só a peça** | esconde as etapas; a peça ocupa a largura toda, centralizada em 600 px |
| **⤢ tela cheia** | modo peça + tela cheia do navegador (Esc volta) |

Serve para trabalhar em dois tempos: preencher sem preview atrapalhando, e
depois revisar a peça sem o formulário ao lado.

---

## O que é imutável (vem do Jira) e o que você edita

| Campo | Origem | Editável? |
|---|---|---|
| **História no Jira** | `Summary` | não — é a verdade do sistema |
| **Pilar** | Epic/Labels/Component | sim (o CSV define, você corrige) |
| **PLUS+** | pilar de não planejadas ou label `plus` | **não** — só selo informativo |
| Status | `Status` | não |
| **Entrega / De / Para / Público / Contexto** | comentário ou prompt de IA | sim |

A coluna PLUS+ mostra `PLUS+` ou `no plano`. Para mudar de lado, a alteração é
no Jira (mover a história para o pilar de não planejadas, ou pôr a label
`plus`). Marcar isso à mão no painel criaria divergência entre a peça e o
sistema — por isso não existe mais o checkbox.

---

## O cabeçalho do painel

Da esquerda para a direita:

| Controle | O que faz |
|---|---|
| `exemplo · …` + **Carregar** | dados **fictícios** para você ver o painel montado. Não são os seus. |
| **Baixar JSON** | dados desta edição — é o arquivo que o CLI (`gerar_farol.py`, `render_png.py`) lê |
| **Baixar HTML** | a peça em HTML, para cliente de e-mail que renderiza bem |
| `2x … 6x` + **Exportar figura (PNG)** | a figura; 4x (2400 px) é o padrão |
| **PDF (vetor)** | página única, texto vetorial, zoom sem perda |
| `cards 1x/2x` + **📱 Cards mobile** | 9 telas 1080×1350 num ZIP, para WhatsApp |
| `🤖 Prompt para IA` | fica na etapa 3 (monta o prompt com os seus cards) |

**Os três exemplos**, que aparecem numa linha logo abaixo do cabeçalho:

| Exemplo | O que é |
|---|---|
| **baremetal** | squad de infraestrutura, 16 cards. Peça cheia, com brownfield e decomissionamento. |
| **banco** | squad de crédito, 6 destaques. Formato enxuto, com números de cliente. |
| **sprint completa** | sprint inteira de infraestrutura (17 cards) **já preenchida**: KPIs, radar com 4 itens e próxima sprint. É o modelo de "painel finalizado" — use como gabarito. |

---

## BAU do ServiceNow: export, não digitação

O BAU **não se preenche à mão**. No ServiceNow, monte um filtro da janela da
sprint e exporte CSV (lista → menu → *Export*):

```
opened_at >= início da sprint AND opened_at <= fim da sprint
AND (sys_class_name = incident OR sys_class_name = change_request)
```

Colunas úteis (o painel reconhece variações de nome):

| Coluna | Para quê |
|---|---|
| `number` | identificar o chamado |
| `type` / `sys_class_name` | separar **incidente** de **CHG** |
| `category` / `subcategory` | os ofensores ("Hardware - Memória 3") |
| `cmdb_ci` | correlação por servidor/recurso ("dcrj2-esx07 1") |
| `made_sla` | percentual de SLA |
| `short_description` | contexto |

No painel, **etapa 5**, cole na caixa **BAU — export do ServiceNow** e clique em
**Consolidar BAU**. Ele calcula e preenche:

- **BAU atendimentos** = número de incidentes (CHG fica de fora da conta do BAU,
  mas entra na nota);
- **BAU SLA** = % de `made_sla` verdadeiro **só entre incidentes**;
- **ofensores** = top 4 categorias, com contagem;
- **nota** = `7 incidentes · 2 CHG · SLA 71% · dcrj2-esx07 1 · …`.

Exemplo mínimo que já funciona:

```
number;type;category;cmdb_ci;made_sla
INC001;Incident;Hardware - Memória;dcrj2-esx07;true
INC002;Incident;Hardware - Memória;dcrj2-esx08;false
CHG001;Change;Hardware - Firmware;dcrj2-rack12;true
```

O que não existir no arquivo não é calculado — nada é estimado. Se o export não
tiver `made_sla`, o SLA fica em branco e você preenche à mão.

**Por que export e não digitar:** a categorização já existe no ServiceNow; o
valor está em **correlacionar** (quantos incidentes de memória, quais CIs
repetem). Digitar perde isso. Um "painel dedicado de BAU" seria um segundo
lugar para manter — o export dá o mesmo resultado em uma colagem.

---

## Pilar de "Entregas não planejadas" → PLUS+

Se no Jira existe um pilar chamado *Entregas não planejadas* (ou "Não
Planejado", "unplanned", "imprevisto", "fora do plano"), **não** o trate como
uma quinta frente:

- o painel reconhece o nome e marca **todos** os cards daquele pilar como
  **PLUS+** automaticamente;
- esses cards ficam no **pilar 0** ("Fora do plano"), que **não** ocupa uma das
  quatro frentes estratégicas nem entra no progresso por pilar;
- como card de destaque, eles mostram só o selo **PLUS+** (sem `PILAR n`);
- aparecem no bloco *Planejado × não planejado*, com a linha
  `no Jira: Não Planejado (3)` — a origem fica explícita para quem lê a peça.

Também vale para numeração: se o CSV trouxer `pilar 5`, ele é lido como o pilar
de não planejadas.

A label `plus`/`plus+` tem o mesmo efeito: o card vira **PLUS+** e vai para o
pilar 0, mesmo que a label traga também um `pilar n`. Entrega PLUS+ não ocupa
P1..P4 em nenhuma parte da peça (card, barras, mobile, prompt da IA e JSON do
CLI). Se em alguma edição você quiser apresentar um card desses dentro de uma
frente, troque o pilar dele para P1..P4 na etapa 3 — é uma decisão manual e vale
só para aquela edição.

### Quais nomes contam como "fora do plano" (etapa 7)

Como cada empresa nomeia o pilar à sua maneira, a lista é **editável** em
**etapa 7 · Fora do plano — nomes de pilar no Jira**. O padrão já cobre
`Não planejado`, `Não planejadas`, `Não previsto`, `Imprevisto`, `Fora do
plano`, `Fora do escopo`, `Demanda extra` e `Unplanned`.

- o casamento ignora acento, hífen, pontuação e caixa (`Não Planejado` =
  `nao planejado`);
- card cujo pilar está na lista vira **PLUS+** no pilar 0;
- se um desses nomes estava sendo usado como nome de uma frente (o painel adota
  nomes do CSV), ele volta ao nome padrão e deixa de disputar P1..P4;
- na etapa 3, a linha acima da tabela mostra quantos cards estão fora do plano
  e de qual pilar eles vieram.

### Os pilares vêm do CSV

Você **não precisa criar pilar nenhum**. O painel:

1. lê os valores distintos da coluna de Pilar/Labels/Epic;
2. se eles forem nomes (e não só `pilar 1..4`), usa esses nomes como os quatro
   pilares, na ordem em que aparecem;
3. se forem só números, mantém os nomes padrão, que você edita na etapa 7;
4. casa cada card com o pilar pelo **nome** (ignorando acento, hífen e
   maiúscula) e, se não achar, por palavra-chave; sem nada, cai no pilar 1.

O seletor de pilar de cada card (**etapa 3**) tem a opção `0 · Fora do plano
(PLUS+)` para o caso de o CSV não trazer essa informação: ao escolher 0 o card
passa a ser **PLUS+**; ao escolher P1..P4 ele entra na frente, como override
manual daquela edição.

---

## A narrativa de venda do card (o DE/PARA do Jira)

Cada card precisa se vender sozinho. O que o painel **não** pede para escrever
vem de relacionamentos do próprio Jira; o que vem de texto vai num bloco único
no **comentário da história** (ou na descrição, se o time preferir).

### O que já vem pronto do Jira — não escreva de novo

| Badge/elemento do card | Origem no Jira |
|---|---|
| `PILAR 1..4` | Epic Link, `component`, ou label `pilar 1`..`pilar 4` / `P1`..`P4` |
| `ENTREGUE` / `ABERTO` | campo `Status` (done/closed/concluído → entregue) |
| `PLUS+` | label `plus` na issue |
| Sprint da edição | campo `Sprint` |
| Dono do card | `Assignee` |

### O que vem do comentário — 6 campos, nesta ordem

```
Entrega: Conciliação automática de recebíveis
De: 4 h por lote
Para: 11 min
Público: 2.100 lotes/mês · backoffice
Contexto: Elimina a conferência manual de planilhas no fechamento contábil.
Atenção: nenhuma
Destaque: sim
```

| Campo | Vai para | Teto | Ideal | O que escrever |
|---|---|---|---|---|
| `Entrega:` | título do card | **60** | 45 | Verbo + objeto, sem jargão de sistema. É o que se lê primeiro. |
| `De:` | "de …" (cinza, riscado) | **30** | 20 | O **antes**, com número e unidade. |
| `Para:` | "→ …" (grande, branco) | **20** | 12 | O **depois**, com número e unidade. É o que vende. |
| `Público:` | linha em negrito | **60** | 40 | Quem sente + volume, separados por `·`. |
| `Contexto:` | parágrafo final | **110** | 90 | Por que isso importa; uma frase, sem adjetivo. |
| `Atenção:` | radar de atenção | **120** | 90 | O risco. `nenhuma` é diferente de vazio. |
| `Destaque:` | marca/desmarca o card | — | — | `sim` ou `não` — deixa a curadoria na mão do responsável. |

Os limites foram **medidos no card** (coluna de 260 px): título com 61
caracteres fecha em duas linhas, `Para:` com 27 cabe em uma linha, `Contexto:`
com 139 ocupa três. O painel mostra o contador `usado/teto` em cada campo e
avisa quando algum card passa do limite.

### Regras que fazem o card vender

1. **Todo `De:` e `Para:` tem número e unidade.** Sem número, o card vira
   descrição de tarefa e perde o lugar na peça.
2. **Mesma unidade dos dois lados.** `4 h → 11 min` (não `4 h → rápido`).
3. **`Público:` responde "quem sente e quanto".** `2.100 lotes/mês · backoffice`
   vale mais que "o backoffice".
4. **`Contexto:` é consequência, não feature.** "Elimina a conferência manual
   de planilhas" em vez de "nova tela de conciliação".
5. **`Atenção: nenhuma` é uma declaração.** Vazio significa "ninguém
   registrou", e o farol trata isso como ponto de atenção.
6. **Um card por entrega.** Se precisa de dois `De:`/`Para:`, são duas
   histórias.

### Rótulos aceitos pelo botão "Ler comentário"

| Campo | Também aceita |
|---|---|
| entrega | `O que entregamos:`, `O que foi entregue:`, `Resultado:` |
| de / para | dentro de `Impacto: antes -> depois \| público \| tipo`, ou linhas `Antes:` / `Depois:` |
| público | `Quem sente:`, `Impacto em:`, `Beneficiários:` |
| contexto | `Por que:` |
| atenção | `Risco:`, `Riscos:` |

---

---

## Fechar a sprint em 5 minutos

O gargalo nunca foi o painel — foi reescrever o card. Este é o caminho mais
curto, com ou sem IA:

| Min | O que fazer | Onde |
|---|---|---|
| 0–1 | Exportar o CSV do Jira da sprint que fechou | Jira → Exportar CSV |
| 1–2 | Arrastar o CSV no painel e conferir o mapeamento | etapa 1 e 2 |
| 2–3 | Marcar 4 a 6 cards como destaque | etapa 3 |
| 3–4 | **🤖 Prompt para IA → colar na IA → colar a resposta → Aplicar** | etapa 3 |
| 4–5 | Conferir os selos, a headline e um risco no radar | etapas 4, 5 e 6 |
| 5 | Visão **E-mail** → exportar PNG 3x (e/ou cards para o celular) | topo |

Sem IA, o mesmo fluxo funciona: preencha os três campos do card na etapa 4
(usa os exemplos clicáveis) ou escreva o bloco `Entrega/De/Para/...` no
comentário do Jira e use **Ler comentário**.

---

## Prompt para IA: o que ele é e como usar

O painel monta o prompt **com os cards reais do seu CSV** — você não escreve
nada à mão. Clique em **🤖 Prompt para IA** (etapa 3):

1. O painel mostra o prompt pronto, com as regras, os limites de caracteres e
   cada card com título do Jira, responsável e o texto atual.
2. **Copiar prompt** e cole no Copilot/ChatGPT corporativo.
3. Cole a resposta no campo da direita e clique em **Aplicar respostas**.
4. O painel reconhece blocos `### CHAVE`, preenche os campos e avisa quais
   chaves não encontrou.

O prompt que ele gera é este (a parte `ENTREGAS` é montada com o seu CSV):

```
Você é analista de comunicação de tecnologia. Reescreva a narrativa de venda
das entregas abaixo para o painel FAROL, lido por diretoria e por outras squads.

REGRAS
1. Português do Brasil, voz ativa, frase curta. Quem lê tem 30 segundos.
2. Traduza a entrega em resultado; não repita o título do Jira no campo Entrega.
3. Todo par De/Para tem número e unidade, e os dois lados medem a mesma coisa
   (tempo, volume, custo, percentual, capacidade).
4. Se o número não estiver no texto do card, escreva [confirmar] — nunca invente.
5. Proibido: robusto, sinérgico, excelência, transformador, jornada, solução,
   otimização.
6. Público = quem sente + volume, separados por " · ".
7. Contexto = a consequência de negócio em uma frase, não a funcionalidade.
8. Atenção = risco real com dono e prazo. Sem risco, escreva "nenhuma".
9. Destaque = "sim" só se a entrega tem De+Para com número; no máximo 6 no total.

LIMITES por campo (caracteres; acima disso o card quebra no layout)
Entrega 60 | De 30 | Para 20 | Público 60 | Contexto 110 | Atenção 120

FORMATO DA RESPOSTA — repita o bloco para cada chave, sem texto fora dele
### <CHAVE>
Entrega: ...
De: ...
Para: ...
Público: ...
Contexto: ...
Atenção: ...
Destaque: sim
```

Dois cuidados:

- **`[confirmar]` é proposital.** A IA não tem os números — ela só reorganiza o
  que está no card. Toda ocorrência de `[confirmar]` é uma pergunta para você.
- **A IA propõe, você decide.** `Destaque: sim` só marca o card; desmarque o que
  não quiser publicar. Nada vai para o Jira — o painel não escreve de volta.

---

## A tabela da curadoria

Cada linha mostra as duas versões, lado a lado:

| Coluna | O que é |
|---|---|
| **História no Jira** | o `Summary` original, somente leitura — a verdade do sistema |
| **Entrega (título da venda)** | o que aparece na peça, editável (vem de `Entrega:`) |

Assim dá para conferir se a narrativa ainda corresponde ao card real sem abrir
o Jira em outra aba.

---

## Radar de atenção: escolher item por item

O radar lê **três fontes** e você controla o que aparece:

1. **Itens manuais** (etapa 6): severidade, título, consequência, dono e pedido.
2. **Ler atenção dos cards**: cria um item para cada card com `Atenção:` no
   comentário, sem duplicar os que já existem.
3. **A caixa à esquerda de cada item** mostra ou oculta aquele item na peça,
   sem apagar o texto. Oculto fica esmaecido na lista e não sai na figura.

O bloco inteiro do radar também pode ser desligado nos chips acima da prévia.

---

## O que cada número significa

| Número | Regra |
|---|---|
| Encerrados | status que casa com done/closed/concluído/resolvido |
| Abertos | qualquer status que não é encerrado, cancelado ou transbordo |
| Transbordados | status com transbordo/carried/rollover |
| Cancelados | status com cancel/cancelado/descartado/won't do |
| Planejado | cards da sprint que não são cancelados nem PLUS+ |
| Fora do plano | cards com label `plus` |
| Progresso por pilar | entregues ÷ planejados do pilar, na sprint. **Cancelado e PLUS+ ficam fora** — eles vivem em *Planejado × não planejado*, então a soma dos quatro pilares bate com o "Planejado" daquele bloco |

Todo número sai do CSV. Se o JSON se contradisser, o gerador **aborta** com a
lista de inconsistências em vez de publicar uma peça errada.

---

## Estrutura

```
FAROL/
├── painel-farol.html              ← abra este
├── CONTEXTO.md                    ← contexto do projeto para o chat/IA
├── LEIA-ME.md                     ← este arquivo
├── entrada/
│   ├── modelo-farol.csv           ← formato esperado
│   └── exemplo-baremetal-Q4S4.csv ← CSV fictício da squad de Baremetal
├── saida/                         ← figuras e HTML aprovados
│   ├── figura-baremetal-q4s4.png     ← 1800 px (3x)
│   ├── figura-baremetal-q4s4-6x.png  ← 3600 px, para celular/zoom
│   └── figura-baremetal-q4s4.pdf     ← vetorial, zoom sem perda
├── dados/
│   ├── dados-q4s4.json            ← modelo de dados (banco)
│   └── dados-baremetal-q4s4.json  ← modelo de dados (Baremetal)
├── historico/                     ← arquive aqui as edições passadas
├── .backup/                       ← snapshots do script de backup
└── src/                           ← código-fonte
    ├── painel-src.html            (fonte legível do painel)
    ├── build_painel.py            gera ../painel-farol.html
    ├── gerar_farol.py             CLI: JSON -> HTML
    ├── render_png.sh              CLI: JSON -> PNG (Linux/macOS)
    ├── render_png.py              CLI: JSON -> PNG (Windows/Linux/macOS)
    ├── backup.sh                  snapshot / rollback (Linux/macOS)
    ├── backup.py                  snapshot / rollback (Windows/Linux/macOS)
    ├── empacotar.py               zip de transporte para outro computador
    ├── chat_para_vscode.py        historico do chat -> VS Code
    ├── icone-farol.png            128×128, fundo transparente
    └── vendor/                    html2canvas (MIT) — recuperável de painel-farol.html
```

### Editar o painel

```bash
python3 src/build_painel.py    # regrava painel-farol.html a partir de src/painel-src.html
```

---

## Marca

```
[farol]  FAROL Computing
         VISÃO PRODUTOS                    fechada em 09/12/2026
```

Campos na etapa 5: **Marca** (`FAROL`), **Complemento da marca** (`Computing`),
**Visão** (`Visão Produtos`) e **Ícone no cabeçalho** (mostrar / sem).

O nome se divide em três camadas, e isso é proposital:

```
FAROL Computing   → a marca (não muda nunca)
VISÃO PRODUTOS    → a lente (Produtos, Engenharia, ServiceNow, Dados)
Q4S4              → a edição (muda a cada sprint)
```

Trocar o ícone: substitua `src/icone-farol.png` (128×128, fundo transparente) e
rode o comando de conversão para `src/icone-farol.b64`, depois
`python3 src/build_painel.py`.

No **e-mail HTML** o ícone vai como imagem embutida (base64) e alguns clientes
bloqueiam. No **PNG** não há problema. Se for enviar HTML para fora, use
"sem ícone".

---

## Antes de disparar — checklist

- [ ] Abriu a figura no **Outlook desktop** (é onde o renderizador decide o jogo)
- [ ] Conferiu no **Gmail web** e no **Outlook mobile**
- [ ] Mínimo de 4 e máximo de 6 destaques
- [ ] Todo card de destaque tem `de → para` com número
- [ ] A headline tem número e público, e cabe em 12 palavras
- [ ] Há **um** risco honesto no radar, com dono e prazo
- [ ] Os valores em R$ podem ser vistos por outras squads
      (se não, troque por horas liberadas ou índice)
- [ ] O rodapé traz a fonte e o horário de fechamento

---

## Cores

Paleta no objeto `C` de `src/painel-src.html`. Validar os hexadecimais com o
brand guide oficial antes de publicar fora da diretoria.

| Uso | Hex |
|---|---|
| Fundo / banda / card / borda | `#0B0B0F` / `#14141A` / `#1E1E26` / `#2A2A34` |
| Marca | `#CC092F` + `#EE2E6B` (acento, nunca fundo de bloco inteiro) |
| Texto | `#FFFFFF` / `#C9C9D1` / `#8A8A96` |
| Entregue / atenção / risco | `#12B76A` / `#F79009` / `#F04438` |
| PLUS+ / BAU | `#FF7A1A` / `#2E90FA` |

---

## Limitações conhecidas

1. **Kanban em e-mail não existe.** Colunas de status em 600 px viram bagunça;
   por isso o bloco de status é uma grade de cards com selo.
2. **Imagem base64 é bloqueada por alguns clientes.** Por isso a peça principal
   é o PNG, não o HTML.
3. **O `de → para` não existe no Jira** a menos que esteja no comentário.
   É o único campo que exige escrita manual — e é o que faz a peça vender.
4. **O painel guarda rascunho no navegador**, não no arquivo. Para levar de um
   computador a outro, exporte o JSON.
5. **A evolução por sprint só aparece com 2+ sprints.** Com uma sprint só não
   existe histórico — o bloco é omitido em vez de inventado. Para tê-lo, basta
   o CSV trazer a sprint anterior junto (veja *Quantos CSVs?*).
6. **O CLI ignora os blocos desligados?** Não: o JSON exportado carrega a marcação
   de `vis`, e o gerador respeita. Mas o CLI não tem os campos de digitação, então
   ajustes finos de texto continuam sendo trabalho do painel.
