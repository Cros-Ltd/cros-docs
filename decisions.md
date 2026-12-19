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
| 18/12 | Links/arquivos abrem no app padrão da distro (`xdg-open`) | autor | Navegadores como apps nativos | Portar handlers próprios |
| 18/12 | Apps de 1ª classe incl. Flatpak (`XDG_DATA_DIRS` + portais) | autor | Launcher/shelf cobrem tudo instalado | Launcher incompleto |
| 18/12 | KibaOS/Lumen = plano B, só se o piloto estourar os 4 GB | autor | Corte remove exo/WebUI que o Cros mantém | Trocar base e perder Files/login |
| 18/12 | Apagar árvores dev (`out-glibc`, `dest-glibc`, `src-160`) após o release passar | usuário | Disco; dev já cumpriu o papel | Recriar do tarball (~1h) |
| 18/12 | Integração com o sistema = um padrão Linux genérico; PAM faz `include login` | usuário | Uma regra p/ todas as distros | Distro sem `/etc/pam.d/login` precisa override documentado |
| 18/12 | OOBE só no primeiro boot; sistema instalado entra direto na sessão | autor (spec) | Instalado não é novo; `CROS_FIRST_BOOT=1` mostra o completo | Religar OOBE onde fizer falta |
| 18/12 | Esconder Play Store/ARC + descoberta estilo loja quando ARC desligado | usuário | Sem Google Play, sem vitrine de loja | Reexibir se o ARC um dia entrar |
| 18/12 | Nome exibido = GECOS ou login, nunca `@local.cros` visível; id interno mantido | usuário | Id é chave de perfil, não nome de gente | Renomear onde o id vazar |
| 18/12 | Account id = `USER@hostname` gravado no 1º login (revogada no mesmo dia) | usuário | Id legível ligado à máquina | Perfil novo se o arquivo sumir |
| 18/12 | Formato do account id EM ABERTO (hostname × escolha no boas-vindas × hash estável) | usuário | Decisão apodrece se apressada; decidir em brainstorming | Troca de formato migra perfil |
| 18/12 | Sem autostart via `~/.bash_profile`; boot direto só via greeter (Task 11) | usuário | Workaround em dotfile não é login | MVP = TTY + `cros-session` até lá |
| 18/12 | Cros não entrega navegador: esconder do launcher/shelf; links no padrão da distro via xdg | usuário | Motor sem codecs é navegador ruim; base do shell segue | Portar handlers próprios |
| 18/12 | Arquivos do usuário = pastas XDG/FHS reais; capturas em `Pictures/Screenshots` | usuário | Nada do usuário preso no perfil | Migrar o que ficar p/ trás |
| 18/12 | Task 11: sessão sem TTY controlador, `SIGINT` ignorado, sair só pelo menu | usuário | `Ctrl+C` no TTY mata a sessão hoje | Manter contenção documentada até lá |
| 18/12 | Teste em container com PipeWire+WirePlumber próprios (runtime privado), nunca o do host | usuário | Ash sob teste mutou o Plasma do host | Assumir vazamento até o fix fechar |
| 19/12 | Neutralidade reafirmada: não escolhe, não recomenda, não embarca navegador; docs e UI sem marca | usuário | Evita licença/codecs | Revisar texto que citar marca |
| 19/12 | Autorização p/ testar à vontade com o usuário dormindo (inclui instalar `_N` no Bluebird) | usuário | Piloto não para de madrugada | Reverter pacote se quebrar o uso |
| 19/12 | Escopo = horizontes "MVP polish" + "Desktop completo"; Distro depois; id de conta com o autor | usuário | Distro precisa de opinião do autor | Reabrir horizonte Distro na hora |
| 19/12 | SEM loja de nenhum tipo (nem atalho "Software"); relatório de hardware sob demanda | usuário | Loja não é papel do shell | Revogar a linha P2 do roadmap que previa o atalho |


