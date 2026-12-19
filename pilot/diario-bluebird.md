# Diário do piloto Bluebird — pacotes `_1` a `_5`

Dispositivo: Chromebook Bluebird (Celeron N4000, 4 GB, eMMC),
Void Linux glibc + runit, firmware UEFI de terceiros. Método:
o autor instala cada pacote no Bluebird e usa de verdade; os
agentes corrigem em caixas de teste e leem os logs do
dispositivo somente por `ssh`. Nada aqui é reconstrução de
memória: cada seção cita o relatório, os commits e o que foi
provado onde. Regressões e incidentes estão contados junto —
este diário existe para transparência, não para marketing.

A spec dos problemas e decisões fica em
`specs/piloto-bluebird.md`; o confronto com o prior art, em
`pilot/licoes-labs.md`.

## `_1` — o primeiro pacote (18/12 ~21:10)

**O que mudou.** Primeira entrega instalável:
`cros-160.0.8177.0_1.x86_64.xbps` (~209 MB, 609 MB
instalados) + tarball `.tar.zst` (~230 MB), 19 dependências
explícitas resolvidas pelo repositório oficial, 6 serviços
runit desligados por padrão, PAM genérico (`include login`),
sessão **Cros** no gerenciador de login. Prova em caixas
limpas: instala → confere → remove sem sobras
(`cros-packaging@2094940`, relatório `pkg-void.md`).

**O que o autor viu no Bluebird.** O processo de GPU entrou
em loop de crash no DRM real e o Ash não subiu de forma
utilizável: `Couldn't create Gbm Device at
/dev/dri/renderD128`, `Unable to initialize GBM`, e o CHECK
fatal de lista de dispositivos DRM vazia no `ash.log`.

**O que fizemos.** Diagnóstico confirmado no código: com
`target_os = "chromeos"`, o build caía na biblioteca de GBM
embutida sem nenhum backend de driver — uma DE Linux
genérica precisa da GBM da Mesa do sistema. Correção em
`cros-shell@af65dcf` (`use_system_minigbm = true`), rebuild
incremental de 84 s, pacote `_2` (relatório `fix-gbm.md`).

## `_2` — GPU resolvida, touchpad morto (18/12 ~21:21)

**O que mudou.** Revisão `_2`: binário linkando
`libgbm.so.1` do sistema (nada de GBM embarcado),
dependência `libgbm` explícita no template
(`cros-packaging@33aee2b`). Portabilidade mantida: loader
`/lib64/ld-linux-x86-64.so.2`, zero `/nix`, GLIBC ≤ 2.31.

**O que o autor viu no Bluebird.** A GPU saiu do loop e o
desktop pintou. Próximo teste, próximo defeito: o touchpad
(Elan I2C) não fazia nada no Cros — o mesmo pad funcionando
normalmente em qualquer gerenciador de janelas na mesma
máquina.

**O que fizemos.** Causa raiz confirmada no código: nenhum
conversor tratava o protocolo multitouch (o conversor
reserva não entende MT), e a decisão de spec era libinput,
não o daemon de gestos do sistema de origem. Correção em
três partes — `use_libinput = true` + patch de compilação
`cros/0019` (ponteiros crus → `raw_ptr`) no shell e a flag
`LibinputHandleTouchpad` ligada por padrão na sessão —
rebuild de 20–38 s, pacote `_3` (`ddc6bd6`, `9836510`,
`cad9d0e`, relatório `fix-touchpad.md`). Tap-to-click liga
por padrão; rolagem de 2 dedos e sensibilidade funcionam
pela rota libinput. Registrado como lacuna aberta: gestos
de 3/4 dedos o conversor atual ignora (trabalho futuro, não
regressão).

## `_3` — touchpad funciona, e a lista de 9 itens (18/12 ~21:41)

**O que mudou.** Revisão `_3`: touchpad via libinput,
dependência `libinput` no template, guia de sistema mínimo
atualizado (`cros-docs@aae73b8`).

**O que o autor viu no Bluebird.** Touchpad funcionando
(ponteiro, tap, rolagem). Usando o desktop de verdade, o
autor levantou então a lista que virou a rodada 2: roda do
mouse não rolava; sem ícone de bateria; sem slider/medidor
de volume; `sudo` recusado no Terminal (`NO_NEW_PRIVS`);
Arquivos fora do `$HOME` real; fileira superior do teclado
incompleta; idioma não seguia o sistema e trocar+reiniciar
matava a sessão; loja e navegador embutidos no
lançador/prateleira; nome de conta vazando o id interno
`…@local.cros`.

