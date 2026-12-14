# Instruções do projeto FAROL Computing

Este arquivo é lido automaticamente pelo Copilot no VS Code em toda sessão.
Ele vale mais que qualquer suposição: se algo aqui conflitar com o que você
"acha" que o projeto faz, **o arquivo vence** — confirme no código.

## Antes de qualquer coisa

Leia, nesta ordem: [HANDOFF.md](../HANDOFF.md) (mapa e ciclo de trabalho) e
[CONTEXTO.md](../CONTEXTO.md) (decisões e armadilhas). Não reconstrua o
histórico por conta própria: está tudo lá.

## O projeto em uma frase

Painel de entregas de sprint que roda **offline num arquivo HTML único**
(`painel-farol.html`), alimentado por CSV do Jira e exports do ServiceNow, e
sai como PNG, PDF ou HTML de e-mail.

## Regras que não se quebram

1. **`painel-farol.html` é GERADO.** A fonte é `src/painel-src.html`. Editar o
   gerado é perder a mudança no próximo build.
2. **A peça é 600 px, `<table>`, CSS inline, sem JS.** Tem de sobreviver a
   Outlook e Gmail. Proibido: flex, grid, `<style>` com classe, SVG externo,
   `title=` (tooltip não existe em e-mail nem no celular).
3. **Nada de `str.format`** em `src/build_painel.py` ou `src/gerar_farol.py`
   sobre o fonte do painel: há chaves `{}` de CSS/JS em toda parte. Use
   `str.replace` com marcador (`<!--HTML2CANVAS-->`, `<!--BUILD-->`).
4. **Paridade obrigatória**: todo bloco/ajuste visual existe em `buildRowList`
   (painel) **e** em `src/gerar_farol.py` (CLI). Mudar um só cria divergência
   entre a tela e o e-mail.
5. **Não mexa no visual sem pedido explícito.** Quando pedirem, valide que os
   datasets de `dados/*.json` continuam gerando o mesmo HTML (exceto a parte
   pedida).
6. **Número não se inventa.** Campo ausente no CSV vira "sem dado" — nunca zero,
   nunca estimativa. Vale para KPI, BAU, radar e tema de headline.
7. **Regra do plano**: `sum(pilares.planejado) == nao_planejado.plano`. PLUS+ e
   cancelado não entram no plano.

## Ciclo de trabalho (sempre, antes de dizer que terminou)

```bash
python3 src/build_painel.py                      # regera painel-farol.html
python3 src/gerar_farol.py dados/dados-q4s4.json /tmp/saida.html   # CLI
```

Depois, abra `painel-farol.html` e confira o carimbo `BUILD` no cabeçalho — se
não mudou, é cache do navegador. Valide com os 4 CSVs de `ingestao/` (sprint
Q4S4) e compare com a tabela de números esperados em
[ingestao/LEIA-ME.md](../ingestao/LEIA-ME.md).

## Onde mexer

| Preciso mudar | Símbolo / arquivo |
|---|---|
| leitura do CSV do Jira | `MAP_GUESS`, `guessMapDe`, `processCsv`, `rebuildCards` |
| leitura do ServiceNow | `SNOW_CAMPOS`, `normSnow`, `consolidarBAU` |
| recorte do BAU pela sprint | `janelaDaEdicao`, `janelaDosCards`, `naJanela` |
| blocos e visões da peça | `BLOCOS`, `VISOES`, `PASSO_BLOCO` |
| headline e temas | `TEMAS`, `avaliarTema`, `valorDoGanho`, `gerarHeadline` |
| radar de atenção | `lerAtencaoDosCards`, `atencaoDaEdicao` |

## Dados

Tudo em `dados/`, `entrada/` e `ingestao/` é **fictício**. Nunca coloque export
real, nome de cliente, host de produção, credencial ou caminho da máquina no
repositório. Se precisar testar com dado real, use cópia fora do repo e apague
depois.
