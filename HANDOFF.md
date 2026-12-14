# HANDOFF — continuar este projeto em outra máquina

Você abriu este repositório num computador diferente (ou numa sessão de chat
nova). Este arquivo existe para você **não precisar da conversa original**: em
10 minutos ele te dá o mapa, as regras que não se quebram e o passo a passo de
cada tipo de ajuste.

Ordem de leitura, se tiver tempo:

1. **este arquivo** (mapa e regras);
2. **[CONTEXTO.md](CONTEXTO.md)** — decisões, armadilhas, regras de negócio que
   já causaram bug (867 linhas, vale a leitura inteira antes de mexer);
3. **[LEIA-ME.md](LEIA-ME.md)** — manual do operador: o que cada bloco diz e o
   que a peça pode afirmar;
4. **[ingestao/LEIA-ME.md](ingestao/LEIA-ME.md)** — teste de carga com os
   números esperados (é o seu teste de regressão).

---

## O mapa em 30 segundos

```
painel-farol.html        ENTREGÁVEL gerado — nunca editar à mão
src/painel-src.html      FONTE do painel: é aqui que 99% das mudanças acontecem
src/build_painel.py      gera painel-farol.html (fonte + html2canvas embutido)
src/gerar_farol.py       renderizador CLI (HTML de e-mail) — paridade obrigatória
dados/*.json             edições aprovadas, usadas como referência
ingestao/*.csv           massa fictícia (180 Jira / 320 INC / 90 CHG / 160 tarefa)
```

Ciclo de trabalho, sempre:

```bash
# 1. editar src/painel-src.html
python3 src/build_painel.py          # 2. gera painel-farol.html
# 3. abrir painel-farol.html e conferir o carimbo BUILD no cabeçalho
python3 src/gerar_farol.py dados/dados-q4s4.json /tmp/saida.html   # 4. CLI
```

O carimbo `BUILD <data> <hora>` no cabeçalho existe para não confundir arquivo
antigo com código novo. Se ele não mudar depois do build, o navegador está com
cache: `Ctrl+Shift+R`.

---

## As 6 regras que não se quebram

1. **`painel-farol.html` é gerado.** Editar ele é perder a mudança no próximo
   build.
2. **A peça é 600 px, em `<table>`, com CSS inline e sem JS.** É o que sobrevive
   a Outlook/Gmail. Nada de flex, grid, SVG externo, `<style>` com classe nova ou
   `title=` (tooltip não funciona em e-mail nem no celular).
3. **Não use `str.format`** no build do painel: o fonte tem chaves `{}` de CSS e
   JS por toda parte. Use `str.replace` com marcador (`<!--HTML2CANVAS-->`,
   `<!--BUILD-->`).
4. **Todo bloco novo precisa existir nos DOIS renderizadores**: `buildRowList`
   (painel) e `gerar_farol.py` (CLI). Se só um mudar, a peça do e-mail divergir
   da que você viu na tela.
5. **Regra de negócio do plano**: `sum(pilares.planejado) == nao_planejado.plano`.
   PLUS+ e cancelado não entram no plano. O validador do CLI cobra isso.
6. **Número não se inventa.** Campo ausente no CSV vira "sem dado", não zero nem
   estimativa. Tema de headline, sinal de BAU e radar seguem a mesma regra.

Antes de dizer "pronto": abra o painel, importe os **4 CSVs de `ingestao/`**,
escolha **Q4S4** e compare com a tabela de números esperados em
[ingestao/LEIA-ME.md](ingestao/LEIA-ME.md). Se bater, você não quebrou nada.

---

## Ajuste nº 1 (o mais provável no corporativo): coluna com outro nome

**Sintoma:** ao arrastar o export do banco, o rodapé do arquivo mostra
`10/13 campos · faltou: categoria, ativo` — ou o bloco BAU aparece sem barras.

**Antes de mexer em código**, tente o caminho sem código: etapa 5 → **Modelo do
arquivo** → aponte a coluna no select. O mapa fica salvo e pode ser exportado com
**Salvar modelo (.json)** para reusar em outra máquina.

**Se o nome for recorrente** (o export sempre traz `u_categoria_infra`), a
mudança certa é acrescentar o sinônimo na tabela — 1 linha, sem tocar em lógica:

| O que | Onde |
|---|---|
| colunas do ServiceNow | `src/painel-src.html` → `const SNOW_CAMPOS = {...}` |
| colunas do Jira | `src/painel-src.html` → `const MAP_GUESS = {...}` |
| nome de pilar "fora do plano" | `DEFAULT_FORA` (também editável na etapa 7) |

Exemplo, dentro de `SNOW_CAMPOS`:

```js
categoria: {rotulo:'Categoria', nomes:['category','categoria','u_categoria_infra']},
```

Regras da comparação: sem acento, sem pontuação, aceita nome **parcial** só com
4+ letras (senão `id` casaria com "priorIDade"). Separador `,` `;` e tab já são
detectados.

---

## Ajuste nº 2: CSV com formato inesperado (duas tabelas, cabeçalho repetido)

Hoje a leitura assume **um cabeçalho + linhas**. Se o export do banco vier com
duas tabelas coladas ou cabeçalho repetido no meio:

- a leitura está em `lerSnow()` (ServiceNow) e `processCsv()` (Jira);
- o teste é sempre o mesmo: arraste o arquivo e veja `N registro(s) · X/13 campos`
  na lista da tela de início;
- escreva o caso no [CONTEXTO.md](CONTEXTO.md) (seção de armadilhas) **e** um
  teste em `ingestao/`, porque esse tipo de formato volta na sprint seguinte.

---

