# Patch maintenance: Cros Ash

Series in `cros-shell/patches/SERIES` (144 lines): lanes `neolacros/` + `cros/` +
`aurade/`, plus `cros/` patches interleaved as prerequisites. Pin: Chromium
`160.0.8177.0`.

## 1. Lanes

- `neolacros/`: 15 base patches, verbatim from neo-lacros 160 (DRM/libseat, exo,
  SNI, notifications, xdg publisher, shell-only, kimpanel, display, tolerant
  runtime).
- `aurade/`: 119 add-ons from AuraDE, rebased from `158.0.8115.0` to 160
  (accounts, OOBE, login, Files, lock, bridges, settings, display). Renamed to the
  Cros brand.
- `cros/`: 10 patches. These are neutral replacements (for NEO 0004 and 0010, and
  for AUR 0015, 0024, and 0051) plus new patches the build requires (0011 to 0014,
  and 0016). Order matters: 0015 before 0032, 0051 before 0054, and 0024 before 0131.
- `musl/`: post-MVP, and **does not exist yet** (no directory, no `SERIES.musl`).
  It will come from cports `main/chromium`.

## 2. Triage classes (`TRIAGE.md`)

177 items (17 neo-lacros + 160 AuraDE), judged by files and hunks, not by names:

| Class | N | What |
|---|---|---|
| base | 15 | NEO 0001–0003, 0005–0009, 0011–0017 |
| add-on | 119 | AuraDE kept (list in TRIAGE.md) |
| cros | 11 | NEO 0004, 0010; AUR 0015, 0024, 0033, 0035, 0051, 0096, 0129, 0139, 0140 |
| out | 32 | NEO duplicates, via crostini+weston, weston.ini, local AI, Android 0143–0159 (except 0154/0159, which are generic) |

Main discards: 0037 = NEO 0006; 0128 = NEO 0005; 0021 plus its 9 children =
NEO 0007 by another route (+ weston + pacman-db). 0026 (top shelf) and 0123 are
out of MVP.

## 3. Rename map and brand-gate

`tools/rename-map.tsv` has 12 lines (for example, `org.aurade.` → `org.cros.`,
`AURADE_` → `CROS_`, `chromiumos-ash` → `cros-shell`, and `AuraDE` → `Cros` plus
the variants `AuraDe`, `auraDe`, `Aurade`, and `AURADE`). `rename.py apply`
rewrites content and file names, longest match first, and **never touches
`From:` headers**. `brand-gate.sh` flags `aurade|pacman|archlinux|chromiumos-ash`
(case-insensitive), except in NOTICE, attribution.md, TRIAGE.md, rename-map.tsv,
`From:` and credit lines, and the globs in `.brand-gate-ignore` (currently only
`patches/SERIES*`).

## 4. Rebase method (used in R1, R2, and R3)

1. Reset src to `cros-baseline`. Apply the patches in SERIES order with
   `git apply --3way`, with **one commit per patch**.
2. On FAIL: run `git apply --reject`, edit the `.rej` files by hand, and commit.
   The `.patch` is **regenerated from the commit's diff** (`git diff` parent..child,
   plus `git apply --check --reverse` for each patch), keeping the original format.
   Rebased patches are plain diffs with no `From:` header. If a patch has a
   `From:` header, keep it.
3. Verify: `check-series.sh --keep-going` until there are 0 FAIL, and
   `brand-gate.sh` exits 0. Results: 87/49 → 104/33 (R1) → 120/18 (R2) → 139/0 (R3).
4. Fix chain heads first. Fixing one FAIL unblocks N others. Examples: the Files
   chain 0051 → 0054 → …, the main_parts/dbus chain 0058 → …, the display chain
   0027 → …, and 0032 → 0034/0052/0159.

## 5. Rules

- **Do not change neolacros behavior.** The `neolacros/` lane takes only minimal
  build fixes (0001 and 0003 in T4). Overlaps are documented in TRIAGE (0112 is a
  fallback only under NEO matching. 0117 uses the real manager in place of the stub).
- **Minimal-scope fixes.** Re-anchor, or add an include or dep that disappeared
  in 160. Do not refactor the surrounding code.
- **Global flags only with a justification.** For example, a new GN dep because
  the block lost it in 160 (0104 `//ui/gfx`, 0108 `//ui/base`).
- **DROP hunks** from Weston, Crostini, pacman, and AI, and from `out`
  prerequisites. A missing prerequisite becomes a rewrite without its context.
  Never reintroduce an out-of-scope patch.
- Build fixes go in `.patch` files (one commit per patch), plus `cros-fix` at the
  top of src. The file is append-only, and build.sh tolerates extras.

## 6. fix(160) commits: all of them, with the reason

Pre-pass (9): `4945824` cros/0011: bindgen/Crubit, outside the toolchain rule,
could not see the nix headers. `0847323` neo/0003: a raw `struct libseat*`
becomes a `raw_ptr` (chromium-rawptr plugin). `963cca6` cros/0024: `callback.h`,
`friend NoDestructor`, and `BindPostTask(...).Run(suspending)`. `6654ee2`
cros/0012: metagen adds nix `-isystem` and drops flags that libclang 21 does not
know. `c7a0631` cros/0013: `CameraPortal` was undefined at link time, and the new
target has no `thread_linux`. `9481094` aurade/0027: drops `case kTop`, which does
not exist in 160. `ba78cb0` cros/0014: `:gio` config under chromeos+pipewire.
`9a75c1b` aurade/0027: a missing `declare` (TS2564). `a75da9c` cros/0014: the same
`:gio` on the remoting common target.

Pass 1 batch (8): `41b53c6` neo/0001: `flat_set<wl_resource*>` becomes
`flat_set<raw_ptr<…>>`. `faab84d` aurade/0112: re-derives `primary_account_id`
from the session. `d42b00d` aurade/0017: the enumerator became `kNewForegroundTab`.
`dcc1adf` aurade/0008: adds include `profile.h`. `dc01883` aurade/0011: adds
include `profile_manager.h`. `8c2d3fe` cros/0015: `GetVar` became
`optional<string>`. `a43cb69` cros/0014: the same `:gio` on `it2me:common` (plus
import of webrtc.gni). `9fff7e8` cros/0016 (new): `//third_party/fontconfig` in
the deps of `language_packs` (upstream gets it from the sysroot). Related commits
without the fix prefix: `211037d` (plus three closure scripts in lite-restore),
and `d594a69` (`copy_dep` does not die on .pak).

## 7. How to bump Chromium

Procedure (Task 10 of the plan):

1. Change the pin in `pins/`.
2. Run `fetch-src.sh` (new baseline).
3. Run `check-series.sh glibc|musl --keep-going`.
4. Rebase each lane with the method in §4.
5. Run `brand-gate`.
6. Build each flavor and run its `smoke.sh`, then run the package smokes.

New AuraDE patches come in through a diff of the upstream SERIES plus triage
(classes in §2). New musl patches come from cports `main/chromium`. A dry run
against the current pin should be a no-op.
