# Lições do prior art — piloto Bluebird

Para cada problema achado no Bluebird: o que o prior art em `Labs/`
já tinha resolvido (com `arquivo:linha`), o que o Cros fez (commit,
patch ou ruling), a lacuna ou risco que sobra e o que fazer a seguir.
Conferência no dispositivo é sempre o critério de aceite — caixa de
teste prova mecanismo, não prova o hardware.

Fontes de prior art: `Labs/aurade/` (projeto de origem, com
`patches/` e `docs/`), `Labs/neo-lacros/` (64 repositórios: pacotes
AUR `aur-*` + fontes `cros-*`), `Labs/kibaos/` e `Labs/kibaos-lumen/`
(KibaOS/Lumen). Fontes do Cros: `Repos/cros-shell`,
`Repos/cros-helpers`, `Repos/cros-session`, `Repos/cros-packaging`,
relatórios em `.superpowers/sdd/2026-12-17-cros-ash-chimera/reports/`
e rulings em `.../progress.md`. A spec resumida fica em
`specs/piloto-bluebird.md`.

Neutralidade (vale para todas as recomendações): o Cros não escolhe,
não recomenda e não embarca navegador. Onde um navegador for preciso,
o padrão é o da distribuição, via `xdg-open`/`xdg-settings`/
`mimeapps`. Gerenciador de pacotes, init e pilha de login são os da
distribuição hospedeira.

## Causa transversal: o teste de runtime morto

**Prior art.** O projeto de origem condiciona as adaptações de Linux
genérico a `!IsRunningOnChromeOS()` — por exemplo o Terminal
(`Labs/aurade/patches/0012-terminal-native-exec.patch:1132`, `allow_new_privs =
!IsRunningOnChromeOS() || desenv`) e o modo de contas locais
(`Labs/aurade/patches/0013-files-local-linux-volumes.patch:87-91`,
`IsAuraDeLocalAccountMode` exige `!IsRunningOnChromeOS()` **e** o
interruptor de sessão). A base neo-lacros faz o oposto: força o teste
para verdadeiro sempre
(`Labs/neo-lacros/aur-chromium-ash-de/patches/0014-ash-standalone-always-chromeos-runtime.patch:6,14`).
Juntos, os dois desenhos se anulam: toda condição `!IsRunningOnChromeOS()`
herdada vira falsa para sempre. Não é defeito de nenhum dos dois
isolado — é defeito da composição híbrida, que o Cros adotou.

**Cros.** Rodada 2 re-portou cada portão para o interruptor de sessão
`--cros-enable-local-accounts` (ver relatório `bluebird-r2.md`,
"Cross-cutting root cause"): patches `cros/0020`–`cros/0022`,
`cros/0026`, sessão e língua. O conserto de `Meus arquivos` (`_5`)
mostrou a segunda dobra do mesmo erro:
`base::GetHomeDir()` também curto-circuita para `/` sob o teste morto
(relatório `fix-myfiles.md` §3, com traço provando rejeição de montagem
por sobreposição).

**Lacuna/risco.** O portão continua morto para qualquer código novo
que copie o idioma `!IsRunningOnChromeOS()` dos patches herdados, e
há portões irmãos ainda não re-portados — o relatório `_5` (§7) lista
o bloco inteiro de serviços de desktop em `main_parts` atrás de outro
portão morto, com colisão de posse de portal se for re-ligado sem
desenho. Auditoria de `NotFatalUntil` restantes com premissa inválida
também está pendente (`fix-myfiles.md` §11).

**Recomendação.** Proibir o idioma morto em código novo: adaptação de
Linux genérico se condiciona ao interruptor de sessão das contas
locais, com comentário citando o patch e o item do piloto. Antes de
qualquer rodada de correções, varrer a série por
`IsRunningOnChromeOS` e classificar cada uso (manter = comportamento
de runtime do sistema de origem faz sentido; re-portar = adaptação de
Linux). Tratar o bloco de serviços de desktop como projeto próprio,
com desenho de posse do portal (`cros` de um lado, anfitrião do Ash do
outro), nunca como troca de portão.

**Verificação no dispositivo.** A cada item abaixo cuja correção muda
um portão: o comportamento aparece sem reiniciar serviço à mão, e o
log da sessão não traz o erro antigo (`grep` no `ash.log`).

---

## 1. GPU: biblioteca de GBM embutida sem drivers

**Prior art.** O projeto de origem já usava a GBM do sistema:
`Labs/aurade/build-chromeos-ash.sh:183` (`use_system_minigbm = true`,
com `target_os = "chromeos"` em `:171` e `is_chromeos_device = false`
em `:177`); o KibaOS herdou a mesma linha
(`Labs/kibaos/build-chromeos-ash.sh:164`). A base neo-lacros **não**
seta a opção (`Labs/neo-lacros/aur-chromium-ash-de/PKGBUILD:362-378`,
lista de args sem `use_system_minigbm`) — no 160 o default embutido
existia para o caminho do sistema de origem, que empacota a própria
biblioteca com backends. Com `target_os="chromeos"`, `is_linux` é
falso e o default cai no embutido sem backend algum: foi o loop de
crash do Bluebird (`Couldn't create Gbm Device`, relatório
`fix-gbm.md`).

**Cros.** `cros-shell@af65dcf` seta `use_system_minigbm = true` nos
dois arquivos de args (`build/args.common.gn:35`,
`build/args.release.gn:49`, com o porquê comentado em `:29-32`/`:42-45`);
pacote `_2` com dependência explícita da biblioteca do sistema
(`cros-packaging@33aee2b`). Prova em caixa: `NEEDED libgbm.so.1`, nenhum
`libminigbm` embarcado, smoke 7/7 (`fix-gbm.md`).

**Lacuna/risco.** Baixa. O risco residual é arquitetural: qualquer
nova GN arg que dependa de `is_linux` pode repetir a armadilha do
default errado sob `target_os="chromeos"`. O dev em Nix não pega isso
(usa libs do Nix); só o release com sysroot pega.

**Recomendação.** Manter a regra: toda biblioteca de sistema com
alternativa embutida entra pelo sistema, com guarda no script de
release (assert de presença no sysroot, como já se faz para libseat e
libinput em `build/build-release.sh:212-241`).

**Verificação no dispositivo.** Religar sem loop de crash da GPU no
`ash.log`; `chrome --version` roda; sessão desenha com aceleração (sem
cair para software à toa).

## 2. Touchpad: conversor, gestos de 3/4 dedos

**Prior art.** Três caminhos, nenhum pronto para o Cros:

- *Daemon de gestos do sistema de origem:* pacote neo
  (`Labs/neo-lacros/cros-gestures-linux/main.cc:18`, inclui
  `gestures/gestures.h`; serviço em
  `cros-gestures-linux.service:7`). É um daemon separado sobre
  evdev cru — a spec do Cros decidiu libinput, não esse daemon.
- *Hospedeiro com compositor intermediário:* no projeto de origem,
  quem possui a libinput é o compositor hospedeiro, e o Ash nem
  consome o touchpad direto (`Labs/aurade/patches/0031-input-display-wayland-lifecycle.patch:210`,
  `:658` — "Weston owns libinput"). Esse desenho some quando o Ash é
  o compositor (base neo-lacros, DRM direto).
- *Conversor embutido com libinput:* existe no upstream, mas desligado
  por default (`use_libinput` default false). Nenhum dos dois projetos
  de `Labs/` o liga nos args que examinamos.

**Cros.** `_3`: `use_libinput = true` (`cros-shell@ddc6bd6`;
`build/args.common.gn:43`, `args.release.gn:50`), patch de compilação
`cros/0019` (ponteiros crus → `raw_ptr`), flag
`LibinputHandleTouchpad` por default na sessão (`cros-session@9836510`).
Resultado provado em caixa: ponteiro, toque para clicar e rolagem de
dois dedos (relatório `fix-touchpad.md`). **Gestos de 3/4 dedos não
funcionam:** o conversor libinput só trata movimento/botão/eixo; os
eventos de gesto de varredura/pinça caem no `default` e a rolagem sai
sempre com contagem de dedos 2, enquanto o consumidor do shell exige
3 ou 4 (`fix-touchpad.md`, seção "Gestos Ash 3/4 dedos").

**Lacuna/risco.** Média: gestos são comportamento esperado do shell
(visão geral com 3 dedos, áreas de trabalho com 4), e o usuário vai
cobrar. O daemon de gestos do prior art não resolve sem reintroduzir
um segundo dono do dispositivo evdev brigando com a libinput.

**Recomendação.** Estender o conversor libinput do próprio shell:
tratar varredura (begin/update/end) lendo a contagem de dedos e
despachando rolagem com 3/4 dedos (espelhando o caminho de gestos
embutido, inclusive o "lift" que vira fling) e pinça despachando o
evento de pinça que o despachante já existe. Nada de daemon novo.

**Verificação no dispositivo.** Toque, rolagem de dois dedos, tap;
3 dedos abre/fecha a visão geral; 4 dedos troca de área de trabalho;
pinça com efeito onde o shell o consome.

## 3. Roda do mouse

**Prior art.** Nenhum dos projetos de `Labs/` trata a roda no
conversor reserva — nos dois, mouse em máquina Linux genérica ou vai
pela libinput do hospedeiro (origem) ou nem é exercitado (neo-lacros
não tem patch de roda). O caminho de gestos embutido do upstream já
converte roda em evento de rolagem, mas só está no código da libinput
de touchpad, não no conversor evdev simples que serve mouses.

**Cros.** Rodada 2: patch `cros/0023` (`cros-shell@cda42b6`) converte
`REL_WHEEL`/`REL_HWHEEL` + alta resolução em evento de rolagem de
mouse no conversor reserva (53px por notch de 120; horizontal negado
seguindo a convenção libinput/Wayland). Compila; sem teste C++ —
mesma posição dos itens 6/7 da rodada 2 (suíte não compila neste
ambiente), verificação é no dispositivo (relatório `bluebird-r2.md`
item 5).