## Ajuste nº 3: bloco novo na peça

Checklist (fora dele, o bloco aparece num lugar só):

1. `BLOCOS` — a lista da etapa 7;
2. **todas** as entradas de `VISOES`;
3. `PASSO_BLOCO` + `BLOCO_ROTULO`;
4. `buildRowList` (painel) **e** `gerar_farol.py` (CLI);
5. `ancora('chave', …)` em volta da `section` para o foco motor↔peça funcionar;
6. se o bloco tem número que gera dúvida, `notaLeitura(...)` explicando embaixo.

---

## Onde ficam as coisas que você vai querer tocar

| Preciso mudar… | Arquivo / símbolo |
|---|---|
| texto, cores, layout da peça | `src/painel-src.html` → renderizadores (`secHead`, `kpiRows`, `section`) |
| blocos e visões | `BLOCOS`, `VISOES`, `PASSO_BLOCO` |
| leitura do CSV do Jira | `MAP_GUESS`, `guessMapDe`, `processCsv`, `rebuildCards` |
| leitura do ServiceNow | `SNOW_CAMPOS`, `normSnow`, `consolidarBAU` |
| recorte do BAU pela sprint | `janelaDaEdicao`, `janelaDosCards`, `naJanela` |
| radar de atenção | `lerAtencaoDosCards`, `atencaoDaEdicao` |
| headline / temas | `TEMAS`, `avaliarTema`, `valorDoGanho`, `gerarHeadline` |
| versão datada do projeto | `python3 src/versionar.py --rotulo <nome>` |

---

## Git no dia a dia (o que rodar e quando)

O repositório de distribuição é `github.com/edvaldonet/farol-v3` (público, para
download sem login). Clonando dele, `origin` já vem configurado. Comandos, do mais frequente para o menos:

| Quando | Comando |
|---|---|
| ver o que mudou | `git status --short` |
| ver a diferença em detalhe | `git diff` (ou `git diff --stat`) |
| **mandar mais uma vez para o GitHub** | `git add -A && git commit -m "o que você fez" && git push` |
| ver os últimos envios | `git log --oneline -5` |
| **começar a trabalhar em outra máquina** | `git pull` |
| desfazer o que ainda não commitou | `git restore <arquivo>` |
| voltar um arquivo ao último commit | `git checkout -- <arquivo>` |

O comando do push é três em um: `add` marca o que entra, `commit` grava o
retrato com mensagem, `push` envia. Mensagem boa diz **o que mudou e por quê**,
em uma linha — é o que você vai ler daqui a três meses.

**Duas máquinas = `git pull` antes de começar.** Se você mexer no notebook e
depois no desktop sem pull, o push é recusado (`rejected`). A correção é:

```bash
git pull --rebase      # traz o do remoto e reaplica o seu por cima
git push
```

Se aparecer conflito, ele é sempre no mesmo lugar: um arquivo que os dois lados
tocaram (normalmente `painel-farol.html`, que é gerado). Resolva rodando o build
de novo:

```bash
git checkout --theirs painel-farol.html 2>/dev/null; python3 src/build_painel.py
git add -A && git rebase --continue
```

## Backup: o que o Git cobre e o que ele NÃO cobre

Ter Git **não é ter backup**. São coisas diferentes:

| Situação | Git resolve? |
|---|---|
| "quebrei o código e quero voltar" | **sim** — `git log`, `git checkout <commit> -- <arquivo>` |
| "quero ver o que mudou na semana passada" | **sim** — `git log -p` |
| "perdi o notebook" | **sim, para o que está no GitHub** |
| "apaguei um arquivo que nunca commitei" | **não** |
| "o `.git` corrompeu" | **não** (sem cópia do remoto) |
| "quero a pasta inteira daqui a 3 sprints, com `versoes/` e dados locais" | **não** — `versoes/` está no `.gitignore` |
| "alguém deu `push --force` e apagou o histórico" | **não**, a não ser que alguém tenha o commit |

O que cobre os buracos, em ordem de custo:

1. **`python3 src/versionar.py --rotulo <nome>`** — snapshot datado do projeto
   inteiro (inclui `versoes/`, `dados/`, `ingestao/`). É o que já é feito a cada
   mudança relevante. Fica local, em `versoes/`.
2. **`python3 src/backup.py criar`** — cópia em `.backup/` com manifesto e
   restauração (`listar`, `restaurar N`, `limpar N`). Útil antes de mexer em algo
   arriscado, porque é um clique para voltar.
3. **O GitHub é a cópia fora da máquina.** Sem push, seu histórico existe só no
   seu SSD.

Regra prática: **commit a cada mudança que funciona; push no fim do dia;
`versionar.py` antes de mexer em algo grande.**

## Dados

Tudo em `dados/`, `entrada/` e `ingestao/` é **fictício**. Não coloque export
real, nome de cliente ou host de produção no repositório: o `.gitignore` não
protege contra isso, só a disciplina. Se precisar testar com dado real, use uma
cópia fora do repo e apague depois.

> **Instruções automáticas:** o VS Code lê
> `.github/copilot-instructions.md` em toda sessão. É o resumo executivo das
> regras deste arquivo — mantenha os dois coerentes ao mudar algo estrutural.

## Se você é o assistente lendo isto

- Confirme no código antes de afirmar; o `CONTEXTO.md` é fonte de verdade, mas o
  código pode ter evoluído depois dele.
- Mudança de visual só quando pedida — e, nesse caso, valide a peça dos
  `dados/*.json` (o HTML gerado deve ser idêntico quando a mudança não é visual).
- Rode o build e o CLI antes de dizer que terminou. Sem isso, não terminou.
