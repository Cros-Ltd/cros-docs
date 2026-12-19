# Como a orquestração funciona

Quem faz o quê no projeto Cros, e onde fica a prova de cada
passo. Vale desde 2026-12-17; sem exceção registrada até
2026-12-19.

## Papéis

- **Opus (orquestrador).** Planeja, escreve os briefs, revisa
  cada entrega, verifica o resultado e faz o push. É o único
  que publica: todo commit dos agentes nasce sem push e só
  vai ao remoto depois da verificação do Opus.
- **Muse Spark 1.3 (esforço max).** Escreve código e docs —
  patches, sessão, helpers, empacotamento e estes documentos
  de processo. Um agente por tarefa, com brief próprio.
- **Muse Ember 1.1 (esforço max).** Analisa o prior art em
  `Labs/` antes de qualquer decisão de desenho: base
  híbrida, KibaOS/Lumen, piloto × prior art, produto/distro,
  compatibilidade. Análise lê tudo e escreve só no seu
  relatório.
- **Autor.** Decide produto (rulings com data em
  `progress.md`), instala e testa no Bluebird, e dá o aceite
  final — conferência no dispositivo é sempre o critério de
  aceite; caixa de teste prova mecanismo, não prova hardware.

## Rastro por tarefa

Toda tarefa deixa quatro pegadas, sempre nos mesmos lugares:

1. Brief em `.superpowers/sdd/<plano>/briefs/<tarefa>.md`
   (escopo, verificação exigida, "sem stash, sem subagents").
2. Linha `START`/`END` com modelo e esforço em `logs/runs.log`
   (horários UTC-3; é a fonte da `timeline.md`).
3. Relatório em `reports/<tarefa>.md`: causa, fix, evidência
   real de execução e o que conferir no dispositivo.
4. Commits pequenos no `main` de cada repo (um por
   componente/item), com a árvore limpa no fim.

Decisões de produto e do orquestrador vão para o ledger
(`progress.md`, linhas `Ruling:`) e daí para `decisions.md`.

## Regras duras

- Agentes nunca fazem push; o Opus verifica e publica.
- Sem stash e sem subagents nas tarefas de execução: o
  agente trabalha inline no repo indicado e entrega a
  árvore limpa.
- Caixas descartáveis para o que é arriscado: `cros-void`
  (build/empacotamento/teste), `cros-build` (release),
  caixas limpas por rodada (`cros-void-clean`,
  `cros-void-tar`) para a prova instala→confere→remove.
- Dispositivo piloto é do autor: nesta rodada quem instalou
  e testou no Bluebird foi ele; os agentes trabalharam em
  caixas e leram logs do dispositivo por `ssh` (somente
  leitura). Houve autorização para instalar `_N` de
  madrugada (ruling 19/12), mas na prática nenhum agente
  precisou usá-la.
- Portas de qualidade por tarefa: suítes do repo, `shellcheck`,
  `brand-gate.sh` e `check-attribution.sh` — tudo com saída
  real colada no relatório, nunca "deve passar".