**Lacuna/risco.** Baixa-média: roda de alta resolução e roda inclinada
podem dobrar ou inverter se a convenção de sinal divergir do resto do
shell. Sem teste automatizado, regressão passa despercebida.

**Recomendação.** Manter `cros/0023` como está; na próxima passada de
unidades, portar um teste mínimo do conversor para a suíte que o
ambiente conseguir compilar, ou registrar o roteiro manual como
contrato (notch, alta resolução, inclinada).

**Verificação no dispositivo.** Roda rola páginas e arquivos na
velocidade de um notch por vez; inclinada rola na horizontal no sinal
certo; roda suave (hi-res) não rola em dobro.

## 4. Bateria: indicador e `org.chromium.PowerManager`

**Prior art.** Três níveis, do mais honesto ao mais falso:

- *Projeto de origem (real, sem a interface do shell):* daemon que lê
  sysfs genérico e expõe `org.<origem>.Power` próprio
  (`Labs/aurade/aurade-power/aurade-powerd:77-79` tampa via ACPI,
  `:253-270` `PreparingForSleep`; listener de sysfs em
  `Labs/aurade/patches/0024-power-linux-host.patch:485-488`). Não serve
  a interface que a bandeja do Ash consome — por isso o patch 0024
  roteia as ações por um ajudante próprio e cai para o init no
  fallback (`:44-59`, `/usr/bin/systemctl`).
- *Shim neo-lacros (desonesto):* lê bateria **fixa** em `BAT0` e brilho
  **fixo** em `intel_backlight`, responde volume 50 e monta nada
  (`Labs/neo-lacros/cros-dbus-shims/cros-dbus-shimd.cpp:131,135,142,144`;
  `SetScreenBrightness` é no-op em `:151-154`; as ações de energia
  chamam o init por `popen` em `:169-175` — silenciosamente quebram em
  runit/dinit). O daemon real do sistema de origem existe no conjunto
  (`Labs/neo-lacros/aur-cros-power-manager/cros-powerd.service:8`), mas
  arrasta a cadeia inteira de bibliotecas do sistema de origem.
- *Conclusão da análise comparativa* (`reports/analysis-ember.md`
  §2.4): portar o daemon de sysfs do projeto de origem, com camada de
  ação plugável por init via `login1`, e não reutilizar as leituras
  fixas do shim.

**Cros.** T5 portou o daemon genérico (`org.cros.Power`, sysfs +
UPower quando presente, inibidor via `login1` — `cros-helpers@faafc7d`)
e derrubou os shims desonestos com a justificativa registrada no
ledger. Rodada 2 fechou a interface que faltava:
`cros-helpers@9ec9405` faz o mesmo daemon servir também
`org.chromium.PowerManager` — propriedades de fonte codificadas em
proto a partir de sysfs, brilho sobe/desce, suspender/reiniciar/
desligar via `logind`, sinais `SuspendImminent`/`SuspendDone`, tampa
via ACPI, térmico nominal. Política de barramento compõe o mesmo
daemon, sem unidade nova. Prova em caixa: proto de 149 bytes, bateria
real 77%, 10 testes novos (relatório `bluebird-r2.md` item 1).

