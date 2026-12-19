# Piloto Bluebird — problemas, decisões e estado

Dispositivo: Chromebook Bluebird (Celeron N4000, 4 GB, eMMC 29 GB),
Void Linux glibc + runit, firmware UEFI de terceiros. Pacotes do piloto:
`_1` inicial, `_2` GPU, `_3` touchpad, `_4` rodada 2, `_5` volta de
`Meus arquivos`. Este documento é a spec dos problemas achados em uso
real, a decisão para cada um e o estado. A comparação com o prior art
em `Labs/` e as recomendações detalhadas ficam em
`pilot/licoes-labs.md`.

Regras que valem para todos os itens:

- O motor que serve de base ao shell não é entregue como navegador do
  usuário: sem loja de apps embutida e sem ícone de navegador no
  lançador/prateleira. Links abrem no navegador padrão da distribuição,
  resolvido por `xdg-open`/`xdg-settings` e `mimeapps` — o Cros não
  escolhe, não recomenda e não embarca um navegador.
- Integração com o sistema = um padrão Linux genérico; ajuste por
  distribuição só quando inevitável e documentado.
- Conta do usuário = conta Linux comum da distribuição. O id interno
  `usuario@local.cros` é só chave de perfil; o nome exibido vem do
  sistema (nome completo do GECOS, senão o login).
- Arquivos do usuário moram nas pastas reais do sistema (`$HOME` e
  diretórios XDG do usuário), nunca presas dentro do perfil do shell.

## Causa transversal (rodada 2)

Cinco dos problemas da rodada 2 tinham a mesma raiz: a base neo-lacros
força `IsRunningOnChromeOS()` para verdadeiro sempre (patch
`neolacros/0014`), o que desliga silenciosamente toda adaptação de
Linux genérico condicionada a `!IsRunningOnChromeOS()` herdada do
projeto de origem em `Labs/`. A correção aplicada foi trocar cada
portão morto pelo interruptor de sessão das contas locais
(`--cros-enable-local-accounts`), que a sessão sempre passa. Itens
afetados: piloto 5 (áudio), 6 (Terminal), 7 (arquivos), 8 (Overview,
sem mudança) e 10. Toda correção nova sobre esse padrão deve usar o
interruptor de sessão, nunca o teste de runtime morto — e deve auditar
os vizinhos, porque os portões mortos restantes são a mesma classe de
erro (ex.: o bloco de serviços de desktop em `main_parts`, item 7).

## Tabela de estado

Status: **empacotado** = correção no pacote `_2`–`_5`, com prova em
caixa de teste; falta a conferência no Bluebird. **Em correção** =
agente `bluebird-r3` trabalhando agora sobre os commits marcados;
não editar esses repos por fora. **Em aberto** = decisão pendente.

