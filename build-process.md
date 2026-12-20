# Processo de build — Cros Ash glibc (MVP)

Pin: Chromium `160.0.8177.0`
(`cros-shell/pins/chromium.version`). Host de build: uma máquina
NixOS x86_64 (20 cores, 30 GiB RAM). Árvores em `Build/`:
`src-160-r1` (fonte + série), `out-glibc` (build, fora do
src, como o PKGBUILD neo-lacros), `dest-glibc` (instalável).
Observado no build de 2026-12-17/18; números estimados estão
marcados.

## 1. fetch-src — fonte pinada

`tools/fetch-src.sh <dir>` baixa o tarball **lite**
`chromium-160.0.8177.0-lite.tar.xz` (~938 MiB), confere o
sha256 contra `pins/chromium.tarball.sha256`
(`4d764b6f…9631`), extrai e transforma o destino num repo
git com um commit único + tag `cros-baseline` (para `git
apply --3way` funcionar). Idempotente: com o baseline do
mesmo pin pronto, não faz nada. O lite remove arquivos
que o alvo chromeos usa; o `build.sh` restaura 76 deles do
upstream pinado com sha (`build/lite-restore.sha256`): 68 do
`third_party/closure_compiler` (incl. `compiler.jar`, 12 MiB),
2 `emoji-metadata`, 3 testes TS/JS de acessibilidade e 3
scripts `closure/bin/build` (estes 3 entraram após a passada
1 quebrar 2 stamps jsbundler).

## 2. check-series — série aplicada

`tools/check-series.sh <glibc|musl> <srcdir>` reseta ao
`cros-baseline`, aplica `patches/SERIES` em ordem com `git
apply --3way` e imprime `OK|FAIL` por patch (falhas vão para
`series-<flavor>.log`). Cada OK vira um commit `series:
<nome>` para `--keep-going` seguir após um FAIL. Série final:
144 patches, 144 OK / 0 FAIL. Regra registrada: nunca rodar
check-series no src de build — o reset+clean destruiriam o
estado (os 8 `cros-fix` do topo ficam só no src).

## 3. GN args — dev atual × release futuro

Build atual é de **desenvolvimento** (`args.common.gn` +
`args.glibc.gn`): `target_os="chromeos"`,
`is_component_build=true`, `symbol_level=0`,
`blink_symbol_level=0`, `dcheck_always_on=false`,
`use_thin_lto=false`, `concurrent_links=1`,
`treat_warnings_as_errors=false`, `chrome_pgo_phase=0`,
`use_clang_modules=false`, `use_sysroot=false`,
`use_libseat=true`, `is_chrome_branded=false`,
`is_official_build=false`, `use_official_google_api_keys=
false`, `ozone_platform_wayland=true`,
`enable_rust=true`, `rtc_use_pipewire=true` +
`rtc_link_pipewire=true`, `use_unified_system_module=false`,
`use_system_libffi=true`, toolchain custom
`//build/cros_nix:cros_nix_clang_x64` (gerado pelo build.sh).

O binário dev resultante tem interpretador
`/nix/store/…-glibc-2.44-57/lib/ld-linux` (verificado com
`file`) e **só roda no NixOS**. O pacote exige um build
**release** posterior: `is_component_build=false`, sysroot
portátil do Chromium (glibc 2.31), sem interpretador
`/nix/store`. Custo se errado: distribuir um binário que não
roda fora do NixOS.

## 4. nix-shell — toolchain + deps

Comando (na raiz do cros-shell):

```
nix-shell build/shell.nix --run './build/build.sh glibc <srcdir> <outdir>'
./build/install-tree.sh <outdir> <destdir>
./build/smoke.sh <destdir>
```

O build.sh exige `CROS_NIX_SHELL=1` e a série já aplicada
(verifica os commits `series:` em ordem, tolerando extras).
Toolchain: clang 24 + rustc 1.101-nightly pré-compilados do
próprio Chromium (`update.py`/`update_rust.py`), `gn` e
`ninja` 1.12.1 do tarball; deps de sistema via
`build/shell.nix` (libseat, dbus, pipewire, libclang 21.1.8
p/ o v8 metagen, headers X11 etc.). Sem sysroot: o clang
bundled recebe flags do nix via toolchain GN custom
(`build/nix-flags.py` + preflight hello-world antes do `gn
gen`). Node hermético v26.13.1 (exato; baixado de nodejs.org
com sha) e symlinks python3/go/java do nix.

