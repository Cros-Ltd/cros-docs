# Decisões — Cros (ledger + spec)

Toda linha `Ruling:` do ledger (`progress.md`) e toda
decisão do autor na spec, com data e motivo. "Orquestrador"
= Opus (planeja/orquestra/revisa); "autor" = dono do
projeto; "usuário" = idem nas escolhas de produto.

| Data | Decisão | Quem | Por quê | Custo se errado |
|---|---|---|---|---|
| 17/12 | Workspace = 5 git repos; T1+T2 num agente só, direto em Repos/ | orquestrador | Tarefas minúsculas e sequenciais | Refazer arquivos pequenos |
| 17/12 | Base híbrida: neo-lacros 160 (DRM/libseat, sem Weston) + complementos AuraDE | usuário (A) | Mais nova, mais leve, completa | Rebase 158→160 desperdiçado |
| 17/12 | Compositor hospedeiro (Smithay/Weston/labwc) permitido como plano B | usuário | Saída se o DRM direto falhar no essencial | Nenhum (é opção) |
| 17/12 | MVP = glibc; musl pós-MVP | autor | Entregar o caminho crítico primeiro | Reordenar tasks |
| 17/12 | Tema Cros ativo só na sessão Cros | autor | Não mexer nas outras sessões | Reordenar tasks |
| 17/12 | Nada pré-compilado; tudo do fonte | orquestrador | Reprodutibilidade e confiança no pin | Reordenar tasks |
| 17/12 | Só `xwayland-satellite`; sem sommelier | orquestrador | 1 processo, simples, testado | Reordenar tasks |
| 17/12 | Sem daemons platform2; QoL "funciona ao instalar" | orquestrador | Prioridade a instalar-e-usar | Reordenar tasks |
| 17/12 | NetworkManager e PipeWire são dependências obrigatórias | autor | Rede e áudio reais via pontes | Refazer pontes p/ outro backend |
| 17/12 | Contas = usuários Linux padrão; greeter próprio pós-MVP | autor | Sessão funciona em qualquer DM já | Retrabalho de login/OOBE |
| 17/12 | IBus/fcitx5/CJK fora do MVP | autor | Layout + compose bastam | Reabrir escopo de IME |
| 17/12 | Vale a licença declarada do neo-lacros (BSD-3), sem bloqueio | autor | PKGBUILDs declaram BSD-3; crédito no NOTICE | Remover código se autor contestar |
| 17/12 | Seguir em `t3-triage` sem worktree nova (T3 e T4) | orquestrador | Linha já fora do main; continua | Mover 1 commit / commits p/ branch própria |
| 17/12 | Shell scripts sem suite TDD commitada | orquestrador | Verificação = runs reais; repo sem harness | Sem regressão automática |
| 17/12 | Mapa estendido com variantes AuraDe/auraDe/Aurade/AURADE | orquestrador | Corpus exige; mapa era "mínimo" | Renome futuro inconsistente (baixo) |
| 17/12 | `.brand-gate-ignore` temporário p/ 0032+0034 e `SERIES*` | orquestrador | Hunks SOLTAR não podem ser editados; manifesto lista faixa | Gate cego p/ 2 arquivos / SERIES (baixo) |
| 17/12 | Out dir fora do src (`Build/out-glibc`) | orquestrador | Padrão do PKGBUILD neo-lacros | Re-gen dentro do src |
| 17/12 | Toolchain = clang+rust pré-compilados do Chromium + deps nix | orquestrador | Hermético onde importa, sistema onde não | Trocar p/ clang do nixpkgs |
| 18/12 | Fixes em `.patch` (1 commit/patch) + `cros-fix` no topo do src | orquestrador | Append-only; build.sh tolera extras; check-series destruiria o src | Rebase manual dos 8 |
| 18/12 | Skrifa FAILED tratado como transiente sob `-j20` | orquestrador | Rebuild isolado OK sem mudança | 1 passada perdida se reaparecer |
| 18/12 | Build dev só valida patches; pacote exige release com sysroot portátil | orquestrador | Binário dev tem interpretador /nix/store | Binário que não roda fora do NixOS |
| 18/12 | Ash + navegador = pacote único `cros-shell` (sem cirurgia Lumen) | autor | Separar exigiria fork do Chromium | Manter fork próprio p/ separar |
| 18/12 | Modo só-shell ligado por padrão (`CROS_SHELL_ONLY=1`) | autor | Ash não abre nem restaura o navegador | Mudar default na sessão |
| 18/12 | Links/arquivos abrem no app padrão da distro (`xdg-open`) | autor | Firefox/Chrome como apps nativos | Portar handlers próprios |
| 18/12 | Apps de 1ª classe incl. Flatpak (`XDG_DATA_DIRS` + portais) | autor | Launcher/shelf cobrem tudo instalado | Launcher incompleto |
| 18/12 | KibaOS/Lumen = plano B, só se o piloto estourar os 4 GB | autor | Corte remove exo/WebUI que o Cros mantém | Trocar base e perder Files/login |


