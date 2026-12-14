# FAROL Computing

Painel de entregas de sprint que vira **peça de comunicação**: um arquivo HTML
único, offline, que transforma o CSV do Jira (e os exports do ServiceNow) em uma
página pronta para apresentar — e em PNG, PDF ou HTML de e-mail.

Não precisa de servidor, banco nem instalação: abrir o arquivo no navegador.

## Baixar

O arquivo pronto está versionado no repositório: **[`FAROL.zip`](FAROL.zip)**
(14,5 MB). Clique nele e use o botão **Download** (ícone de seta, à direita).

Esse caminho não passa por `codeload.github.com`, que algumas redes
corporativas bloqueiam — por isso o zip está no repositório em vez de só no
botão verde *Code → Download ZIP*.

Link direto, se preferir:
`https://raw.githubusercontent.com/edvaldonet/farol-v3/main/FAROL.zip`

Depois de extrair, o projeto inteiro está em `FAROL/`.

## Como usar (5 passos)

1. Abra **`painel-farol.html`** (duplo clique).
2. Clique em **▶ Preparar a entrega** e arraste os arquivos: o CSV do Jira e,
   se tiver, os exports do ServiceNow (incidentes, CHG e tarefas de mudança).
   Os arquivos são reconhecidos **pelo conteúdo**, não pelo nome.
3. Escolha a **sprint desta edição** no recorte que aparece.
4. Clique em **Gerar o primeiro painel** — headline, KPIs, destaques, radar,
   quarter e BAU já saem montados a partir da base.
5. Ajuste o que quiser nas etapas 3 a 7 e exporte (**PNG**, **PDF** ou **HTML**).

Quer ver antes de ter dados? O seletor de exemplo no topo carrega uma sprint
fictícia completa.

## O que ele entrega

| Saída | Para quê |
|---|---|
| Figura PNG | apresentação, Teams, WhatsApp (cards mobile de 1080×1350) |
| PDF vetorial | zoom infinito, impressão |
| HTML de e-mail | corpo de e-mail com layout em tabela, sem CSS externo |
| JSON da edição | reabrir a peça, versionar, ou gerar pelo CLI |

**Sete recortes da mesma base**, sem digitar nada de novo: **E-mail** (capa +
destaques + BAU, o que cabe no corpo da mensagem), Completa, Executiva, Produtos,
Operação, Infra e Impacto.

## Estrutura

```
HANDOFF.md             ← mapa para quem continua em outra máquina
painel-farol.html      ← o entregável (gerado; não editar à mão)
src/painel-src.html    ← fonte do painel (é aqui que se edita)
src/build_painel.py    ← painel-src.html + html2canvas → painel-farol.html
src/gerar_farol.py     ← renderizador CLI (mesmo desenho, sem navegador)
src/render_png.py      ← PNG/PDF por Chrome headless
src/versionar.py       ← snapshot datado do projeto inteiro
src/backup.py          ← backup/restauração com manifesto
dados/                 ← edições aprovadas (JSON) usadas como referência
ingestao/              ← massa de teste (CSVs fictícios) + passo a passo
entrada/               ← modelos de CSV de entrada
historico/             ← registro das decisões do projeto
saida/                 ← exemplos de saída já gerados
```

## Baixar em outra máquina (notebook da empresa)

```bash
git clone https://github.com/edvaldonet/farol-v3.git
cd farol-v3
```

**Não precisa instalar nada** para usar: abra `painel-farol.html` no navegador
(duplo clique). É o único arquivo necessário em campo — os demais são fonte,
teste e histórico.

Se pedir senha, use um **token** (GitHub → Settings → Developer settings →
Personal access tokens → Fine-grained, escopo `Contents: read` neste repo).
Com `gh` instalado: `gh auth login` e depois `gh repo clone edvaldonet/farol-v3`.

**Se a rede da empresa bloquear o GitHub**, o caminho é o pacote de transporte
(gerado na máquina de origem):

```bash
python3 src/empacotar.py        # zip de ~4 MB para OneDrive/Teams/e-mail
```

O que **não** vem no clone: `versoes/` (snapshots datados, ficam só na máquina de
origem — regenere com `python3 src/versionar.py`) e `.backup/`.

### Arquivo do banco ≠ arquivo daqui

O motor não depende de nome fixo de coluna: compara o cabeçalho sem acento,
aceita nome parcial e conhece sinônimos em inglês e português. Se ainda faltar
algo, **Modelo do arquivo** (etapa 5) aponta a coluna uma vez e guarda o mapa.

Para levar esse mapa entre máquinas: **Salvar modelo (.json)** aqui, **Carregar
modelo** lá — ou arraste o `.json` junto com os CSVs na tela de início.

> O histórico das decisões do projeto está em [CONTEXTO.md](CONTEXTO.md) e as
> conversas em [historico/](historico). É o que viaja: as sessões cruas do
> VS Code não, porque carregam caminho e usuário da máquina.

## Reconstruir

```bash
python3 src/build_painel.py            # regera painel-farol.html
python3 src/gerar_farol.py dados/dados-q4s4.json saida/farol.html
python3 src/versionar.py --rotulo minha-mudanca
```

## Documentação

- **[HANDOFF.md](HANDOFF.md)** — **comece por aqui em outra máquina**: mapa do
  código, as 6 regras que não se quebram e o passo a passo de cada ajuste
  (inclusive "a coluna do meu CSV tem outro nome").
- **[LEIA-ME.md](LEIA-ME.md)** — manual do operador: cada etapa, cada campo,
  o que a peça pode afirmar.
- **[.github/copilot-instructions.md](.github/copilot-instructions.md)** — regras
  que o Copilot lê sozinho em toda sessão (fonte, peça 600px, paridade, build).
- **[CONTEXTO.md](CONTEXTO.md)** — memória técnica: decisões, armadilhas,
  regras de negócio que já causaram bug.
- **[ingestao/LEIA-ME.md](ingestao/LEIA-ME.md)** — teste de carga do zero ao
  painel, com os números esperados.

## Dados

Tudo em `dados/`, `entrada/` e `ingestao/` é **fictício**: nomes de pessoas,
hosts, valores e números foram inventados para testar o motor. Nenhum dado real
de cliente, colaborador ou sistema de produção está neste repositório.
