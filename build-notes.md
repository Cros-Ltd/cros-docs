# Build glibc do Cros Ash — notas (160.0.8177.0)

Host: máquina de build NixOS (x86_64, 20 cores, 30 GiB RAM). Src:
`Build/src-160-r1` (série `SERIES` aplicada via `check-series.sh`
→ 140 OK/0 FAIL). Out: `Build/out-glibc` (fora do src, como o
PKGBUILD neo-lacros). Dest: `Build/dest-glibc`.

Comando (na raiz do cros-shell):

```
nix-shell build/shell.nix --run './build/build.sh glibc <srcdir> <outdir>'
./build/install-tree.sh <outdir> <destdir>
./build/smoke.sh <destdir>
```

## Toolchain (pré-compilados do próprio Chromium)

- `tools/clang/scripts/update.py` → clang 24
  (`llvmorg-24-init-17044-gc3223914-65`, ~333 MiB).
- `tools/rust/update_rust.py` → rustc 1.101-nightly + bindgen,
  crubit `rs_bindings_from_cc` (~1,5 GiB). Ambos rodam no NixOS
  via nix-ld (`/lib64/ld-linux` → nix-ld).
- `gn` = `buildtools/linux64/gn`, `ninja` =
  `third_party/ninja/ninja` (1.12.1), ambos do tarball.

## Deps via nix (`build/shell.nix`)

Host tools: pkg-config, python3, go, perl, bison, flex, gperf,
curl, git, file, jre_headless (java 21, closure), nodejs (reserva;
o build usa o node hermético abaixo). Libs: seatd (libseat),
dbus, glib, libxkbcommon, nss, nspr, systemdMinimal (libudev),
mesa, libgbm (`libgbm`), libglvnd, libdrm, pipewire, expat,
libuuid, libcap, libffi, libpulseaudio, alsa-lib, pciutils,
cups, libxshmfence, bluez, pam,
llvmPackages.libclang + python3Packages.libclang (21.1.8,
trio casado p/ o v8 metagen). X11 (só headers; links via
dlopen): libX11, libxcb, libXext, libXfixes, libXrandr,
libXrender, libXcomposite, libXdamage, libXtst, libXi,
libXScrnSaver, libXcursor, libXinerama.

## Por que sem sysroot + como o clang acha o sistema

`use_sysroot=false` (neutro, sem Debian embutido). O clang
bundled recebe as flags do nix via toolchain GN custom
(`custom_toolchain` + `host_toolchain` =
`//build/cros_nix:cros_nix_clang_x64`, gerado pelo build.sh em
`<srcdir>/build/cros_nix/BUILD.gn`): `extra_cflags`,
`extra_cxxflags` e `extra_ldflags` vêm de `build/nix-flags.py`
(NIX_CFLAGS_COMPILE/LDFLAGS + search dirs do `cc`, menos os
headers internos do gcc — o `stdarg.h` do gcc-16 quebra o
clang 24 —, mais `-B` p/ crt*.o, `--dynamic-linker` explícito,
`-fuse-ld=lld` e `-rpath` p/ cada `-L`, que os host tools e o
chrome final precisam em runtime; `$ORIGIN` o GN já põe).
Um preflight hello-world valida as flags antes do `gn gen`.

## GN args (`build/args.{common,glibc}.gn`)

Base neo-lacros sem tiers prebuilt/stub: `target_os=chromeos`,
`is_component_build=true`, `symbol_level=0`,
`blink_symbol_level=0`, `dcheck_always_on=false`,
`use_thin_lto=false`, `concurrent_links=1`,
`treat_warnings_as_errors=false`, `chrome_pgo_phase=0`,
`use_clang_modules=false`, `use_sysroot=false`,
`use_libseat=true`. Complementos AuraDE: `is_chrome_branded=
false`, `is_chromeos_device=false`, `is_official_build=false`,
`use_official_google_api_keys=false`,
`ozone_platform_wayland=true` (DRM é default chromeos; runtime
usa `--ozone-platform=drm`). Ajustes Cros: `enable_rust=true`,
`rtc_use_pipewire=true` + `rtc_link_pipewire=true` (o
pipewire bundled afirma `is_linux`),
`use_unified_system_module=false` (exigiria `/usr/include`),
`v8_metagen_*` (nix, v. acima). `use_system_minigbm` (158)
não existe mais no 160. `use_system_libffi=true` (glibc):
sem sysroot não há `libffi_pic.a`; o nix entra com `libffi`.

## Resto do tarball lite (`build/lite-restore.sha256`)