## 5. Passadas ninja `-k 0` — estratégia e porquê

O `build.sh` roda ninja puro (para no primeiro erro). A
primeira tentativa (v1, noite de 17→18) foi interrompida em
`[16399/63018]` (~26%, sem FAILED no log) após horas de
ciclo conserta-um-recompila. A estratégia v2 troca isso por
passadas `ninja -k 0 -j20 chrome`: cada passada coleta
**todos** os erros de uma vez, corrige-se em lote
estreito e só então recompila — duas recompilações em
massa em vez de dezenas de pequenas:

- Passada 1: 11 FAILED, wall=12923s (~3h35m). Lote: 8
  `.patch` corrigidos + 1 novo (`cros/0016`) + 3 arquivos no
  lite-restore; 11/11 edges refeitos OK em rebuild isolado.
  Um FAILED (skrifa rust) passou isolado sem mudança e foi
  tratado como transiente sob `-j20` (não reapareceu).
- Passada 2: 0 FAILED, wall=16s (282 edges); `chrome`
  linkado (283 MB). BUILD.gn mudou entre passadas, então o
  `gn gen` foi re-rodado dentro do nix-shell.

## 6. install-tree + smoke

`install-tree.sh <outdir> <destdir>` instala
`usr/lib/cros-shell/{chrome,…}` via `gn desc runtime_deps`
(10953 entradas, 0 ausentes; com fallback estático) +
licenças em `usr/share/licenses/cros-shell/`. Precisou de 1
fix: `copy_dep` retornava 1 em não-executáveis (.pak) e o
`set -e` abortava o loop. `smoke.sh` 7/7 PASS: chrome
executável, sandbox presente, `--version` =
`Chromium 160.0.8177.0`, 3 licenças, brand-gate limpo.

## 7. Linha do tempo real (horários de runs.log e logs)

| Quando (UTC-3) | O quê |
|---|---|
| 17/12 18:26–18:27 | Tarball lite baixado; `src-160`/`src-160-r1` criados |
| 17/12 20:40 | t4-build v1 inicia (runs.log; sem END registrado) |
| 18/12 09:51 | check-series 143 OK / 0 FAIL (`series-glibc.log`) |
| 18/12 ~10:38 | v1 interrompida em [16399/63018]; t4-build-v2 inicia |
| 18/12 ~10:41–14:16 | Passada 1 `-k 0`: 11 FAILED, wall=12923s (início estimado) |
| 18/12 ~14:16–14:30 | Lote de 9 fixes + rebuild isolado 11/11 verde |
| 18/12 14:30 | Passada 2: 0 FAILED, wall=16s; chrome linkado |
| 18/12 14:31 | install-tree OK; smoke 7/7 PASS; cros-shell `d594a69` |
| 18/12 14:33 | t4-build-v2 END rc=0 |

## 8. Disco e RAM

`du -sh` após o smoke: src 12G, out-glibc 8,4G, dest-glibc
1,2G. Tarball lite: 983.521.936 bytes (~938 MiB). Binário
`chrome`: 283.560.776 bytes (~270 MiB). Host com 30 GiB RAM
e 20 cores; ninja com `-j20` e `concurrent_links=1`.

## 9. Release portátil — container + sysroot (18/12)

O binário dev (§3) não sai do NixOS, então o pacote usa um
build **release** separado: `build/build-release.sh <src>
<out-release>` re-executa dentro do distrobox `cros-build`
(Ubuntu 24.04), com sysroot bullseye do Chromium (glibc
2.31, ~209 MiB), `is_component_build=false` (chrome único),
`use_sysroot=true` e loader `/lib64/ld-linux-x86-64.so.2`.
GN args próprios em `build/args.release.gn` (arquivo
completo, sem herança do dev). Detalhes e fixes do setup
em `cros-shell@36c1c03` e no relatório `t4-release.md`.

- `gn gen`: 43475 targets. Passada 1 (`-k 0 -j16`,
  wall=12578s): 3 FAILED — 2 transientes do rust (rebuild
  isolado verde, mesma classe do skrifa no dev) + 1 real:
  `spa_pod_type_size` não existe no PipeWire 0.3.65 do
  sysroot → novo patch `cros/0018` (inlines equivalentes
  do próprio 0.3.65). Série 146.
- Passada 2 (wall=4112s): 0 FAILED; `chrome` linkado +
  `chrome_sandbox` + crashpad + mojo_proxy.