| # | Problema no piloto | Decisão | Estado |
|---|---|---|---|
| 1 | GPU em loop de crash: biblioteca de GBM embutida sem nenhum driver | Usar a GBM da Mesa do sistema (`use_system_minigbm = true`) | Empacotado `_2` (`cros-shell@af65dcf`, `cros-packaging@33aee2b`) |
| 2 | Touchpad morto: nenhum conversor tratava o protocolo multitouch | Touchpad via libinput (`use_libinput`), sem daemon de gestos do sistema de origem | Empacotado `_3` (`ddc6bd6`, `9836510`, `cad9d0e`); gestos de 3/4 dedos seguem abertos (ver abaixo) |
| 3 | Roda do mouse não rolava | Converter `REL_WHEEL`/`REL_HWHEEL` no conversor evdev reserva (patch `cros/0023`) | Empacotado `_4` (`cda42b6`) |
| 4 | Ícone de bateria ausente: ninguém servia `org.chromium.PowerManager` | O daemon de energia do Cros passa a servir esse nome (propriedades de fonte em proto, brilho, tampa, suspensão via `login1`) | Empacotado `_4` (`cros-helpers@9ec9405`) |
| 5 | Sem slider/medidor de volume: cliente de áudio embutido nunca ligava | Cliente PipeWire por padrão em conta local (patch `cros/0020`) + sessão garante a pilha PipeWire/WirePlumber antes do shell (`cros-audio ensure`) | Empacotado `_4` (`3bfd88b`, `170967c`) |
| 6 | `sudo` recusado no Terminal (`NO_NEW_PRIVS`) | Shell local sem `NO_NEW_PRIVS` em conta local (patch `cros/0021`) | Empacotado `_4` (`7dd25e5`) |
| 7 | Arquivos: `Meus arquivos` devia ser `$HOME`, diretórios XDG, capturas em `Pictures/Screenshots`; loops de crash (`volume_manager` CHECK, `string_ordinal` CHECK); criar/copiar/colar não funciona | `Meus arquivos` = `$HOME` real (patch `cros/0022` como corrigido em `93e5419`); downloads no diretório XDG real; capturas em `Pictures/Screenshots`; montagem falha degrada sem crashar; pinos sem o navegador embutido sem crashar. Escrita (criar/copiar/colar/recortar/renomear/apagar) em correção na rodada 3 | Listagem e fim dos loops empacotados `_5` (`93e5419`, `e66083c`), provados em caixa; escrita **em correção (R3)** |
| 8 | Teclado: fileira superior e tecla de busca, layout XKB do sistema | Classificação interna por `i8042` mantida; restaura o atalho da tecla de Overview (patch `cros/0025`); sessão resolve o layout (`CROS_XKB_*` > `XKB_DEFAULT_*` > vconsole > rc.conf > localectl > `LANG`), exporta para apps nativos e semeia o método de entrada só no primeiro uso | Empacotado `_4` (`d363598`, `4dc43a8`) |
| 9 | Idioma devia seguir o sistema; trocar o idioma e reiniciar matava a sessão | Sessão deriva o idioma de `LC_ALL`/`LC_MESSAGES`/`LANG` (`CROS_LANG` força), passa `--lang` e semeia `intl.app_locale` sem atropelar a escolha feita na interface; `StopSession` do shim encerra quem chamou, como o gerente real | Empacotado `_4` (`6191bb4`, `c37c3d3`) |
| 10 | Loja de apps embutida, descoberta estilo loja e navegador embutido no lançador/prateleira; o Cros não pode escolher um navegador | Pinos padrão só arquivos/terminal/configurações; migração despinando loja e navegador embutido em perfis existentes; descoberta estilo loja escondida junto; links `http(s)` abrem no padrão da distribuição via `xdg-open`; sem lançador de navegador próprio | Empacotado `_4` (`84c0fb4`, `399c6a2`, `56b067d`); neutralidade reafirmada em `progress.md` (19/12) |
| 11 | Nome exibido vazava o id interno `…@local.cros`; formato do id segue em aberto | Exibido = nome completo do GECOS ou login, nunca o id (patch `cros/0027`); id interno mantido no MVP. Formato definitivo do id (hostname, escolha no boas-vindas ou hash estável) **em aberto** — decidir em sessão de brainstorming própria | Nome exibido empacotado `_4` (`52700f3`); formato do id **em aberto** |
| 12 | Boas-vindas só no primeiro boot em sistema já instalado | Sem `CROS_FIRST_BOOT=1`: semeia conclusão de boas-vindas + login direto (`--login-user`/`--login-profile`, sem `--login-manager`); com a variável, boas-vindas completa | Empacotado (`cros-session@4043ea4`), revalidado em `_4`/`_5` |
| 13 | `Ctrl+C` no TTY mata a sessão; login definitivo via gerenciador de login gráfico, sem systemd | MVP aceito: login no TTY + `cros-session`, sair pelo menu. Definitivo (Task 11): sessão sob gerenciador de login via `greetd`, sem TTY controlador, ignorando `SIGINT`; `turnstile`/serviços por usuário quando houver | **Em aberto (Task 11)**; regra registrada em `progress.md` (18/12) |
| 14 | Apps nativos não abrem: ambiente (`WAYLAND_DISPLAY`/`DISPLAY`) dos processos lançados, ponte X11 subindo antes do servidor exo, apps fora do lançador | Todo processo lançado recebe ambiente completo de sessão; ponte X11 só sobe quando o socket exo aceita conexão e reinicia se morrer; publicador XDG lista entradas de `XDG_DATA_DIRS` (inclui exportações Flatpak) com ícones | **Em correção (R3)** — base parcial já existe (`cros-session` monta `XDG_DATA_DIRS` com Flatpak e espera o socket uma vez); rodada 3 fecha ambiente, reinício da ponte e listagem |
| 15 | Teste em container silenciava o áudio do host (runtime compartilhado) | Teste mantém áudio, mas na pilha PipeWire+WirePlumber do próprio container, com diretório de runtime privado; nunca no servidor do host | **Em correção (R3)**; regra refinada em `progress.md` (18/12) |
| 16 | PAM por distribuição virava matriz de variantes | Um arquivo genérico `/etc/pam.d/cros` com `include login` nas quatro facilidades; distro sem `/etc/pam.d/login` ganha override documentado do empacotador | Empacotado (`cros-helpers@5269f81`), provado em Void e em sistema baseado em Debian |
| 17 | Gerente de sessão (shim) e tela preta | Shim `org.chromium.SessionManager` em barramento de sistema próprio (raiz); sem barramento de sistema, entrada aninhada sobe barramento privado antes do shell; pré-voo de GPU/renderização na sessão | Empacotado (`0ec020a`… shim, `658039c` aninhado, `cf715e2`/`aa82423` correções de socket/política) |
| 18 | Build: dev em Nix não roda fora; release precisa de sysroot portátil; erros em lote | Dev (Nix, só valida patches) ≠ pacote: release em container com sysroot portátil (glibc 2.31, loader `/lib64/ld-linux…`), `ninja -k 0 -j16` por lotes | Empacotado (`cros-shell@36c1c03` e seguintes; pacotes `_1`–`_5`) |