O `-lite` remove arquivos que o alvo chromeos usa; o build.sh
restaura do upstream pinado com sha (76 arquivos): 68 de
`third_party/closure_compiler` (js_binary.py, js_library.py,
compiler.py, `compiler/compiler.jar` 12 MiB, `externs/`,
`interfaces/`) + 2 × `emoji-metadata` (submódulo
googlefonts@173b9b2: `emoji_15_0_ordering.json`,
`emoticon_ordering.json`) + 3 × testes TS/JS de
acessibilidade + 3 × `google-closure-library/closure/bin/build`
(`source.py`, `treescan.py`, `depswriter.py`: `jsbundler.py`).
`enable_js_type_check` fica no default
`true`: desligar quebra refs sem guarda (eche/media_app_ui);
o jar roda no java 21 do nix (symlink em
`third_party/jdk/current/bin/java`, cujo esqueleto vem vazio).

## Node hermético

`check_version.js` exige exatamente v26.13.1 (nix tem
24.22.3/26.14.0): o build.sh baixa o tarball oficial,
confere `SHASUMS256.txt` (`518674de…`) e instala só
`bin/node` em `third_party/node/linux/node-linux-x64/`.
python3/go symlinks do nix; `llvm-libclang` (CIPD, fora do
lite) suprido pelo trio nix 21.1.8 via `v8_metagen_*`.

## Fix de patch exigido pelo build (série: 144)

- `cros/0011-nix-libclang-system-includes` (novo, após
  `cros/0010`): bindgen/Crubit re-invocam o clang fora da
  regra do toolchain e falhavam sem os headers; o patch soma
  em `libclang_args.gni` um `exec_script` (allowlist em
  `build/dotfile_settings.gni`) que devolve os `-isystem`
  de `CROS_NIX_CFLAGS`, `[]` quando unset.
- `neolacros/0003` (1 linha): `struct libseat*` →
  `raw_ptr<struct libseat>` no header do drm host (plugin
  chromium-rawptr; o include já existia).
- `cros/0024`: `callback.h` p/ o membro `RepeatingCallback`,
  `friend NoDestructor` + include, e `BindPostTask(runner,
  cb).Run(suspending)` (arg ia no slot de `Location`).
- `cros/0012` (novo, após `0011`): `v8/tools/metagen/
  metagen.py` soma `-isystem` de `CROS_NIX_CFLAGS` e descarta
  flags que o libclang 21 não conhece (diagnóstico/
  sanitizer-ignore, irrelevantes p/ AST).
- `cros/0013` (novo, após `0012`): factory webrtc compila no
  chromeos com pipewire mas `dbus/xdg` só entrava em
  `is_linux` → novo alvo `xdg:camera_portal` (sem
  thread_linux, `#error` no chromeos).
- `aurade/0027`: drop do `case ShelfAlignment::kTop` (morto;
  Top nunca suportado no 160).
- `cros/0014` (novo, após `0013`): config `:gio` do portal
  webrtc nos alvos remoting `platform_interfaces` e `common`
  sob chromeos+pipewire.
- `aurade/0027` (2ª parte): `declare` em
  `auraDisplayScaleOptions_` no `display.ts` (TS2564).
- Passada `-k 0` nº 1 (11 FAILED): `neolacros/0001`
  (`flat_set<wl_resource*>` → `flat_set<raw_ptr<…>>`),
  `aurade/0011` (`profile_manager.h`), `aurade/0008`
  (`profile.h`), `aurade/0017` (`kNewForegroundTab`),
  `aurade/0112` (`primary_account_id` rederivado),
  `cros/0015` (`GetVar` → `optional`), `cros/0014`
  (mesmo `:gio` no `it2me:common` + import de
  `webrtc.gni`), `cros/0016` (novo, após `0014`:
  `//third_party/fontconfig` nos deps do
  `language_packs`; upstream escapa via sysroot).
  Série atual: 144.
- `build/install-tree.sh`: `return 0` no fim do
  `copy_dep` (o `[ -x ] && chmod` retornava 1 p/
  .pak/dados e o `set -e` abortava o loop).

## Disco e wall time

`du -sh`: src 12G, out-glibc 8,4G, dest-glibc 1,2G
(2026-12-18, após smoke PASS). Ninja: passada 1
(`-k 0`, 46619 edges, 11 FAILED) wall=12923s;
passada 2 (282 edges, 0 FAILED, link) wall=16s.
`chrome` = 283 MB (component build, `symbol_level=0`).
Nota: build de desenvolvimento; packaging usa release
posterior. Interpretador: ld-linux do glibc/nix (rpath).
