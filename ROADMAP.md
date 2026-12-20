# Roadmap — Cros

**Status: alpha.** Horizontes são ordem de produto, não datas. Nada
aqui é compromisso de distro: o Cros é um desktop para qualquer
distro Linux atual; uma distribuição própria, se vier, nasce sobre
o desktop provado — sem promessas de prazo ou de escopo neste
documento.

**Status: alpha.** Horizons are product order, not dates. Nothing
here is a distro commitment: Cros is a desktop for any current Linux
distro; an own distribution, if it ever comes, grows on top of the
proven desktop — no timelines or scope promised in this document.

Fontes / Sources: backlog do piloto (`pilot/licoes-labs.md` §20),
spec de produto (`specs/produto-e-distro.md`), matriz de
compatibilidade Linux (`docs/superpowers/specs/2026-12-19-compatibilidade-linux.md`
no repo de trabalho) e o ledger de rulings (`decisions.md`).

## O que funciona hoje / What works today

- Sessão Ash em DRM/libseat sem compositor hospedeiro, com fallback
  por software; entrada **Cros** em qualquer gerenciador de login ou
  `cros-session` num TTY. / Ash session on DRM/libseat with no host
  compositor, software fallback, **Cros** entry in any login manager
  or `cros-session` from a TTY.
- Files (UI original do Chromium, sem a camada retirada): criar pasta,
  copiar/colar/recortar/renomear/arrastar dentro da janela, lixeira
  restaurável, "Abrir com…" seguindo o padrão da distro (mimeapps).
  / Files (stock Chromium UI): folder creation, copy/cut/paste/rename,
  in-window drag, restorable trash, "Open with…" honoring the distro
  default app.
- Apps nativos da distro (Wayland e X11 via satellite onde empacotado)
  abertos pelo lançador ou pelo Terminal, com item próprio na shelf
  (ícone via correspondência app_id→.desktop), pin/unpin e relançamento.
  / Distro-native apps (Wayland, and X11 via satellite where packaged)
  from launcher or Terminal, own shelf item, pin/unpin and relaunch.
- Áudio PipeWire da distro (volume/controle do shell), rede via
  NetworkManager, energia via login1/UPower (suspender/bloquear),
  conta Linux comum com nome de exibição do GECOS/login, pastas do
  usuário nos diretórios XDG reais da distro.
  / Distro PipeWire audio, NetworkManager networking, login1/UPower
  power (suspend/lock), plain Linux account with GECOS/login display
  name, real XDG user directories.
- Instalação pelo tarball em Void, Arch Linux, Fedora e Debian 13
  (prova em caixa limpa 2026-12-20) e pelo pacote `.xbps` no Void;
  remoção limpa pelo manifesto em todos os casos. No Debian 13 o
  `xwayland-satellite` ainda não é empacotado (apps X11 sem ponte).
  / Tarball install proven in clean boxes on Void, Arch Linux,
  Fedora and Debian 13; `.xbps` package on Void; manifest-based clean
  uninstall everywhere. Debian 13 does not package
  `xwayland-satellite` yet (no X11 bridge there).
- Hardware real: o piloto roda num Chromebook com firmware liberado
  rodando Linux (o Cros em si é para qualquer PC; o apelido do piloto
  é só da máquina). / Real hardware: the pilot runs on a Chromebook
  with free firmware running Linux (Cros itself is for any PC; the
  pilot nickname belongs to the machine).

## Problemas conhecidos / Known issues

- Sessão aninhada de teste exige renderização por software
  (`CROS_FORCE_SOFTWARE_RENDERING=1` + bus de sessão limpo): sem isso
  o contexto de GPU aninhado falha e o Ash aborta ao criar o display.
  Em hardware real (DRM direto) não se aplica. Na primeira subida
  aninhada observou-se um crash com reinício automático antes da
  sessão estabilizar. / Nested test sessions need software rendering
  (otherwise the nested GPU context fails and Ash aborts creating
  the display); real hardware (direct DRM) is unaffected. One
  crash-and-auto-restart at first nested start was observed before
  the session stabilized.
- Arrastar arquivo entre janelas (Files ↔ app nativo) não completa:
  bloqueio concreto na transcodificação de `wl_data_device` do exo
  (o receptor ignora ou morre). Dentro do Files funciona. Retomar com
  mouse real no dispositivo. / Cross-window file drag (Files ↔ native
  app) does not complete: concrete blocker in exo `wl_data_device`
  transcoding. In-window drag works.
