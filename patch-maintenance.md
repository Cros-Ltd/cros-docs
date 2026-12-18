# Manutenção de patches — Cros Ash

Série em `cros-shell/patches/SERIES` (144 linhas): faixas
`neolacros/` + `cros/` + `aurade/` (+ `cros/` intercalados
como pré-requisitos). Pin: Chromium `160.0.8177.0`.

## 1. Faixas (lanes)

- `neolacros/` — 15 patches base, verbatim do neo-lacros
  160 (DRM/libseat, exo, SNI, notificações, publisher xdg,
  shell-only, kimpanel, display, runtime tolerante).
- `aurade/` — 119 complementos do AuraDE, rebaseados de
  `158.0.8115.0` para 160 (contas/OOBE/login, Files, lock,
  pontes, settings, display). Renomeados p/ marca Cros.
- `cros/` — 10 patches: substitutos neutros (de NEO 0004 e
  0010; de AUR 0015, 0024, 0051) + novos exigidos pelo
  build (0011–0014, 0016). Posição importa: 0015 antes de
  0032; 0051 antes de 0054; 0024 antes de 0131.
- `musl/` — pós-MVP: **não existe** (sem dir, sem
  `SERIES.musl`); virá do cports `main/chromium`.

## 2. Classes de triagem (`TRIAGE.md`)

177 itens (17 neo-lacros + 160 AuraDE), julgados por
arquivos+hunks, não por nomes:

| Classe | N | O quê |
|---|---|---|
| base | 15 | NEO 0001–0003, 0005–0009, 0011–0017 |
| complemento | 119 | AuraDE mantidos (lista em TRIAGE.md) |
| cros | 11 | NEO 0004, 0010; AUR 0015, 0024, 0033, 0035, 0051, 0096, 0129, 0139, 0140 |
| fora | 32 | Duplicatas do NEO, via crostini+weston, weston.ini, IA local, Android 0143–0159 (exceto 0154/0159, genéricos) |

Descartes principais: 0037=NEO 0006, 0128=NEO 0005,
0021+9 filhos=NEO 0007 por outra via (+weston+pacman-db);
0026 top-shelf e 0123 fora do MVP.

## 3. Mapa de renome + brand-gate

`tools/rename-map.tsv` tem 12 linhas (ex.:
`org.aurade.`→`org.cros.`, `AURADE_`→`CROS_`,
`chromiumos-ash`→`cros-shell`, `AuraDE`→`Cros` + variantes
`AuraDe/auraDe/Aurade/AURADE`). `rename.py apply` reescreve
conteúdo e nomes de arquivo do mais longo p/ o mais curto
e **nunca toca cabeçalhos `From:`**. `brand-gate.sh` acusa
`aurade|pacman|archlinux|chromiumos-ash` (case-insensitive)
exceto em NOTICE, attribution.md, TRIAGE.md,
rename-map.tsv, linhas `From:` e de crédito, e globs de
`.brand-gate-ignore` (hoje: só `patches/SERIES*`).

## 4. Método de rebase (usado em R1/R2/R3)

1. Reset do src ao `cros-baseline`; aplicar em ordem
   SERIES com `git apply --3way` + **1 commit por patch**.
2. FAIL: `git apply --reject`, edição manual dos `.rej`,
   commit; `.patch` **regenerado do diff do commit**
   (`git diff` pai..filho + `git apply --check --reverse`
   por patch), preservando o formato — os rebaseados são
   plain diff, sem `From:`; se houver `From:`, mantê-lo.
3. Verificar: `check-series.sh --keep-going` até 0 FAIL +
   `brand-gate.sh` exit 0. Resultado: 87/49 → 104/33 (R1)
   → 120/18 (R2) → 139/0 (R3).
4. Cabeças de cadeia primeiro: um FAIL resolvido libera N
   (cadeias Files 0051→0054→…, main_parts/dbus 0058→…,
   display 0027→…, 0032→0034/0052/0159).

## 5. Regras

- **Não mudar comportamento neolacros**: faixa `neolacros/`
  só recebe fix de compilação mínimo (0001, 0003 no T4);
  overlaps documentados em TRIAGE (0112 = só fallback sob
  o matching NEO; 0117 = manager real no lugar do stub).
- **Fix de escopo mínimo**: re-ancorar, adicionar include
  ou dep que sumiu no 160; nada de refatorar o entorno.
- **Flags globais só com justificativa** (ex.: dep GN nova
  porque o bloco perdeu a dep no 160 — 0104 `//ui/gfx`,
  0108 `//ui/base`).
- **SOLTAR hunks** de Weston/Crostini/pacman/IA e de
  pré-requisito `fora`; pré-req ausente vira reescrita sem
  o contexto dele (nunca reintroduzir o patch fora).
- Fixes de build vão em `.patch` (1 commit por patch) +
  `cros-fix` no topo do src (append-only; o build.sh
  tolera extras).

## 6. Commits fix(160) — todos, com o porquê

Pré-passada (9): `4945824` cros/0011 — bindgen/Crubit fora
da regra do toolchain não viam headers do nix;
`0847323` neo/0003 — `struct libseat*` cru vira `raw_ptr`
(plugin chromium-rawptr); `963cca6` cros/0024 — `callback.h`,
`friend NoDestructor` e `BindPostTask(...).Run(suspending)`;
`6654ee2` cros/0012 — metagen soma `-isystem` do nix e
descarta flags que o libclang 21 desconhece; `c7a0631`
cros/0013 — `CameraPortal` indefinido no link, novo alvo
sem `thread_linux`; `9481094` aurade/0027 — drop do `case
kTop` (não existe no 160); `ba78cb0` cros/0014 — config
`:gio` sob chromeos+pipewire; `9a75c1b` aurade/0027 —
`declare` que faltava (TS2564); `a75da9c` cros/0014 — mesmo
`:gio` no alvo remoting common.

Lote da passada 1 (8): `41b53c6` neo/0001 —
`flat_set<wl_resource*>` vira `flat_set<raw_ptr<…>>`;
`faab84d` aurade/0112 — rederiva `primary_account_id` da
sessão; `d42b00d` aurade/0017 — enumerador virou
`kNewForegroundTab`; `dcc1adf` aurade/0008 — include
`profile.h`; `dc01883` aurade/0011 — include
`profile_manager.h`; `8c2d3fe` cros/0015 — `GetVar` virou
`optional<string>`; `a43cb69` cros/0014 — mesmo `:gio` no
`it2me:common` (+import webrtc.gni); `9fff7e8` cros/0016
(novo) — `//third_party/fontconfig` nos deps de
`language_packs` (upstream escapa via sysroot). Relacionados
(sem prefixo fix): `211037d` (+3 scripts closure no
lite-restore) e `d594a69` (`copy_dep` não morre em .pak).

## 7. Como subir o Chromium (bump)

Procedimento (Task 10 do plano): trocar o pin em
`pins/` → `fetch-src.sh` (novo baseline) →
`check-series.sh glibc|musl --keep-going` → rebase por
faixa com o método do §4 → `brand-gate` → builds +
`smoke.sh` de cada sabor → smokes de pacote. Patches novos
do AuraDE entram por diff da SERIES upstream + triagem
(classes do §2); patches musl novos vêm do cports
`main/chromium`. Validar a seco contra o pin atual deve ser
no-op.




