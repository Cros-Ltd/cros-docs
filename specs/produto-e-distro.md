# Cros como produto — desktop completo hoje, base de distro amanhã

**Data:** 2026-12-19 · **Tipo:** análise de produto/distro (leitura em
`Labs/`; escrita só neste arquivo) · **Tom:** decisão de produto, não
inventário de código.

**Visão do autor, em uma frase:** o Cros é um desktop completo e
polido — o equivalente, para o ecossistema Linux fora do ChromeOS, do
que o COSMIC é para a sua distro de origem — e, mais tarde, a base
da sua própria distro, melhor que o KibaOS nos pontos em que ele é
protótipo disfarçado de produto.

**Fontes lidas por completo no recorte de produto:** `Labs/kibaos/`
(instalador, greeter, login, power, hardware, host-bridge,
account/system-helper, Atlas, kibad, kai, distribuição de pacotes,
branding, docs), `Labs/kibaos-lumen/` (`lumen/`, `lde/PLAN.md`,
`ash/style/kibaos_theme.*`), a análise anterior em
`Labs/analises/2026-12-18-kibaos-lumen-ember.md`, e, onde relevante,
a origem BSD ([crédito](https://github.com/Cam396/aurade)) e o
neo-lacros. O lado Cros: `Repos/cros-shell`, `cros-helpers`,
`cros-session`, `cros-packaging`, `cros-docs` e a spec em
`docs/superpowers/specs/2026-12-17-cros-ash-chimera-design.md`.

## Veredito em uma tela

O KibaOS entrega o que o Cros ainda não tem como **produto**: ISO
instalável, instalador GUI+TUI com journal e recuperação, greeter
gráfico com fallback textual, snapshot pré-update com entrada de
rollback no boot, Plymouth, wallpapers com metadados, loja Flatpak
própria e contrato de telemetria fail-closed. Isso é exatamente a
escada que separa "desktop que roda no piloto" de "produto que uma
pessoa instala sem ajuda".

O preço, porém, está no substrato: o Lumen corta o browser do
Chromium e, com ele, o host que serve Files, Settings, Terminal,
Diagnostics e todos os SWAs, além do `components/exo` que torna app
nativo cidadão de primeira classe. A sessão de produção continua
sendo Weston kiosk + Ash como cliente X11, e o servidor Wayland
próprio declara no código que não encaminha input nem importa
dmabuf. Ou seja: o KibaOS é uma distro de verdade sobre um shell
ainda em bancada; o Cros é um shell de verdade sem distro ainda.

**A recomendação deste documento é não inverter essa ordem.**
Completar o desktop polido sobre a base completa que já temos
(exo, login/OOBE, Files, Settings, DRM direto) e construir a camada
de distro por cima — instalador, greeter, updates com rollback,
tema aplicado, apps padrão da distro hospedeira — reaproveitando as
**ideias e os contratos** do KibaOS, nunca o seu código GPL, e
comprando do Lumen só o que é BSD e serve sem a cirurgia do corte.
"Melhor que o KibaOS" não é slogan: é manter exo + WebUI + DRM
direto onde eles pagam o custo de um compositor hospedeiro e de um
servidor Wayland imaturo, e copiar deles o que fazem bem e é
neutro — journal de instalação, manifesto de perguntas, snapshot
pré-update, greeter que não prende ninguém para fora, e a disciplina
de testes do instalador.

## Regras que valem para todas as áreas

Estas decisões do autor atravessam cada seção abaixo; nenhuma
recomendação as viola:

1. **O Cros nunca escolhe, recomenda nem embarca um navegador.**
   Links e arquivos abrem no padrão da distribuição hospedeira via
   `xdg-open`/`xdg-settings`/`mimeapps`. O motor embutido no binário
   do shell não vira ícone de prateleira, pin de lançador nem loja.
2. **Neutro de init e de distro:** systemd, runit e dinit são
   cidadãos iguais; sem gerenciador de pacotes obrigatório; toda
   integração com o sistema é um padrão Linux genérico, e ajuste
   por distribuição só quando inevitável e documentado.
3. **Sem daemons do sistema de origem do Ash.** Conta é usuário
   Linux comum; rede é NetworkManager; áudio é PipeWire; energia,
   disco e Bluetooth são os serviços reais da distro hospedeira,
   traduzidos por pontes do Cros.
4. **Tudo do fonte, pin reproduzível.** Nada de binário opaco de
   navegador de terceiros como padrão, e pin que anda só anda com
   a série de patches re-verificada.
5. **Degradação honesta.** Sem backend, a interface diz
   "indisponível"; nunca devolve sucesso falso, bateria fixa ou
   volume inventado.

## Licenças — mapa rápido (detalhe por área)

| Peça | Licença declarada | Evidência |
|---|---|---|
| KibaOS (topo/agregado, instalador, CI, scripts de build) | GPL-3.0 | `Labs/kibaos/LICENSE`, `Labs/kibaos/README.md` |
| 11 subpacotes herdados (shell, login, power, hardware, greeter, host-bridge, account/system-helper, android, webapp-shortcuts, rede shill, pacote do shell*) | BSD-3 da origem | `Labs/kibaos/<pacote>/LICENSE` e `PKGBUILD` de cada um |
| Serviço de arquivos (`kibaosfs`) | MIT da origem | `Labs/kibaos/kibaosfs/LICENSE` |
| Lumen (`lumen/`, tema, glue) | BSD estilo Chromium; cabeçalhos "The KibaOS Authors" | `Labs/kibaos-lumen/LICENSE`, `LICENSE.chromium_os`, `lumen/*.cc` |
| Atlas (loja Flatpak, repo externo pinado) | GPL-3.0-or-later | `Labs/kibaos/kibaos-atlas/PKGBUILD` |
| KibaD (daemon adaptativo/telemetria, repo externo pinado) | GPL-3.0-only | `Labs/kibaos/kibad/PKGBUILD` |
| Assistente de voz (kai/Gummi) | GPL-3.0-or-later | `Labs/kibaos/kibaos-kai/LICENSE`, `README.md` |
| Navegador opcional pré-compilado | GPL-3.0-only AND BSD-3 | `Labs/kibaos/helium-browser-bin/PKGBUILD` |
| Metapacote completo | GPL | `Labs/kibaos/kibaos-full/PKGBUILD` |
| Ventoinha de Mac Intel dentro de `kibaos-hardware` | GPL-3.0-or-later (o resto do pacote é BSD-3) | `Labs/kibaos/kibaos-hardware/PKGBUILD` |
| Cros (todos os repos) | BSD-3-Clause | `Repos/*/LICENSE`, `meson.build` de helpers/session |

\* O pacote do shell guarda o `LICENSE` BSD do sistema de origem do
Ash. Leitura prática para o Cros: código BSD reutiliza-se da fonte
limpa (origem ou Lumen) com NOTICE; código GPL do topo e dos pacotes
novos **não se copia** — reimplementa-se a ideia. Este documento
segue essa linha em cada recomendação.

## 1. Instalador e imagem instalável

**O que KibaOS/Lumen fazem.** Uma ISO ArchISO x86_64, UEFI +
systemd-boot apenas (`Labs/kibaos/installer/archiso/profiledef.sh`),
live system completo que se copia para o disco (não baixa pacotes
para montar a base), com engine determinística não-interativa
(`Labs/kibaos/installer/bin/kibaos-install`, ~2.700 linhas), journal
append-only sem segredos (`installer/lib/kibaos-journal.sh`),
staging de pacotes verificado antes do passo destrutivo quando há
espaço, duas frentes sobre o mesmo engine (GUI em Python/GTK4 e TUI;
contrato em `installer/UI_CONTRACT.md`: a UI nunca cria segunda
política de segurança), hardware-qualify por DMI/PCI
(`installer/lib/kibaos-hardware.sh`), ajuda com QR/explicação em
linguagem simples e uma suíte de testes do instalador com dezenas
de scripts (`installer/tests/run.sh`). Opções reais: apagar o disco
ou "alongside" sem encolher partição existente, LUKS2 opcional,
Btrfs (padrão, único com snapshot/rollback) / ext4 / xfs, swap
(none/file/zram), fuso, locale, keymap testável antes da senha,
perfil de features por RAM, apps extras, snapshot pré-update,
Secure Boot com chave por-imagem (`installer/SECURE_BOOT.md`).

**Julgamento.** É a peça mais madura do KibaOS como produto — e a
mais acoplada: ArchISO, cópia do squashfs live, `arch-chroot`,
systemd-boot e o gerenciador de pacotes da base estão costurados no
engine. A disciplina (manifesto de perguntas em
`installer/lib/kibaos-questions.sh` onde cada default é validado
pelo próprio validador e cada flag tem de ser parseada pelo engine;
contrato de execute-path que proíbe fingir prova com mocks) é
superior à de muito instalador profissional. O código, porém, vive
sob o GPL-3 do topo: para o Cros BSD, é referência de desenho, não
fonte de cópia.

**Cros hoje.** Não há instalador nem ISO — é não-objetivo explícito
da spec (`docs/superpowers/specs/2026-12-17-cros-ash-chimera-design.md`:
"Não é distro: entrega pacotes"). O que existe é instalação como
pacote sobre sistema já instalado: tarball com `install.sh`/
`uninstall.sh` idempotentes e template xbps do piloto
(`Repos/cros-packaging/tarball/`, `void/`), guias
`Repos/cros-docs/install/sistema-minimo.md` e `void.md` (Void
glibc + runit no Bluebird: elogind/libseat, NetworkManager,
PipeWire, portais, grupos do usuário). A sessão sobe em qualquer
DM e até sem DM, do TTY (`Repos/cros-session/bin/cros-session`).

**Recomendação — caminho próprio, ideias deles.** Não portar o
instalador ArchISO: ele só faz sentido numa distro Arch/systemd, e
o Cros precisa ser instalável em Void/runit, Debian, Chimera/musl e
outras. O caminho coerente com a visão é em dois tempos: (a) agora,
polir o "instale sobre a sua distro" até virar produto — um
`cros-install` agnóstico que detecta init/pacotes/PAM da hospedeira,
antes de mexer no disco mostra o plano, nunca apaga nada sem
confirmação com identidade do disco, e deixa journal útil; (b) na
fase distro, uma imagem live própria (superfície mínima, sem
exigir gerenciador específico além do que a imagem carrega) reusando
o **desenho** deles: manifesto de perguntas como dado, journal sem
segredos, GUI e TUI como duas vistas do mesmo engine, testes de
execute-path em disco descartável antes de qualquer promessa.
Licenças: reimplementação BSD do Cros; nada do instalador GPL entra.

## 2. Primeiro boot / OOBE

**O que KibaOS/Lumen fazem.** No KibaOS, o primeiro boot é o
sistema já instalado pelo instalador da §1: conta, rede, idioma,
fuso, keymap, wallpaper, escala e acessibilidade já vêm escritos
pelo engine (`installer/bin/kibaos-install` grava
`etc/kibaos-install/accessibility`, hits de feature profile e de
telemetria); uma unit de first-boot confere que a acessibilidade
pedida na instalação sobreviveu ao reboot
(`installer/bin/kibaos-first-boot-accessibility`, silenciosa quando
tudo chegou). O wizard de conta local do Ash sobrevive só como UI
sem o backing de login do browser (§4) — quem toma conta da
primeira autenticação é o greeter externo.

**Julgamento.** O mérito aqui é o contrato "o que se pediu na
instalação tem de estar de pé depois do reboot, e se não estiver, a
máquina diz" — inclusive a leitura sem `eval`/`source` de um arquivo
que uma unit root lê. O defeito é de produto: sem o host WebUI do
Lumen, o OOBE "do desktop" degenera para "o que o instalador
conseguiu pré-escrever"; todo o resto (descoberta de rede no
primeiro boot, idioma interativo) depende de o greeter/sessão
improvisarem.

**Cros hoje.** A decisão já está certa e registrada: sem
`CROS_FIRST_BOOT=1`, a sessão marca o OOBE como concluído e entra
direto na conta Linux que o DM/greeter autenticou — numa máquina
já instalada, rede/idioma/fuso/teclado são os do sistema
(`Repos/cros-session/bin/cros-session`, `data/features.conf`:
`CROS_FIRST_BOOT=0`). Com a variável, o OOBE completo aparece para
a futura distro. Os patches de conta local/OOBE sem prompts do
serviço de origem estão na série (faixa da origem, patches
0001–0003, 0093–0095 e 0097 em `Repos/cros-shell/patches/SERIES`),
e o idioma segue o
sistema via sessão (`cros/0026` e afins; ver
`Repos/cros-docs/specs/piloto-bluebird.md` itens 9 e 12).

**Recomendação — manter o nosso desenho, importar a conferência.**
O modelo "sistema instalado = sem boas-vindas; imagem de distro =
boas-vindas completa atrás de flag da distro" é superior ao deles
para um desktop que vive dentro de outras distros. O que copiar é o
princípio deles: quando a distro Cros escrever escolhas na
instalação (acessibilidade, idioma, escala), um check de first-boot
confere por conteúdo — nunca pela existência do arquivo — que elas
chegaram, e reporta no console e no journal quando não chegaram.
Acessibilidade pós-reboot é o caso de teste que vale o código.

## 3. Contas de usuário

**O que KibaOS/Lumen fazem.** Conta Linux criada pelo instalador,
com aviso explícito de que o username não muda depois (só uma conta
nova troca) e hostname validado como visível na rede
(`installer/lib/kibaos-questions.sh`, perguntas `username`/
`hostname`). Autenticação e troca de senha para o desktop passam
por um helper C++ pequeno que fala PAM e nunca lê o shadow direto
(`Labs/kibaos/kibaos-account-helper/`, BSD-3, pilha
`kibaos.pam` incluída da pilha de login da base Arch). O greeter
decide quem é "pessoa" na lista de contas em lógica sem toolkit
(`kibaos-greeter/accounts.py` + testes). No Lumen, o backing de
contas do browser (perfis, sign-in, `account_manager`) não existe:
o delegate de tarefas/corál e afins degradam vazio, e a identidade
visível é a que o instalador/greeter trouxeram.

**Julgamento.** A separação "PAM é a fronteira" está certa e o
helper é pequeno demais para dar problema. O acoplamento está no
nome da pilha incluída e no username imutável como regra de
produto — aceitável numa distro própria, ruim num desktop que mora
dentro da conta que a hospedeira já criou.

**Cros hoje.** Conta Linux comum da hospedeira, sem conta de
serviço de identidade: o id interno `usuario@local.cros` é só
chave de perfil, o nome exibido vem do GECOS ou do login (patch
`cros/0027`, pacote `_4` do piloto; nunca o id — item 11 de
`specs/piloto-bluebird.md`). O helper de conta é neutro:
`cros-account-helper` + **um** `/etc/pam.d/cros` genérico com
`include login` nas quatro facilidades, provado em Void e em
sistema da família Debian (`cros-helpers@5269f81`; distro sem
`/etc/pam.d/login` ganha override documentado do empacotador).
Os patches de contas locais/login/OOBE e o título de conta sem
nome próprio estão na série completa; o formato definitivo do id
interno (hostname, escolha no boas-vindas ou hash estável) segue
decisão em aberto, de propósito sem patch apressado.

**Recomendação — já estamos certos; completar a superfície.**
Manter conta Linux + PAM genérico (superior ao deles para o nosso
caso: funciona em qualquer hospedeira sem trocar pilha). Fechar
as duas pontas de produto: (a) decidir o id interno em sessão
própria antes da fase distro, porque a distro vai gravá-lo em
imagem — hostname é o candidato honesto; (b) exercitar no
dispositivo a página de pessoas das Configurações do shell
completo (troca de senha via helper, foto/nome via GECOS da
hospedeira): é SWA legítimo do Chromium completo, não precisa de
subsistema novo.

## 4. Greeter, login e bloqueio

**O que KibaOS/Lumen fazem.** greetd como DM, com `tuigreet`
(texto) como padrão despachado (`Labs/kibaos/kibaos-login/kibaos.toml`)
e greeter gráfico próprio em Python/GTK4/libadwaita
(`Labs/kibaos/kibaos-greeter/`, BSD-3 da origem, estendido) rodando
sobre Weston kiosk porque GTK4 não desenha num VT puro
(`kibaos-greeter-session`). Três desenhos merecem cópia conceitual:
fallback automático para o greeter textual após 3 saídas rápidas
na mesma boot (`kibaos-greeter-session`), nota de falha de sessão
que o greeter lê de `/dev/shm` (validade de 15 min) em vez de deixar
a pessoa redigitar a senha certa até travar (`kibaos-greeter/failure.py`,
`README.md` do greeter), e preferências de acessibilidade lidas na
tela de login a partir do registro da instalação
(`kibaos-greeter/preferences.py`: contraste, escala de texto 100–300,
cursor, tipo, movimento reduzido). A sessão é supervisionada
(`kibaos-login/kibaos-session-supervisor`) e o menu de energia
conversa com ela por controle de sessão ligado ao logind. O lock
do Ash, sem o backing de login cortado no Lumen, perde o
autenticador real e fica no marcador do shim de session-manager.

**Julgamento.** Como tela de login, é produto sério: ninguém fica
preso para fora por um greeter quebrado, e a falha de sessão é
*explicada* em vez de repetida. Como arquitetura para o Cros, tem
três pesos: GTK4/libadwaita + Python como dependência nova de
runtime só para desenhar login; Weston embaixo mesmo num produto
que vende "sem compositor hospedeiro"; e widgets de greeter
(clima, alertas) que são escopo de lock-screen, não de login — o
greeter deles já carrega `weather.py`/`alerts.py` inteiros. E o
lock pós-suspend precisa de autenticador de verdade, que o corte
removeu.

**Cros hoje.** Por decisão registrada, greeter próprio é pós-MVP:
a sessão funciona em qualquer DM (`cros-session` instala a entrada
`.desktop` de sessão para qualquer gerenciador) e, sem DM, login
no TTY + `cros-session` (`Repos/cros-docs/install/sistema-minimo.md`
§4). O preço é conhecido e está no piloto como item 13: `Ctrl+C`
no TTY mata a sessão; o conserto definitivo (Task 11) é sessão sob
greetd, sem TTY controlador, ignorando `SIGINT`, com greeter
gráfico próprio e textual de emergência. O lado do shell está
feito: lock pede a senha da conta (patch 0130 + `cros-unlock-check`
sobre PAM em `Repos/cros-session/unlock/`), acordar do sono volta
bloqueado (0133), e o shim de session-manager vive em barramento
de sistema próprio com entrada aninhada de reserva (piloto item
17). O nome exibido segue o GECOS/login (§3).

**Recomendação — greeter próprio, init-neutro, sem Weston na sessão.**
Executar a Task 11 com o desenho deles onde ele é neutro e o nosso
onde ele não é: greetd (protocolo de conversa independe de init;
units/templates para systemd, runit e dinit como já fazemos nos
helpers), greeter gráfico pequeno com a lógica sem toolkit separada
da parte que desenha (conversa greetd, quem é pessoa, seletor de
sessão — o desenho deles, reimplementado em BSD do Cros a partir
da fonte BSD da origem, nunca do topo GPL), fallback textual
contado por boot, nota de falha de sessão com expiração, e
preferências de acessibilidade lidas do sistema (dconf/GTK da
hospedeira + registro simples), não de um arquivo só nosso. O
compositor mínimo sob o greeter é aceitável *só* para a tela de
login (o greeter precisa de um servidor de exibição); a sessão
Cros continua DRM direto, sem hospedeiro. Clima e alertas no
greeter: fora — login mostra conta, rede, acessibilidade, energia
e erro; o resto é lock-screen opcional depois. E o contrato é um
só (§7 das lições do piloto): bloquear, suspender, tampa e crash
do shell voltam todos bloqueados pedindo a senha.

## 5. Atualizações, rollback e "caminho de volta"

**O que KibaOS/Lumen fazem.** Sistema mutável da base Arch com
repositório assinado (chave pública pinada em `pins/`, fingerprint
no instalador) servido de release/src hospedado com fallback para
a cópia local escrita no disco na instalação. A ponte do hospedeiro
serializa jobs de pacotes por job-id, exige polkit para mutação e,
em sistema Btrfs instalado, **se recusa a atualizar sem antes**
criar um snapshot read-only pré-update com kernel/initramfs
preservados atrás de uma entrada de boot de rollback
(`Labs/kibaos/kibaos-host-bridge/README.md`;
`installer/bin/kibaos-recovery`: snapshots manuais/factory,
retenção de 3, `boot-normal|boot-rollback` one-shot via
systemd-boot, `default-*` só com token de confirmação). O instalador
pergunta "snapshot antes de cada update?" (padrão não, nas
perguntas avançadas) e o README vende a promessa em linguagem
simples: "a way back". Não há esquema A/B de partições nem imagem
atômica: há Btrfs + entradas de boot, e ext4/xfs instalam sem
rollback nenhum — dito com honestidade nas perguntas.

**Julgamento.** O contrato operacional é o melhor desenho de
update dos três conjuntos: snapshot obrigatório *antes* do job,
payload de boot do snapshot guardado, falha de snapshot aborta a
atualização, retenção limitada. O limite é estrutural: tudo
assume Btrfs + systemd-boot + o gerenciador da base; num sistema
ext4 nem a promessa existe; e "rollback" aqui é voltar o sistema
inteiro, não transação de pacote.

**Cros hoje.** Honestidade total e nada mais: a ponte de pacotes
responde "não suportado" com lista vazia (`Packages.Check()` em
`Repos/cros-helpers/README.md`), a atualização é a da hospedeira,
e o piloto atualiza substituindo o pacote inteiro (`_1`–`_5` em
`Repos/cros-packaging/void/`, com rollback = remover o pacote e
conferir que não restou nada, `cros-docs/install/void.md` §5). A
spec já fixou a regra: se um dia houver atualização gerenciada
pelo produto, ela atualiza **o produto**, nunca promete atualizar
a distribuição alheia.

**Recomendação — três horizontes, sem prometer A/B cedo.**
(a) *Desktop:* manter o stub honesto e plugar, quando houver
desenho, um backend genérico de pacotes da hospedeira atrás da
ponte (mesma interface JSON `{v1, op, ok}`, job-id, polkit) —
nunca o gerenciador de uma distro só. (b) *Desktop completo:*
adotar o contrato deles como opção onde o filesystem suporta:
snapshot pré-update (Btrfs onde houver; onde não houver, a UI diz
que não há caminho de volta em vez de fingir), retenção curta e
configurável, entrada de boot de rollback quando o bootloader da
hospedeira for o que a distro desenhou. Reimplementação BSD do
Cros sobre comandos genéricos (`btrfs subvolume snapshot -r`,
systemd-boot/`bootctl` quando presente) — `kibaos-recovery` é
GPL no agregado, então lê-se o desenho, não o script.
(c) *Distro:* decidir com números entre snapshot+boot-entries
(mais barato em disco — decisivo num eMMC de 29 GB) e imagem A/B
atômica (mais simples de assinar e de testar, custa o dobro do
root). Minha recomendação de produto: começar por snapshot+boot
entries, porque é o caminho que já funciona sobre sistema
mutável e não exige reformatar a vida de quem instalou; A/B de
partições só se a distro nascer image-based desde o dia um.
Em qualquer dos dois, assinatura de artefato e de cadeia de boot
são requisito, não enfeite (§13).

## 6. Loja de apps e integração Flatpak

**O que KibaOS/Lumen fazem.** Toda instalação traz Flatpak com o
remote Flathub adicionado pelo instalador, com comentário explícito
no engine ("Flatpak sem remote é um programa sem nada para
instalar"). A loja é o Atlas: app Python/GTK4 em repo externo
pinado por commit, empacotado por um PKGBUILD mínimo
(`Labs/kibaos/kibaos-atlas/PKGBUILD`, GPL-3.0-or-later; build =
`compileall` como cheque de sintaxe, testes contra um `flatpak`
falso). Além da loja, a ponte do hospedeiro expõe busca de apps do
catálogo AppStream da base com ícone, instalar/atualizar/desinstalar
como jobs — mas o próprio README lista os adaptadores Chromium
necessários como trabalho futuro (pareamento, disco no Files,
uninstall com progresso/rollback na UI). No Lumen, sem exo, app
Flatpak Wayland nem tem onde morar em produção; na prática a
sessão Weston+X11 é o caminho.

**Julgamento.** "Flatpak sempre, com remote, desde o instalador" é
a decisão certa e barata. A loja em si é um app como outro
qualquer, fora do shell — desenho certo, licença errada para
copiarmos (GPL-or-later isolada é aceitável numa distro como
pacote separado; dentro do nosso shell BSD, não). O buraco é o
mesmo de §8: API de hospedeiro pronta, UI do shell devendo.

**Cros hoje.** Por ruling, o Cros **não tem loja embutida**:
o piloto removeu a descoberta estilo loja e o navegador embutido
do lançador/prateleira (item 10, pacote `_4`), manteve só pinos de
arquivos/terminal/configurações e roteia link pelo padrão da
distribuição. Flatpak é cidadão de primeira classe por construção,
não por loja: a sessão monta `XDG_DATA_DIRS` com os exports de
Flatpak do sistema e do usuário e o publicador XDG lista tudo no
lançador/shelf com ícones (item 14 em correção na rodada 3, com
base parcial já na sessão). Portais: backend Cros próprio
(settings, screenshot, screencast, inhibit, wallpaper, atalhos)
+ fallback GTK (`Repos/cros-helpers/portal/`, `cros-session/data/xdg/`).

**Recomendação — loja é da hospedeira; integração é nossa.**
Não construir loja própria no horizonte desktop: o lançador já
cobre "tudo que está instalado, de qualquer origem" (pacote da
distro, Flatpak, AppImage via `.desktop`), e "instalar coisa nova"
é papel do gerenciador da hospedeira — um botão "Software" que
abre a loja da distribuição via `xdg-open` resolve sem manter
catálogo nenhum. Se a fase distro precisar de curadoria própria,
a loja nasce como **pacote separado** (processo e licença próprios,
GPL-3.0-or-later é aceitável ali, como o Atlas deles), nunca como
componente do shell BSD e nunca reaproveitando o código deles.
O trabalho que é nosso desde já: fechar o item 14 no dispositivo
(app Wayland e X11 abrem pelo lançador e pelo Terminal, ambiente
completo em todo lançamento, ponte X11 que espera o socket aceitar
e reinicia se morrer) e provar portal de chooser/arquivo com
Flatpak real dentro da sessão.

## 7. Tema, marca e consistência visual

**O que KibaOS/Lumen fazem.** Três camadas amarradas: (1) o tema
do Ash no Lumen — mixer de cores próprio com 8 acentos (família
azul/teal), superfícies claras/escuras nomeadas, sombras azul-
marinho, escala de raios por tipo de superfície e, no plano
"Liquid Shell", glass com blur do hospedeiro
(`Labs/kibaos-lumen/ash/style/kibaos_theme.cc`, `PLAN.md` na raiz
do Lumen). (2) Apps nativos: a sessão liga
`~/.config/gtk-4.0/gtk.css` como import do CSS compartilhado do
pacote **e** de um `colors.css` que o Ash escreve no runtime a cada
troca de cor do desktop, respeitando arquivo do usuário e deixando
opt-out por apagar as linhas importadas; layout de decoração GTK
forçado para minimizar/maximizar/fechar; `kdeglobals` de partida
para Qt/KDE; Xresources para X11 (script filho da sessão e os
arquivos `kibaos-gtk-settings.ini`/`kibaos-kdeglobals` do pacote
do shell).
(3) Marca espalhada com disciplina de teste: tokens/estilos do
instalador e do greeter são cópias byte-idênticas verificadas por
teste (`kibaos-greeter/tests/shared_test.py`), wallpapers do
instalador são 28 fotos com manifesto medido (luminância, luz,
fuso do lugar — para o wallpaper automático por hora do dia),
Plymouth com barra pré-renderizada em centenas de frames PNG.
Os defaults de mime revelam o preço: pasta abre no Files deles e
link abre no navegador que eles escolheram (§11).

**Julgamento.** A ideia central — "o Ash é a fonte da cor, e GTK4,
Qt e X11 bebem dela em runtime, sem tocar na config de outras
sessões" — é exatamente o desenho que um desktop polido precisa, e
o mecanismo de import com opt-out limpo está no nível certo de
invasão. Os limites: paleta de acento monocromática (oito azuis),
o set de fotos do instalador **não** é o do desktop instalado
(diz o próprio `installer/wallpapers/README.md`), fontes são
escolha do instalador (Atkinson/OpenDyslexic para a11y, JetBrains
Mono no live) sem política de fontes do sistema instalado, e ícones/
cursores bons dependem de temas externos creditados
(`ACKNOWLEDGMENTS.md`: temas de ícone/cursor da comunidade).

**Cros hoje.** O tema já é nosso por import BSD: `CrosJelly`
(GTK2/3/4, Qt5ct/Qt6ct, Kvantum, schemes KDE) e o gerador
`CrosIcons`, vindos do neo-lacros, gerados no build de
`cros-session` (`themes/NOTICE`: BSD-3, com o aviso de proveniência
registrado) e aplicados **só dentro da sessão Cros**
(`CROS_THEME=1` em `data/features.conf`, decisão do autor: não
mexer nas outras sessões). Paleta/tipografia do shell e do Files
são patches `cros/` da série (0035/0051 convertidos), exportação
de cor para GTK/KDE é o patch 0113, cursores de app Linux o 0117,
e a resposta de aparência via portal é o 0104. O que **não** há:
wallpaper padrão embarcado (`CROS_DEFAULT_WALLPAPER=` vazio =
gradiente), set de fotos próprio, política de fontes além das da
hospedeira (a spec mínima lista as fontes usuais das distros como
requisito encontrado) e boot splash — nenhuma referência a
Plymouth nos repos do Cros.

**Recomendação — reusar a base que já é nossa, adotar o mecanismo
deles, desenhar a marca.** (a) Manter CrosJelly/CrosIcons como
base BSD (já importados, com NOTICE) e evoluir os tokens num lugar
só. (b) Adotar o mecanismo de runtime deles, reimplementado:
Ash escreve as cores correntes para GTK4/Qt na sessão, arquivo do
usuário nunca é sobrescrito, opt-out é apagar a linha de import.
(c) Wallpaper: encomendar/selecionar set próprio pequeno (8–12
imagens livres, com manifesto medido como o deles — luminância e
luz importam para cor automática e contraste) e padrão embarcado
não-vazio; gradiente cru não é acabamento de produto. (d) Fontes:
as da hospedeira por padrão; Atkinson/OpenDyslexic como pacotes
opcionais documentados, nunca impostos. (e) Boot splash: só na
fase distro, tema Plymouth simples (imagem + barra) ou logo de
firmware — Plymouth é agnóstico de init, então não fere a regra;
não gastar MVP com frames pré-renderizados.

## 8. Cobertura de Configurações

**O que KibaOS/Lumen fazem.** Sem `ash/webui/` e sem o backend de
settings do browser, não há app de Configurações do sistema: o que
resta são as telas rápidas e detalhadas **dentro** do Ash em Views
— Quick Settings com tiles e sliders, visões detalhadas de rede e
Bluetooth (`Labs/kibaos-lumen/ash/system/network/`,
`system/bluetooth/`), menu de energia, e o diálogo de preferências
**do Files** (`Labs/kibaos/files-app/js/18-settings.js`, que é
preferência do app de arquivos, não do sistema). Display avançado,
páginas de áudio, pessoas, data/hora, idioma, teclado, a11y
completa, impressão e "sobre" simplesmente não têm onde morar.
A ponte do hospedeiro já expõe Bluetooth, armazenamento e pacotes
como API, mas o README admite que os adaptadores Chromium (agente
de pareamento, disco no Files, progresso/rollback na UI) ainda
faltam.

**Julgamento.** Para um shell, quick settings honesto vale mais
que página vazia — e o Lumen acerta ao degradar. Para um produto
chamado "desktop completo", a ausência do app de Configurações é
uma ausência de produto: é onde a pessoa troca usuário, impressora,
teclado e idioma. O KibaOS compensa parcialmente com o instalador
(perguntas de idioma/teclado/fuso/acessibilidade) e com as
preferências do greeter, ou seja, configurações de sistema
espalhadas em três lugares que não compartilham dono.

**Cros hoje.** O Chromium completo traz o app de Configurações
como SWA, e os patches pertinentes estão na série: áudio PipeWire
(0023), display/escala (0027), diagnósticos de hardware Linux
(0025), acessibilidade com TTS da hospedeira (0020/0030), Bluetooth
via ponte (0058), "sobre" e wallpapers convertidos para a marca
Cros (0096, classe `cros/`), pessoas/contas locais (0001–0003,
0141). Fora da série, de propósito: escala/resolução por monitor
via mecanismo do hospedeiro (0123) e prateleira no topo opcional (0026).
O que está **provado no dispositivo** até aqui é bem mais curto:
bateria/brilho e volume por baixo dos panos (pacotes `_2`–`_4`),
teclado/layout e idioma seguindo o sistema (`cros-session`),
bloqueio. Monitor externo/HiDPI, Bluetooth pareado, impressão,
IME da hospedeira e passada de acessibilidade com usuário real
são backlog conhecido (licoes do piloto §19), não surpresa.

| Área | KibaOS/Lumen hoje | Cros hoje (série + helpers) | Próximo passo de produto |
|---|---|---|---|
| Display/escala/rotação | Sem página; escala decidida no instalador (`display_scale`) | Página SWA + patches 0027/0119/0122/0124/0126; externo/HiDPI não exercitados | Aceite com monitor externo antes de prometer |
| Rede | Quick settings + adapter NM→shill (BSD); página completa ausente | Adapter próprio + patch 0038; NM é dependência obrigatória | Provar Wi-Fi real no dispositivo (scan real, sem rede falsa) |
| Bluetooth | API na ponte pronta; adaptador/agente de pareamento pendente | Patch 0058 + ponte BlueZ real; nada pareado ainda | Parear mouse/teclado/fone; reconexão pós-suspend |
| Som | Cliente sem as páginas PipeWire; sem slider garantido | Cliente PipeWire por padrão (`cros/0020`) + `cros-audio ensure` na sessão | Conferir slider/medidor e troca de saída no Bluebird |
| Energia/bateria | Daemon próprio fora da interface do Ash; menu via patch | Daemon único servindo os dois nomes; 0131/0133 na série | Matriz suspender/tampa/bloqueio no dispositivo |
| Impressoras | Nada | Nada | Espiga curta na fase distro: diálogo da hospedeira (CUPS dela) |
| Usuários | Conta do instalador; senha via helper PAM | Página de pessoas + helper PAM genérico; id interno em aberto (§3) | Decidir id; exercitar troca de senha |
| Data/hora, região/idioma | Perguntas do instalador; fuso segue patch 0136 | Sessão deriva idioma/fuso/teclado do sistema; shim de tempo real | Trocar idioma no sistema e pela UI, religar sem quebrar |
| Teclado/layout | Campo de teste no instalador; XKB→config do greeter | Cadeia XKB da sessão exportada aos apps; fileira superior no piloto | Gestos 3/4 dedos seguem abertos (conversor libinput) |
| Acessibilidade | Registro do instalador + conferência no 1º boot + prefs no greeter; doc aspiracional WCAG | TTS da hospedeira na série (0020/0030); nenhuma passada real ainda | Passada curta com fala/ampliação da hospedeira ligadas |
| Sobre | Página cortada com o browser | Página SWA com patches 0096/0139 (`cros/`) | Marca/versão finais na fase distro |

**Julgamento.** No papel o Cros cobre mais (tem o app inteiro);
na prova, menos do que parece — cada página depende de uma ponte
(áudio, energia, rede, Bluetooth) cujo comportamento no hardware
real é o trabalho em curso do piloto. Isso é a ordem certa de
risco: primeiro a ponte prova, depois a página promete.

**Recomendação.** Tratar a tabela como contrato de aceite, não
como catálogo: página/tile só aparece como funcional quando a
ponte por trás provou no dispositivo; sem backend, mostra
"indisponível" com o motivo (regra dos helpers). Ordem de prova:
som e energia (uso diário) → rede real → display externo/HiDPI →
Bluetooth → pessoas/senha → idioma/teclado → passada de
acessibilidade → "sobre". Impressão é a única área sem dono nos
três conjuntos: não inventar subsistema — quando chegar, é o
diálogo de impressão da distribuição funcionando dentro da sessão
(serviço e drivers dela), com espiga curta e critério de saída.

## 9. Conjunto de apps padrão

**O que KibaOS/Lumen fazem.** A base instalada é deliberadamente
mínima (kernel/firmware, rede, PipeWire, UPower, udisks2, polkit,
BlueZ, um editor de texto, Flatpak) e o metapacote completo puxa o
resto (`Labs/kibaos/kibaos-full/PKGBUILD`). Por cima, o instalador
oferece perfil de features por RAM (auto: Standard abaixo de 8 GB,
Plus acima; Advanced Plus e Advanced Plus AI baixam modelo de
linguagem local) e apps extras nominais: um navegador específico
pré-compilado, um editor de código específico, Waydroid e devtools
(`installer/bin/kibaos-install`, flag `--apps`; perguntas em
`kibaos-questions.sh`). O padrão de mime amarra o pacote: link abre
nesse navegador quando instalado (`kibaos-mimeapps.list` no pacote
do shell).

**Julgamento.** Perfil por capacidade da máquina é pensamento de
produto que falta em muita distro — e o Advanced Plus AI é o
exemplo contrário: ~1 GB de modelo no primeiro uso, CPU de
inferência num hardware-alvo de 4 GB, escopo que o próprio
`agent-context` admite não compilado na ponta do shell. E o
"navegador padrão do produto" é exatamente a decisão que o Cros
não pode tomar: além do ruling, é binário opaco pré-compilado
x86_64 de terceiro, contra a regra "tudo do fonte".

**Cros hoje.** O conjunto padrão é do shell, não da distro:
Files (SWA sobre o `$HOME` real, XDG e capturas em
`Pictures/Screenshots` — escrita em correção na rodada 3 do
piloto), Terminal nativo com `sudo` funcionando em conta local
(patch `cros/0021`), Configurações e Diagnósticos como SWAs da
série completa. Pinos de prateleira pós-correção: só
arquivos/terminal/configurações. Todo o resto é o app que a
hospedeira instalou, aparecendo sozinho no lançador pelo
publicador XDG — editor, suíte de escritório, mídia e navegador
são dela, e link nenhum passa por escolha nossa.

**Recomendação — SWAs do shell + apps da hospedeira, sem lista
nossa de navegador.** Desktop completo não precisa de seleção
curada de apps de terceiros: precisa de (a) Files/Terminal/
Settings/Diagnostics polidos e provados, (b) todo `.desktop` da
hospedeira visível e abrindo (item 14 do piloto), (c) um atalho
"Software" genérico que abre a loja da hospedeira (§6). Perfil
por RAM como ideia é bem-vindo em versão honesta — p. ex. efeitos
e wallpaper animado por capacidade de GPU/RAM, sempre opt-out —
sem modelo de IA local. Na fase distro, um instalador pode
perguntar por **categorias** que a imagem traz como pacotes da
própria distro (editor, ferramentas de desenvolvimento, Waydroid
se um dia couber); navegador permanece fora da pergunta: a imagem
pode trazer o padrão que a distro Cros escolher como distro,
mas o desktop Cros vendido para outras distros não escolhe.

## 10. Hardware: teclado, áudio, firmware e os pequenos consertos

**O que KibaOS/Lumen fazem.** O pacote de hardware (BSD-3 + um
daemon de ventoinha GPL de Mac Intel) entrega três consertos
pequenos e corretos: economia de energia de Wi-Fi desligada via
config do NetworkManager, país regulatório do Wi-Fi derivado do
fuso (script `iw reg set` disparado por udev e por dispatcher do
NM, sem path-unit porque `timedatectl` troca o link), e teclado
embutido utilizável já no prompt de desbloqueio de disco em
Surface e Macs 2015–2017 via fragmento de initcpio
(`Labs/kibaos/kibaos-hardware/`). O instalador detecta a máquina
por DMI/PCI e age ou avisa: Broadcom que só roda com driver
proprietário ganha o DKMS certo; MacBook Air 2011 ganha guarda de
driver e opção de kernel escrita na entrada de boot instalada;
T2 e touchscreen de Surface são **avisados, não instalados**;
Chromebook ganha só o aviso de que alto-falante/microfone pedem
ajuste por modelo — com endereço para a documentação de terceiros
e o alerta de que o ajuste errado pode danificar o alto-falante —
sem nenhum arquivo de áudio por modelo embarcado
(`installer/lib/kibaos-hardware.sh`).

**Julgamento.** O padrão é impecável onde o conserto é genérico:
pequeno, condicional, testado, com o "não sei" dito em voz alta.
A lacuna é justamente o nosso hardware-alvo: nenhuma distro do
conjunto entrega áudio de Chromebook por modelo, teclado da
fileira superior com firmware de origem CrOS, nem orientação de
firmware além do Secure Boot do caminho feliz. Para máquinas que
nasceram Chromebook, o KibaOS é hoje um aviso bem escrito.

**Cros hoje.** O piloto Bluebird é a prova viva do caminho
contrário — consertos no shell e na sessão, não no instalador:
GBM do sistema em vez da embutida sem driver (`use_system_minigbm`,
pacote `_2`), touchpad via libinput (tap e rolagem de dois dedos
provados; gestos de 3/4 dedos abertos), roda de mouse no conversor
evdev, fileira superior e tecla de busca classificadas com layout
XKB que a sessão resolve da cadeia do sistema e exporta aos apps
nativos, áudio PipeWire garantido antes do shell. O firmware do
Bluebird já é UEFI de terceiros trocado pelo dono: o Cros assume
a máquina flashada e não flasheia, substitui nem promete firmware
nenhum — a spec mínima só exige kernel com DRM/KMS, glibc e os
serviços da hospedeira.

**Recomendação — vencer aqui é barato e é a nossa cara.**
(a) *Áudio por modelo:* tratar `alsa-ucm-conf` e firmware de áudio
(SOF etc.) como o que são — pacotes da hospedeira, listados na
spec mínima — e construir, com o uso, uma lista curta e testada
por placa/máquina conhecida (Bluebird primeiro), avisando como
eles avisam quando o modelo não é conhecido: nada de
deploy cego de UCM capaz de estragar alto-falante. (b) *Teclado:*
fileira superior e busca já mapeiam; falta a conferência de
layout testável no primeiro boot/OOBE da distro (a ideia do
campo de teste deles) e teclado no desbloqueio de disco como
item de fase distro, na forma que cada initramfs da hospedeira
pedir — documentado por hospedeira, nunca fingido como genérico.
(c) *Firmware:* orientação, não entrega. A distro Cros deve
detectar firmware de fábrica vs. UEFI já substituído, explicar
em linguagem simples o que cada um implica para boot e Secure
Boot, e apontar os recursos públicos de firmware para
Chromebooks como leitura externa do dono — o Cros não empacota
nem flasheia firmware de máquina nenhuma. Pré-voo de firmware
recusando tarde demais é pior que pré-voo que avisa cedo; esse
desenho de recusa explicada é dos melhores do instalador deles e
entra como requisito do nosso (§1/§11). (d) *Pequenos consertos
genéricos:* país do Wi-Fi pelo fuso e economia de energia de
Wi-Fi como snippets de configuração opcionais documentados para
hospedeira com NetworkManager (arquivos de texto em `conf.d`,
sem unit de init específico) — ideia deles, forma nossa.

## 11. Recuperação, diagnóstico e modos seguros

**O que KibaOS/Lumen fazem.** Além do rollback de update (§5), há
um kit coerente: ferramenta de recuperação sem comandos
destrutivos (snapshot manual rotulado, one-shot normal/rollback,
default só com token, reinstall do bootloader sem tocar variáveis
EFI, coleta de diagnóstico via hardware-qualify); journal de
instalação que diz onde uma falha parou o disco; tela de erro de
sessão com motivo legível em vez de tela preta; modos
`kibaos.session=safe|verbose` na linha de comando do kernel para
software-rendering verbose quando o desktop não sobe; e a própria
imagem live como caminho de teste-e-resgate antes de instalar.

**Julgamento.** Recuperação tratada como parte do produto, não
como favor: os comandos que mudam o default exigem confirmação
explícita, nada apaga snapshot por `rm` recursivo perigoso, e o
modo seguro é acessível por quem já está trancado para fora da
sessão — que é exatamente quando ele é necessário. O limite é o
de sempre nesse conjunto: systemd-boot, Btrfs e journalctl como
pressupostos.

**Cros hoje.** Recuperação é "remova o pacote e confira o que
restou" (guia do Void §5) mais logs da sessão em
`~/.local/state/cros/` e `/tmp/cros-*.log`. A sessão tem pré-voo
de GPU/renderização com fallback software explícito e entrada
aninhada de desenvolvimento com barramento privado (piloto item
17) — o espírito do modo seguro já existe, sem o nome nem a tela
de erro dedicada. Diagnósticos de hardware há como página SWA
da série (0025), sem relatório exportável equivalente ao
hardware-qualify deles.

**Recomendação — adotar o kit, reimplementado e neutro.**
Três entregas, todas BSD do Cros: (1) tela de erro de sessão com
motivo em linguagem simples e próximo passo acionável (a sessão
já sabe recusar; falta dizer por quê na tela, com log junto);
(2) modo seguro nomeado e documentado (`CROS_SESSION=safe` por
ambiente ou parâmetro: renderização software + log verboso),
acionável sem sessão gráfica; (3) `cros-hardware-report`:
arquivo local `0600` com DMI, PCI curto, kernel, init, versão do
pacote e logs recentes, gerado sob demanda para a pessoa anexar
a um relato — nada é enviado sozinho (§12). Na fase distro,
isto se junta ao snapshot/entrada de rollback (§5) e à mídia
live como caminho de resgate completo. Nada do kit deles é
copiado: os scripts são GPL no agregado; o desenho é que se herda.

## 12. Telemetria e privacidade

**O que KibaOS/Lumen fazem.** Há um daemon dedicado (KibaD,
GPL-3.0-only, repo externo pinado) que junta duas coisas: coleta de
telemetria de hardware "consent-gated" e um modelo adaptativo de
UI que aprende com cliques via AT-SPI e tenta realocar widgets por
um overlay layer-shell (`Labs/kibaos/kibad/PKGBUILD`,
`kibad-runtime.patch` — que, no nosso compositor sem layer-shell,
já precisou aprender a desligar só a parte que não funciona). O
contrato de consentimento é a parte séria: página de privacidade
no instalador que exige rolar até o fim antes de aceitar escolha,
registro de consentimento versionado validado por forma exata
(escopo misto e arquivo gravável são rejeitados, ausência de
registro = sem consentimento), cópia byte a byte para o sistema
instalado e suíte dedicada (`installer/tests/test-telemetry.sh`).

**Julgamento.** A engenharia de consentimento é exemplar e é a
parte reutilizável como ideia. A coleta, não: aprender com clique
e telemetria de hardware numa distro pequena compra dado de
valor estatístico duvidoso ao preço da pergunta que todo mundo
faz de qualquer distro nova — "o que vocês mandam para fora?".
Num shell sem layer-shell o daemon adaptativo nem liga o overlay;
sobra a telemetria, que é a parte que não queremos de jeito nenhum.

**Cros hoje.** Posição de ausência, por desenho: métricas só em
estado local (patch 0019 da série), porta de depuração fechada
nos builds de release (0136), nenhum helper envia nada, e o único
artefato de diagnóstico é arquivo local que a pessoa gera e
anexa se quiser (§11). A spec de origem do projeto também
trabalhava com "sem métricas externas" no perfil base.

**Recomendação — melhor que o deles: não ter.** Postura de
produto, escrita no "Sobre" e nos docs: *o Cros não coleta
telemetria, não tem conta, não envia diagnóstico sozinho*.
Se um dia o autor decidir propor relatório opt-in de crash, o
piso é o contrato de consentimento deles — rolar-e-ler, schema
validado, ausência = não, arquivo local que a pessoa envia —
nunca o daemon adaptativo por AT-SPI. Prioridade: nunca sem
decisão explícita do autor; não é item de roadmap.

## 13. Documentação, release e confiança

**O que KibaOS/Lumen fazem.** A camada pública é produto de
verdade: README em linguagem não-técnica com passos numerados,
dicas por situação (Mac, Secure Boot, Erase vs. Alongside) e
promessas em frases curtas; guias por máquina que marcam o que
não foi conferido como não conferido (`docs/README.md`,
`docs/macbook-air-2011.md`); `ACCESSIBILITY.md` aspiracional mas
honesto ("não afirmamos estar livres de barreiras"), `SECURITY.md`
com canal privado, `SUPPORT.md`; contexto para agentes em três
documentos (`agent-context/`); e um pipeline de release com
gates (série verificada contra pin, manifesto de hashes da GUI,
smoke de ISO em VM com KVM, signing de repositório, checksums).
Furos: `CHANGELOG.md` é um stub de duas linhas e os
agradecimentos omitem a origem BSD do miolo (§licenças).

**Julgamento.** É o padrão a copiar em tom: documento de usuário
que uma pessoa sem vocabulário de sistema consegue seguir, e
documento técnico que admite lacuna em vez de fingir cobertura.
O `build-from-source.md` também é modelo de honestidade
operacional (diz >100 GB, 16 GB de RAM, 6 h de CI — sem vender
facilidade que não existe).

**Cros hoje.** Engenharia bem documentada, produto ainda sem
camada própria: `decisions.md`, `timeline.md`, `build-process.md`,
`patch-maintenance.md`, guias de instalação (`install/`) e as
lições do piloto são fortes e honestos — mas são docs de quem
constrói, não de quem instala e usa. Não há guia de usuário,
política de segurança/suporte curta, pipeline de release assinado
(os pacotes do piloto são artefatos locais) nem smoke de imagem
em VM. E há dívida concreta: o `README.md` de `cros-docs` ainda
cita o pin antigo da origem (158) enquanto build e série estão
no 160.0.8177.0 — corrigir na próxima passada de docs.

**Recomendação — duas camadas, como eles, com o nosso conteúdo.**
Usuário: README de produto em linguagem simples ("instale sobre
a sua distro em seis passos", o que esperar no primeiro boot,
como voltar atrás), guia por máquina começando pelo Bluebird
(com o que foi conferido e o que não foi, no padrão deles), e
`SECURITY`/`SUPPORT`/`ACCESSIBILITY` curtos e verdadeiros —
acessibilidade declarando o que a passada do §8 provar, nem mais.
Engenharia: manter o que já é bom e somar, na fase distro, os
gates que importam — série verificada contra pin (já temos
`check-series`), checksums e assinatura de artefato com chave
offline fora do repo, e smoke de primeiro boot em VM antes de
chamar uma imagem de pronta. Pin que anda sem re-verificação é
o defeito que o episódio do pin deles em dezembro documenta;
não repetir.

## Roadmap — do polimento à distro

Horizontes são ordem de produto, não datas. Prioridade segue o
backlog já vivo do piloto (P0 bloqueia uso no dispositivo hoje;
P1 é o próximo tropeço conhecido ou decisão que apodrece; P2/P3
são seguintes). Nada aqui viola os rulings: sem navegador
escolhido, init-neutro, sem daemons do sistema de origem.

| Horizonte | Área | Entrega | Prioridade |
|---|---|---|---|
| MVP polish | Apps nativos | Rodada 3: ambiente completo em todo lançamento, ponte X11 esperando aceitar conexão + reinício limitado, lançador varrendo `XDG_DATA_DIRS`/Flatpak — provado no Bluebird | P0 |
| MVP polish | Arquivos | Escrita completa (criar/copiar/colar/recortar/renomear/apagar) no `$HOME` real, provada em caixa e no dispositivo | P0 |
| MVP polish | Sessão | Contenção do `Ctrl+C` no TTY documentada (sair pelo menu); áudio de teste isolado do host | P0 |
| MVP polish | Áudio/energia | Slider/medidor de volume e bateria/brilho conferidos no calor do dispositivo; widget de bateria visível | P0 |
| MVP polish | Docs | Corrigir pin citado no README de `cros-docs`; guia de instalação do sistema mínimo revisado com a rodada 3 | P1 |
| Desktop completo | Login/greeter | Task 11: greetd + greeter próprio com fallback textual contado, nota de falha de sessão, prefs de a11y do sistema; sessão sem TTY controlador | P1 |
| Desktop completo | Contas | Decidir formato do id interno (sem patch apressado); página de pessoas exercitada com troca de senha via PAM genérico | P1 |
| Desktop completo | Configurações | Provas no dispositivo na ordem §8: som/energia → rede real → display externo/HiDPI → Bluetooth pareado → idioma/teclado → a11y → sobre | P1–P2 |
| Desktop completo | Sessão segura | Tela de erro de sessão com motivo; `CROS_SESSION=safe` documentado; auditoria `IsRunningOnChromeOS` da série fechada | P1 |
| Desktop completo | Tema | Cores de runtime do Ash para GTK4/Qt com opt-out limpo; wallpaper padrão embarcado + set pequeno com manifesto medido | P2 |
| Desktop completo | Recuperação | `cros-hardware-report` sob demanda (`0600`, local); gestos de 3/4 dedos no conversor libinput | P2 |
| Desktop completo | Pacotes | Desenho do backend genérico atrás da ponte (stub honesto até lá); atalho "Software" abrindo a loja da hospedeira | P2 |
| Distro | Instalador | Imagem live + instalador agnóstico de init (manifesto de perguntas como dado, journal sem segredos, GUI+TUI, pré-voo de firmware/boot explicando recusa) | P2 |
| Distro | Primeiro boot | OOBE completo atrás de flag da imagem; conferência pós-reboot de acessibilidade/idioma/escala escolhidos | P2 |
| Distro | Updates/rollback | Snapshot pré-update + entrada de rollback onde o FS suporta (retenção curta); decisão snapshot vs. imagem A/B com números de disco; assinatura offline + checksums + smoke de 1º boot em VM | P2 |
| Distro | Hardware | Lista curta testada de áudio por modelo (Bluebird primeiro); teclado testável no OOBE; snippets NM de Wi-Fi (país/powersave) documentados | P2–P3 |
| Distro | Marca | Boot splash simples; fontes da distro como padrão com Atkinson/OpenDyslexic opcionais; guia de usuário e guias por máquina no padrão deles | P3 |
| Distro | Loja/impressão | Loja própria só se a curadoria da distro exigir — pacote separado, licença própria, nunca dentro do shell; impressão como espiga sobre o diálogo da hospedeira | P3 |
| Distro | Sabores | musl/apk depois do glibc provado (já é o plano da spec); empacotamento por hospedeiras (`cros-packaging`) crescendo por demanda real | P3 |

## O que deliberadamente não vem do KibaOS

Para fechar sem ambiguidade, o que este documento recomenda
**não** trazer, mesmo quando a ideia vizinha é boa: o corte do
browser do Lumen com seus delegates inertes como substituto de
produto; o servidor Wayland próprio sem input/dmabuf/text-input
enquanto o exo completo existir; a sessão Weston+X11 de produção
(tela de erro e modo seguro, sim — hospedeiro permanente, não);
o assistente de voz e seus modelos locais; o daemon adaptativo
por AT-SPI e qualquer telemetria (§12); o navegador
pré-compilado escolhido pelo produto e seu default de mime;
código sob o GPL-3 do topo (instalador, CI, scripts de sessão
e recuperação leem-se como desenho, reimplementam-se em BSD);
e a imagem/distro acoplada a uma base só — a nossa distro, quando
nascer, nasce sobre o desktop que já provou viver em qualquer
hospedeira.

**Síntese.** O KibaOS prova que dá para empacotar Ash como
produto instalável, e ensina journal, snapshot, greeter honesto e
instalador testável melhor que a maioria. O Cros já prova o
contrário no substrato: Ash completo, DRM direto, apps nativos,
conta Linux, init qualquer. Juntar as duas provas — substrato
nosso, ofício de produto deles reimplementado em BSD, rulings
intactos — é o desktop completo desta spec e, depois, a distro.
Melhor que o KibaOS não é uma frase de marketing neste plano: é
exo, WebUI e DRM direto onde eles pagam Weston e um servidor
Wayland imaturo, mais instalador, rollback e greeter onde eles
já pagaram o preço de aprender.