- Mudanças externas no sistema de arquivos aparecem no Files só ao
  navegar/reabrir (sem watcher ao vivo para os mounts locais);
  operações próprias atualizam na hora. Lixeira fica no padrão da UI
  (`$HOME/.Trash`), não no caminho freedesktop comum.
  / External filesystem changes appear in Files on navigation only;
  own operations update immediately. Trash uses the stock UI location
  (`$HOME/.Trash`).
- Sem comando "novo arquivo" no Files original (documentado, por
  desenho da UI); use Nova pasta + seu editor/Terminal.
  / No "new file" command in stock Files (documented, stock UI).
- Ícones só em XPM/SVG caem para placeholder. / XPM/SVG-only app
  icons fall back to a placeholder.
- Ctrl+C num TTY mata a sessão (sem greeter próprio ainda); saia
  sempre pelo menu. / Ctrl+C on a TTY kills the session (no own
  greeter yet); always exit through the menu.
- Pin congelado em Chromium `160.0.8177.0`, sem correções de
  segurança automáticas do upstream. / Frozen pin, no automatic
  upstream security fixes.
- Câmera, gerenciador de tarefas do Ash e Diagnóstico ainda não
  enxergam o hardware Linux real (ver grupos abaixo).
  / Camera, Ash task manager and Diagnostics do not see real Linux
  hardware yet (see groups below).

## Polimento do MVP / MVP polish

Ordem imediata de trabalho do piloto. / Immediate pilot work order.

| Item | Como ajudar / How to help | Tags |
|---|---|---|
| Auditoria "des-Google": esconder/desligar o que depende de conta/serviço externo (assistente, Drive no Files, Phone Hub, sync, apps de ajuda) e a página "Sobre" virar "Sobre o Cros" com créditos certos | Varredura da UI marcada item a item; preferir flags/prefs a patch novo / UI sweep item by item; prefer flags/prefs over new patches | help-wanted |
| Câmera via V4L2 da distro (hoje o Ash procura um serviço que não existe neste alvo) | Testar em hardware com webcam UVC; provar app Câmera e captura / Test on UVC webcam hardware; prove Camera app and capture | help-wanted |
| Gerenciador de tarefas do Ash mostrando processos Linux (CPU/memória/encerrar), agrupado por app quando possível | Levantar a ponte de processos `/proc`; fallback: monitor leve da distro / Build the `/proc` process bridge; fallback: the distro's lightweight monitor | help-wanted |
| Arrastar-e-soltar entre janelas: corrigir a transcodificação `wl_data_device` do exo | Reproduzir com dois apps nativos + Files; captura de protocolo dos dois lados / Reproduce with two native apps + Files; protocol capture both sides | help-wanted |
| Sessão segura documentada (`CROS_SESSION=safe`) e tela de erro com motivo quando o shell morre | Testar as três mortes (shell, shim, render node); saída de volta bloqueado / Test the three deaths (shell, shim, render node); always back to locked | help-wanted |
| Prova de hardware além do piloto: mais máquinas, mais relatos (template `hardware_report`) | Instalar numa máquina sua e relatar o que funciona/falha / Install on your machine and report what works or fails | good-first-issue |
| Gestos de touchpad de 3/4 dedos no conversor libinput existente | Teste em dispositivo com touchpad; mapear gestos aos despachantes / Device test with a touchpad; map gestures to existing dispatchers | good-first-issue |
| Ícones XPM (e depois SVG) de apps na shelf em vez de placeholder | Implementar o caminho de ícone que falta (conceito já mapeado na matriz de compatibilidade) / Implement the missing icon path (already mapped in the compat spec) | good-first-issue |

## Desktop completo / Complete desktop

O que separa o piloto de um desktop diário completo. / What separates
the pilot from a complete daily desktop.

