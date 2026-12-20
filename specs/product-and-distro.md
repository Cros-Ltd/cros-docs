# Cros as a product: a full desktop today, a distro base tomorrow

**Date:** 2026-12-19 · **Type:** product and distro analysis (reads from
`Labs/`; writes only to this file) · **Tone:** a product decision, not a
code inventory.

**The author's view in one sentence:** Cros is a complete, polished
desktop. For the Linux ecosystem outside ChromeOS, it plays the role that
COSMIC plays for your home distro. Later it becomes the base of your own
distro, and that distro is better than KibaOS where KibaOS is a prototype
dressed up as a product.

**Sources read in full for the product scope:** `Labs/kibaos/`
(installer, greeter, login, power, hardware, host-bridge,
account/system-helper, Atlas, kibad, kai, package distribution, branding,
docs), `Labs/kibaos-lumen/` (`lumen/`, `lde/PLAN.md`,
`ash/style/kibaos_theme.*`), the earlier analysis in
`Labs/analises/2026-12-18-kibaos-lumen-ember.md`, and, where relevant, the
BSD origin ([credit](https://github.com/Cam396/aurade)) and neo-lacros. On
the Cros side: `Repos/cros-shell`, `cros-helpers`, `cros-session`,
`cros-packaging`, `cros-docs`, and the spec at
`docs/superpowers/specs/2026-12-17-cros-ash-chimera-design.md`.

## Verdict in one screen

KibaOS delivers what Cros does not have yet as a **product**: an
installable ISO, a GUI and TUI installer with a journal and recovery, a
graphical greeter with a text fallback, a pre-update snapshot with a
rollback entry at boot, Plymouth, wallpapers with metadata, its own Flatpak
store, and a fail-closed telemetry contract. That is exactly the ladder
that separates "a desktop that runs on the pilot" from "a product a person
can install without help."

The cost is in the substrate. Lumen cuts the Chromium browser and, with it,
the host that serves Files, Settings, Terminal, Diagnostics and all the
SWAs. It also cuts `components/exo`, which makes native apps first-class
citizens. The production session is still Weston kiosk with Ash running as
an X11 client, and Lumen's own Wayland server says in its code that it does
not forward input or import dmabuf. So KibaOS is a real distro on a shell
that is still on the bench. Cros is a real shell with no distro yet.

**This document recommends not reversing that order.** Finish the polished
desktop on the full base we already have (exo, login/OOBE, Files, Settings,
direct DRM). Then build the distro layer on top: installer, greeter,
updates with rollback, applied theme, and default apps from the host
distro. Reuse the **ideas and contracts** of KibaOS, never its GPL code.
From Lumen, take only what is BSD and works without the cut surgery.

"Better than KibaOS" is not a slogan here. It means keeping exo, WebUI and
direct DRM where they avoid the cost of a host compositor and an immature
Wayland server. It also means copying what KibaOS does well and in a
neutral way: the installation journal, the question manifest, the
pre-update snapshot, a greeter that does not lock anyone out, and the
installer's test discipline.

## Rules that apply to every area

These decisions from the author cut across every section below. No
recommendation breaks them:

1. **Cros never chooses, recommends or ships a browser.** Links and files
   open in the host distribution's default app, through
   `xdg-open`/`xdg-settings`/`mimeapps`. The engine built into the shell
   binary does not become a shelf icon, a launcher pin or a store entry.
2. **Neutral to init and distro.** systemd, runit and dinit are equal
   citizens. No package manager is mandatory. Every system integration is a
   generic Linux standard. Per-distro tweaks are allowed only when
   unavoidable, and they must be documented.
3. **No daemons from Ash's source system.** Accounts are plain Linux users.
   Networking is NetworkManager. Audio is PipeWire. Power, disk and
   Bluetooth are the host distro's real services, reached through Cros
   bridges.
4. **Everything from source, reproducible pins.** No opaque third-party
   browser binary as a default. A pin only counts as working if the patch
   series has been re-verified.
5. **Honest degradation.** Without a backend, the interface says
   "unavailable." It never returns a false success, a fixed battery level
   or an invented volume.

## Licenses: quick map (details per area)

| Part | Declared license | Evidence |
|---|---|---|
| KibaOS (top level/aggregate, installer, CI, build scripts) | GPL-3.0 | `Labs/kibaos/LICENSE`, `Labs/kibaos/README.md` |
| 11 inherited subpackages (shell, login, power, hardware, greeter, host-bridge, account/system-helper, android, webapp-shortcuts, shill network, shell package*) | BSD-3 from the origin | `Labs/kibaos/<pacote>/LICENSE` and each `PKGBUILD` |
| File service (`kibaosfs`) | MIT from the origin | `Labs/kibaos/kibaosfs/LICENSE` |
| Lumen (`lumen/`, theme, glue) | BSD, Chromium style; headers say "The KibaOS Authors" | `Labs/kibaos-lumen/LICENSE`, `LICENSE.chromium_os`, `lumen/*.cc` |
| Atlas (Flatpak store, external repo pinned) | GPL-3.0-or-later | `Labs/kibaos/kibaos-atlas/PKGBUILD` |
| KibaD (adaptive daemon/telemetry, external repo pinned) | GPL-3.0-only | `Labs/kibaos/kibad/PKGBUILD` |
| Voice assistant (kai/Gummi) | GPL-3.0-or-later | `Labs/kibaos/kibaos-kai/LICENSE`, `README.md` |
| Optional prebuilt browser | GPL-3.0-only AND BSD-3 | `Labs/kibaos/helium-browser-bin/PKGBUILD` |
| Full metapackage | GPL | `Labs/kibaos/kibaos-full/PKGBUILD` |
| Intel Mac fan driver inside `kibaos-hardware` | GPL-3.0-or-later (the rest of the package is BSD-3) | `Labs/kibaos/kibaos-hardware/PKGBUILD` |
| Cros (all repos) | BSD-3-Clause | `Repos/*/LICENSE`, `meson.build` of helpers/session |

\* The shell package keeps the BSD `LICENSE` of Ash's source system. For
Cros, the practical rule is this. BSD code is reused from a clean source
(the origin or Lumen) with a NOTICE. GPL code from the top level and from
new packages is **not copied**. Its idea is reimplemented instead. This
document follows that line in every recommendation.

## 1. Installer and installable image

**What KibaOS/Lumen do.** An ArchISO x86_64 image, UEFI + systemd-boot
only (`Labs/kibaos/installer/archiso/profiledef.sh`). It is a full live
system that gets copied to disk. It does not download packages to build the
base. The engine is deterministic and non-interactive
(`Labs/kibaos/installer/bin/kibaos-install`, about 2,700 lines). The journal
is append-only and holds no secrets (`installer/lib/kibaos-journal.sh`).
Package staging is verified before the destructive step when there is
space. There are two front ends on the same engine: a GUI in Python/GTK4 and
a TUI. The contract is in `installer/UI_CONTRACT.md`, and the UI never
creates a second security policy. Hardware is qualified by DMI/PCI
(`installer/lib/kibaos-hardware.sh`). Help includes QR codes and plain
language explanations. There is an installer test suite with dozens of
scripts (`installer/tests/run.sh`). The real options are: wipe the disk, or
install "alongside" without shrinking an existing partition; optional LUKS2;
Btrfs (the default, and the only one with snapshot/rollback), ext4 or xfs;
swap (none/file/zram); time zone, locale, and a keymap that can be tested
before the password; a feature profile based on RAM; extra apps; a
pre-update snapshot; and Secure Boot with a per-image key
(`installer/SECURE_BOOT.md`).

**Assessment.** It is the most mature piece of KibaOS as a product, and the
most coupled. ArchISO, copying the live squashfs, `arch-chroot`,
systemd-boot and the base's package manager are all stitched into the
engine. The discipline is better than many professional installers. The
question manifest in `installer/lib/kibaos-questions.sh` validates each
default with the validator itself, and each flag must be parsed by the
engine. An execute-path contract forbids faking proof with mocks. The code,
however, lives under the top-level GPL-3. For Cros (BSD) it is a design
reference, not a source to copy.

**Cros today.** There is no installer and no ISO. This is an explicit
non-goal of the spec (`docs/superpowers/specs/2026-12-17-cros-ash-chimera-design.md`:
"Not a distro: it delivers packages"). What exists is installation as a
package on a system that is already installed. That means a tarball with
idempotent `install.sh`/`uninstall.sh` scripts and the pilot's xbps template
(`Repos/cros-packaging/tarball/`, `void/`). It also means the guides
`Repos/cros-docs/install/minimal-system.md` and `void.md` (Void glibc +
runit on the Bluebird: elogind/libseat, NetworkManager, PipeWire, portals,
user groups). The session starts from any DM, and even with no DM it starts
from the TTY (`Repos/cros-session/bin/cros-session`).

**Recommendation: our own path, their ideas.** Do not port the ArchISO
installer. It only makes sense on an Arch/systemd distro. Cros has to be
installable on Void/runit, Debian, Chimera/musl and others. The path that
fits the vision has two steps.

(a) Now: turn "install on top of your distro" into a real product. Write a
distro-agnostic `cros-install` that detects the host's init, packages and
PAM. Before it touches the disk, it shows the plan. It never erases
anything without a confirmation that identifies the disk. It keeps a
useful journal.

(b) In the distro phase: a Cros live image of its own, with a minimal
surface and no package manager required beyond what the image carries. It
reuses their **design**: the question manifest as data, a journal with no
secrets, GUI and TUI as two views of the same engine, and execute-path
tests on a throwaway disk before any promise is made.

Licensing: a BSD reimplementation by Cros. Nothing from the GPL installer
goes in.

## 2. First boot / OOBE

**What KibaOS/Lumen do.** In KibaOS, first boot is the system already
installed by the installer in §1. Account, network, language, time zone,
keymap, wallpaper, scale and accessibility are already written by the
engine (`installer/bin/kibaos-install` writes
`etc/kibaos-install/accessibility`, along with feature profile and
telemetry flags). A first-boot unit checks that the accessibility settings
chosen during installation survived the reboot
(`installer/bin/kibaos-first-boot-accessibility`). It stays silent when
everything arrived. Ash's local account wizard survives only as UI, without
the browser's login backing (§4). The external greeter takes charge of the
first authentication.

**Assessment.** The merit is the contract: what was asked for during
installation must be in place after the reboot, and if it is not, the
machine says so. That includes reading a file that a root unit reads, with
no `eval` or `source`. The flaw is a product one. Without Lumen's WebUI host,
the "desktop" OOBE degrades to "whatever the installer managed to
pre-write." Everything else, such as network discovery on first boot or
interactive language selection, depends on the greeter and session
improvising.

**Cros today.** The decision is already right and recorded. Without
`CROS_FIRST_BOOT=1`, the session marks OOBE as done and goes straight into
the Linux account the DM/greeter authenticated. On an installed machine,
network, language, time zone and keyboard come from the system
(`Repos/cros-session/bin/cros-session`, `data/features.conf`:
`CROS_FIRST_BOOT=0`). With the variable set, the full OOBE appears for the
future distro. The local-account and OOBE patches, without the source's
prompts, are in the series. They are in the source's range: patches
0001–0003, 0093–0095 and 0097 in `Repos/cros-shell/patches/SERIES`. The
language follows the system through the session (`cros/0026` and related;
see `Repos/cros-docs/specs/bluebird-pilot.md`, items 9 and 12).

**Recommendation: keep our design, import their checks.** The model "an
installed system skips the welcome; a distro image gets the full welcome
behind a distro flag" is better than theirs for a desktop that lives inside
other distros. What to copy is their principle. When the Cros distro
writes choices during installation (accessibility, language, scale), a
first-boot check confirms by content, never by whether a file exists, that
they arrived. If they did not, it reports to the console and the journal.
Accessibility after reboot is the test case that matters.

## 3. User accounts

**What KibaOS/Lumen do.** The installer creates a Linux account. It warns
explicitly that the username cannot change later (only a new account gets a
different one). It also validates the hostname as visible on the network
(`installer/lib/kibaos-questions.sh`, questions `username`/`hostname`).
Authentication and password change for the desktop go through a small C++
helper that talks to PAM and never reads the shadow file directly
(`Labs/kibaos/kibaos-account-helper/`, BSD-3, with the `kibaos.pam` stack
included from the Arch login stack). The greeter decides who counts as a
"person" in the account list, using logic that has no toolkit
(`kibaos-greeter/accounts.py` + tests). In Lumen, the browser's account
backing (profiles, sign-in, `account_manager`) does not exist. The task and
corál delegates and similar ones degrade to empty. The visible identity is
whatever the installer and greeter brought.

**Assessment.** The separation "PAM is the boundary" is right, and the
helper is too small to cause trouble. The coupling sits in the name of the
included stack and in the immutable username as a product rule. That is
acceptable for a distro of their own. It is bad for a desktop that lives
inside the account the host already created.

**Cros today.** A normal Linux account from the host, with no identity
service account. The internal id `usuario@local.cros` is only a profile key.
The displayed name comes from GECOS or the login (patch `cros/0027`, pilot
package `_4`). It is never the id (item 11 of `specs/bluebird-pilot.md`).
The account helper is neutral: `cros-account-helper` plus **one** generic
`/etc/pam.d/cros` with `include login` in the four facilities. It was
proven on Void and on a Debian-family system (`cros-helpers@5269f81`). A
distro without `/etc/pam.d/login` gets a documented override from the
packager. The local-account, login and OOBE patches, and the title for
accounts with no given name, are in the full series. The final format of the
internal id (hostname, a choice in the welcome, or a stable hash) is still
open. It is deliberately left without a rushed patch.

**Recommendation: we are already right; complete the surface.** Keep the
Linux account and the generic PAM. It is better than their approach for our
case, because it works on any host without changing the stack. Close the
two product ends. (a) Decide the internal id in its own session before the
distro phase, because the distro will write it into the image. The hostname
is the honest candidate. (b) Exercise the People page of the full shell's
Settings on the device: password change through the helper, and photo and
name from the host's GECOS. It is a legitimate SWA of full Chromium, and it
needs no new subsystem.

## 4. Greeter, login and lock

**What KibaOS/Lumen do.** greetd is the DM. The default dispatched option is
`tuigreet`, a text greeter (`Labs/kibaos/kibaos-login/kibaos.toml`). There is
also a custom graphical greeter in Python/GTK4/libadwaita
(`Labs/kibaos/kibaos-greeter/`, BSD-3 from the origin, extended). It runs on
Weston kiosk, because GTK4 does not draw on a bare VT
(`kibaos-greeter-session`). Three designs are worth copying in concept. The
first is an automatic fallback to the text greeter after 3 quick exits in
the same boot (`kibaos-greeter-session`). The second is a session-failure
note that the greeter reads from `/dev/shm` (valid for 15 minutes), instead
of letting the person retype the correct password until they get stuck
(`kibaos-greeter/failure.py`, the greeter's `README.md`). The third is
accessibility preferences read on the login screen from the installation
record (`kibaos-greeter/preferences.py`: contrast, text scale 100–300,
cursor, type, reduced motion). The session is supervised
(`kibaos-login/kibaos-session-supervisor`). The power menu talks to it
through session control tied to logind. The Ash lock, with the login backing
cut in Lumen, loses its real authenticator and falls back to the marker of
the session-manager shim.

**Assessment.** As a login screen, it is a serious product. Nobody gets
locked out by a broken greeter, and a session failure is explained instead
of repeated. As an architecture for Cros, it has three drawbacks. GTK4,
libadwaita and Python become a new runtime dependency, just to draw a login
screen. Weston sits underneath, even in a product that sells "no host
compositor." And the greeter carries widgets such as weather and alerts,
which belong to lock-screen scope, not login. Their greeter already includes
`weather.py` and `alerts.py` in full. Finally, a lock after suspend needs a
real authenticator, and the cut removed it.

**Cros today.** By a recorded decision, a custom greeter is post-MVP. The
session works under any DM. `cros-session` installs the session `.desktop`
entry for any manager. Without a DM, you log in on the TTY and start
`cros-session` (`Repos/cros-docs/install/minimal-system.md`, §4). The cost
is known, and it is item 13 in the pilot: `Ctrl+C` on the TTY kills the
session. The proper fix is Task 11. It means a session under greetd, with no
controlling TTY, ignoring `SIGINT`, plus a graphical greeter of its own and
a text emergency greeter. The shell side is done. Lock asks for the account
password (patch 0130 and `cros-unlock-check` over PAM in
`Repos/cros-session/unlock/`). Waking from sleep comes back locked (0133).
The session-manager shim lives on its own system bus, with a nested fallback
entry (pilot item 17). The displayed name follows GECOS or the login (§3).

**Recommendation: our own greeter, init-neutral, no Weston in the session.**
Execute Task 11 with their design where it is neutral, and with ours where
it is not. Use greetd, whose conversation protocol does not depend on init.
Ship units or templates for systemd, runit and dinit, as the helpers already
do. Use a small graphical greeter, with the logic that has no toolkit kept
apart from the drawing: the greetd conversation, who counts as a person, and
the session picker. This is their design, reimplemented under Cros BSD from
the origin's BSD source, never from the GPL top level. Add a text fallback
counted per boot, and a session-failure note with an expiry. Read
accessibility preferences from the system (the host's dconf/GTK, plus a
simple record), not from a file of our own. A minimal compositor under the
greeter is acceptable **only** for the login screen, because the greeter
needs a display server. The Cros session itself stays on direct DRM, with no
host. Weather and alerts are out of the greeter. Login shows the account,
network, accessibility, power and errors. The rest can come later as an
optional lock screen. The contract is single: lock, suspend, lid close and a
shell crash all come back locked and ask for the password (§7 of the pilot
lessons).

## 5. Updates, rollback and the "way back"

**What KibaOS/Lumen do.** A mutable system on an Arch base, with a signed
repository. The public key is pinned in `pins/`, and its fingerprint is in
the installer. Packages come from a hosted release/src, with a fallback to
the local copy written to disk at installation. The host bridge serializes
package jobs by job-id, and it requires polkit for any mutation. On an
installed Btrfs system, it **refuses to update unless it first creates** a
read-only pre-update snapshot. The kernel and initramfs are kept behind a
rollback boot entry (`Labs/kibaos/kibaos-host-bridge/README.md`;
`installer/bin/kibaos-recovery`: manual and factory snapshots, retention of
3, one-shot `boot-normal|boot-rollback` through systemd-boot, and
`default-*` only with a confirmation token). The installer asks "snapshot
before each update?" (default: no, in the advanced questions). The README
sells the promise in plain language: "a way back." There is no A/B partition
scheme and no atomic image. There is Btrfs plus boot entries. ext4 and xfs
install with no rollback at all, and the questions say so honestly.

**Assessment.** The operational contract is the best update design of the
three sets. The snapshot is mandatory *before* the job, its boot payload is
kept, a failed snapshot aborts the update, and retention is limited. The
limit is structural. Everything assumes Btrfs, systemd-boot and the base's
manager. On an ext4 system the promise does not exist. And "rollback" here
means reverting the whole system, not a package transaction.

**Cros today.** Total honesty, and nothing more. The package bridge answers
"not supported" with an empty list (`Packages.Check()` in
`Repos/cros-helpers/README.md`). Updates come from the host. The pilot
updates by replacing the whole package (`_1`–`_5` in
`Repos/cros-packaging/void/`). Rollback means removing the package and
checking that nothing is left (`cros-docs/install/void.md` §5). The spec has
already set the rule. If a product-managed update ever exists, it updates
**the product**, and it never promises to update someone else's
distribution.

**Recommendation: three horizons, no early A/B promise.**

(a) *Desktop:* keep the honest stub. When a design exists, plug a generic
host package backend behind the bridge, with the same JSON interface
(`{v1, op, ok}`), job-id and polkit. Never the manager of a single distro.

(b) *Full desktop:* adopt their contract as an option where the filesystem
supports it. Take a pre-update snapshot where Btrfs is present. Where it is
not, the UI says there is no way back, instead of pretending there is.
Keep retention short and configurable. Add a rollback boot entry when the
host's bootloader is the one the distro was designed for. Reimplement it
under Cros BSD, on generic commands (`btrfs subvolume snapshot -r`,
systemd-boot or `bootctl` when present). `kibaos-recovery` is GPL as a
whole, so we read its design, not its script.

(c) *Distro:* decide with numbers between snapshot plus boot entries, which
is cheaper on disk (that matters on a 29 GB eMMC), and an atomic A/B image,
which is simpler to sign and test but costs twice the root. My product
recommendation is to start with snapshot plus boot entries. It is the path
that already works on a mutable system, and it does not force a reformat on
whoever installed it. A/B partitions make sense only if the distro is born
image-based from day one. Either way, artifact signing and boot-chain
signing are requirements, not decoration (§13).

## 6. App store and Flatpak integration

**What KibaOS/Lumen do.** Every installation comes with Flatpak. The
installer adds the Flathub remote, with an explicit comment in the engine:
"Flatpak without a remote is a program with nothing to install." The store
is Atlas: a Python/GTK4 app in an external repo, pinned by commit and packaged
by a minimal PKGBUILD (`Labs/kibaos/kibaos-atlas/PKGBUILD`,
GPL-3.0-or-later). Its build is `compileall`, used as a syntax check, and its
tests run against a fake `flatpak`. Beyond the store, the host bridge exposes
app search over the base's AppStream catalog, with icons, and
install/update/uninstall as jobs. The README itself lists the Chromium
adapters as future work: pairing, disk access in Files, and uninstall with
progress and rollback in the UI. In Lumen, without exo, a Wayland Flatpak app
has nowhere to live in production. In practice the Weston + X11 session is
the path.

**Assessment.** "Always Flatpak, with a remote, from the installer" is the
right decision, and a cheap one. The store is an app like any other, and it
sits outside the shell. The design is good, but the license is wrong for
copying into our BSD shell. GPL-or-later code is fine in isolation in a
distro, as a separate package. Inside our BSD shell it is not. The gap is the
same one as in §8: the host API is ready, and the shell UI is still missing.

**Cros today.** By ruling, Cros **has no built-in store**. The pilot removed
the store-style discovery and the built-in browser from the launcher and
shelf (item 10, package `_4`). It kept only pins for files, terminal and
settings, and it routes links through the distribution's default. Flatpak is
a first-class citizen by construction, not through a store. The session
builds `XDG_DATA_DIRS` with the system and user Flatpak exports. The XDG
publisher lists everything in the launcher and shelf, with icons (item 14,
being corrected in round 3, with a partial base already in the session).
For portals, Cros has its own backend (settings, screenshot, screencast,
inhibit, wallpaper, shortcuts) plus a GTK fallback (`Repos/cros-helpers/portal/`,
`cros-session/data/xdg/`).

**Recommendation: the store belongs to the host; the integration is ours.**
Do not build a store of our own on the desktop horizon. The launcher already
covers "everything installed, from any source": distro packages, Flatpak,
and AppImages through `.desktop` files. Installing something new is the job
of the host's package manager. A "Software" button that opens the
distribution's store via `xdg-open` solves it, without maintaining any
catalog. If the distro phase needs its own curation, the store is born as a
**separate package**, with its own process and license. GPL-3.0-or-later is
acceptable there, as it is for their Atlas. It is never a component of the
BSD shell, and it never reuses their code.

The work that is ours right now: close item 14 on the device. Wayland and X11
apps should open from the launcher and from Terminal, with a full environment
on every launch. The X11 bridge should wait for the socket to accept
connections, and restart if it dies. And prove the file chooser portal with
real Flatpak inside the session.

## 7. Theme, brand and visual consistency

**What KibaOS/Lumen do.** Three layers, tied together. (1) The Ash theme in
Lumen: its own color mixer, with 8 accents (a blue/teal family), named light
and dark surfaces, navy shadows, a radius scale by surface type, and, in the
"Liquid Shell" plan, glass with blur from the host
(`Labs/kibaos-lumen/ash/style/kibaos_theme.cc`, `PLAN.md` at the root of
Lumen). (2) Native apps. The session links `~/.config/gtk-4.0/gtk.css` as an
import of the package's shared CSS **and** of a `colors.css` that Ash writes
at runtime on every desktop color change. It respects user files and offers
an opt-out: delete the imported lines. It also forces the GTK decoration
layout to minimize/maximize/close, provides a starting `kdeglobals` for
Qt/KDE, and sets up Xresources for X11 (a session child script, plus the
`kibaos-gtk-settings.ini` and `kibaos-kdeglobals` files from the shell
package). (3) Brand spread across the system, with disciplined testing. The
installer and greeter tokens and styles are byte-identical copies, checked by
a test (`kibaos-greeter/tests/shared_test.py`). The installer's wallpapers
are 28 photos with a measured manifest (luminance, light, the place's time
zone, used for the automatic wallpaper by hour of day). The Plymouth bar is
pre-rendered in hundreds of PNG frames. The mime defaults show the cost:
folders open in their Files, and links open in whichever browser they chose
(§11).

**Assessment.** The core idea is that Ash is the source of color, and GTK4,
Qt and X11 draw from it at runtime without touching the config of other
sessions. That is exactly the design a polished desktop needs. The import
mechanism, with its clean opt-out, sits at the right level of intrusion. The
limits are these. The accent palette is monochrome (eight blues). The
installer's photo set is **not** the installed desktop's set, as the
installer's own `installer/wallpapers/README.md` says. Fonts are the
installer's choice (Atkinson/OpenDyslexic for accessibility, JetBrains Mono
in the live image), with no font policy for the installed system. And good
icons and cursors depend on external themes that are credited
(`ACKNOWLEDGMENTS.md`: community icon and cursor themes).

**Cros today.** The theme is already ours, by BSD import. `CrosJelly` covers
GTK2/3/4, Qt5ct/Qt6ct, Kvantum and KDE schemes. The `CrosIcons` generator
comes from neo-lacros. Both are generated during the `cros-session` build
(`themes/NOTICE`: BSD-3, with the provenance notice recorded). They are
applied **only inside the Cros session** (`CROS_THEME=1` in
`data/features.conf`, the author's decision: do not touch the other
sessions). The shell and Files palette and typography are `cros/` patches in
the series (0035/0051, converted). Color export to GTK/KDE is patch 0113.
Linux app cursors are 0117, and the appearance answer through the portal is
0104. What is **missing**: a bundled default wallpaper (with
`CROS_DEFAULT_WALLPAPER=` empty, the default is a gradient), a Cros photo set,
a font policy beyond the host's fonts (the minimal spec lists the usual
distro fonts as a requirement found), and a boot splash. No reference to
Plymouth exists in the Cros repos.

**Recommendation: reuse the base we already own, adopt their mechanism,
design the brand.**

(a) Keep CrosJelly and CrosIcons as the BSD base. They are already imported,
with NOTICE, and the tokens should evolve in one place.

(b) Adopt their runtime mechanism, reimplemented. Ash writes the current
colors for GTK4 and Qt during the session. A user's file is never
overwritten, and the opt-out is deleting the import line.

(c) Wallpaper: commission or select a small set of our own, 8 to 12 free
images, with a measured manifest like theirs. Luminance and light matter for
automatic color and contrast. Ship a non-empty default. A raw gradient is not
product polish.

(d) Fonts: the host's fonts by default. Atkinson and OpenDyslexic ship as
documented optional packages, never imposed.

(e) Boot splash: only in the distro phase, as a simple Plymouth theme (image
plus bar), or a firmware logo. Plymouth is init-agnostic, so it does not
break the rule. Do not spend MVP effort on pre-rendered frames.

## 8. Settings coverage

**What KibaOS/Lumen do.** Without `ash/webui/` and the browser's settings
backend, there is no system Settings app. What remains are the quick and
detailed views **inside** Ash, in Views: Quick Settings with tiles and
sliders, detailed network and Bluetooth views
(`Labs/kibaos-lumen/ash/system/network/`, `system/bluetooth/`), the power
menu, and the **Files** preferences dialog (`Labs/kibaos/files-app/js/18-settings.js`),
which is a preference of the file app, not of the system. Advanced display,
audio pages, people, date and time, language, keyboard, full accessibility,
printing and "about" simply have nowhere to live. The host bridge already
exposes Bluetooth, storage and packages as an API. But the README admits the
Chromium adapters are still missing: the pairing agent, disk in Files, and
progress and rollback in the UI.

**Assessment.** For a shell, honest quick settings are worth more than an
empty page, and Lumen is right to degrade this way. For a product called
"full desktop," the missing Settings app is a product gap. It is where a
person changes user, printer, keyboard and language. KibaOS partly makes up
for it with the installer (language, keyboard, time zone and accessibility
questions) and with the greeter's preferences. In other words, system
settings are spread across three places that do not share an owner.

**Cros today.** Full Chromium ships the Settings app as an SWA, and the
relevant patches are in the series. Audio is PipeWire (0023). Display and
scale are 0027. Linux hardware diagnostics are 0025. Accessibility with the
host's TTS is 0020/0030. Bluetooth goes through the bridge (0058). "About"
and wallpapers are converted to the Cros brand (0096, class `cros/`). People
and local accounts are 0001–0003 and 0141. Outside the series, on purpose,
are per-monitor scale and resolution through the host's mechanism (0123) and
the optional top shelf (0026). What is **proven on the device** so far is
much shorter. Battery, brightness and volume work through the low-level
packages (`_2`–`_4`). Keyboard layout and language follow the system
(`cros-session`), and so does locking. External monitors and HiDPI, paired
Bluetooth, printing, the host's IME, and an accessibility pass with a real
user are known backlog (pilot lessons §19), not surprises.

| Area | KibaOS/Lumen today | Cros today (series + helpers) | Next product step |
|---|---|---|---|
| Display/scale/rotation | No page; scale set in the installer (`display_scale`) | SWA page + patches 0027/0119/0122/0124/0126; external/HiDPI not exercised | Acceptance test with an external monitor before promising it |
| Network | Quick settings + NM→shill adapter (BSD); full page missing | Own adapter + patch 0038; NM is a required dependency | Prove real Wi-Fi on the device (real scan, no fake network) |
| Bluetooth | API in the bridge ready; adapter/pairing agent pending | Patch 0058 + real BlueZ bridge; nothing paired yet | Pair a mouse, keyboard and headphones; reconnect after suspend |
| Sound | Client without the PipeWire pages; no guaranteed slider | PipeWire client by default (`cros/0020`) + `cros-audio ensure` in the session | Check slider, meter and output switching on the Bluebird |
| Power/battery | Own daemon outside Ash's interface; menu through a patch | One daemon serving both names; 0131/0133 in the series | Matrix of suspend, lid and lock on the device |
| Printers | Nothing | Nothing | Short spike in the distro phase: the host's dialog (its CUPS) |
| Users | Installer account; password through the PAM helper | People page + generic PAM helper; internal id open (§3) | Decide the id; exercise password change |
| Date/time, region/language | Installer questions; time zone follows patch 0136 | Session derives language, time zone and keyboard from the system; real-time shim | Change the language in the system and in the UI, restart without breaking |
| Keyboard/layout | Test field in the installer; XKB → greeter config | XKB chain of the session exported to apps; top row in the pilot | 3/4-finger gestures still open (libinput converter) |
| Accessibility | Installer record + first-boot check + prefs in the greeter; aspirational WCAG doc | Host TTS in the series (0020/0030); no real pass yet | Short pass with the host's speech and magnification turned on |
| About | Page cut along with the browser | SWA page with patches 0096/0139 (`cros/`) | Final brand and version in the distro phase |

**Assessment.** On paper, Cros covers more. It has the whole app. In practice
it proves less than it appears to. Each page depends on a bridge (audio,
power, network, Bluetooth), and how that bridge behaves on real hardware is
the pilot's ongoing work. That is the right order of risk: the bridge proves
itself first, and only then does the page promise anything.

**Recommendation.** Treat the table as an acceptance contract, not a
catalog. A page or tile appears as functional only when the bridge behind it
has been proven on the device. Without a backend, it shows "unavailable" with
the reason, as the helpers' rule says. The proof order is: sound and power
(daily use), then real network, then external display and HiDPI, then
Bluetooth, then people and password, then language and keyboard, then an
accessibility pass, then "about." Printing is the one area with no owner in
all three sets. Do not invent a subsystem for it. When it arrives, it is the
distribution's print dialog running inside the session, using the
distribution's service and drivers, with a short spike and clear exit
criteria.

## 9. Default app set

**What KibaOS/Lumen do.** The installed base is deliberately minimal: kernel
and firmware, networking, PipeWire, UPower, udisks2, polkit, BlueZ, a text
editor, and Flatpak. The full metapackage pulls in the rest
(`Labs/kibaos/kibaos-full/PKGBUILD`). On top of that, the installer offers a
feature profile by RAM (auto: Standard below 8 GB, Plus above; Advanced Plus
and Advanced Plus AI download a local language model) and named extra apps: a
specific prebuilt browser, a specific code editor, Waydroid and devtools
(`installer/bin/kibaos-install`, flag `--apps`; questions in
`kibaos-questions.sh`). The mime defaults tie the package together. Links
open in that browser when it is installed (`kibaos-mimeapps.list` in the
shell package).

**Assessment.** A profile based on the machine's capacity is product thinking
that many distros lack. Advanced Plus AI is the counterexample, though. It
means about 1 GB of model on first use, CPU inference on a 4 GB target
hardware, and a scope that the `agent-context` itself admits is not compiled
on the shell side. The "product's default browser" is exactly the decision
Cros cannot make. Beyond the ruling, it is an opaque prebuilt third-party
x86_64 binary, which goes against the "everything from source" rule.

**Cros today.** The default set belongs to the shell, not the distro. It
consists of Files (an SWA over the real `$HOME`, XDG, and screenshots in
`Pictures/Screenshots`, with writing being corrected in round 3 of the pilot),
a native Terminal with `sudo` working in a local account (patch `cros/0021`),
and Settings and Diagnostics as SWAs from the full series. The shelf pins
after the fix are only files, terminal and settings. Everything else is the
app the host installed. It appears on its own in the launcher through the XDG
publisher. Editors, office suites, media and browsers belong to the host, and
no link goes through a choice of ours.

**Recommendation: SWAs from the shell plus the host's apps, with no list of
browsers from us.** A full desktop does not need a curated selection of
third-party apps. It needs three things. (a) Files, Terminal, Settings and
Diagnostics, polished and proven. (b) Every `.desktop` file from the host
visible and opening (pilot item 14). (c) A generic "Software" shortcut that
opens the host's store (§6). A capacity-based profile is a good idea in an
honest version, for example effects and animated wallpaper depending on GPU
and RAM capacity, always with an opt-out. It should not include a local AI
model. In the distro phase, an installer can ask about **categories** that
the image ships as the distro's own packages: an editor, development tools,
Waydroid if it ever fits. The browser stays out of that question. The image
can ship whatever default browser the Cros distro picks as a distro. The Cros
desktop sold to other distros does not pick one.

## 10. Hardware: keyboard, audio, firmware and the small fixes

**What KibaOS/Lumen do.** The hardware package (BSD-3, plus a GPL fan daemon
for Intel Macs) delivers three small, correct fixes. The first turns off Wi-Fi
power saving through the NetworkManager config. The second sets the Wi-Fi
regulatory country from the time zone, with an `iw reg set` script triggered
by udev and by an NM dispatcher. It has no path unit, because `timedatectl`
replaces the link. The third makes the built-in keyboard usable already at the
disk unlock prompt, on Surface and on 2015–2017 Macs, through an initcpio
fragment (`Labs/kibaos/kibaos-hardware/`). The installer detects the machine
by DMI/PCI and either acts or warns. Broadcom chips that only work with a
proprietary driver get the right DKMS. The 2011 MacBook Air gets a driver
guard and a kernel option written into the installed boot entry. T2 chips and
Surface touchscreens are **warned about, not installed**. For Chromebooks, the
installer only warns that speaker and microphone need per-model tuning. It
gives a link to third-party documentation and a warning that a wrong tweak can
damage the speaker. It embeds no per-model audio file
(`installer/lib/kibaos-hardware.sh`).

**Assessment.** The pattern is flawless where the fix is generic: small,
conditional, tested, with the "I don't know" said out loud. The gap is exactly
our target hardware. None of the distros in the set ships per-model
Chromebook audio, a top-row keyboard with source CrOS firmware, or firmware
guidance beyond the happy-path Secure Boot. For machines that were born as
Chromebooks, KibaOS is today a well-written warning.

**Cros today.** The Bluebird pilot is the live proof of the opposite path.
Fixes go into the shell and the session, not the installer. The system GBM is
used instead of the built-in one, which has no driver (`use_system_minigbm`,
package `_2`). Touchpad works through libinput, with tap and two-finger
scrolling proven. 3- and 4-finger gestures are still open. The mouse wheel goes
through the evdev converter. The top row and the search key are classified,
using an XKB layout that the session resolves from the system chain and
exports to native apps. Pipewire audio is guaranteed before the shell starts.
The Bluebird's firmware is third-party UEFI that its owner swapped in. Cros
takes the machine as flashed. It does not flash, replace or promise any
firmware. The minimal spec only requires a kernel with DRM/KMS, glibc, and the
host's services.

**Recommendation: winning here is cheap, and it fits us.**

(a) *Per-model audio:* treat `alsa-ucm-conf` and audio firmware (SOF and
similar) for what they are: host packages, listed in the minimal spec. Build,
over time, a short tested list per known board or machine, starting with the
Bluebird. When the model is unknown, warn the way they do. No blind deployment
of UCM that could damage a speaker.

(b) *Keyboard:* the top row and search already map correctly. Still missing is
a layout check that can be tested on the distro's first boot or OOBE (the idea
behind their test field). Keyboard input at disk unlock is a distro-phase item,
in whatever form each host's initramfs requires. Document it per host, and
never present it as generic.

