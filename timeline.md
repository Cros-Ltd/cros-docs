# Linha do tempo — Cros 2026-12-17 → 2026-12-19

Agentes Muse via `muse exec` (orquestração Opus); horários
de `logs/runs.log` (UTC-3). Código e docs por Spark 1.3,
análises por Ember 1.1, esforço max. Detalhe da orquestração
em `orquestracao.md`; diário do piloto em `pilot/diario-bluebird.md`.

| Quando | O quê | Agente | Resultado |
|---|---|---|---|
| 17/12 | Spec rev. 2 (híbrida) + plano SDD aprovados | Opus + autor | MVP = glibc; 11 tasks |
| 17/12 17:46–17:54 | T1+T2: 5 repos + rename-map/brand-gate | Spark (t1-t2, t2-fix) | pytest 13/13; gate 0 |
| 17/12 18:00–18:09 | T3 triagem: 177 patches em 4 classes | Spark (t3-triage) | TRIAGE.md (`cdfb3b3`) |
| 17/12 18:02–18:07 | Análise AuraDE × neo-lacros | Ember | Base neo + complementos AuraDE |
| 17/12 18:15–18:42 | T3 série glibc sem rebase | Spark (t3-series) | 87 OK / 49 FAIL |
| 17/12 18:48–19:18 | R1 rebase até aurade/0034 + cros/0015 | Spark (r1) | 104 OK / 33 FAIL |
| 17/12 19:22–19:57 | R2 rebase 0034→0076 + cros/0051 | Spark (r2) | 120 OK / 18 FAIL |
| 17/12 20:02–20:35 | R3 rebase 0077→fim + cros/0024 | Spark (r3) | 139 OK / 0 FAIL |
| 17/12 20:40–18/12 ~10:38 | T4 build v1 (ninja puro) | Spark (t4-build) | Interrompida em [16399/63018] |
| 18/12 02:24–02:31 | Análise KibaOS/Lumen | Ember | Rejeitado p/ MVP; plano B |
| 18/12 09:51 | check-series de confirmação | — | 143 OK / 0 FAIL |
| 18/12 10:38–14:33 | T4 build v2 (passadas `-k 0`) | Spark (t4-build-v2) | chrome linkado; smoke 7/7 |
| 18/12 14:33–14:38 | docs-process: 4 docs de processo | Spark | timeline/decisions/build/patches |
| 18/12 14:37–14:45 | fix-nested: SEGV sem delegate de display | Spark | `cros/0017`; Ash aninhado passa do init |
| 18/12 14:51–15:30 | T6 sessão (launcher, temas, portais) | Spark (t6-session) | suite 14/14; meson + DESTDIR OK |
| 18/12 14:51–15:46 | T5 helpers neutros (12 commits) | Spark (t5-helpers) | pytest 66 host + 66 musl |
| 18/12 14:51–19:56 | T4 release portátil (cros-build + sysroot) | Spark (t4-release) | chrome linkado; strip 700→400 MB; smoke 7/7 |
| 18/12 15:35–15:49 | T6 OOBE só no primeiro boot | Spark (t6-oobe) | login direto; suite 15/15 |
| 18/12 16:27–16:51 | T5b lacunas (áudio, session-control, PAM, runit) | Spark (t5b-gaps) | pytest 95; PAM por distro |
| 18/12 16:52–17:00 | T5c PAM genérico (`include login`) | Spark (t5c-pam) | 1 arquivo; provado em Void e Debian |
| 18/12 19:57–20:33 | Void e2e: primeira rodada no cros-void | Spark (void-e2e) | GREEN headless; 7 defeitos; `teste-void.sh` |
| 18/12 20:37–21:10 | pkg-void: tarball + `.xbps` `_1` | Spark (pkg-void) | 230 M + 209 M; prova em caixas limpas |
| 18/12 ~21:10 | `_1` no Bluebird | autor | Loop de crash da GPU no DRM real |
| 18/12 21:15–21:21 | fix-gbm: GBM da Mesa do sistema | Spark (fix-gbm) | rebuild 84 s; pacote `_2` |
| 18/12 21:28–21:41 | fix-touchpad: libinput + flag | Spark (fix-touchpad) | rebuild 20–38 s; pacote `_3` |
| 18/12 21:41–23:00 | bluebird-r2: 9 itens do piloto | Spark (bluebird-r2) | causa transversal; pacote `_4` |
| 18/12 23:14–19/12 00:50 | fix-myfiles: loop de login do `_4` | Spark (fix-myfiles2) | 2 crash fixes; pacote `_5` |
| 19/12 02:00– | bluebird-r3: apps nativos, escrita, áudio (em curso) | Spark (bluebird-r3) | item D commitado 02:15; `_6` pendente |
| 19/12 02:07–02:13 | Análise piloto × prior art | Ember (analysis-pilot) | `pilot/licoes-labs.md` |
| 19/12 02:11–02:16 | Análise produto/distro (KibaOS/Lumen) | Ember (analysis-distro) | `specs/produto-e-distro.md` |
| 19/12 02:53– | analysis-compat + este docs-process2 | Ember + Spark | Compat em curso; este commit |

Estado em 19/12 ~03:00: série 154 patches, pacotes `_1`–`_5`
no Bluebird, rodada 3 em curso (`_6` pendente). Falta conferir
no dispositivo: fim do loop de login, Arquivos em `$HOME`,
bateria/volume, `sudo`, teclado, idioma, e os itens da R3.