| Item | Como ajudar / How to help | Tags |
|---|---|---|
| Greeter próprio (greetd + gráfico + fallback textual contado, sessão sem TTY controlador, ignorando SIGINT) | Desenho e implementação por fatias; teste de boot→login→sessão / Design and sliced implementation; boot→login→session test | help-wanted |
| Decisão do formato do id interno de conta (hostname × boas-vindas × hash estável) — decisão do autor, sem patch apressado | Trazer critérios e custo de migração para a sessão de decisão / Bring criteria and migration cost to the decision session | help-wanted |
| Portais honestos: dono único de Settings no shell, fachadas removidas (Screenshot/ScreenCast/Inhibit hoje respondem sem entregar), OpenURI via padrão da distro | Auditar interface a interface contra a matriz de compatibilidade §4 / Audit interface by interface against compat spec §4 | help-wanted |
| Inhibit de verdade: portal + idle-inhibit Wayland → login1 via powerd | Um adaptador só, nos dois lados / One adapter, both sides | help-wanted |
| Seleção primária real (colar com botão do meio) transferindo dados | Implementar no exo reusando a maquinaria de clipboard; ou desanunciar o global até lá / Implement in exo reusing clipboard machinery; or stop advertising the global until then | help-wanted |
| Runner de autostart XDG init-agnóstico (keyring/IME/agentes da distro sobem na sessão) | Implementar na sessão; provar em runit e em processo puro / Implement in the session; prove under runit and plain processes | help-wanted |
| Matriz de clipboard X11↔Wayland (texto/imagem/arquivo) e matriz por toolkit (GTK3/4, Qt5/6, Electron, SDL) com `wayland-info` do exo | Prova registrada por célula, sem código novo até falhar / Recorded proof per cell, no new code until it fails | good-first-issue |
| Auditoria de decorações: portão morto da moldura Ash corrigido, sem título duplo (GTK3 × libadwaita × Qt) | Um app por toolkit conferindo moldura certa ao fechar / One app per toolkit checking the right frame decoration | good-first-issue |
| Ambiente completo e único em todo lançamento de app (tema, sessão, escala) | Fechar o ponto único de injeção; provar lançador × Terminal / Close the single injection point; prove launcher × Terminal | help-wanted |
| Tema em runtime: cores do Ash para GTK4/Qt dentro da sessão, com saída limpa pelo usuário; wallpaper padrão embarcado | Desenho do arquivo de runtime sem sobrescrever config do usuário / Runtime file design that never clobbers user config | help-wanted |
| Acessibilidade: AT-SPI/fala/ampliação da distro ligados pela interface, sem reset do sistema | Passada curta com os recursos da distro ligados / Short pass with distro accessibility features on | good-first-issue |
| Bluetooth pareado pela distro (mouse/teclado/fone), reconexão após suspender | Teste em hardware real com o serviço da distro / Real-hardware test with the distro service | good-first-issue |
| Impressão pelo diálogo da distro dentro da sessão | Espiga curta: uma página de teste a partir de app nativo / Short spike: one test page from a native app | help-wanted |

## Depois / Later

Sem compromisso de escopo ou prazo. / No scope or date commitments.

| Item | Como ajudar / How to help | Tags |
|---|---|---|
| Captura de tela/output por protocolo para ferramentas externas (hoje só a interna do shell) | Só com caso de uso nomeado; implementação grande / Only with a named use case; large implementation | help-wanted |
| Provar o linux-dmabuf já anunciado pelo exo (v3, observado via `wayland-info` em 2026-12-20) em vídeo/jogos reais; corrigir só o que falhar | Medir com player/jogo real por toolkit / Measure with a real player/game per toolkit | help-wanted |
| Resposta inline em notificação; ícone SVG na shelf | Por item, com prova em app real / Per item, with proof in a real app | good-first-issue |
| Desenho de atualização do produto (atualiza o Cros, nunca a distro alheia) e snapshot pré-update onde o sistema de arquivos suporta | Desenho primeiro, sem prometer caminho de volta onde ele não existe / Design first; promise a way back only where one exists | help-wanted |
| GeoClue/assistant de localização da distro quando houver caso de uso | Reusar o serviço da distro, sem backend próprio / Reuse the distro service, no own backend | good-first-issue |

Deliberadamente fora, por ruling: navegador próprio ou recomendado,
loja de apps de qualquer tipo (nem atalho para a loja da distro),
protocolos de outros shells (layer-shell, lock externo,
foreign-toplevel de terceiros), codecs proprietários embutidos.
Tudo isso é papel da distro hospedeira ou de apps dela.

Deliberately out, by ruling: an own or recommended browser, any app
store (not even a distro-store shortcut), other shells' protocols
(layer-shell, external lockers, third-party foreign-toplevel),
embedded proprietary codecs. All of that belongs to the host distro
or its apps.