(c) *Firmware:* guidance, not delivery. The Cros distro should detect factory
firmware versus UEFI that has already been replaced. It should explain in
plain language what each one means for boot and Secure Boot, and point to
public firmware resources for Chromebooks as external reading for the owner.
Cros does not package or flash firmware for any machine. A preflight that
refuses too late is worse than one that warns early. Their design of
explained refusal is one of the best in their installer, and it becomes a
requirement of ours (§1/§11).

(d) *Small generic fixes:* the Wi-Fi country from the time zone, and Wi-Fi
power saving, as optional documented config snippets for hosts running
NetworkManager. They are plain text files in `conf.d`, with no init-specific
unit. It is their idea, in our form.

## 11. Recovery, diagnostics and safe modes

**What KibaOS/Lumen do.** Beyond the update rollback (§5), there is a coherent
kit. It includes a recovery tool with no destructive commands: a labeled manual
snapshot, one-shot normal/rollback, a default that changes only with a token,
and a bootloader reinstall that leaves the EFI variables alone. It also
collects diagnostics through hardware-qualify. There is an installation journal
that records where a failure stopped the disk. A session error screen shows a
readable reason instead of a black screen. Kernel command-line modes,
`kibaos.session=safe|verbose`, give verbose software rendering when the desktop
will not start. And the live image itself is the test-and-rescue path before
installing.