**O que fizemos.** Rodada 2 (18/12 21:41–23:00,
`bluebird-r2.md`): 7 patches no shell (`cros/0020`–`0027`),
daemon de energia servindo `org.chromium.PowerManager`,
idioma/XKB/abertura de links na sessão — e a descoberta da
**causa transversal**: a base força `IsRunningOnChromeOS()`
para verdadeiro sempre, o que desliga silenciosamente toda
adaptação de Linux herdada do projeto de origem; cada fix
re-portou o portão morto para o interruptor de sessão das
contas locais. Rebuild de 329 s, pacote `_4`
(`cros-packaging@7bcfb6a`).

## `_4` — a regressão: loop de crash no login (18/12 ~23:00)

**O que mudou.** Revisão `_4`: a rodada 2 completa.

**O que o autor viu no Bluebird.** Regressão honesta: o
login entrou em loop de crash (~2 s) e o desktop não abria
mais — o `_4` quebrou o que o `_3` tinha funcionando. O
`ash.log` mostrava `Check failed: success` em
`volume_manager.cc:1703` ao montar o volume de downloads.

**O que fizemos.** Reproduzimos em caixa (perfil dentro e
fora de `$HOME` — a primeira hipótese, "sobreposição de
perfil dentro do `$HOME`", foi **falsificada**: o crash era
idêntico nos dois modos) e o traço provou a causa real: o
mesmo teste de runtime morto da rodada 2 fazia
`GetHomeDir()` retornar `/`, então "Meus arquivos = `$HOME`"
registrava a raiz `/`, que colidia com as montagens de
sistema e disparava o CHECK — fatal porque `NotFatalUntil`
desta versão começa a crashar nela. Atrás dele havia um
**segundo** crash mascarado (ordinal de pinos sem o pino do
navegador embutido). Ambos corrigidos em `cros-shell@93e5419`
(`cros/0022` e `cros/0026` emendados, sem churn de série),
pacote `_5` (relatório `fix-myfiles.md`). Lição registrada:
a caixa provou mecanismo, mas só o dispositivo prova o
hardware — e listagem sozinha não aceita um item de
Arquivos.

## `_5` — fim do loop, Arquivos lista `$HOME` (19/12 ~00:50)

**O que mudou.** Revisão `_5`: os dois crash fixes, montagem
que degrada sem crashar, pinos sem o navegador embutido
(`cros-packaging@e66083c`).

**O que o autor viu no Bluebird.** Fim do loop de login.
Com o desktop de volta, o uso real revelou a próxima camada:
apps gráficos da distribuição não abriam (`cannot open
display`, ponte X11 morrendo com `NoCompositor` por subir
antes do servidor exo, aviso de grupo `wayland`); apps
instalados não apareciam no lançador; e em Arquivos a
listagem funcionava mas criar/copiar/colar falhavam.

**O que fizemos e provamos.** Em caixa, antes do dispositivo:
login saudável de 60–90 s com zero FATals, caminho de
degradação provado com `HOME=/`, desktop pintado com os
pinos Arquivos/Terminal/Configurações, e captura de tela
inspecionada pixel a pixel mostrando "Meus arquivos"
listando as 6 pastas do `$HOME` de teste (abertura
automática temporária, revertida e rebuildada — o binário
final não a contém). Downloads e capturas seguem para os
roteiros de aceite no dispositivo. Os três achados do autor
viraram a rodada 3 (brief `bluebird-r3.md`, itens A–C).

## Incidente: o teste que mutou o áudio do host (18/12)

Durante os testes em container, o diretório de runtime era
compartilhado entre host e container (`/run/user/1000`
visível dos dois lados). O Ash sob teste conectou no
servidor PipeWire do **host** e mutou a sessão pessoal do
autor. Ruling do autor no mesmo dia, em duas etapas:
primeiro "teste em container NUNCA toca o áudio do host",
refinado para "mantém áudio, mas em PipeWire+WirePlumber
próprios no container, com diretório de runtime privado".
A correção entrou na rodada 3, item D
(`cros-session@6627e7b`, 19/12 02:15): a entrada de teste
roda a sessão num runtime novo e privado (só o socket
aninhado do hospedeiro é ponteado), sobe PipeWire próprio
nele, limpa as variáveis de áudio do host e remove tudo ao
sair — com opt-outs documentados. Até esse fix, todo teste
com áudio foi assumido como capaz de vazar.

## Rodada 3 — em curso (desde 19/12 02:00)

Escopo fechado no brief `bluebird-r3.md`: (A) ambiente
completo em todo processo lançado + ponte X11 esperando o
socket exo e reiniciando; (B) lançador listando `.desktop`
de `XDG_DATA_DIRS` (inclui Flatpak) com ícones; (C) escrita
em Arquivos (criar/copiar/colar/recortar/renomear/apagar/
arrastar) no `$HOME` real; (D) isolamento de áudio do teste
— este já commitado (ver incidente acima). Verificação
exigida em caixa com capturas de tela antes do dispositivo;
pacote `_6` ainda não empacotado no momento desta escrita.
Sem relatório `bluebird-r3.md` ainda: esta seção será
atualizada quando a rodada fechar.