## Itens que voltam como defeito novo depois do pacote

Dois achados do autor no dispositivo após o `_5` não eram regressão
dos itens acima — eram lacuna que a caixa de teste não exercitava:

- **Apps nativos (item 14).** No Terminal, app gráfico da distribuição
  saía com erro de display; a ponte X11 morria com `NoCompositor`
  (subiu antes de o servidor exo aceitar conexão) e o aviso de grupo
  `wayland` não encontrado aparecia no log. A lista do lançador não
  mostrava os apps instalados da distribuição.
- **Arquivos sem escrita (item 7).** A listagem de `$HOME` foi provada
  em caixa (`_5`), mas criar pasta/arquivo e copiar/colar no dispositivo
  falham. A rodada 3 trata os dois como defeito de ambiente/serviço,
  não de montagem.

## O que falta conferir no Bluebird

Nenhuma conferência abaixo foi feita no dispositivo nesta rodada de
documentação; são os critérios de aceite do próximo pacote:

1. Atualizar para o pacote corrente, religar: sem loop de crash de
   login, prateleira só com arquivos/terminal/configurações.
2. Arquivos mostra `$HOME`; download cai em `~/Downloads`; captura cai
   em `~/Pictures/Screenshots`.
3. Bateria e porcentagem na bandeja; teclas/slider de brilho e volume
   mexem de verdade; menu de energia suspende e volta bloqueado.
4. No Terminal: `sudo true` funciona e o shell mostra `NoNewPrivs: 0`.
5. Fileira superior age por inteiro; `br-abnt2` (ou o layout do
   sistema) digita ç e sinais mortos no shell e nos apps.
6. Trocar o idioma do sistema e religar: interface segue o sistema;
   trocar pelo menu de configurações e reiniciar volta para sessão
   funcionando, sem recuperação manual.
7. Nomes de conta exibidos são nome completo ou login — nunca o id
   interno `@local.cros`.
8. (Rodada 3) App gráfico da distribuição abre pelo lançador e pelo
   Terminal; app X11 abre pela ponte; em Arquivos dá para criar pasta
   e arquivo, copiar, colar, recortar, renomear e apagar na pasta
   pessoal de teste.

## Fora desta spec

- Gestos de 3/4 dedos do touchpad (item 2b em `pilot/licoes-labs.md`):
  o conversor libinput atual ignora gestos de varredura/pinça; correção
  é trabalho novo no conversor, não regressão do `_3`.
- Login gráfico definitivo e `Ctrl+C` no TTY (item 13): Task 11.
- Formato do id interno de conta (item 11): decisão em aberto.
- Suspender/retomar, tampa, monitores externos, HiDPI, Bluetooth,
  impressão, notificações, bloqueio, atualizações, IME e
  acessibilidade: o prior art já tropeçou em todos; o mapa do que
  vem a seguir está em `pilot/licoes-labs.md` §19.