**Assessment.** Recovery is treated as part of the product, not as a favor.
Commands that change the default require explicit confirmation. Nothing deletes
snapshots with a dangerous recursive `rm`. The safe mode is reachable by someone
who is already locked out of the session, which is exactly when it is needed.
The limit is the usual one for this set: systemd-boot, Btrfs and journalctl are
assumed.

**Cros today.** Recovery means "remove the package and check what's left"
(Void guide §5), plus the session logs in `~/.local/state/cros/` and
`/tmp/cros-*.log`. The session has a GPU and rendering preflight, with an
explicit software fallback. It has a nested development entry with a private bus
(pilot item 17). So the spirit of a safe mode exists, without the name or a
dedicated error screen. Hardware diagnostics exist as an SWA page in the series
(0025), but there is no exportable report equivalent to their hardware-qualify.

**Recommendation: adopt the kit, reimplemented and neutral.** Three deliverables,
all BSD under Cros. (1) A session error screen with a reason in plain language
and a next step the person can act on. The session already knows how to refuse.
What it lacks is saying why, on screen, with the log attached. (2) A named,
documented safe mode, `CROS_SESSION=safe`, set by environment or parameter:
software rendering plus verbose logging. It should be reachable without a
graphical session. (3) `cros-hardware-report`: a local file with mode `0600`
holding DMI, short PCI info, kernel, init, package version and recent logs. It
is generated on demand, so the person can attach it to a bug report. Nothing is
sent automatically (§12). In the distro phase, this joins the snapshot and
rollback entry (§5) and the live image as the full rescue path. None of their kit
is copied. Their scripts are GPL as a whole. What we inherit is the design.