**Lacuna/risco.** Baixa no indicador; média no ciclo de suspender:
o gancho de sono do projeto de origem é de systemd
(`Labs/aurade/aurade-power/aurade-power-sleep:2`, "systemd invokes
this as root") e no Cros o gancho runit/dinit "não tem diretório
padrão; só o script shippa" (relatório `t5-helpers.md`, lacunas).
Acordar sem redesenhar ou destravado é o defeito clássico dessa
classe (ver §19).

**Recomendação.** Manter um daemon só, dois nomes. Não ressuscitar
shim de bateria de caminho fixo. Completar o ciclo de sono: confirmar
no dispositivo o par suspender→retomar travado e redesenhando; se o
gancho do init não disparar, registrar o equivalente documentado por
init em vez de depender de diretório que só um init tem.

**Verificação no dispositivo.** Ícone e porcentagem na bandeja;
teclas e slider de brilho movem o painel; fechar a tampa suspende (ou
age como configurado); menu de energia suspende e retoma bloqueado.

## 5. Volume: slider e medidor (cliente PipeWire, não CRAS)

**Prior art.** O projeto de origem tem a única integração de áudio
real dos três conjuntos: cliente PipeWire embutido que implementa a
interface que o shell consome (registrado em
`Labs/aurade/patches/0023-audio-pipewire-settings.patch:934-948`,
inicialização preferindo o cliente PipeWire ao substituto falso;
núcleo do cliente em `:2008-2027`), mais ajustes finos de bolha de
volume e nomes curtos de dispositivo (`0132`, `0135`, `0137` na mesma
pasta) e um ajudante de sessão que garante a pilha
(`Labs/aurade/aurade/aurade-audio:10-27`, comandos `ensure/status/
set-*/mute-*`; cascata init-then-spawn direto em `:52-73`). O shim
neo-lacros de áudio é desonesto: captura `wpctl status` **uma vez** e
devolve sempre 50 de volume
(`Labs/neo-lacros/cros-dbus-shims/cros-dbus-shimd.cpp:76,82-85`).

**Cros.** Os patches `0023/0132/0135/0137` entraram na série, mas a
inicialização que preferia o cliente PipeWire estava atrás de dois
portões mortos (só-substituto + teste de runtime forçado): o shell
caía no cliente falso, sem slider. Rodada 2: patch `cros/0020`
(`cros-shell@3bfd88b`) prefere o cliente PipeWire sob o interruptor
de contas locais, e `cros-session@170967c` roda `cros-audio ensure`
(ajudante portado em `cros-helpers@3f19dae`, que antes ninguém
chamava) antes de subir o shell. Prova: compila no release, TDD da
sessão 40/40 (`bluebird-r2.md` item 2).

**Lacuna/risco.** Média-baixa. O ajudante de áudio tenta a cascata de
inits (sysd de usuário, dinit de usuário presumido, runit de usuário,
spawn direto) — em init fora do piloto, degradação silenciosa para
spawn direto pode deixar dois WirePlumbers ou nenhum. E o slider só
existe se a pilha da distribuição estiver instalada: declarar
PipeWire+WirePlumber como dependência da sessão (já estão na spec
mínima, `install/sistema-minimo.md` §1), não como opcional mudo.

**Recomendação.** Manter cliente embutido apontando para a pilha da
distribuição; nunca o shim com valores fixos. A sessão garante a
pilha **antes** do shell (ordem importa: shell sem servidor de áudio
nasce com o cliente falso). Se a pilha não subir, a bandeja deve
dizer "sem áudio" e não mostrar slider mentiroso — comportamento a
conferir, não a inventar agora.

**Verificação no dispositivo.** Slider e medidor nas configurações
rápidas mexem o volume real; Configurações → Áudio lista dispositivos
reais (alto-falante, fone, microfone); tirar/pôr o fone muda a saída.

## 6. `sudo` no Terminal (`NO_NEW_PRIVS`)

**Prior art.** O projeto de origem resolve exatamente isto no
Terminal nativo: o shell local é um shell Linux de verdade, então
precisa de semântica normal de privilégios para `sudo`/`pkexec`
funcionarem (`Labs/aurade/patches/0012-terminal-native-exec.patch:1124-1134`).
O lock de tela do mesmo projeto usa a mesma liberação no caminho de
desbloqueio (`0130-...patch:375`, `allow_new_privs = true`).

**Cros.** O patch entrou na série, mas a condição
`!IsRunningOnChromeOS()` estava morta (ver causa transversal): o
Terminal herdava `NO_NEW_PRIVS` e o `sudo` morria sem erro útil.
Rodada 2: patch `cros/0021` (`cros-shell@7dd25e5`) libera sob o
interruptor de contas locais.

**Lacuna/risco.** Baixa. Regra de segurança continua valendo para
processos que não são o shell do usuário; a liberação é só para o
processo do Terminal em conta local.

**Recomendação.** Manter a liberação restrita ao lançamento do shell
em conta local. Não generalizar para outros lançamentos do shell.

**Verificação no dispositivo.** No Terminal do Cros: `sudo true`
funciona; `grep NoNewPrivs /proc/$$/status` no shell mostra `0`.

## 7. Arquivos: `$HOME`, diretórios XDG, capturas, loops de crash e escrita

Este item junta quatro defeitos que o autor viu em sequência, mais um
(quinto) ainda em correção. Separar é importante porque têm causas
diferentes.

### 7a. `Meus arquivos` = `$HOME`, downloads e capturas nos diretórios reais

**Prior art.** O projeto de origem resolve a primeira parte:
`GetMyFilesFolderForProfile` devolve `$HOME` em conta local
(`Labs/aurade/patches/0013-files-local-linux-volumes.patch:96-109`
as linhas do arquivo do patch; "Return $HOME/Downloads as MyFiles folder" é o fallback
antigo logo abaixo, em `:109`), registra as pastas do usuário como volumes de
raiz local (`:227`, `Pictures` entre elas) e isenta esses volumes da
proibição de montagem sobreposta (`:329-333`, comentário do "HACK").
O redesenho posterior de Arquivos (`0077`–`0089`, mesma pasta) troca
a janela inteira por um aplicativo que lê/escreve via serviço local
em loopback (`0089:10-14,36-41` no patch já renomeado para o serviço
do Cros).

**Cros.** Rodada 2 (`c82e5ee`, patch `cros/0022` + `cros-session@06199a0`):
`Meus arquivos` = `$HOME` re-portando o portão para o interruptor de
sessão, downloads no diretório XDG real, capturas em
`Pictures/Screenshots` pré-criado pela sessão. A listagem foi a
origem do defeito seguinte.

### 7b. Loop `volume_manager` CHECK ao montar downloads

**Causa (provada, relatório `fix-myfiles.md` §3).** Com o teste de
runtime forçado, `GetHomeDir()` devolve `/` — a montagem de "Meus
arquivos" registrava `/`, que se sobrepõe às montagens de sistema
(`/media/archive`, `/media/removable`) e tomava o CHECK em
`volume_manager.cc:1703`. O projeto de origem nunca quebra aqui
porque não força o teste: o `GetHomeDir()` real devolve `$HOME` e as
montagens vivem sob um diretório temporário sem sobreposição
(`fix-myfiles.md` §3). A hipótese inicial "perfil dentro de `$HOME`
sobrepõe" foi falsada pela reprodução nos dois layouts.

**Cros (`_5`).** `cros/0022` emendada (`cros-shell@93e5419`): o
curto-circuito para `/` é ignorado quando o interruptor de contas
locais está presente, e `MountDownloadsVolume` degrada para o
`Meus arquivos` local do perfil com `LOG(ERROR)` em vez de crashar.
Prova: sessão ativa 60–90s em caixa, caminho de degradação exercitado
com `HOME=/`, zero FATAL de volume (`fix-myfiles.md` §7).

### 7c. Loop `string_ordinal` CHECK nos pinos (mascarado pelo 7b)

**Causa (provada em §4 do mesmo relatório).** Remover o pino do
navegador embutido (item 10) quebrou a pré-condição de um ajudante
que ancora pinos "depois do navegador embutido": sem esse pino e sem
nenhum outro (perfil novo), o ordinal de âncora é inválido e toda
operação dispara CHECK. Era pré-existente à rodada 2 na forma
mascarada — com o conserto de 7b, apareceu no primeiro login.

**Cros (`_5`).** `cros/0026` emendada no mesmo commit: ancora antes
do primeiro aplicativo pinado quando o navegador embutido não está
pinado; comportamento upstream com o pino presente fica idêntico.
Auditoria dos irmãos registrada no relatório (um CHECK irmão segue
inalcançável em conta local; o de M162 foi mantido só fora do Cros).

**Lacuna/risco (7a–7c).** Médio: a classe "CHECK cuja premissa a
rodada 2 invalidou" pode ter mais membros. O relatório deixa a
auditoria de `NotFatalUntil` restantes como pendência explícita.

### 7d. Criar/copiar/colar não funciona no dispositivo (rodada 3, em correção)

**Prior art.** O projeto de origem tem duas metades que precisam
andar juntas: (i) os patches de volumes locais sobre o gerenciador
embutido (`0013`, mais `0039`–`0089`, `0114/0115`, `0154/0155`, `0159`
— a série do Cros herdou quase todos); (ii) a **sessão sobe o serviço**
de arquivos local antes do shell e o encerra com a sessão
(`Labs/aurade/chromiumos-ash/chromiumos-ash-session-child.sh:247-270`:
serviço em loopback na porta prefixada do pacote, via gerenciador de
usuário quando há, lançamento direto como reserva; "uma sessão o
possui dos dois extremos"). Sem (ii), a metade (i) que fala com o
serviço não tem com quem falar.

**Cros.** A série traz (i) inclusive o redesenho que vira a janela
(`0088`) e a permissão CSP para o serviço em loopback (`0089`, já
renomeado para o nome do serviço do Cros). Mas **nenhum repositório
do Cros embarca nem sobe esse serviço**: busca por
`crosfs`/`auradefs`/porta loopback em `cros-session`, `cros-helpers`
e no template de pacote volta vazia, enquanto o prior art sobe o
daemon na sessão-filho (`:261-270`). A listagem de `$HOME` foi provada
em caixa no `_5` (captura de tela inspecionada,
`fix-myfiles.md` §7), mas criação/cópia/colar **não** foram provadas
— nem em caixa nem no dispositivo. O relatório ainda registra, como
desvio deliberado fora do escopo, que o bloco de serviços de desktop
(`ShowFolders` etc.) segue atrás de portão morto (ver causa
transversal), com colisão de posse de portal a desenhar.

**Lacuna/risco.** **Alto e atual (P0):** é o defeito que o autor
encontra hoje ao usar a máquina. A hipótese de trabalho da rodada 3
(serviço de arquivos não subindo / montagem somente-leitura / portão
de recurso) está no brief `bluebird-r3.md` item C; não foi confirmada
nesta análise e não deve ser tratada como causa fechada.

**Recomendação.** Fechar a metade que falta, no desenho mais
estreito que houver: ou subir o serviço de arquivos local na sessão
(como o prior art: antes do shell, dono é a sessão, porta fixa do
pacote, reserva por lançamento direto) **ou**, se o caminho de
volumes embutido for o que responde pela janela, provar por que a
escrita é recusada e corrigir a permissão/portão na origem. Decidir
com evidência da rodada 3, não por analogia. Em qualquer caso,
criar pasta/arquivo, copiar, colar, recortar, renomear, apagar e
arrastar entre janelas viram roteiro de aceite em caixa **antes** do
dispositivo, incluindo a pasta pessoal de teste — listagem sozinha
não aceita o item.

**Verificação no dispositivo.** Em `~/Documents` (pasta de teste):
criar pasta e arquivo, copiar/colar, recortar, renomear, apagar,
arrastar para outra janela; abrir um arquivo com o aplicativo padrão
da distribuição; download cai em `~/Downloads`; captura cai em
`~/Pictures/Screenshots`.

## 8. Teclado: fileira superior, tecla de busca e layout XKB do sistema

**Prior art.** Três peças separadas no projeto de origem:

- *Atalhos de teclado desktop:* o patch de origem troca a tecla de
  busca/chamadora no topo por Super (`Super` abre a lista de apps,
  `Super+Shift` alterna a visão geral) e remove o binding nu da tecla
  de mídia de lançamento que o Cros precisou restaurar
  (`Labs/aurade/patches/0006-desktop-accelerators.patch:9-14`).
- *Fileira superior como função ou como mídia:* override por
  variável de ambiente e classificação por dispositivo
  (`Labs/aurade/patches/0031-input-display-wayland-lifecycle.patch:520,540-551,600-618`),
  mais o conversor de `weston.ini` da sessão hospedeira (`:137-210`) —
  esta última não se aplica ao Cros, onde o shell é o compositor.
- *Layout do console para a sessão gráfica:* o greeter de origem lê
  `XKBLAYOUT`/`XKBVARIANT`/modelo/opções de `/etc/vconsole.conf` e
  escreve a seção de teclado do hospedeiro, com reserva US quando
  não há nada (`Labs/aurade/aurade-greeter/aurade-greeter-session:90-121`,
  em especial `:100-113` e o fallback `:119`). O instalador grava as
  mesmas linhas (`Labs/aurade/aurade-boot/README.md:50`).

**Cros.** Rodada 2: a classificação interna (`i8042`) já tratava a
fileira no Bluebird, exceto o binding removido — restaurado nu como
visão geral (patch `cros/0025`, `cros-shell@d363598`). A sessão
(`cros-session@4dc43a8`) resolve o layout com a cascata
`CROS_XKB_*` > `XKB_DEFAULT_*` > vconsole > `rc.conf` > localectl >
idioma (`bin/cros-session:235-447`, conversão vconsole em `:247-248`),
exporta `XKB_DEFAULT_*` para os apps nativos e semeia o método de
entrada correspondente só na primeira vez, sem atropelar a escolha
do usuário. Prova: 5 testes de sessão novos, suíte 40/40
(`bluebird-r2.md` item 6). A variante `layout1,layout2` múltipla é
exportada aos apps mas não semeia método de entrada — troca de
layout segue do usuário, pelo desenho.

**Lacuna/risco.** Baixa-média: teclado com fileira física diferente
(externo sem fileira de mídia, função travada por hardware) depende
da classificação interna e do override; o override da origem por
ambiente não foi portado, só a cascata de layout da sessão. Teclado
externo é o caso a exercitar.

**Recomendação.** Manter layout do **sistema** como fonte (sessão lê
vconsole/ambiente, nunca embute layout próprio). Se um teclado
externo aparecer com fileira errada, portar o override por ambiente
da origem como variável `CROS_*` documentada, não como novo patch de
comportamento.

**Verificação no dispositivo.** Fileira inteira age (voltar,
atualizar, tela cheia, visão geral, brilho, volume, captura); tecla
de busca/supervisor abre o lançador; com layout `br-abnt2` no
vconsole, `ç ^ ~` e teclas mortas digitam certo no ambiente gráfico,
no Terminal e nos apps; o seletor de método de entrada mostra
`xkb:br::por` (ou o equivalente do sistema).

## 9. Idioma: seguir o sistema e reiniciar sem matar a sessão

**Prior art.** O idioma no prior art é problema de **sessão**, não de
patch: o caminho de lançamento da origem lê `locale.conf` no shell
que sobe cada app (`Labs/aurade/patches/0098-...:664-672` — remover
o `LANG=C.UTF-8` prefixado que abria tudo em inglês) e a tela de
boas-vindas tem telas de idioma próprias (`0095`, `patches/`). Não
há, no prior art examinado, quem derive o idioma da interface do
shell a partir de `LC_ALL`/`LANG` nem quem reinicie a sessão por
dentro — no desenho de origem, reiniciar é derrubar e subir a sessão
pela sessão-filho com guarda de loop de crash (§13).

**Cros.** Rodada 2, duas metades que andam juntas
(`cros-session@6191bb4` + `cros-helpers@c37c3d3`):

- *Idioma:* `bin/cros-shell:99-201` deriva a etiqueta do ambiente
  (`LC_ALL` > `LC_MESSAGES` > `LANG`; `CROS_LANG` força), passa
  `--lang` e semeia `intl.app_locale` no primeiro uso. Escolha feita
  na interface vence (pref diferente da semente ⇒ sem `--lang`);
  mudança do idioma do sistema re-semeia enquanto o pref ainda é
  a semente.
- *Reinício:* o shim de sessão passa a encerrar quem chamou
  (`SIGTERM`, depois `SIGABRT` após 3s), como o gerente real — antes,
  ninguém era dono do ciclo de vida do processo do shell, então
  "reiniciar" pela interface não relançava nada e a sessão morria
  suja. O laço da sessão relança, com teste travando o relançamento.

**Lacuna/risco.** Média-baixa: perfil existente cuja escolha de
idioma na interface coincida com a semente antiga pode ser
re-semeado por cima na troca de sistema — aceitável pelo desenho
(pref == semente significa "ninguém escolheu ainda"), mas é o tipo de
surpresa que volta como defeito. O contrato de boas-vindas foi
estreitado de propósito (semeadura de idioma escreve um `Local
State` só de idioma; a tela de boas-vindas, quando roda, vence pela
lógica do marcador — `bluebird-r2.md`, notas).

**Recomendação.** Manter as duas metades juntas: idioma derivado do
sistema com escolha do usuário intocável, reinício sempre pelo dono
do ciclo de vida (shim encerra, sessão relança). Não introduzir
segundo mecanismo de reinício (sinal novo, relaunch dentro do shell).

**Verificação no dispositivo.** Mudar o idioma do sistema e religar:
a interface segue. Mudar pela interface e reiniciar: volta para
sessão funcionando, sem recuperação manual. Escolha da interface
sobrevive a reboots e não é atropelada por troca posterior do sistema.

## 10. Loja embutida, navegador embutido e neutralidade

**Prior art.** Nenhum dos três conjuntos resolve "não entregar
navegador": o projeto de origem mantém integração web própria
(`Labs/aurade/patches/0017-google-web-integration.patch`, apps web e
conta na interface — a série do Cros mantém o patch só como
complemento de login, sem a entrega de navegador) e a base
neo-lacros assume o binário completo como produto. O corte do
KibaOS/Lumen vai na direção contrária à do Cros: remove a interface
web inteira do shell (`Labs/kibaos/patches/STATUS` documenta as
perdas) e empacota um navegador externo pré-compilado de terceiros
que a spec do Cros rejeita por obrigar tudo do fonte. Ou seja: a
neutralidade do Cros é decisão de produto própria, não herança.

**Cros.** Ruling do autor (18/12, refinado 19/12): sem entrega de
navegador (sem codecs, ruim), sem loja embutida, sem descoberta
estilo loja; links abrem no padrão da distribuição. Rodada 2
(`cros-shell@84c0fb4`, patch `cros/0026`; `cros-session@399c6a2`,
`56b067d`): pinos padrão só arquivos/terminal/configurações, migração
despinando loja e navegador embutido em perfis existentes (e não
re-pinando), bloco de descoberta desabilitado, lançador escondendo os
três, abertura `http(s)` roteada para fora (`xdg-open`; `file://`
fica no motor), lançador de navegador próprio removido da sessão.
As linhas de configurações da loja já eram condicionadas à presença
do subsistema Android — que o Cros não liga. Prova: compila no
release; `_4` instala sem o lançador próprio (`bluebird-r2.md`
item 8). O defeito 7c (ordinal dos pinos) nasceu desta rodada e foi
fechado no `_5`.

**Lacuna/risco.** Baixa, com um resíduo de auditoria: todo caminho
que assume "navegador embutido pinado" é uma premissa a caçar (foi o
7c). Resta também a decisão registrada de não abrir links pelo
bloco de serviços de desktop do Ash (colisão de posse de portal,
§7d e causa transversal) — a rota atual é a sessão, via
`cros-open-url`.

**Recomendação.** Neutralidade por construção: nenhum ícone, pino,
entrada de menu ou tela de configurações oferece navegador; toda
abertura de link/arquivo passa pela resolução padrão da distribuição
(`xdg-open`/`xdg-settings`/`mimeapps.list`), falhando alto quando o
padrão não existe. Assumir, em revisão de patch, que "navegador
embutido pinado" é premissa inválida em conta local.

**Verificação no dispositivo.** Prateleira e lançador sem navegador
embutido, sem loja e sem descoberta estilo loja — inclusive no perfil
criado antes do `_4`. Clicar num link `http(s)` abre o padrão da
distribuição; nenhum lançador de navegador do próprio produto existe
no sistema.

## 11. Conta: nome exibido × id interno `@local.cros` (em aberto)

**Prior art.** O projeto de origem fixa o id como chave de perfil e
aceita a consequência: conta local é `usuario@local.<origem>` com
fluxo offline (`Labs/aurade/patches/0001-local-accounts-core.patch:40,132,184,272`,
constante do domínio repetida nos pontos de uso; documento em
`Labs/aurade/docs/local-accounts.md:16`). O nome dado pode não
existir — patch tardio da origem trata justamente o título vazio em
configurações caindo para nome exibido e depois para o próprio id
(`Labs/aurade/patches/0141-an-account-without-a-given-name-keeps-its-title.patch:14-26`
nos hunks). Ou seja: a origem protegeu a **superfície** (título nunca
vazio/quebrado), não trocou o formato do id.

**Cros.** Decisões em três atos (`progress.md`, 18/12): (1) backlog —
exibido nunca é o id; id interno mantido. (2) Ruling seguinte adotou
id = usuário@hostname gravado no primeiro login — **revogado na
sequência pelo próprio autor**: o formato fica **em aberto**
(hostname × escolha no boas-vindas × hash estável independente do
hostname), a decidir em brainstorming; o MVP mantém
`usuario@local.cros` interno. (3) Rodada 2 implementa só a parte
fechada: nome exibido a partir do sistema (patch `cros/0027`,
`cros-shell@52700f3` — preenche o nome exibido do GECOS, senão o
login, para contas sem nome persistido; em memória, edição de GECOS
aparece no próximo login; id intocado).

**Lacuna/risco.** Média: é a única decisão de identidade em aberto, e
ela é irreversível depois que houver perfis reais (trocar o formato
do id troca a pasta/diretório do perfil). O custo de adiar é baixo
enquanto o piloto for de um usuário; o custo de chutar é recriar
perfil.

**Recomendação.** Não decidir por acidente em patch: manter id
interno atual e nome exibido do sistema até a sessão de decisão
registrada. Critérios a levar para essa sessão: trocar o hostname
não pode trocar o perfil; apagar o arquivo de estado local não pode
mudar a identidade; nome exibido continua vindo do cadastro do
sistema, nunca do id.

**Verificação no dispositivo.** Pods de login, tela bloqueada, cartão
do usuário nas configurações rápidas e Configurações → Contas mostram
nome completo ou login — nunca o id interno. Trocar o hostname e
religar mantém o mesmo perfil e os mesmos arquivos.

## 12. Boas-vindas só no primeiro boot

**Prior art.** A origem tem fluxo completo de conta local e
configuração inicial sem serviços externos (`0002` telas da conta
local, `0093`–`0095` remoção de telas/prompt de terceiros, `0097`
"mostra esta máquina") e consulta a conclusão pela preferência
`OobeComplete` (`Labs/aurade/patches/0002-local-account-oobe.patch:499`,
`IsOobeCompleted`). O desenho de origem presume sessão sob
gerenciador de login gráfico, onde a tela de login/boas-vindas decide.

**Cros.** O piloto não tem gerenciador de login (§13): a sessão
direta sinaliza "usuário já logado" sem a flag de gerenciador, e a
sessão semeia a conclusão de forma idempotente (marcador +
`OobeComplete=true` + usuário logado + `profile_requires_policy=false`,
fundindo sem remover chaves; `bin/cros-session:121-205,447-459`).
Só `CROS_FIRST_BOOT=1` mostra o fluxo completo. Contrato ajustado na
rodada 2: a semente de idioma pode criar um `Local State` só com o
idioma — "não cria estado" virou "não semeia conclusão de boas-vindas".
O vaivém de política (guarda que derrubava login direto) foi fechado
em caixa no e2e do Void (`cf715e2`, relatório `void-e2e.md` §3.2) —
mesma classe do item 17.

**Lacuna/risco.** Baixa no piloto (uma máquina, sistema já
instalado); média quando houver imagem de primeira instalação: o
caminho `CROS_FIRST_BOOT=1` é exercitado só por testes de sessão, não
no dispositivo com o gerenciador de login da Task 11 (§13).

**Recomendação.** Manter o interruptor único e explícito
(`CROS_FIRST_BOOT`), semeando conclusão apenas no caminho instalado.
Quando a Task 11 entregar o login gráfico, o primeiro boot real deve
passar pelo fluxo completo uma vez, no dispositivo, antes de declarar
o item fechado para imagens novas.

**Verificação no dispositivo.** Sistema instalado: religar cai direto
na sessão, sem boas-vindas. `CROS_FIRST_BOOT=1 cros-session` em sessão
de teste sobe o fluxo completo e, ao concluir, boots seguintes voltam
a ser diretos.

## 13. `Ctrl+C` no TTY mata a sessão; login definitivo (Task 11)

**Prior art.** Nos dois conjuntos com sessão completa, quem sobe e
supervisiona a sessão gráfica é um gerenciador de login ou um
compositor hospedeiro filho dele — nunca um shell de TTY em primeiro
plano:

- *Origem:* sessão sob gerenciador de login sobe o compositor
  hospedeiro, que lança a sessão-filho como seu cliente
  (`Labs/aurade/chromiumos-ash/chromiumos-ash-session.sh:187-192`,
  `exec dbus-run-session -- weston … -- sessão-filho`, com
  pré-voo de renderização em `:17-90`, recusa com tela de erro de
  sessão em `:45-51` e código 78). A sessão-filho supervisiona com
  laço de reinício, guarda anti loop de crash, log rotativo da sessão
  anterior preservado e recusa honesta quando outro compositor já
  segura o socket
  (`Labs/aurade/chromiumos-ash/chromiumos-ash-session-child.sh:284-360`,
  em especial a recusa `:320-360`). Sinais vão para limpeza
  (`trap cleanup EXIT INT TERM` em `:219`), nunca para matar a
  sessão pelo teclado do usuário.
- *Greeter de origem:* pacote dedicado sobre `greetd`, com greeter
  textual **mantido de propósito** como caminho de emergência quando
  o gráfico não sobe
  (`Labs/aurade/aurade-greeter/PKGBUILD:12,21-25`; a sessão do greeter
  publica o layout vconsole do §8). O documento de contas locais
  exige revisão de segurança própria antes de beta e proíbe senhas em
  argv/ambiente/log (`Labs/aurade/docs/local-accounts.md:41-55`).
- *neo-lacros:* sessão sob alvo de usuário do init, com ativação de
  ambiente via barramento
  (`Labs/neo-lacros/cros-session/ash-session:127-145`) — também sem
  TTY controlador.

**Cros.** Piloto aceita o arranjo provisório com os olhos abertos
(rulings de 18/12 em `progress.md`): login no TTY + `cros-session`,
explicitamente sem autostart por perfil de shell; sair só pelo menu.
O defeito é conhecido e nomeado: como a sessão roda em primeiro plano
no terminal, `Ctrl+C` entrega o sinal ao grupo inteiro e derruba a
sessão gráfica. O definitivo é a Task 11: sessão sob gerenciador de
login gráfico via `greetd`, **sem systemd** (o piloto roda runit), sem
TTY controlador, com a sessão em nova sessão/grupo ignorando
`SIGINT` e com serviços de usuário do init da distribuição quando
houver. O esqueleto já existe no Cros: entrada `Cros` em
`wayland-sessions/` para qualquer gerenciador de login escolher
(`cros-session/data/wayland-sessions/cros.desktop`), serviços de
sessão por init e o verbo de troca de usuário restrito ao greeter
existente (`cros-helpers`, `cros-session-control` — hoje sem pacote
que forneça o greeter, erro honesto, relatório `t5-helpers.md`).

**Lacuna/risco.** **Alto para uso diário, baixo para o piloto
assistido:** um `Ctrl+C` reflexo no TTY (ou um SIGHUP ao fechar o
terminal) derruba a sessão sem salvar nada. É o item em que gasto
zero em paliativo é a decisão certa — qualquer remendo no laço do
TTY (ignorar sinal, relançar no shell) vira código morto quando o
gerenciador de login chegar e pode mascarar o defeito real.

**Recomendação.** Não remendar o TTY. Ordem de entrega da Task 11:
(1) `greetd` como gerenciador de login do piloto, com o greeter
gráfico próprio e o textual de emergência mantido como caminho de
entrada (lição do prior art acima); (2) sessão lançada por ele em
nova sessão, sem TTY controlador, ignorando `SIGINT`; (3) sair só
pelo menu ou pelo gerenciador. Autenticação só via PAM do §16,
senha nunca em argv/ambiente. Manter `cros-session` no TTY como
caminho de recuperação documentado, não como caminho principal.

**Verificação no dispositivo.** Boot cai no greeter gráfico; senha
errada não entra e não vaza no log; login sobe a sessão; `Ctrl+C` no
TTY de recuperação não derruba a sessão gráfica; desligar o greeter
gráfico (pacote removido) ainda deixa entrar pelo textual; sair pelo
menu volta ao greeter.

## 14. Apps nativos: ambiente, ponte X11, lançador e Flatpak

**Prior art.** Os dois conjuntos concordam no desenho, divergem no
mecanismo:

- *Publicador de apps:* a base neo-lacros cria publicador próprio a
  partir de `.desktop` XDG, lendo `XDG_DATA_DIRS` (+ casa do usuário)
  em tempo de execução
  (`Labs/neo-lacros/aur-chromium-ash-de/patches/0007-ash-xdg-desktop-app-publisher-and-shelf.patch:138-160`,
  coleta de raízes em `GetDesktopRoots`). A origem reutiliza o
  publicador do subsistema de apps Linux e corrige ~15 bordas depois
  (foco ao abrir, item na prateleira, tamanho útil, ícones XPM,
  cursor do desktop, aparecer/sumir quando o pacote muda — análise
  em `reports/analysis-ember.md` §2.8). Sozinho, o publicador novo
  **não** traz essas bordas.
- *Ambiente de lançamento:* a origem injeta o ambiente inteiro em
  cada app (`WAYLAND_DISPLAY` do socket do servidor de janelas,
  backend gráfico do toolkit, `MOZ_ENABLE_WAYLAND=1`, sessão XDG —
  `Labs/aurade/patches/0021-linux-apps-integration.patch:540-580`) e
  depois corrige os dois erros clássicos: não prefixar idioma nem
  forçar software (`0098-...:646-672`) e, quando a ponte X11 existe,
  entregar o `DISPLAY` dela ao app
  (`0098-...:649-660`, via variável de sessão). Sem display, a origem
  **diz ao usuário** em vez de deixar o app sair calado (`:674-687`,
  toast de "sem display").
- *Ponte X11:* na origem, a sessão-filho escolhe o número do display
  uma vez (`session-child:84-110`), espera o socket do servidor de
  janelas aparecer, sobe a ponte como cliente dele e **tenta de novo
  até 10 vezes** se a ponte terminar cedo (socket velho que recusa a
  primeira conexão), com pausa entre tentativas
  (`session-child:173-198`); recursos X11 são mesclados quando o
  socket X aparece (`:121-131`). A base neo-lacros usa outro
  mecanismo (dois processos do subsistema de origem, um Wayland e um
  X11, sob alvo de usuário — `Labs/neo-lacros/cros-session/ash-session:167-190`)
  que a spec do Cros rejeitou: só a ponte simples, um processo só.
- *Flatpak:* nenhum prior art sobe exportações Flatpak por padrão na
  sessão que examinamos; é extensão do desenho XDG (diretórios de
  exportação entram em `XDG_DATA_DIRS`), já prevista na decisão do
  Cros de apps de primeira classe com portais.

**Cros.** Base atual (pré-rodada 3): publicador neo-lacros na série
(`neolacros/0007` — lê `XDG_DATA_DIRS`, mas **não injeta ambiente
nenhum** ao lançar: busca no patch só acha a leitura dos diretórios);
sessão já monta `XDG_DATA_DIRS` com as exportações Flatpak de sistema
e de usuário (`bin/cros-session:489-495`), escolhe o display X11 e
exporta `DISPLAY`/`CROS_HOST_APP_X11_DISPLAY` (`:647-660`), publica o
ambiente ao barramento de ativação (`:801-803`) e sobe a ponte
esperando o socket aparecer — **uma tentativa só**, sem reinício
(`:913-933`, chamada em `:976` a cada volta do laço). Sintomas do
autor no dispositivo após o `_5` (brief `bluebird-r3.md` itens A/B):
app gráfico pelo Terminal sai com erro de display; a ponte morre com
`NoCompositor` (subiu antes de o servidor aceitar conexão ou com
`WAYLAND_DISPLAY` errado); o lançador não lista os apps instalados.
Leitura cruzada: socket "existir" não é "aceitar conexão com
compositor pronto" — é exatamente o caso em que a origem tenta 10
vezes; e app lançado pelo Terminal herda o ambiente do shell, que no
DRM direto (sem hospedeiro) traz `WAYLAND_DISPLAY` vazio/errado em
vez do nome do socket do servidor de janelas.

**Lacuna/risco.** **Alto e atual (P0, rodada 3).** Sem ambiente
correto, nenhum app nativo abre — nem pelo lançador nem pelo
Terminal — e a ponte sem reinício vira falha permanente até religar.

**Recomendação.** Fechar os três pontos no desenho do prior art, na
camada mais estreita:

1. *Ambiente em todo lançamento:* sessão publica
   `WAYLAND_DISPLAY=<nome do socket exo>`, `XDG_RUNTIME_DIR`,
   `DISPLAY=<ponte>`, `XDG_SESSION_TYPE=wayland` e a preferência de
   backend por toolkit (`MOZ_ENABLE_WAYLAND=1` somente onde o toolkit
   o entende, `QT_QPA_PLATFORM`, `GDK_BACKEND`, `SDL_VIDEODRIVER`,
   `_JAVA_AWT_WM_NONREPARENTING=1` conforme o brief da rodada 3) —
   tanto no caminho do lançador/publicador quanto no shell do
   Terminal, que herda da sessão. Não prefixar idioma nem forçar
   renderização por software (lição do `0098`).
2. *Ponte sobe depois e de novo:* esperar o socket **aceitar
   conexão** (não só existir), com tempo limite; se a ponte morrer,
   reiniciar com pausa e número limitado de tentativas (espelhar as
   10 tentativas da origem), matando a ponte ao fim da sessão para o
   display ficar livre. Silenciar o aviso de grupo `wayland`: o
   servidor não deve exigir esse grupo.
3. *Lançador lista o sistema inteiro:* publicador varre
   `XDG_DATA_DIRS` (incluindo exportações Flatpak já montadas pela
   sessão) + diretório do usuário, com ícone, e lança com o ambiente
   do ponto 1. Conferir qual interruptor/recurso liga o publicador e
   ligá-lo por padrão na sessão — listagem desligada por gate é o
   defeito mais provável do sintoma "nada aparece".

Sem display (renderização por software, servidor desligado), avisar
na interface em vez de deixar o app sair calado — comportamento do
prior art (`0098`, toast) a recuperar quando houver o ponto de
injeção certo.

**Verificação no dispositivo (caixa primeiro).** Na caixa Void da
rodada 3, com aplicativos gráficos e um X11 simples instalados:
abrir pelo lançador **e** pelo Terminal (janela aparece nas duas
vias), app X11 pela ponte, app recém-instalado aparece sem religar.
No Bluebird: mesmo roteiro, mais conferir o log da ponte sem
`NoCompositor` repetido e sem o aviso de grupo.

## 15. Isolamento de teste: container não toca o áudio do host

**Prior art.** Nenhum: busca por runtime privado/`PIPEWIRE_REMOTE`
nos três conjuntos só acha o diretório de runtime privado do
**instalador** da origem (não da sessão de teste). As caixas de teste
do prior art rodam na máquina de desenvolvimento com o runtime do
usuário compartilhado — o defeito é específico do ambiente de
desenvolvimento do Cros (container distrobox sobre o host, com
`/run/user/<uid>` visível dos dois lados), não um defeito conhecido
dos projetos de origem.

**Cros.** Ruling do autor em duas etapas (`progress.md`, 18/12):
primeiro "teste em container NUNCA toca o áudio do host"; refinado no
mesmo dia para "mantém áudio, mas em PipeWire+WirePlumber próprios
no container (runtime dir privado), nunca o do host". Na base que
foi ao dispositivo (`_5`), a entrada de teste
(`bin/cros-nested:36-44,53-120`) subia barramento de sistema privado,
mas **passava o `XDG_RUNTIME_DIR` do host intacto** (a rodada 3, em
curso no momento desta escrita, implementa runtime privado com só o
socket aninhado do hospedeiro ponteado e pilha de áudio própria —
diff ainda não commitado em `cros-session`, na mesma direção desta
recomendação)
(de propósito: o `WAYLAND_DISPLAY` aninhado mora lá) — e o socket do
servidor de áudio mora no mesmo diretório, então o shell sob teste
conecta no servidor do host e já silenciou a sessão do autor uma vez
(brief da rodada 3, item D; relatório `fix-myfiles.md` §7 tem o
rastro do teste vazando para o anfitrião).

**Lacuna/risco.** **Alto para quem desenvolve** (dano colateral fora
da caixa: mutar/silenciar a sessão do host), baixo para o produto.
Enquanto não fechar, todo teste com áudio deve ser assumido como
capaz de vazar.

**Recomendação.** Separar os dois usos do runtime no teste: manter o
caminho do `WAYLAND_DISPLAY` do anfitrião apontando para o socket
aninhado, mas dar ao container/runtime de teste um PipeWire+
WirePlumber próprios (diretório de runtime privado do container,
ambiente do servidor de áudio apontando só para ele —
`PIPEWIRE_REMOTE` inválido ou socket próprio). Aplicar a mesma
disciplina a qualquer outro socket do host alcançável pelo runtime
compartilhado onde for prático. Travar com teste: a suíte/smoke de
teste falha se o cliente sob teste resolver o servidor do host.

**Verificação.** Em caixa: teste com áudio sobe, volume do teste não
move o volume do host (conferir os dois lados), e o log do teste
mostra o servidor de áudio privado. No host: sessão pessoal intacta
depois de rodar a suíte completa de teste.

## 16. PAM: um arquivo genérico para todas as distribuições

**Prior art.** A origem inclui a pilha pelo nome fixo da sua
distribuição (`Labs/aurade/aurade-account-helper/aurade.pam:1-6`:
quatro facilidades incluindo o serviço de login da distribuição de
origem; helper autentica via PAM lendo a senha por stdin, nunca por
argv — `aurade-account-helper.cc:181-189`, regra repetida no
documento de contas em `Labs/aurade/docs/local-accounts.md:16-20`).
O lock de tela acompanha um segundo serviço mínimo
(`Labs/aurade/chromiumos-ash/aurade-lock.pam:1-3`).

**Cros.** Começou com variantes por distribuição + autodeteção
(`cros-helpers@8c2a6e2`), provadas em Void e em sistema baseado em
Debian; o autor então fixou a regra "integração = padrão Linux
genérico, ajuste só se inevitável" e as variantes viraram **um
arquivo só**: `/etc/pam.d/cros` com `include login` nas quatro
facilidades (`cros-helpers@5269f81`;
`account-helper/pam/cros.pam:1-6`), sem opção de build nem probe. O
serviço de bloqueio segue o mesmo desenho mínimo
(`cros-session/data/cros-lock.pam`). Prova registrada no relatório
`t5-helpers.md` (follow-up T5c): senha certa sai 0 calada, errada
sai 1 com erro honesto, nos dois containers; testes de arquivo único
em `tests/test_pam_generic.py`.

**Lacuna/risco.** Baixa. O único caso fora do desenho é uma
distribuição sem o serviço de login padrão — tratada como override
documentado de quatro linhas a cargo do empacotador, mantendo o
nome do serviço `cros` (registrado no ledger como custo aceito).

**Recomendação.** Manter o arquivo único. Nada de variantes por
distribuição no produto; empacotador de distro sem o serviço padrão
instala o equivalente mínimo e documenta. Senha sempre por stdin,
nunca em argv/ambiente/log (regra da origem, vale para o greeter da
Task 11).

**Verificação no dispositivo.** Login e desbloqueio de tela aceitam a
senha real da conta; senha errada é recusada sem deixar segredo no
`ash.log`; `cros-account-helper` responde certo/errado nos dois casos.

## 17. Gerente de sessão (shim) e tela preta

**Prior art.** A origem trata os dois como problema de sessão:
shim de gerente de sessão no barramento de sistema com marcador de
tela bloqueada que impede **relançar destravado** depois de crash
(análise comparativa §2.2: portar shim + supervisor juntos, senão o
relançamento volta destravado), pré-voo de renderização antes de
subir qualquer coisa (render node existe? tem 3D por trás? pode ser
aberto por permissão — três respostas diferentes, três destinos:
desenha em software, recusa com erro legível, recusa por permissão)
e sessão de erro quando a sessão não sobe (`chromiumos-ash-session.sh:17-95`
acima; sessão-filho com log e recusa honesta de segundo compositor
em `session-child:284-360`). A base neo-lacros, por sua vez, tolera
a ausência dos serviços do sistema de origem por desenho (patches
`0015`/`0016` da sua série: checks de runtime tolerantes, posse de
barramento tolerante) — mas assume que o barramento existe.

**Cros.** Três camadas, todas empacotadas:

- *Shim:* `org.chromium.SessionManager` no sistema, dono raiz por
  política, servido pelos helpers; a sessão o alcança pelo nome no
  barramento (ativação sobe o shim), nunca o lança (`cros-session`
  § religar/OOBE e relatório `t6-session.md`). O verbo que encerra
  quem chamou foi corrigido na rodada 2 (§9).
- *Sem barramento de sistema:* em container não há sistema nenhum e
  o shell abortava em envio por barramento nulo — a entrada aninhada
  sobe barramento de sistema **privado** antes do shell e o
  supervisiona (`cros-session@658039c`; relatório `void-e2e.md` §3.5).
- *Pré-voo:* a sessão já decide software-vs-GPU por render node
  (sem render node → SwiftShader; falha de permissão em DRM →
  recusa 78) e guarda de loop de crash no relançamento
  (`t6-session.md`, entregue). Duas correções de socket/política do
  e2e Void (`cf715e2`) e o conserto do delegate de display aninhado
  (`cros/0017`, `aa82423`, relatório `fix-nested.md`) são da mesma
  família: o shell morria no init antes de pintar qualquer coisa.

**Lacuna/risco.** Médio-baixo no piloto. Restam os desenhos finos do
prior art não portados: marcador de bloqueio sobrevivente a crash
(provado só enquanto o shim viver; se o shim morrer junto, o
relançamento volta destravado — conferir) e tela de erro de sessão
quando o pré-voo recusa (hoje o usuário vê TTY/log, não uma tela do
produto). Os erros ruidosos tolerados no log (`ResourceManager`,
`CrosDisks` ausentes) são benignos por tolerância dos clientes —
registrados como ruído aceito, sem daemon novo (`bluebird-r2.md`,
notas).

**Recomendação.** Manter as três camadas. Antes de declarar o item
fechado, exercitar no dispositivo as três mortes: matar o shell
(tela bloqueada volta), matar o shim (relançamento não volta
destravado), tirar a permissão do render node (recusa legível, não
tela preta). A tela de erro de sessão é trabalho da Task 11 (greeter
mostra a falha), não um remendo novo agora.

**Verificação no dispositivo.** Logar, cair o shell de fora,
relançar: volta bloqueado pedindo a senha. Sem rede/GPU o log diz o
porquê em vez de silêncio. Nenhuma tela preta termina só no
TTY sem explicação no log da sessão.

## 18. Build: Nix vs. release portátil, `ninja -k 0` em lotes

**Prior art.** Os três conjuntos constroem de um jeito cada:

- *Origem:* script monolítico na distribuição de origem, args
  explícitos com sistema (`use_system_minigbm`, sysroot ligado,
  sem branded — `build-chromeos-ash.sh:169-192`), `ninja` seco
  parando no primeiro erro, pacote da própria distribuição.
- *Base neo-lacros:* receita de pacote da distribuição com args
  escritos em arquivo (visíveis no log, lição de um "sysroot faltando"
  silencioso — `PKGBUILD:453-461`), dois passes de ninja (código
  gerado antes do alvo principal — `PKGBUILD:472-473`) e camadas
  pré-compiladas/pré-geradas que a spec do Cros rejeita (opacas,
  anti-simples de portar).
- *KibaOS/Lumen:* build menor por cortar a interface web (§10),
  com patches novos só para religar o que o corte apagou do grafo
  de build (`0162`–`0177` na sua série) — economia real de tempo,
  produto diferente.

**Cros.** Dois builds, papéis separados e registrados
(`build/build-release.sh:3-9,278-289`; relatórios `t4-build.md`,
`t4-release.md`, `build-process.md`):

- *Dev em Nix:* rápido para validar patches, mas o binário sai com
  interpretador do Nix e **não roda fora do host** — ruling explícito:
  dev só valida, pacote exige release. Custo se errado: distribuir
  binário que não roda em sistema nenhum.
- *Release em container:* sysroot portátil do projeto (glibc 2.31,
  loader `/lib64/ld-linux-x86-64.so.2`, `RPATH=$ORIGIN`), dependências
  de sistema injetadas/guarded no sysroot (libseat, libinput), libs
  do sistema linkadas, strip só no instalado, smoke em container
  limpo. Prova registrada a cada pacote (`_1`–`_5`): interp, `NEEDED`,
  teto de glibc, zero referências ao host de build.
- *Lotes:* em vez de conserta-um-recompila, passadas
  `ninja -k 0 -j16` que coletam **todos** os erros de uma vez,
  lote estreito de correções, recompilação curta seguinte. Medido:
  passada 1 com 11 falhas em horas, lote de 9 correções, passado
  seguinte zerado em segundos (`t4-release.md`). Transiente de
  ferramenta sob `-j` alto é tratado como transiente **uma** vez —
  reapareceu, investiga-se (ruling no ledger).

**Lacuna/risco.** Médio: é o processo mais caro do projeto e o mais
fácil de regredir em silêncio (um `.pc` que some do sysroot refeito,
um default de args que volta a embutir biblioteca — §1). Os guardas
pontuais existem (asserts de libinput/libseat no script de release);
a classe inteira não tem guarda única.

**Recomendação.** Manter dev≠pacote e lotes `-k 0`. A cada pacote:
conferir interpretador, `NEEDED` proibidos (embutidos substituídos
pelo sistema), teto de glibc e smoke fora do host de build — a
mesma lista que os relatórios `_2`–`_5` já repetem, como portão,
não como memória. Nova biblioteca de sistema entra pela mesma via:
presente no sysroot com guarda idempotente + dependência explícita
no template do pacote.

**Verificação no dispositivo.** Pacote novo instala limpo no
Bluebird, `--version` roda, `ldd` sem "não encontrado", serviços
sobem e a sessão loga — sem tocar na máquina de build.

## 19. O que o prior art já tropeçou e o piloto ainda não

Nada abaixo foi encontrado pelo autor no Bluebird até aqui — são
armadilhas conhecidas dos conjuntos de `Labs/`, mapeadas para não
chegar nelas de olhos fechados. Ordem dentro da seção = ordem do
briefing, não prioridade; a prioridade está no backlog (§20).

### 19.1 Suspender/retomar e tampa

**Prior art.** A origem trata sono como contrato dos dois lados:
o daemon adquire inibidor de sono, libera com atraso ao suspender
para os renderizadores descarregarem, e readquire ao acordar
(`Labs/aurade/aurade-power/aurade-powerd:185-207,253-270`); a tampa
é lida de `/proc/acpi/button/lid/*/state`
(`aurade-powerd:77-79`); o gancho de sistema é do init de origem e
roda como raiz dos dois lados do sono
(`Labs/aurade/aurade-power/aurade-power-sleep:2-6`). No shell, o menu
de energia oferece dormir (`0131`) e a área de trabalho acorda
**bloqueada e desenhando** (`0133` — título do patch é o contrato:
sem ele, acordar destravado ou com tela preta).

**Cros hoje.** Patches `0131` e `0133` estão na série; o daemon serve
os sinais de iminente/concluído em volta do sono via `login1` (§4).
O gancho por init segue a lacuna registrada (só o script shippa).

**Recomendação.** Tratar "acordar travado e desenhando" como critério
escrito, com a matriz tampa × menu × tempo limite de suspensão
automática exercitada no dispositivo. Se o gancho do init não
disparar (runit/dinit sem diretório padrão), documentar o equivalente
uma vez, por init — nunca fingir sucesso.

**Verificação.** Suspender pelo menu e pela tampa, retomar: sessão
bloqueada, senha desbloqueia, desenho e áudio voltam, bateria não
zerou por suspensão falha.

### 19.2 Monitores externos e hotplug

**Prior art.** A origem dedicou quatro patches ao tema, todos sobre
o desenho "o Ash desenha direto, sem hospedeiro": cada monitor é seu
próprio display na sua escala (`0122`), tamanho de display sobrevive
a escala fora da lista (`0119`), texto subpixel nítido em monitor de
resolução comum (`0124`), e girar nas configurações gira no
compositor (`0126`); áreas de trabalho e rotação sobrevivem à
composição por software (`0125`). Um quinto patch, tela de escala/
resolução por monitor nas configurações (`0123`), foi **descartado**
pelo Cros na triagem por usar o mecanismo do hospedeiro
(`weston.ini`) que não existe no desenho direto
(`cros-shell/patches/TRIAGE.md:148`).

**Cros hoje.** `0119`, `0122`, `0124`, `0125`, `0126` estão na série;
o caminho de display não-CrOS + EGL da base está em `neolacros/0011`.
Nada disso foi exercitado com monitor externo no Bluebird (piloto é
uma tela só).

**Recomendação.** Não reimportar mecanismo de hospedeiro: escala e
rotação por monitor devem ir pelo configurador de display do shell.
Aceite com monitor externo antes de prometer suporte: ligar/desligar
a quente, escala diferente por monitor, girar, fechar a tampa com
externa ligada.

**Verificação.** Hotplug muda a área sem reiniciar a sessão; cada
monitor na sua escala; rotação aplicada; fechar a tampa não derruba
o monitor externo se essa for a configuração.

### 19.3 HiDPI e escala

**Prior art.** Escala configurável na sessão da origem (patch `0027`,
leitura da escala configurada e aplicação como fator do dispositivo
em `Labs/aurade/patches/0027-display-scaling-settings.patch:354-378`),
com o conserto de que a escala pode não constar da lista oferecida
(`0119`) e de nitidez subpixel em resoluções comuns (`0124`).

**Cros hoje.** `0027`, `0119` e `0124` na série. O piloto (tela do
Bluebird, resolução comum) não exercita escala ≠ 1 nem mistura de
escalas (ver 19.2).

**Recomendação.** Escala é preferência do usuário persistida pela
sessão, nunca embutida por modelo de máquina. Testar a matriz
100%/125%/150% numa tela só e a mistura com externa antes de
documentar "suporta HiDPI".

**Verificação.** Trocar escala redesenha sem cortar texto nem
clarear; apps nativos seguem a escala do seu monitor; voltar a 100%
não deixa resto de layout.

### 19.4 Bluetooth

**Prior art.** Dois desenhos sobrepostos: forçar todos os
consumidores de Bluetooth no serviço BlueZ da distribuição, mesmo
onde o sistema de origem usaria a pilha própria
(`Labs/aurade/patches/0004-session-lifecycle-generic-linux.patch:802-812`),
e pareamento simplificado via ponte do hospedeiro para dispositivos
sem teclado/tela (`Labs/aurade/patches/0058-bluetooth-justworks-host-bridge.patch`,
inteiro). A base neo-lacros empacota a pilha própria — que o Cros não
usa (sessão passa o interruptor de substitutos da pilha, ver classes
no ledger).

**Cros hoje.** `0004` (na parte de Bluetooth) e `0058` estão na
série; a ponte fala com BlueZ real quando presente. Nenhum
dispositivo pareado ainda no piloto.

**Recomendação.** Bluetooth é serviço da distribuição (BlueZ); o
shell consome a interface dele. Parear um mouse/teclado e um fone,
testar reconexão automática, e só então declarar suporte — sem
empacotar pilha própria.

**Verificação.** Parear, reconectar após suspender, remover pareamento
pela interface; áudio Bluetooth aparece como saída quando conectado.

### 19.5 Impressão

**Prior art.** **Não há solução nos três conjuntos.** Busca por
impressão/CUPS nos patches e documentos das duas origens não acha
implementação — só vestígios: a receita da base declara a biblioteca
de impressão da distribuição como dependência
(`Labs/neo-lacros/aur-chromium-ash-de/PKGBUILD:104`) e a árvore do
corte Lumen guarda o código de impressão do upstream
(`Labs/kibaos-lumen/printing/`), que sem a interface web do shell não
tem quem o sirva como produto. A checklist de hardware da origem nem
cita imprimir (`Labs/aurade/docs/hardware-test-checklist.md`, passe
de desktop inteiro sem o item).

**Cros hoje.** Nada: nem diálogo, nem filas, nem verificação.

**Recomendação.** Não inventar subsistema: impressão é **da
distribuição** (serviço de impressão + drivers dela). O trabalho do
Cros, quando esse dia chegar, é o mínimo honesto — o diálogo de
imprimir dos apps da distribuição funciona dentro da sessão (portais
e ambiente corretos, §14) e uma impressora da distribuição aparece
lá. Tratar como espiga (spike) curta com critério de saída, não como
item de piloto.

**Verificação (quando a espiga abrir).** Imprimir uma página de teste
pela distribuição para impressora (ou fila simulada dela) a partir de
um app nativo dentro da sessão.

### 19.6 Notificações

**Prior art.** A base neo-lacros serve notificações **dentro do
shell**, sem daemon: anfitrião de `org.freedesktop.Notifications` no
centro de notificações (patch `0006` da sua série) e anfitrião de
ícones de bandeja SNI (`0005`), com o legado XEmbed via serviço
separado da sessão (`Labs/neo-lacros/cros-session/xembedsniproxy.service:3-4`).
A origem fez o mesmo por outra via (patch `0037` da sua série) — que
o Cros descartou como duplicata do `0006` (`TRIAGE.md`, classe
"fora"). Um refinamento da origem, resposta embutida na notificação
(`0150`), também ficou fora da série do Cros. Lição registrada na
análise comparativa: dois donos da mesma interface de notificações é
conflito garantido — nunca rodar daemon concorrente junto do
anfitrião interno.

**Cros hoje.** `neolacros/0005` e `neolacros/0006` na série (bandeja
SNI e notificações dentro do shell, sem daemon extra).

**Recomendação.** Um dono só: o anfitrião interno. Validar com apps
reais da distribuição (SNI de verdade, ação de clique, expiração),
incluindo app X11 via ponte. Resposta embutida só entra se um app do
roteiro precisar e o anfitrião não tiver ações.

**Verificação.** Notificação de app da distribuição aparece, clica e
abre o app; bandeja mostra ícone de app em execução; nenhuma segunda
interface de notificações registrada na sessão.

### 19.7 Bloqueio de tela

**Prior art.** A origem fecha o ciclo inteiro: tela de bloqueio pede
a senha da conta (§16) em vez de aceitar a sessão (`0130`,
`Labs/aurade/patches/0130-the-lock-screen-locks-and-asks-for-the-account-password.patch`),
o patch de lifecycle roteia bloquear/encerrar pelo gerente de sessão
(`0004:43-49,136` nos hunks: pedir bloqueio, capacidade de bloquear
da sessão) e o despertar do sono volta **travado** (`0133`, §19.1) —
os três são um contrato só: dormir, bloquear e acordar destravado é
defeito, não preferência.

**Cros hoje.** `0130` e `0133` na série; verificação de senha pelo
serviço PAM de bloqueio (§16); marcador de bloqueio do shim (§17,
incluindo o caso "shim morre junto" ainda a exercitar).

**Recomendação.** Um contrato: toda transição que sai da sessão
ativa (bloquear à mão, suspender, fechar a tampa quando configurado,
crash do shell) volta bloqueada pedindo a senha da conta. Testar as
quatro transições, não só o botão de bloquear.

**Verificação.** Bloquear, suspender, fechar tampa, matar o shell;
as quatro voltas pedem senha e nenhuma volta destravada.

### 19.8 Atualizações

**Prior art.** A origem liga a interface de atualizações ao
gerenciador de pacotes **da sua distribuição**
(`Labs/aurade/patches/0033-pacman-update-ui.patch:124-176` nos hunks:
cliente de mecanismo de atualização inicializado no barramento do
sistema, detector de atualização reagendado). Para o Cros esse
desenho é o oposto do desejado: a triagem rebaixou o patch a
contrato honesto — a ponte de pacotes responde "não suportado" com
lista vazia (`cros-helpers`, contrato documentado em
`reports/t5-helpers.md`; classe "cros" em `TRIAGE.md` para o `0033`).

**Cros hoje.** Atualização é **da distribuição hospedeira**, fora do
shell: nenhum mecanismo de atualização do produto, nenhuma tela
prometendo o que não se cumpre. O pacote do piloto é substituído
inteiro a cada revisão (tarball/xbps), como os relatórios de pacote
registram.

**Recomendação.** Manter a honestidade: interface não oferece
"atualizar o sistema" pelo Cros, e a ponte de pacotes continua
respondendo não-suportado até haver desenho próprio decidido. Se um
dia houver atualização gerenciada pelo produto, ela atualiza o
produto — nunca promete atualizar a distribuição alheia.

**Verificação.** Configurações não exibem atualização falsa nem
pendurada; trocar o pacote do piloto por revisão nova instala limpo
e mantém o perfil (já provado em caixa `_1`–`_5`).

### 19.9 Método de entrada (IME)

**Prior art.** Divergência total: a origem **não** tem IME (o máximo
é o contexto simples de entrada como reserva nos previews do
instalador — análise comparativa §2.10); a base neo-lacros tem a
pilha completa no desenho — texto de entrada v3 + método v2 no
servidor de janelas (`0002` da sua série), anfitrião de painel de
método (`0009`, `0012`) e teclado virtual próprio (`0013`) — mas o
decodificador que a acompanha é binário extraído de imagem do sistema
de origem, que a análise marca como **não deve entrar** no Cros
(licença/proveniência).

**Cros hoje.** Série traz `0002`, `0009`, `0012`, `0013` (caminho de
protocolo pronto). Decisão de MVP registrada: IME completo
(IBus/fcitx5/CJK) fora; layout XKB + teclas mortas bastam (§8 semeia
o método XKB correspondente). Nenhum IME da distribuição foi
exercitado ainda na sessão.

**Recomendação.** Protocolo pronto, produto mínimo: XKB do sistema
primeiro (§8). IME da distribuição entra quando o usuário o instalar
— a sessão só precisa publicar o ambiente de entrada e não brigar
com o método escolhido. Nunca empacotar o decodificador binário de
proveniência fechada.

**Verificação.** Com o método da distribuição instalado pelo usuário:
candidatas aparecem no app certo, troca de layout pelo teclado não
quebra atalho do shell, e sem IME instalado as teclas mortas do XKB
seguem digitando certo (critério já coberto no §8).

### 19.10 Acessibilidade

**Prior art.** A origem liga a fala à pilha da distribuição: texto
para fala via serviço de fala do sistema (`0020`) exposto como
provedor de acessibilidade do shell (`0030`), ambos na sua série de
patches; a checklist de hardware manda exercitar a passada de
desktop inteira de uma vez (display, áudio, rede, Bluetooth,
suspensão, arquivos Terminal, bateria, tampa, USB —
`Labs/aurade/docs/hardware-test-checklist.md`, passe de desktop).

**Cros hoje.** `0020` e `0030` estão na série. Nenhuma passada de
acessibilidade foi feita no piloto (sem leitor de tela/feature
exercitada com usuário real).

**Recomendação.** Acessibilidade é do sistema hospedeiro (serviço de
fala, ampliadores do toolkit): o Cros garante que estejam na sessão e
não os substitui por motor próprio. A verificação é uma passada
curta e honesta — fala liga/desliga, anuncia bandeja e menus —, não
uma certificação.

**Verificação.** Ligar a fala na interface: menus e bandeja são
anunciados; desligar silencia de vez; ampliação do sistema não é
resetada pela sessão.

## 20. Backlog priorizado

P0 = bloqueia uso no dispositivo hoje. P1 = piloto sem rodeio ou
decisão que apodrece. P2 = próximo tropeço conhecido (§19). P3 =
quando houver capacidade; não prometer em material do piloto.

| Pri | Item | Ação | Verificação de saída |
|---|---|---|---|
| P0 | 14 Apps nativos | Rodada 3: ambiente completo em todo lançamento, ponte esperando aceitar conexão + reinício limitado, publicador ligado por padrão varrendo `XDG_DATA_DIRS`+Flatpak | Caixa: app gráfico e X11 abrem pelo lançador e pelo Terminal; dispositivo: mesmo roteiro + log da ponte limpo |
| P0 | 7d Arquivos (escrita) | Rodada 3: fechar a metade que falta (serviço de arquivos da sessão **ou** permissão/portão da escrita), com roteiro de escrita em caixa antes do dispositivo | Caixa e dispositivo: criar/copiar/colar/recortar/renomear/apagar/arrastar na pasta pessoal de teste |
| P0 | 15 Isolamento de teste | Servidor de áudio próprio do teste em runtime privado de container; suíte falha se resolver o servidor do host | Teste com áudio não move o volume do host; sessão do host intacta após a suíte |
| P0 | 13 Login/TTY (contenção) | Sem remendo: documentar saída pelo menu; Task 11 é o conserto (ver P1) | Roteiro do piloto sem `Ctrl+C` no TTY; nenhum paliativo de sinal no laço |
| P1 | 13 Task 11 (greeter) | `greetd` + greeter gráfico próprio + textual de emergência; sessão sem TTY controlador ignorando `SIGINT` | Boot→greeter→sessão; greeter gráfico fora do ar ainda entra pelo textual |
| P1 | 11 Id interno de conta | Sessão de decisão (hostname × boas-vindas × hash), critérios do §11; não decidir em patch | Decisão registrada com custo de troca; perfil atual preservado |
| P1 | 2b Gestos 3/4 dedos | Estender conversor libinput: varredura 3/4 dedos e pinça pelos despachantes existentes | Dispositivo: 3 dedos visão geral, 4 dedos áreas de trabalho, pinça onde consumida |
| P1 | 17 Shim/morte de sessão | Exercitar as três mortes (shell, shim, permissão de render node) no dispositivo | Volta bloqueado nos três casos, sem tela preta silenciosa |
| P1 | Causa transversal (auditoria) | Varrer a série por `IsRunningOnChromeOS`; classificar manter × re-portar; auditar `NotFatalUntil` órfãos | Lista com destino por uso; nenhum portão morto novo entra em revisão |
| P2 | 19.1 Sono/tampa | Matriz menu/tampa no dispositivo; gancho por init documentado onde faltar | Acordar travado e desenhando nas três transições (§19.7) |
| P2 | 19.2–19.3 Monitor externo/HiDPI | Aceite com monitor externo: hotplug, escala/rotação por monitor pelo configurador do shell | Troca a quente sem religar; escala mista legível |
| P2 | 19.4 Bluetooth | Parear mouse/teclado e fone via BlueZ da distribuição | Reconexão após suspender; saída de áudio troca ao conectar |
| P2 | 19.6–19.7 Notificações/bloqueio | Roteiro com apps reais da distribuição (ação, clique, bandeja); repetir contrato de bloqueio do §19.7 | Notificação age; nenhum segundo dono da interface |
| P2 | 19.9 IME da distribuição | Publicar ambiente de entrada; exercitar com o método que o usuário instalar | Candidata no app certo; XKB sem IME continua correto |
| P2 | 19.10 Acessibilidade | Passada curta com fala/ampliação da distribuição ligadas pela interface | Liga/desliga limpo; sistema não é resetado pela sessão |
| P3 | 19.5 Impressão | Espiga curta: diálogo de impressão da distribuição dentro da sessão | Página de teste impressa a partir de app nativo |
| P3 | 19.8 Atualizações do produto | Desenho próprio, quando houver: atualiza o produto, nunca a distribuição | Nenhuma tela promete o que a ponte não entrega |
| P3 | 7d Bloco de serviços de desktop | Desenho de posse de portal (sessão × anfitrião do shell) antes de re-ligar portões | `ShowFolders`/portal com dono único provado em caixa |