- `install-tree.sh` dentro do container (no host NixOS o
  `licenses.py` morre sem `pkg-config` no PATH): 10202
  entradas. Strip só no instalado (`llvm-strip` bundled):
  700 → 400 MB; `out-release/chrome` segue não-stripado
  para debug. Smoke 7/7 PASS.
- Portabilidade conferida: interpretador
  `/lib64/ld-linux-x86-64.so.2`, zero `/nix/store`,
  `RPATH=$ORIGIN`, GLIBC máxima 2.25 no chrome (≤ 2.18
  nos demais ELFs), NEEDEDs só com SONAMEs portáteis.
- `du`: `dest-release` 622M, `out-release` 7,8G. As
  árvores dev (`out-glibc`, `dest-glibc`, `src-160`)
  foram apagadas após o release passar (ruling 18/12).

## 10. Rebuilds incrementais — uma rodada, minutos

Toda rodada do piloto reusa o mesmo par
(`src-160-r1` + `out-release`): aplica/ementa patches,
roda `build/build-release.sh` (que checa a série por
presença, tolerando os `cros-fix` do topo), `install-tree`
no container, strip do instalado e smoke. Tempos reais:

| Rodada | Edges | Wall | Resultado |
|---|---|---|---|
| fix-gbm (`use_system_minigbm`) | 276 | 84 s | 0 FAILED |
| fix-touchpad (tentativa 1) | 164 | 38 s | 3 FAILED (rawptr do header libinput) |
| fix-touchpad (`cros/0019`) | 52 | 20 s | 0 FAILED |
| bluebird-r2 (7 patches) | 290 | 329 s | 0 FAILED |
| fix-myfiles (`cros/0022`) | 84 | 45 s | 0 FAILED |
| fix-myfiles (`cros/0026`) | 3 | 16 s | 0 FAILED |

Regra: `install-tree` do zero (`rm -rf` no dest) quando
alguma biblioteca sai do `runtime_deps` (foi assim que o
`libminigbm.so` obsoleto não vazou para o `_2`).

## 11. Packaging flow — tarball + xbps (cros-void)

Empacotar roda no distrobox `cros-void` (Void glibc; o host
NixOS não tem meson). Ordem fixa:

1. `tarball/make-tarball.sh glibc`: meson setup/compile +
   DESTDIR install de helpers e sessão (`--prefix=/usr`,
   `buildtype=release`), cópia de `Build/dest-release/usr/`,
   LICENSE+NICE por repo, 6 serviços runit, `install.sh`
   / `uninstall.sh` / `FILES` / `VERSION`; tar com
   `--sort=name --owner=0 --group=0`; build dirs em mktemp
   (nunca dentro dos repos-fonte).
2. Template `void/srcpkgs/cros/`: template local `-bin`
   (distfile = tarball via URL `file://` + pré-semeadura
   em `hostdir/sources/`, `checksum` pinado, `depends`
   explícitos, `conf_files`, serviços via `vsv`, sandbox
   4755 restaurado em `do_install`).
3. `./xbps-src pkg cros` (checkout reutilizável em
   `Build/void-packages/`) → `Build/dist/cros-*.xbps` +
   tarball lado a lado.
4. Prova em caixas limpas (`cros-void-clean`,
   `cros-void-tar`): instala → `--version`, ldd sem
   "not found", serviços presentes, sandbox 4755 →
   remove → árvore limpa. Revisão (`revision=N`) sobe a
   cada rodada: `_1` inicial, `_2` GBM, `_3` libinput,
   `_4` rodada 2, `_5` volta de `Meus arquivos`.

## 12. Bluebird install flow — repo xbps local

O Bluebird nunca compila: o `.xbps` chega pronto da
máquina de build (guia completo em `install/void.md`):

1. Levar o arquivo (`scp` ou pendrive) e montar um
   repositório local: `xbps-rindex -a *.xbps`.
2. `xbps-install --repository=~/crosrepo -Sy cros` —
   as dependências vêm do repositório oficial.
3. Habilitar os 6 serviços runit (`ln -s` em
   `/var/service/`); sem os links a sessão sobe os
   mesmos daemons como filhos dela.
4. Entrar pela sessão **Cros** no gerenciador de login
   ou por `cros-session` num TTY; sair pelo menu.
5. Rollback: remover os links + `xbps-remove cros`.

Gotcha registrado: atualizando para um `.xbps` novo com
o mesmo nome de arquivo, apagar e reindexar o repo —
`xbps-rindex -a` pula o que já está no índice.