## 12. Telemetry and privacy

**What KibaOS/Lumen do.** A dedicated daemon, KibaD (GPL-3.0-only, external pinned
repo), does two things. It collects hardware telemetry that is gated on consent.
It also runs an adaptive UI model that learns from clicks through AT-SPI and
tries to move widgets with a layer-shell overlay
(`Labs/kibaos/kibad/PKGBUILD`, `kibad-runtime.patch`). On our compositor, which
has no layer-shell, that patch already had to learn to turn off just the part
that does not work. The consent contract is the serious part. The installer's
privacy page makes the user scroll to the end before accepting a choice. The
consent record is versioned and validated by an exact form. Mixed scope and a
writable file are rejected, and no record means no consent. The record is copied
byte for byte to the installed system, and there is a dedicated suite
(`installer/tests/test-telemetry.sh`).

**Assessment.** The consent engineering is exemplary, and it is the part worth
reusing as an idea. The collection is not. Learning from clicks and collecting
hardware telemetry in a small distro buys statistically doubtful data. The cost
is the question every new distro gets: "what do you send out?" On a shell without
layer-shell, the adaptive daemon does not even turn on the overlay. What is left
is the telemetry, which is the part we do not want at all.

**Cros today.** A deliberate absence. Metrics stay in local state only (patch
0019 in the series). The debug port is closed in release builds (0136). No helper
sends anything. The only diagnostic artifact is a local file that the person
generates and attaches if they want to (§11). The original spec of the project
also assumed "no external metrics" in the base profile.

**Recommendation: better than theirs, which is to not have it.** A product
stance, written into "About" and the docs: *Cros collects no telemetry, has no
account, and sends no diagnostics on its own.* If the author ever decides to
propose opt-in crash reports, the floor is their consent contract: scroll and
read, a validated schema, absence means no, and a local file that the person
chooses to send. Never the AT-SPI adaptive daemon. Priority: never, without an
explicit decision by the author. It is not a roadmap item.

## 13. Documentation, release and trust

**What KibaOS/Lumen do.** The public layer is a real product. There is a README in
non-technical language with numbered steps, situational tips (Mac, Secure Boot,
Erase vs. Alongside), and promises made in short sentences. Per-machine guides
mark what was not checked as not checked (`docs/README.md`,
`docs/macbook-air-2011.md`). `ACCESSIBILITY.md` is aspirational but honest ("we
do not claim to be free of barriers"). `SECURITY.md` has a private channel,
`SUPPORT.md` covers support, and there is context for agents in three documents
(`agent-context/`). The release pipeline has gates: a series verified against the
pin, a hash manifest for the GUI, a smoke test of the ISO in a KVM VM, repository
signing, and checksums. The gaps are these. `CHANGELOG.md` is a two-line stub, and
the acknowledgments leave out the BSD origin of the core (see the licenses
section).

**Assessment.** This is the standard to copy in tone. The user document can be
followed by someone with no system vocabulary. The technical document admits gaps
instead of faking coverage. `build-from-source.md` is also a model of operational
honesty. It says >100 GB, 16 GB of RAM and 6 h of CI, and it sells no ease that
does not exist.

**Cros today.** The engineering is well documented, but the product has no layer
of its own yet. `decisions.md`, `timeline.md`, `build-process.md`,
`patch-maintenance.md`, the installation guides (`install/`) and the pilot lessons
are strong and honest. But they are docs for the people who build it, not for
people who install and use it. There is no user guide, no short security or
support policy, no signed release pipeline (the pilot packages are local
artifacts), and no VM smoke test of an image. There is also a concrete debt. The
`README.md` of `cros-docs` still cites the old origin pin (158), while the build
and the series are on 160.0.8177.0. That needs fixing in the next docs pass.

**Recommendation: two layers, as they do, with our content.** For users: a product
README in plain language ("install on top of your distro in six steps," what to
expect on first boot, how to go back), a per-machine guide starting with the
Bluebird (with what was checked and what was not, in their style), and short,
truthful `SECURITY`, `SUPPORT` and `ACCESSIBILITY` files. The accessibility file
should state what the §8 pass proves, and nothing more. For engineering: keep what
is already good, and add, in the distro phase, the gates that matter. That means a
series verified against the pin (we already have `check-series`), checksums and
artifact signing with an offline key kept outside the repo, and a first-boot smoke
test in a VM before calling an image ready. A pin that works without
re-verification is the defect their pin episode in December documents. Do not
repeat it.

## Roadmap: from polish to distro

The horizons are the order of the product, not dates. Priority follows the pilot's
live backlog. P0 blocks use on the device today. P1 is the next known stumble, or a
decision that gets worse with time. P2 and P3 come after. Nothing here breaks the
rulings: no browser chosen, init-neutral, no daemons from the source system.

| Horizon | Area | Deliverable | Priority |
|---|---|---|---|
| MVP polish | Native apps | Round 3: full environment on every launch, X11 bridge waiting for connections to be accepted, plus a limited restart; launcher scanning `XDG_DATA_DIRS`/Flatpak. Proven on the Bluebird | P0 |
| MVP polish | Files | Full write support (create/copy/paste/cut/rename/delete) in the real `$HOME`, proven in a test box and on the device | P0 |
| MVP polish | Session | Containment of `Ctrl+C` on the TTY documented (exit through the menu); test audio isolated from the host | P0 |
| MVP polish | Audio/power | Volume slider/meter and battery/brightness checked on the device under real load; battery widget visible | P0 |
| MVP polish | Docs | Fix the pin cited in the `cros-docs` README; minimal system install guide revised with round 3 | P1 |
| Full desktop | Login/greeter | Task 11: greetd + own greeter with a counted text fallback, session-failure note, system accessibility prefs; session with no controlling TTY | P1 |
| Full desktop | Accounts | Decide the internal id format (no rushed patch); exercise the People page with a password change through generic PAM | P1 |
| Full desktop | Settings | Device proofs in the §8 order: sound/power → real network → external display/HiDPI → paired Bluetooth → language/keyboard → a11y → about | P1–P2 |
| Full desktop | Safe session | Session error screen with a reason; `CROS_SESSION=safe` documented; `IsRunningOnChromeOS` audit of the series closed | P1 |
| Full desktop | Theme | Ash runtime colors for GTK4/Qt with a clean opt-out; default bundled wallpaper + small set with a measured manifest | P2 |
| Full desktop | Recovery | `cros-hardware-report` on demand (`0600`, local); 3/4-finger gestures in the libinput converter | P2 |
| Full desktop | Packages | Design of the generic backend behind the bridge (honest stub until then); "Software" shortcut opening the host's store | P2 |
| Distro | Installer | Live image + init-agnostic installer (question manifest as data, journal with no secrets, GUI+TUI, firmware/boot preflight explaining refusals) | P2 |
| Distro | First boot | Full OOBE behind an image flag; post-reboot check of the chosen accessibility/language/scale | P2 |
| Distro | Updates/rollback | Pre-update snapshot + rollback entry where the FS supports it (short retention); snapshot vs. A/B image decision with disk numbers; offline signing + checksums + first-boot smoke test in a VM | P2 |
| Distro | Hardware | Short tested per-model audio list (Bluebird first); keyboard testable in OOBE; Wi-Fi NM snippets (country/powersave) documented | P2–P3 |
| Distro | Brand | Simple boot splash; host fonts as default with optional Atkinson/OpenDyslexic; user guide and per-machine guides in their style | P3 |
| Distro | Store/printing | Own store only if the distro's curation requires it, as a separate package with its own license, never inside the shell; printing as a spike on the host's dialog | P3 |
| Distro | Flavors | musl/apk after glibc is proven (already the plan in the spec); packaging by host distros (`cros-packaging`) growing with real demand | P3 |

## What we deliberately do not take from KibaOS

To close this without ambiguity, here is what this document recommends **not**
taking, even when the nearby idea is good. The Lumen browser cut, with its inert
delegates as a product substitute. Our own Wayland server without input, dmabuf or
text-input while the full exo exists. The production Weston + X11 session (the
error screen and safe mode, yes; a permanent host, no). The voice assistant and
its local models. The adaptive AT-SPI daemon and any telemetry (§12). The
prebuilt browser chosen by the product, and its mime default. Code under the GPL-3
top level (the installer, CI, and the session and recovery scripts are read as
design and reimplemented under BSD). And a distro image tied to a single base:
our distro, when it is born, will be born on the desktop that has already proven
it can live on any host.

**Summary.** KibaOS proves that Ash can be packaged as an installable product. It
also teaches the journal, the snapshot, an honest greeter and a testable installer,
and it does so better than most. Cros already proves the opposite on the
substrate: a complete Ash, direct DRM, native apps, a Linux account, and any init.
Putting the two proofs together is the plan. Use our substrate, reimplement their
product craft under BSD, and keep the rulings intact. That is the full desktop in
this spec, and then the distro. "Better than KibaOS" is not marketing in this plan.
It means exo, WebUI and direct DRM where they pay for Weston and an immature Wayland
server, plus installer, rollback and greeter where they have already paid the price
of learning.
