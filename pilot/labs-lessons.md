# Lessons from the prior art: pilot Bluebird

For each problem found on the Bluebird: what the prior art in `Labs/` had
already solved (with `arquivo:linha`), what Cros did (commit, patch or ruling),
the gap or risk that remains, and what to do next. Verification on the
device is always the acceptance criterion. A test box proves the mechanism,
not the hardware.

Prior art sources: `Labs/aurade/` (the source project, with `patches/` and
`docs/`), `Labs/neo-lacros/` (64 repos: `aur-*` AUR packages and `cros-*`
sources), and `Labs/kibaos/` and `Labs/kibaos-lumen/` (KibaOS/Lumen). Cros
sources: `Repos/cros-shell`, `Repos/cros-helpers`, `Repos/cros-session`,
`Repos/cros-packaging`. Reports are in
`.superpowers/sdd/2026-12-17-cros-ash-chimera/reports/`, and rulings are in
`.../progress.md`. The condensed spec is in `specs/bluebird-pilot.md`.

Neutrality (applies to every recommendation): Cros does not choose, does not
recommend and does not ship a browser. Where a browser is needed, the default
is the distribution's, through `xdg-open`/`xdg-settings`/`mimeapps`. The
package manager, init and login stack are those of the host distribution.

## Cross-cutting cause: the dead runtime test

**Prior art.** The source project gates generic Linux adaptations on
`!IsRunningOnChromeOS()`. Examples are the Terminal
(`Labs/aurade/patches/0012-terminal-native-exec.patch:1132`,
`allow_new_privs = !IsRunningOnChromeOS() || desenv`) and the local accounts
mode (`Labs/aurade/patches/0013-files-local-linux-volumes.patch:87-91`,
where `IsAuraDeLocalAccountMode` requires `!IsRunningOnChromeOS()` **and**
the session switch). The neo-lacros base does the opposite. It forces the
test to true, always
(`Labs/neo-lacros/aur-chromium-ash-de/patches/0014-ash-standalone-always-chromeos-runtime.patch:6,14`).
Put together, the two designs cancel each other out. Every inherited
`!IsRunningOnChromeOS()` condition becomes false, permanently. Neither design
is a defect on its own. The defect is in the hybrid composition that Cros
adopted.

**Cros.** Round 2 re-ported each gate to the session switch
`--cros-enable-local-accounts` (see the report `bluebird-r2.md`, "Cross-cutting
root cause"). This covered patches `cros/0020`–`cros/0022`, `cros/0026`, and
the session and language. Fixing `Meus arquivos` (`_5`) exposed a second layer of
the same error. `base::GetHomeDir()` also short-circuits to `/` under the dead
test (report `fix-myfiles.md` §3, with a trace showing the mount was rejected
for overlap).

**Gap/risk.** The gate stays dead for any new code that copies the
`!IsRunningOnChromeOS()` idiom from the inherited patches. Sibling gates have
not been re-ported yet. Report `_5` (§7) lists the whole block of desktop
services in `main_parts`, behind another dead gate. Re-enabling it without a
design would collide with portal ownership. The audit of remaining
`NotFatalUntil` checks with an invalid premise is also pending
(`fix-myfiles.md` §11).

**Recommendation.** Forbid the dead idiom in new code. Generic Linux
adaptation is conditioned on the local-accounts session switch, with a
comment that cites the patch and the pilot item. Before any round of fixes,
sweep the series for `IsRunningOnChromeOS` and classify each use. Keep it if
it is the source system's runtime behavior, which makes sense. Re-port it if
it is a Linux adaptation. Treat the desktop services block as its own project,
with a portal ownership design: `cros` on one side, the Ash host on the other.
Never handle it as a gate swap.

**Device verification.** For each item below whose fix changes a gate, the
behavior shows up without restarting a service by hand, and the session log
no longer shows the old error (`grep` in `ash.log`).

---

## 1. GPU: GBM library embedded without drivers

**Prior art.** The source project already used the system GBM.
`Labs/aurade/build-chromeos-ash.sh:183` sets `use_system_minigbm = true`, with
`target_os = "chromeos"` at `:171` and `is_chromeos_device = false` at `:177`.
KibaOS inherited the same line (`Labs/kibaos/build-chromeos-ash.sh:164`). The
neo-lacros base **does not** set the option
(`Labs/neo-lacros/aur-chromium-ash-de/PKGBUILD:362-378`, an args list without
`use_system_minigbm`). In 160, the embedded default existed for the source
system's path, which ships its own library with backends. With
`target_os="chromeos"`, `is_linux` is false, so the default falls back to the
embedded library, which has no backend at all. That was the Bluebird's crash
loop (`Couldn't create Gbm Device`, report `fix-gbm.md`).

**Cros.** `cros-shell@af65dcf` sets `use_system_minigbm = true` in both args
files (`build/args.common.gn:35`, `build/args.release.gn:49`, with the reason
commented at `:29-32` and `:42-45`). Package `_2` has an explicit dependency on
the system library (`cros-packaging@33aee2b`). Test box proof: `NEEDED libgbm.so.1`, no embedded `libminigbm`, smoke test 7/7 (`fix-gbm.md`).

**Gap/risk.** Low. The residual risk is architectural. Any new GN arg that
depends on `is_linux` can repeat the wrong-default trap under
`target_os="chromeos"`. The Nix dev build does not catch it, because it uses
the Nix libraries. Only the release build with its sysroot catches it.

**Recommendation.** Keep the rule: any system library that has an embedded
alternative comes from the system. Guard it in the release script with a
presence assert in the sysroot, as is already done for libseat and libinput in
`build/build-release.sh:212-241`.

**Device verification.** Restart without a GPU crash loop in `ash.log`.
`chrome --version` runs. The session draws with acceleration, and does not fall
back to software for no reason.

## 2. Touchpad: converter, 3/4-finger gestures

**Prior art.** Three paths, none ready for Cros:

- *Gesture daemon of the source system:* a neo package
  (`Labs/neo-lacros/cros-gestures-linux/main.cc:18`, includes
  `gestures/gestures.h`; service in `cros-gestures-linux.service:7`). It is a
  separate daemon on raw evdev. The Cros spec chose libinput, not this daemon.
- *Host with an intermediate compositor:* in the source project, the host
  compositor owns libinput, and Ash never consumes the touchpad directly
  (`Labs/aurade/patches/0031-input-display-wayland-lifecycle.patch:210`, `:658`,
  "Weston owns libinput"). This design goes away when Ash is the compositor
  (neo-lacros base, direct DRM).
- *Built-in converter with libinput:* it exists upstream, but it is off by
  default (`use_libinput` defaults to false). Neither project in `Labs/` turns
  it on in the args we examined.

**Cros.** `_3`: `use_libinput = true` (`cros-shell@ddc6bd6`;
`build/args.common.gn:43`, `args.release.gn:50`). Build patch `cros/0019`
changes raw pointers to `raw_ptr`. The session turns on the
`LibinputHandleTouchpad` flag by default (`cros-session@9836510`). Proven in
the test box: pointer movement, tap to click, and two-finger scroll (report
`fix-touchpad.md`). **3/4-finger gestures do not work.** The libinput converter
only handles motion, buttons and axes. Swipe and pinch gesture events fall to
`default`, and scrolling always reports a finger count of 2. The shell's
consumer requires 3 or 4 (`fix-touchpad.md`, section "Gestos Ash 3/4 dedos").

**Gap/risk.** Medium. Gestures are expected shell behavior: 3-finger overview,
4-finger workspace switching. Users will notice. The source's gesture daemon
does not solve this without bringing back a second owner of the evdev device,
which would fight libinput.

**Recommendation.** Extend the shell's own libinput converter. Handle swipe
(begin, update, end) by reading the finger count, and dispatch scrolling for
3 and 4 fingers. Mirror the built-in gesture path, including the "lift" that
becomes a fling. Dispatch pinch through the pinch event the dispatcher already
has. No new daemon.

**Device verification.** Touch, two-finger scroll, tap. Three fingers open and
close the overview. Four fingers switch workspace. Pinch has an effect where
the shell consumes it.

## 3. Mouse wheel

**Prior art.** None of the projects in `Labs/` handles the wheel in the reserve
converter. In both sets, a mouse on a generic Linux machine either goes through
the host's libinput (source), or is never exercised (neo-lacros has no wheel
patch). The upstream built-in gesture path already turns the wheel into a
scroll event, but only in the libinput touchpad code, not in the simple evdev
converter that serves mice.

**Cros.** Round 2: patch `cros/0023` (`cros-shell@cda42b6`) converts
`REL_WHEEL`/`REL_HWHEEL` with high resolution into a mouse scroll event in the
reserve converter. One notch of 120 units equals 53 px. Horizontal is negated,
following the libinput/Wayland convention. It compiles. There is no C++ test.
It is in the same position as items 6 and 7 of round 2, because the suite does
not compile in this environment. Verification happens on the device (report
`bluebird-r2.md` item 5).

**Gap/risk.** Low to medium. High-resolution wheels and tilt wheels can double
or invert if the sign convention differs from the rest of the shell. Without an
automated test, a regression goes unnoticed.

**Recommendation.** Keep `cros/0023` as it is. In the next units pass, port a
minimal converter test into the suite if the environment can compile it.
Otherwise, record the manual script as the contract: notch, high resolution,
tilt.

**Device verification.** The wheel scrolls pages and files one notch at a time.
Tilt scrolls horizontally in the right direction. A smooth (hi-res) wheel does
not scroll twice as far.

## 4. Battery: indicator and `org.chromium.PowerManager`

**Prior art.** Three levels, from most honest to most fake:

- *Source project (real, without the shell's interface):* a daemon that reads
  generic sysfs and exposes its own `org.<origem>.Power`
  (`Labs/aurade/aurade-power/aurade-powerd:77-79` for the lid via ACPI,
  `:253-270` for `PreparingForSleep`; sysfs listener in
  `Labs/aurade/patches/0024-power-linux-host.patch:485-488`). It does not serve
  the interface that Ash's tray consumes. That is why patch 0024 routes actions
  through a helper of its own, and falls back to the init
  (`:44-59`, `/usr/bin/systemctl`).
- *neo-lacros shim (dishonest):* it reads a **fixed** battery at `BAT0` and a
  **fixed** brightness at `intel_backlight`. It always answers volume 50 and
  mounts nothing
  (`Labs/neo-lacros/cros-dbus-shims/cros-dbus-shimd.cpp:131,135,142,144`;
  `SetScreenBrightness` is a no-op at `:151-154`). Its power actions call the
  init through `popen` at `:169-175`, which silently breaks under runit and
  dinit. The source system's real daemon exists in the set
  (`Labs/neo-lacros/aur-cros-power-manager/cros-powerd.service:8`), but it
  drags along the whole library chain of the source system.
- *Conclusion of the comparative analysis* (`reports/analysis-ember.md` §2.4):
  port the source project's sysfs daemon, with a pluggable action layer per
  init through `login1`. Do not reuse the fixed readings from the shim.

**Cros.** T5 ported the generic daemon (`org.cros.Power`, sysfs plus UPower
when present, inhibitor through `login1`; `cros-helpers@faafc7d`). It removed
the dishonest shims, with the justification recorded in the ledger. Round 2
closed the missing interface. `cros-helpers@9ec9405` makes the same daemon also
serve `org.chromium.PowerManager`. It provides power-source properties encoded
in proto from sysfs, brightness up and down, suspend/restart/shutdown through
`logind`, `SuspendImminent`/`SuspendDone` signals, the lid via ACPI, and a
nominal thermal state. The bus policy composes the same daemon, with no new
unit. Test box proof: a 149-byte proto, a real battery at 77%, and 10 new
tests (report `bluebird-r2.md` item 1).

**Gap/risk.** Low for the indicator. Medium for the suspend cycle. The source's
sleep hook is systemd-based (`Labs/aurade/aurade-power/aurade-power-sleep:2`,
"systemd invokes this as root"). On Cros, the runit/dinit hook "has no default
directory; only the script ships" (report `t5-helpers.md`, gaps). Waking up
without a redesign, or waking up unlocked, is the classic defect of this class
(see §19).

**Recommendation.** Keep one daemon with two names. Do not revive the
fixed-path battery shim. Complete the sleep cycle: confirm on the device that
suspend then resume comes back locked and redrawn. If the init hook does not
fire, record the equivalent, documented per init. Do not depend on a directory
that only one init has.

**Device verification.** Icon and percentage in the tray. Keys and the
brightness slider move the panel. Closing the lid suspends (or does what is
configured). The power menu suspends and resumes locked.

## 5. Volume: slider and meter (PipeWire client, not CRAS)

**Prior art.** The source project has the only real audio integration of the
three sets. It is an embedded PipeWire client that implements the interface the
shell consumes. It is registered in
`Labs/aurade/patches/0023-audio-pipewire-settings.patch:934-948`, and it
initializes by preferring the PipeWire client over the fake substitute. The
client core is at `:2008-2027`. The source also adds fine-tuning of the volume
bubble and short device names (`0132`, `0135`, `0137` in the same folder). A
session helper guarantees the stack (`Labs/aurade/aurade/aurade-audio:10-27`,
commands `ensure/status/set-*/mute-*`; the init-then-spawn cascade is at
`:52-73`). The neo-lacros audio shim is dishonest. It captures `wpctl status`
**once**, and always returns 50 for volume
(`Labs/neo-lacros/cros-dbus-shims/cros-dbus-shimd.cpp:76,82-85`).

**Cros.** The patches `0023/0132/0135/0137` are in the series. But the
initialization that preferred the PipeWire client sat behind two dead gates:
substitute-only, plus a forced runtime test. The shell fell back to the fake
client, with no slider. Round 2: patch `cros/0020` (`cros-shell@3bfd88b`)
prefers the PipeWire client under the local-accounts switch. `cros-session@170967c`
runs `cros-audio ensure` before starting the shell. That helper was ported in
`cros-helpers@3f19dae`, and nothing called it before. Proof: it compiles in
release, and session TDD passes 40/40 (`bluebird-r2.md` item 2).

**Gap/risk.** Medium-low. The audio helper tries a cascade of inits: user
sysd, presumed user dinit, user runit, then direct spawn. On an init outside
the pilot, the silent fallback to direct spawn can leave two WirePlumbers or
none. The slider exists only if the distribution's stack is installed. Declare
PipeWire and WirePlumber as a session dependency (they are already in the
minimal spec, `install/minimal-system.md` §1), not as a silent optional.

**Recommendation.** Keep the embedded client, pointed at the distribution's
stack. Never use the shim with fixed values. The session guarantees the stack
**before** the shell, because order matters: a shell started with no audio
server comes up with the fake client. If the stack does not come up, the tray
must say "no audio" and must not show a misleading slider. This is behavior to
check, not to invent now.

**Device verification.** The slider and meter in quick settings move the real
volume. Settings → Audio lists real devices (speaker, headphones, microphone).
Plugging or unplugging headphones switches the output.

## 6. `sudo` in Terminal (`NO_NEW_PRIVS`)

**Prior art.** The source project solves exactly this in its native Terminal.
The local shell is a real Linux shell, so it needs normal privilege semantics
for `sudo` and `pkexec` to work
(`Labs/aurade/patches/0012-terminal-native-exec.patch:1124-1134`). The same
project's screen lock uses the same release on the unlock path
(`0130-...patch:375`, `allow_new_privs = true`).

**Cros.** The patch is in the series, but the condition `!IsRunningOnChromeOS()`
was dead (see the cross-cutting cause). The Terminal inherited `NO_NEW_PRIVS`,
and `sudo` died with no useful error. Round 2: patch `cros/0021`
(`cros-shell@7dd25e5`) releases it under the local-accounts switch.

**Gap/risk.** Low. The security rule still applies to processes that are not
the user's shell. The release is only for the Terminal process in a local
account.

**Recommendation.** Keep the release limited to the shell launch in a local
account. Do not generalize it to other shell launches.

**Device verification.** In the Cros Terminal, `sudo true` works.
`grep NoNewPrivs /proc/$$/status` in the shell shows `0`.

## 7. Files: `$HOME`, XDG directories, screenshots, crash loops and writing

This item groups four defects that the author saw in sequence, plus a fifth
that is still being fixed. Separating them matters, because they have different
causes.

### 7a. `Meus arquivos` = `$HOME`, downloads and screenshots in the real directories

**Prior art.** The source project solves the first part. `GetMyFilesFolderForProfile`
returns `$HOME` in a local account (`Labs/aurade/patches/0013-files-local-linux-volumes.patch:96-109`,
the lines of the patch file; "Return $HOME/Downloads as MyFiles folder" is the
older fallback just below, at `:109`). It registers the user's folders as
local root volumes (`:227`, `Pictures` among them). It exempts those volumes
from the ban on overlapping mounts (`:329-333`, the "HACK" comment). The later
redesign of Files (`0077`–`0089`, same folder) replaces the whole window with
an app that reads and writes through a local service on loopback
(`0089:10-14,36-41` in the patch, already renamed to the Cros service).

**Cros.** Round 2 (`c82e5ee`, patch `cros/0022` + `cros-session@06199a0`):
`Meus arquivos` = `$HOME`, with the gate re-ported to the session switch. Downloads
go to the real XDG directory. Screenshots go to `Pictures/Screenshots`, which
the session creates in advance. The listing was the origin of the next defect.

### 7b. `volume_manager` CHECK loop when mounting downloads

**Cause (proven, report `fix-myfiles.md` §3).** With the runtime test forced,
`GetHomeDir()` returns `/`. The "My files" mount registered `/`. That overlaps
the system mounts (`/media/archive`, `/media/removable`) and tripped the CHECK
at `volume_manager.cc:1703`. The source project never breaks here, because it
does not force the test. Its real `GetHomeDir()` returns `$HOME`, and its
mounts live under a temporary directory with no overlap (`fix-myfiles.md` §3).
The initial hypothesis, "a profile inside `$HOME` overlaps," was falsified by
reproducing it in both layouts.

**Cros (`_5`).** `cros/0022` was amended (`cros-shell@93e5419`). The
short-circuit to `/` is ignored when the local-accounts switch is present.
`MountDownloadsVolume` degrades to the profile's local `Meus arquivos`, with a
`LOG(ERROR)`, instead of crashing. Proof: an active session for 60–90 seconds
in the test box, with the degradation path exercised under `HOME=/`, and zero
volume FATALs (`fix-myfiles.md` §7).

### 7c. `string_ordinal` CHECK on the pins (masked by 7b)

**Cause (proven in §4 of the same report).** Removing the built-in browser pin
(item 10) broke the precondition of a helper that anchors pins "after the
built-in browser." With no such pin and no other pin (a new profile), the anchor
ordinal is invalid, and every operation triggers a CHECK. It existed before
round 2 in a masked form. Once 7b was fixed, it appeared on the first login.

**Cros (`_5`).** `cros/0026` was amended in the same commit. It anchors before
the first pinned app when the built-in browser is not pinned. Upstream behavior,
with the pin present, is unchanged. An audit of the sibling checks is recorded
in the report. One sibling CHECK stays unreachable in a local account. The M162
one was kept, but only outside Cros.

**Gap/risk (7a–7c).** Medium. The class "a CHECK whose premise round 2
invalidated" may have more members. The report leaves the audit of the
remaining `NotFatalUntil` checks as an explicit open item.

### 7d. Create, copy and paste do not work on the device (round 3, being fixed)

**Prior art.** The source project has two halves that must work together. (i)
The local-volume patches on top of the built-in manager (`0013`, plus
`0039`–`0089`, `0114/0115`, `0154/0155`, `0159`; the Cros series inherited
almost all of them). (ii) **The session starts the local files service** before
the shell, and stops it with the session
(`Labs/aurade/chromiumos-ash/chromiumos-ash-session-child.sh:247-270`: a service
on loopback at the package's prefixed port, through the user manager when there
is one, with a direct launch as fallback. "One session owns it from both ends").
Without (ii), half (i), which talks to the service, has nobody to talk to.

**Cros.** The series includes (i), including the redesign that becomes the
window (`0088`) and the CSP permission for the loopback service (`0089`, already
renamed to the Cros service name). But **no Cros repository ships or starts this
service**. A search for `crosfs`, `auradefs` or a loopback port in
`cros-session`, `cros-helpers` and the package template comes back empty. The
source starts the daemon in the child session (`:261-270`). The `$HOME` listing
was proven in the test box on `_5` (screenshot inspected, `fix-myfiles.md` §7).
But create, copy and paste have **not** been proven, either in the test box or
on the device. The report also records, as a deliberate out-of-scope deviation,
that the desktop services block (`ShowFolders` and so on) stays behind a dead
gate. See the cross-cutting cause. Its portal ownership collision still needs a
design.

**Gap/risk.** **High and current (P0).** This is the defect the author hits
today when using the machine. Round 3's working hypothesis (the file service
not starting, a read-only mount, or a resource gate) is in the brief
`bluebird-r3.md` item C. It was not confirmed in this analysis, and it should
not be treated as a closed cause.

**Recommendation.** Close the missing half in the narrowest design possible.
Either start the local file service in the session, as the prior art does:
before the shell, owned by the session, on a fixed package port, with a direct
launch as fallback. **Or**, if the embedded volume path is what answers the
window, prove why writing is refused, and fix the permission or gate at the
source. Decide with evidence from round 3, not by analogy. In either case,
creating a folder or file, copying, pasting, cutting, renaming, deleting and
dragging between windows become an acceptance script in the test box,
**before** the device. That includes the personal test folder. A directory
listing alone does not pass the item.

**Device verification.** In `~/Documents` (the test folder): create a folder
and a file, copy and paste, cut, rename, delete, and drag to another window.
Open a file with the distribution's default app. A download lands in
`~/Downloads`. A screenshot lands in `~/Pictures/Screenshots`.

## 8. Keyboard: top row, search key and the system XKB layout

**Prior art.** Three separate pieces in the source project.

- *Desktop keyboard shortcuts:* the source patch swaps the top search/launcher
  key for Super. `Super` opens the app list, and `Super+Shift` toggles the
  overview. It also removes the bare binding of the media launch key, which
  Cros had to restore (`Labs/aurade/patches/0006-desktop-accelerators.patch:9-14`).
- *Top row as function keys or as media keys:* an override through an
  environment variable, plus per-device classification
  (`Labs/aurade/patches/0031-input-display-wayland-lifecycle.patch:520,540-551,600-618`).
  It also has the converter for the host session's `weston.ini`
  (`:137-210`). That last part does not apply to Cros, where the shell is the
  compositor.
- *Console layout for the graphical session:* the source greeter reads
  `XKBLAYOUT`, `XKBVARIANT`, the model and the options from
  `/etc/vconsole.conf`. It writes the keyboard section of the host, with a US
  fallback when there is nothing to read
  (`Labs/aurade/aurade-greeter/aurade-greeter-session:90-121`, especially
  `:100-113` and the fallback at `:119`). The installer writes the same lines
  (`Labs/aurade/aurade-boot/README.md:50`).

**Cros.** Round 2. The internal classification (`i8042`) already handled the
top row on the Bluebird, except for the removed binding. That binding was
restored bare, as the overview (patch `cros/0025`, `cros-shell@d363598`). The
session (`cros-session@4dc43a8`) resolves the layout through the cascade
`CROS_XKB_*` > `XKB_DEFAULT_*` > vconsole > `rc.conf` > localectl > language
(`bin/cros-session:235-447`, vconsole conversion at `:247-248`). It exports
`XKB_DEFAULT_*` to native apps. It seeds the matching input method only the
first time, without overriding the user's choice. Proof: 5 new session tests,
suite at 40/40 (`bluebird-r2.md` item 6). The multi-layout variant
`layout1,layout2` is exported to apps but does not seed an input method.
Switching layouts is up to the user, by design.

**Gap/risk.** Low to medium. A keyboard with a different physical top row
(an external one with no media row, or function keys locked in hardware)
depends on the internal classification and the override. The source's
environment override was not ported, only the session's layout cascade. An
external keyboard is the case to exercise.

**Recommendation.** Keep the **system** layout as the source. The session reads
vconsole or the environment, and never embeds a layout of its own. If an
external keyboard shows the wrong top row, port the source's environment
override as a documented `CROS_*` variable, not as a new behavior patch.

**Device verification.** The whole top row works: back, reload, fullscreen,
overview, brightness, volume, capture. The search/supervisor key opens the
launcher. With layout `br-abnt2` in vconsole, `ç ^ ~` and dead keys type
correctly in the graphical environment, in Terminal and in the apps. The input
method selector shows `xkb:br::por`, or the system's equivalent.

## 9. Language: follow the system, and restart without killing the session

**Prior art.** In the source project, language is a **session** problem, not a
patch problem. The source's launch path reads `locale.conf` in the shell that
starts each app (`Labs/aurade/patches/0098-...:664-672`, which removed the
`LANG=C.UTF-8` prefix that opened everything in English). The welcome screen has
its own language screens (`0095`, `patches/`). In the prior art examined,
nobody derives the shell interface language from `LC_ALL` or `LANG`, and nobody
restarts the session from inside. In the source design, a restart means tearing
the session down and bringing it back up through the child session, with a
crash-loop guard (§13).

**Cros.** Round 2 had two halves that work together (`cros-session@6191bb4` +
`cros-helpers@c37c3d3`).

- *Language:* `bin/cros-shell:99-201` derives the label from the environment
  (`LC_ALL` > `LC_MESSAGES` > `LANG`; `CROS_LANG` forces it). It passes `--lang`
  and seeds `intl.app_locale` on first use. A choice made in the interface wins.
  A preference that differs from the seed means no `--lang`. Changing the system
  language re-seeds while the preference is still the seed.
- *Restart:* the session shim now terminates its caller (`SIGTERM`, then
  `SIGABRT` after 3 s), as the real manager does. Before this, nobody owned the
  lifecycle of the shell process. So "restart" from the interface relaunched
  nothing, and the session died dirty. The session loop relaunches, with a test
  that locks in the relaunch.

**Gap/risk.** Medium-low. An existing profile whose interface language choice
matches the old seed can be re-seeded over when the system language changes.
That is acceptable by design: preference equal to seed means nobody has chosen
yet. But it is the kind of surprise that comes back as a defect. The welcome
contract was narrowed on purpose. Language seeding writes a `Local State` that
holds only the language. The welcome screen, when it runs, wins through the
marker logic (`bluebird-r2.md`, notes).

**Recommendation.** Keep the two halves together. The language is derived from
the system, and the user's choice is untouchable. Restart is always owned by the
lifecycle owner: the shim terminates, and the session relaunches. Do not
introduce a second restart mechanism, such as a new signal or a relaunch inside
the shell.

**Device verification.** Change the system language and restart: the interface
follows. Change it in the interface and restart: the session comes back working,
with no manual recovery. The interface choice survives reboots and is not
overwritten by a later system change.

## 10. Built-in store, built-in browser and neutrality

**Prior art.** None of the three sets solves "do not ship a browser." The source
project keeps its own web integration (`Labs/aurade/patches/0017-google-web-integration.patch`:
web apps and the account in the interface). The Cros series keeps that patch only
as a login complement, without browser delivery. The neo-lacros base assumes the
full binary as a product. The KibaOS/Lumen cut goes in the opposite direction to
Cros. It removes the whole web interface from the shell (`Labs/kibaos/patches/STATUS`
documents the losses), and it ships a prebuilt external browser from a third party.
The Cros spec rejects that, because it requires everything from source. In
other words, Cros's neutrality is its own product decision, not an inheritance.

**Cros.** The author's ruling (18/12, refined 19/12): no browser delivery (no
codecs, and it is bad), no built-in store, no store-style discovery. Links open
in the distribution's default. Round 2 (`cros-shell@84c0fb4`, patch `cros/0026`;
`cros-session@399c6a2`, `56b067d`) set the default pins to files, terminal and
settings only. The migration unpins the store and the built-in browser from
existing profiles, and it does not re-pin them. The discovery block is disabled.
The launcher hides all three. `http(s)` opens are routed outside (`xdg-open`),
while `file://` stays in the engine. The Cros browser launcher is removed from
the session. The store's settings lines were already conditioned on the presence
of the Android subsystem, which Cros does not enable. Proof: it compiles in
release, and `_4` installs without its own launcher (`bluebird-r2.md` item 8).
The 7c defect (the pin ordinal) came out of this round and was closed in `_5`.

**Gap/risk.** Low, with one audit residue. Every path that assumes "built-in
browser pinned" is a premise to hunt down. That was 7c. Also still open is the
recorded decision not to open links through the Ash desktop services block,
because of the portal ownership collision (§7d and the cross-cutting cause). The
current route is the session, via `cros-open-url`.

**Recommendation.** Neutrality by construction. No icon, pin, menu entry or
settings screen offers a browser. Every link or file opening goes through the
distribution's default resolution (`xdg-open`, `xdg-settings`, `mimeapps.list`),
and fails loudly when no default exists. In patch review, assume that "built-in
browser pinned" is an invalid premise in a local account.

**Device verification.** The shelf and launcher have no built-in browser, no
store, and no store-style discovery. This includes the profile created before
`_4`. Clicking an `http(s)` link opens the distribution's default. No launcher
for the product's own browser exists in the system.

## 11. Account: display name × internal id `@local.cros` (open)

**Prior art.** The source project fixes the id as the profile key, and it
accepts the consequence. A local account is `usuario@local.<origem>`, with an
offline flow (`Labs/aurade/patches/0001-local-accounts-core.patch:40,132,184,272`;
the domain constant is repeated at each point of use; document at
`Labs/aurade/docs/local-accounts.md:16`). The given name may not exist. A late
patch from the source handles exactly that case. An empty title in settings falls
back to the display name, and then to the id itself
(`Labs/aurade/patches/0141-an-account-without-a-given-name-keeps-its-title.patch:14-26`,
in the hunks). In other words, the source protected the **surface**: the title is
never empty or broken. It did not change the format of the id.

**Cros.** Decisions came in three acts (`progress.md`, 18/12). (1) Backlog: the
display name is never the id, and the internal id is kept. (2) The next ruling
adopted id = user@hostname, recorded at first login. **The author revoked it in
sequence.** The format stays **open**: hostname, a choice in the welcome, or a
stable hash independent of the hostname. It will be decided in brainstorming. The
MVP keeps the internal `usuario@local.cros`. (3) Round 2 implements only the
closed part: the display name comes from the system (patch `cros/0027`,
`cros-shell@52700f3`). It fills the display name from GECOS, and then from the
login, for accounts with no persisted name. In memory, a GECOS edit shows up at
the next login. The id is untouched.

**Gap/risk.** Medium. This is the only open identity decision, and it is
irreversible once real profiles exist. Changing the id format changes the profile
folder. The cost of waiting is low while the pilot has one user. The cost of
guessing is recreating the profile.

**Recommendation.** Do not decide by accident in a patch. Keep the current
internal id and the system display name until the recorded decision session. The
criteria for that session: changing the hostname must not change the profile.
Deleting the local state file must not change the identity. The display name
keeps coming from the system's account record, never from the id.

**Device verification.** Login pods, the locked screen, the user card in quick
settings, and Settings → Accounts all show the full name or the login, never the
internal id. Changing the hostname and rebooting keeps the same profile and the
same files.

## 12. Welcome only on first boot

**Prior art.** The source has a complete local account flow and an initial setup
with no external services. That covers the `0002` local account screens,
`0093`–`0095` (removing third-party screens and prompts), and `0097` ("shows this
machine"). It checks completion through the `OobeComplete` preference
(`Labs/aurade/patches/0002-local-account-oobe.patch:499`, `IsOobeCompleted`). The
source design assumes a session under a graphical login manager, where the login
or welcome screen decides.

**Cros.** The pilot has no login manager (§13). The direct session signals "user
already logged in" without the manager flag. The session seeds completion
idempotently: a marker, `OobeComplete=true`, the logged-in user and
`profile_requires_policy=false`, merged without removing keys
(`bin/cros-session:121-205,447-459`). Only `CROS_FIRST_BOOT=1` shows the full
flow. The contract was adjusted in round 2. Language seeding can create a
`Local State` with only the language. "Creates no state" became "does not seed
welcome completion." The policy back-and-forth (a guard that dropped direct
login) was closed in a test-box run of the Void e2e (`cf715e2`, report
`void-e2e.md` §3.2). It is the same class as item 17.

**Gap/risk.** Low on the pilot, which is one machine with the system already
installed. Medium once a first-install image exists. The `CROS_FIRST_BOOT=1` path
is exercised only by session tests, not on the device with the Task 11 login
manager (§13).

**Recommendation.** Keep the single explicit switch, `CROS_FIRST_BOOT`, and seed
completion only on the installed path. Once Task 11 delivers the graphical login,
the first real boot must go through the full flow once, on the device, before the
item is declared closed for new images.

**Device verification.** On an installed system, a restart goes straight into the
session, with no welcome. `CROS_FIRST_BOOT=1 cros-session` in a test session
brings up the full flow. When that finishes, later boots go straight in again.

## 13. `Ctrl+C` on the TTY kills the session; the permanent login (Task 11)

**Prior art.** In the two sets with a full session, what starts and supervises
the graphical session is a login manager, or a host compositor that is its child.
It is never a TTY shell in the foreground.

- *Source:* a session under the login manager starts the host compositor, which
  launches the child session as its client
  (`Labs/aurade/chromiumos-ash/chromiumos-ash-session.sh:187-192`:
  `exec dbus-run-session -- weston … -- sessão-filho`). It has a rendering
  preflight at `:17-90`, a refusal with a session error screen at `:45-51`, and
  exit code 78. The child session supervises with a restart loop, a crash-loop
  guard, a rotating log that preserves the previous session, and an honest refusal
  when another compositor already holds the socket
  (`Labs/aurade/chromiumos-ash/chromiumos-ash-session-child.sh:284-360`, especially
  the refusal at `:320-360`). Signals go to cleanup (`trap cleanup EXIT INT TERM`
  at `:219`). They never kill the session through the user's keyboard.
- *Source greeter:* a dedicated package on `greetd`. A text greeter is **kept on
  purpose** as the emergency path when the graphical one does not come up
  (`Labs/aurade/aurade-greeter/PKGBUILD:12,21-25`; the greeter session publishes the
  vconsole layout from §8). The local accounts document requires its own security
  review before beta. It forbids passwords in argv, environment or log
  (`Labs/aurade/docs/local-accounts.md:41-55`).
- *neo-lacros:* a session under the init's user target, with environment
  activation through the bus (`Labs/neo-lacros/cros-session/ash-session:127-145`).
  It also has no controlling TTY.

**Cros.** The pilot accepts the provisional arrangement with its eyes open
(rulings of 18/12 in `progress.md`): login on the TTY plus `cros-session`,
explicitly without autostart per shell profile, and exit only through the menu.
The defect is known and named. The session runs in the foreground in the terminal,
so `Ctrl+C` delivers the signal to the whole process group and kills the graphical
session. The permanent fix is Task 11. It means a session under a graphical login
manager via `greetd`, **without systemd** (the pilot runs runit), with no
controlling TTY. The session runs in a new session and group, ignores `SIGINT`,
and uses the distribution's init user services when they are available. The
skeleton already exists in Cros. There is a `Cros` entry in `wayland-sessions/`
for any login manager to pick (`cros-session/data/wayland-sessions/cros.desktop`),
session services per init, and a user-switching verb restricted to the existing
greeter (`cros-helpers`, `cros-session-control`). Today no package provides the
greeter, so the verb returns an honest error (report `t5-helpers.md`).

**Gap/risk.** **High for daily use, low for the assisted pilot.** A reflexive
`Ctrl+C` on the TTY, or a SIGHUP when the terminal closes, kills the session
without saving anything. This is the item where spending zero effort on stopgaps
is the right decision. Any patch to the TTY loop, such as ignoring the signal or
relaunching from the shell, becomes dead code once the login manager arrives. It
could also hide the real defect.

**Recommendation.** Do not patch the TTY. Delivery order for Task 11:

1. `greetd` as the pilot's login manager, with the graphical greeter of its own
   and the text emergency greeter kept as an entry path (the lesson from the prior
   art above).
2. The session started by it, in a new session, with no controlling TTY, ignoring
   `SIGINT`.
3. Exit only through the menu or the manager.

Authentication goes only through the PAM of §16. Passwords never go in argv or the
environment. Keep `cros-session` on the TTY as a documented recovery path, not as
the main path.

**Device verification.** Boot lands on the graphical greeter. A wrong password
does not get in, and does not leak into the log. Login starts the session.
`Ctrl+C` in the recovery TTY does not kill the graphical session. Removing the
graphical greeter package still lets you in through the text one. Exiting through
the menu returns to the greeter.

## 14. Native apps: environment, X11 bridge, launcher and Flatpak

**Prior art.** The two sets agree on the design and differ on the mechanism.

- *App publisher:* the neo-lacros base creates its own publisher from XDG
  `.desktop` files. It reads `XDG_DATA_DIRS`, plus the user's home, at run time
  (`Labs/neo-lacros/aur-chromium-ash-de/patches/0007-ash-xdg-desktop-app-publisher-and-shelf.patch:138-160`;
  root collection in `GetDesktopRoots`). The source reuses the publisher of the
  Linux apps subsystem, and fixes about 15 edge cases on top of it: focus on
  open, shelf item, usable size, XPM icons, desktop cursor, and appearing or
  disappearing when the package changes (analysis in `reports/analysis-ember.md`
  §2.8). The new publisher does **not** bring those fixes by itself.
- *Launch environment:* the source injects the whole environment into each app.
  That covers `WAYLAND_DISPLAY` for the window server socket, the toolkit's
  graphics backend, `MOZ_ENABLE_WAYLAND=1`, and the XDG session
  (`Labs/aurade/patches/0021-linux-apps-integration.patch:540-580`). Then it fixes
  the two classic errors. It does not prefix the language, and it does not force
  software rendering (`0098-...:646-672`). When the X11 bridge exists, it hands
  the app the bridge's `DISPLAY` (`0098-...:649-660`, through a session variable).
  With no display, the source **tells the user** instead of letting the app exit
  silently (`:674-687`, a "no display" toast).
- *X11 bridge:* in the source, the child session picks the display number once
  (`session-child:84-110`). It waits for the window server's socket to appear,
  starts the bridge as its client, and **retries up to 10 times** if the bridge
  exits early. That covers a stale socket that refuses the first connection. There
  is a pause between attempts (`session-child:173-198`). X11 resources are merged
  when the X socket appears (`:121-131`). The neo-lacros base uses another
  mechanism: two processes from the source subsystem, one Wayland and one X11,
  under a user target (`Labs/neo-lacros/cros-session/ash-session:167-190`). The
  Cros spec rejected it. Only the simple bridge is used, as a single process.
- *Flatpak:* none of the prior art examined starts Flatpak exports by default in
  its session. It is an extension of the XDG design: export directories go into
  `XDG_DATA_DIRS`. The Cros decision already foresees it, since apps are first
  class with portals.

**Cros.** The current base, before round 3, is the following. The neo-lacros
publisher is in the series (`neolacros/0007`). It reads `XDG_DATA_DIRS`, but it
**does not inject any environment** when launching. A search of the patch finds
only the directory reading. The session already builds `XDG_DATA_DIRS` with the
system and user Flatpak exports (`bin/cros-session:489-495`). It chooses the X11
display and exports `DISPLAY` and `CROS_HOST_APP_X11_DISPLAY` (`:647-660`). It
publishes the environment to the activation bus (`:801-803`). It starts the bridge
and waits for the socket to appear. That is **one attempt only**, with no restart
(`:913-933`, called at `:976` on every pass of the loop).

Symptoms the author saw on the device after `_5` (brief `bluebird-r3.md` items
A/B): a graphical app launched from Terminal exits with a display error. The
bridge dies with `NoCompositor`, either because it started before the server
accepted connections or because `WAYLAND_DISPLAY` was wrong. The launcher does not
list the installed apps. Read together, these point to one thing. A socket that
**exists** is not a compositor that **accepts connections**. That is exactly the
case where the source tries 10 times. An app launched from Terminal inherits the
shell's environment. On direct DRM, with no host, that environment has an empty or
wrong `WAYLAND_DISPLAY`, not the name of the window server's socket.

**Gap/risk.** **High and current (P0, round 3).** Without the correct environment,
no native app opens, either from the launcher or from Terminal. A bridge with no
restart becomes a permanent failure until the next reboot.

**Recommendation.** Close the three points using the prior art's design, in the
narrowest layer.

1. *Environment on every launch:* the session publishes
   `WAYLAND_DISPLAY=<nome do socket exo>`, `XDG_RUNTIME_DIR`, `DISPLAY=<ponte>`,
   `XDG_SESSION_TYPE=wayland`, and the per-toolkit backend preference
   (`MOZ_ENABLE_WAYLAND=1` only where the toolkit understands it, `QT_QPA_PLATFORM`,
   `GDK_BACKEND`, `SDL_VIDEODRIVER`, and `_JAVA_AWT_WM_NONREPARENTING=1` as the
   round 3 brief specifies). This applies both to the launcher/publisher path and
   to the Terminal shell, which inherits from the session. Do not prefix the
   language, and do not force software rendering (the lesson of `0098`).
2. *The bridge starts after the server is ready, and retries:* wait for the socket
   to **accept a connection**, not just exist, with a timeout. If the bridge dies,
   restart it with a pause and a limited number of attempts. Mirror the source's
   10 attempts. Kill the bridge when the session ends, so the display is free.
   Silence the `wayland` group warning. The server should not require that group.
3. *The launcher lists the whole system:* the publisher scans `XDG_DATA_DIRS`
   (including the Flatpak exports the session already mounts) plus the user
   directory, with icons. It launches with the environment from point 1. Check
   which switch or feature enables the publisher, and turn it on by default in the
   session. A listing disabled by a gate is the most likely cause of the "nothing
   appears" symptom.

With no display (software rendering, server off), warn in the interface instead of
letting the app exit silently. That is the prior art's behavior (`0098`, the
toast), to be recovered once the right injection point exists.

**Device verification (test box first).** In the round 3 Void test box, with
graphical apps and a simple X11 app installed: open an app from the launcher **and**
from Terminal, and the window appears by both routes. An X11 app works through the
bridge. A newly installed app appears without a reboot. On the Bluebird, the same
script applies. Also check the bridge log for no repeated `NoCompositor` and no
group warning.

## 15. Test isolation: a container does not touch host audio

**Prior art.** None. A search for private runtime or `PIPEWIRE_REMOTE` across the
three sets only finds the private runtime directory of the **source's installer**,
not of the source's test session. The prior art's test boxes run on the development
machine, with the user's runtime shared. The defect is specific to the Cros
development environment: a distrobox container on the host, with
`/run/user/<uid>` visible from both sides. It is not a known defect of the source
projects.

**Cros.** The author's ruling came in two steps (`progress.md`, 18/12). First: "a
test in a container NEVER touches host audio." It was refined the same day to: "keep
audio, but in a PipeWire+WirePlumber of its own inside the container (private
runtime dir), never the host's." In the base that went to the device (`_5`), the
test entry (`bin/cros-nested:36-44,53-120`) started a private system bus. But it
**passed the host's `XDG_RUNTIME_DIR` through untouched**. That was deliberate,
because the nested `WAYLAND_DISPLAY` lives there. The audio server's socket also
lives in that directory. So the shell under test connects to the host's server, and
it has already silenced the author's session once (brief of round 3, item D; report
`fix-myfiles.md` §7 has the trace of the test leaking into the host). Round 3, which
was in progress when this was written, implements a private runtime. It points only
at the nested host socket, and it gets its own audio stack. Its diff is not yet
committed in `cros-session`. It follows the same direction as this recommendation.

**Gap/risk.** **High for the developer**, because of collateral damage outside the
box, such as muting or silencing the host session. Low for the product. Until this
is closed, any test with audio must be assumed capable of leaking.

**Recommendation.** Separate the two uses of the runtime in the test. Keep the host
`WAYLAND_DISPLAY` path pointing at the nested socket. Give the container or test
runtime a PipeWire+WirePlumber of its own: a private runtime directory for the
container, with the audio server's environment pointing only at it (an invalid
`PIPEWIRE_REMOTE`, or a socket of its own). Apply the same discipline to any other
host socket reachable through the shared runtime, wherever it is practical. Lock it
in with a test. The suite or smoke test fails if the client under test resolves the
host's server.

**Verification.** In the test box: a test with audio starts, the test volume does not
move the host volume (check both sides), and the test log shows the private audio
server. On the host: the personal session is intact after running the full test suite.

## 16. PAM: one generic file for all distributions

**Prior art.** The source includes the stack under the fixed name of its
distribution (`Labs/aurade/aurade-account-helper/aurade.pam:1-6`: four facilities,
including the login service of the source distribution). The helper authenticates
through PAM. It reads the password from stdin and never from argv
(`aurade-account-helper.cc:181-189`, a rule repeated in the accounts document at
`Labs/aurade/docs/local-accounts.md:16-20`). The screen lock comes with a second,
minimal service (`Labs/aurade/chromiumos-ash/aurade-lock.pam:1-3`).

**Cros.** Round 2 started with per-distribution variants plus auto-detection
(`cros-helpers@8c2a6e2`). They were proven on Void and on a Debian-based system. The
author then set the rule "integration = generic Linux standard, adjusted only if
unavoidable." The variants became **a single file**: `/etc/pam.d/cros` with
`include login` in the four facilities (`cros-helpers@5269f81`;
`account-helper/pam/cros.pam:1-6`). It has no build option and no probe. The lock
service follows the same minimal design (`cros-session/data/cros-lock.pam`). The
proof is recorded in report `t5-helpers.md` (follow-up T5c). The correct password
exits 0 silently. A wrong one exits 1 with an honest error. This holds in both
containers. Single-file tests are in `tests/test_pam_generic.py`.

**Gap/risk.** Low. The only case outside the design is a distribution without the
default login service. It is handled as a documented four-line override, owned by
the packager, and the service name stays `cros` (recorded in the ledger as an
accepted cost).

**Recommendation.** Keep the single file. No per-distribution variants in the
product. A distro packager without the default service installs the minimal
equivalent and documents it. The password always goes through stdin, never through
argv, the environment or the log. This is the source's rule, and it applies to the
greeter of Task 11 too.

**Device verification.** Login and screen unlock accept the account's real password.
A wrong password is refused, with no secret left in `ash.log`.
`cros-account-helper` answers right or wrong correctly in both cases.

## 17. Session manager (shim) and black screen

**Prior art.** The source treats both as a session problem. It has a session manager
shim on the system bus, with a locked-screen marker that prevents **relaunching
unlocked** after a crash. The comparative analysis (§2.2) says to port the shim and
the supervisor together. Otherwise the relaunch comes back unlocked. It also runs a
render preflight before starting anything. Does the render node exist? Is there 3D
behind it? Can it be opened by permission? Those are three different answers with
three different outcomes: draw in software, refuse with a readable error, or refuse
for lack of permission. Finally, it shows an error session when the session does not
start (`chromiumos-ash-session.sh:17-95` above, and the child session with a log and
an honest refusal of a second compositor at `session-child:284-360`). The neo-lacros
base, for its part, tolerates the absence of the source system's services by design
(patches `0015`/`0016` of its series: tolerant runtime checks, tolerant bus
ownership). But it assumes the bus exists.

**Cros.** Three layers, all packaged.

- *Shim:* `org.chromium.SessionManager` on the system bus, owned by root by policy,
  served by the helpers. The session reaches it by name on the bus (activation
  starts the shim). It never launches it (`cros-session` §restart/OOBE and report
  `t6-session.md`). The verb that ends the caller was fixed in round 2 (§9).
- *No system bus:* in a container there is no system at all. The shell used to abort
  when sending on a null bus. The nested entry now starts a **private** system bus
  before the shell, and supervises it (`cros-session@658039c`; report
  `void-e2e.md` §3.5).
- *Preflight:* the session already decides software or GPU from the render node
  (no render node means SwiftShader; a permission failure on DRM means refusal 78).
  It has a crash-loop guard on relaunch (`t6-session.md`, delivered). Two socket and
  policy fixes from the Void e2e (`cf715e2`), and the fix for the nested display
  delegate (`cros/0017`, `aa82423`, report `fix-nested.md`), belong to the same
  family. In each case the shell died during init, before it painted anything.

**Gap/risk.** Medium-low on the pilot. Some fine-grained designs of the prior art
were not ported. One is the locked-screen marker that survives a crash. It is proven
only while the shim lives. If the shim dies with it, the relaunch comes back unlocked.
This needs checking. The other is an error screen when the session's preflight
refuses. Today the user sees a TTY and a log, not a product screen. The noisy errors
tolerated in the log (`ResourceManager`, `CrosDisks` missing) are harmless, because
the clients tolerate them. They are recorded as accepted noise, with no new daemon
(`bluebird-r2.md`, notes).

**Recommendation.** Keep the three layers. Before declaring the item closed,
exercise the three deaths on the device. Kill the shell: the locked screen comes
back. Kill the shim: the relaunch must not come back unlocked. Remove permission from
the render node: the refusal is readable, not a black screen. The session error
screen is Task 11 work (the greeter shows the failure), not a new patch for now.

**Device verification.** Log in, drop the shell from outside, relaunch: it comes back
locked and asks for the password. Without network or GPU, the log says why instead of
staying silent. No black screen ends only at the TTY with no explanation in the
session log.

## 18. Build: Nix vs. the portable release, `ninja -k 0` in batches

**Prior art.** The three sets each build in their own way.

- *Source:* a monolithic script in the source distribution, with explicit args that
  include the system (`use_system_minigbm`, sysroot on, no branding;
  `build-chromeos-ash.sh:169-192`). It runs a dry `ninja` that stops at the first
  error, and it uses the distribution's own package.
- *neo-lacros base:* a distribution package recipe with the args written to a file,
  visible in the log. That is a lesson from a silent "sysroot missing"
  (`PKGBUILD:453-461`). It runs two ninja passes: generated code before the main
  target (`PKGBUILD:472-473`). It also uses precompiled and pregenerated layers that
  the Cros spec rejects, because they are opaque and hard to port.
- *KibaOS/Lumen:* a smaller build, made by cutting the web interface (§10), with new
  patches only to reconnect what the cut erased from the build graph (`0162`–`0177`
  in its series). That is a real saving in time, but a different product.

**Cros.** Two builds, with separate roles that are recorded
(`build/build-release.sh:3-9,278-289`; reports `t4-build.md`, `t4-release.md`,
`build-process.md`).

- *Dev on Nix:* fast for validating patches. But the binary comes out with the Nix
  interpreter and **does not run outside the host**. The ruling is explicit: dev only
  validates, and a package requires the release build. The cost of getting this
  wrong is shipping a binary that runs on no system.
- *Release in a container:* the project's portable sysroot (glibc 2.31, loader
  `/lib64/ld-linux-x86-64.so.2`, `RPATH=$ORIGIN`). System dependencies are injected
  or guarded in the sysroot (libseat, libinput). System libraries are linked. Strip
  runs only on the installed copy. A smoke test runs in a clean container. Each
  package records its proof (`_1`–`_5`): interpreter, `NEEDED`, glibc ceiling, and
  zero references to the build host.
- *Batches:* instead of fixing one and recompiling, run passes of `ninja -k 0 -j16`
  that collect **all** the errors at once. Then apply a narrow batch of fixes, and a
  short recompile. Measured: pass 1 had 11 failures in hours. A batch of 9 fixes was
  applied, and the next pass came back clean in seconds (`t4-release.md`). A tool
  transient under a high `-j` is treated as a transient **once**. If it reappears,
  it is investigated (ruling in the ledger).

**Gap/risk.** Medium. This is the most expensive process in the project, and the
easiest to regress silently. A `.pc` file that disappears from a rebuilt sysroot, or
a default of the args that goes back to embedding a library (§1), are examples. The
point fixes exist: the libinput and libseat asserts in the release script. But the
whole class has no single guard.

**Recommendation.** Keep dev separate from the package, and keep the `-k 0` batches.
For each package, check the interpreter, the forbidden `NEEDED` entries (embedded
libraries that the system should replace), the glibc ceiling, and a smoke test outside
the build host. This is the same list the `_2`–`_5` reports already repeat. Make it a
gate, not a memory. A new system library enters the same way: present in the sysroot
with an idempotent guard, plus an explicit dependency in the package template.

**Device verification.** A new package installs cleanly on the Bluebird. `--version`
runs, `ldd` shows no "not found", the services start, and the session logs in,
without touching the build machine.

## 19. What the prior art has already tripped over, and the pilot has not yet

None of the items below has been found by the author on the Bluebird so far. These are
known traps in the `Labs/` sets, mapped so the pilot does not walk into them blind.
The order within this section follows the brief, not priority. Priority is in the
backlog (§20).

### 19.1 Suspend/resume and the lid

**Prior art.** The source treats sleep as a contract on both sides. The daemon takes
a sleep inhibitor. It releases it with a delay on suspend, so the renderers can flush,
and it reacquires it on wake (`Labs/aurade/aurade-power/aurade-powerd:185-207,253-270`).
The lid is read from `/proc/acpi/button/lid/*/state` (`aurade-powerd:77-79`). The
system hook belongs to the source's init and runs as root on both sides of the sleep
(`Labs/aurade/aurade-power/aurade-power-sleep:2-6`). In the shell, the power menu
offers sleep (`0131`). The desktop wakes **locked and drawing** (`0133`; the patch
title is the contract, because without it the desktop wakes unlocked or with a black
screen).

**Cros today.** Patches `0131` and `0133` are in the series. The daemon serves the
"about to sleep" and "done sleeping" signals through `login1` (§4). The per-init hook
is still the recorded gap (only the script ships).

**Recommendation.** Treat "wakes locked and drawing" as a written criterion. Exercise
the matrix of lid × menu × automatic suspend timeout on the device. If the init hook
does not fire (runit or dinit have no default directory), document the equivalent
once per init. Never fake success.

**Verification.** Suspend from the menu and from the lid, then resume. The session is
locked, the password unlocks it, drawing and audio come back, and the battery has not
dropped to zero because of a failed suspend.

### 19.2 External monitors and hotplug

**Prior art.** The source gave four patches to this topic, all built on the design
"Ash draws directly, with no host." Each monitor is its own display at its own scale
(`0122`). A display size survives a scale that is not in the list (`0119`). Subpixel
text is sharp on a common-resolution monitor (`0124`). Rotating in settings rotates in
the compositor (`0126`). Workspaces and rotation survive software composition (`0125`).
A fifth patch, the per-monitor scale and resolution screen in settings (`0123`), was
**discarded** by Cros during triage. It uses the host's mechanism (`weston.ini`), which
does not exist in the direct design (`cros-shell/patches/TRIAGE.md:148`).

**Cros today.** `0119`, `0122`, `0124`, `0125` and `0126` are in the series. The
non-CrOS display path and EGL of the base are in `neolacros/0011`. None of this has
been exercised with an external monitor on the Bluebird, because the pilot has a single
screen.

**Recommendation.** Do not reimport a host mechanism. Scale and rotation per monitor
should go through the shell's display configurator. Accept it with an external monitor
before promising support. Test hot plugging and unplugging, different scale per
monitor, rotation, and closing the lid with the external monitor connected.

**Verification.** Hotplug changes the workspace without restarting the session. Each
monitor has its own scale. Rotation applies. Closing the lid does not drop the external
monitor, if that is the configured behavior.

### 19.3 HiDPI and scale

**Prior art.** Scale is configurable in the source's session (patch `0027`, which reads
the configured scale and applies it as the device factor in
`Labs/aurade/patches/0027-display-scaling-settings.patch:354-378`). It comes with a fix
for when the scale is not in the offered list (`0119`), and for subpixel sharpness at
common resolutions (`0124`).

**Cros today.** `0027`, `0119` and `0124` are in the series. The pilot (the Bluebird
screen, at a common resolution) does not exercise a scale other than 1, or a mix of
scales (see 19.2).

**Recommendation.** Scale is a user preference, persisted by the session. It is never
embedded per machine model. Test the matrix of 100%, 125% and 150% on one screen, and
then a mix with an external screen, before documenting "supports HiDPI."

**Verification.** Changing the scale redraws without cutting off text or washing out
colors. Native apps follow the scale of their monitor. Going back to 100% leaves no
leftover layout.

### 19.4 Bluetooth

**Prior art.** Two overlapping designs. The first forces every Bluetooth consumer onto
the distribution's BlueZ service, even where the source system would use its own stack
(`Labs/aurade/patches/0004-session-lifecycle-generic-linux.patch:802-812`). The second
is simplified pairing through the host bridge, for devices with no keyboard or screen
(`Labs/aurade/patches/0058-bluetooth-justworks-host-bridge.patch`, the whole patch). The
neo-lacros base packages its own stack, which Cros does not use. The session passes the
switch for the stack substitutes (see the classes in the ledger).

**Cros today.** `0004` (its Bluetooth part) and `0058` are in the series. The bridge
talks to real BlueZ when it is present. No device is paired yet on the pilot.

**Recommendation.** Bluetooth is a service of the distribution (BlueZ). The shell
consumes its interface. Pair a mouse or keyboard and a headset. Test automatic
reconnection. Only then declare support, and never package a stack of our own.

**Verification.** Pair, reconnect after suspend, and remove a pairing through the
interface. Bluetooth audio appears as an output when connected.

### 19.5 Printing

**Prior art.** **No solution exists in the three sets.** A search for printing or CUPS in
the patches and documents of the two origins finds no implementation, only traces. The
neo-lacros recipe declares the distribution's printing library as a dependency
(`Labs/neo-lacros/aur-chromium-ash-de/PKGBUILD:104`). The Lumen cut keeps the upstream
printing code (`Labs/kibaos-lumen/printing/`), but without the shell's web interface
there is nobody to serve it as a product. The source's hardware checklist does not even
mention printing (`Labs/aurade/docs/hardware-test-checklist.md`, the full desktop pass
without the item).

**Cros today.** Nothing: no dialog, no queues, no verification.

**Recommendation.** Do not invent a subsystem. Printing **belongs to the distribution**
(its print service and drivers). When that day comes, Cros's job is the minimal honest
thing. The distribution's print dialog works inside the session (portals and the
correct environment, §14), and a printer from the distribution shows up there. Treat it
as a short spike with exit criteria, not as a pilot item.

**Verification (when the spike opens).** Print a test page through the distribution to a
printer (or its simulated queue), from a native app inside the session.

### 19.6 Notifications

**Prior art.** The neo-lacros base serves notifications **inside the shell**, with no
daemon. It hosts `org.freedesktop.Notifications` in the notification center (patch `0006`
of its series), and it hosts SNI tray icons (`0005`). The legacy XEmbed runs through a
separate session service (`Labs/neo-lacros/cros-session/xembedsniproxy.service:3-4`).
The source did the same by another route (patch `0037` of its series), which Cros
discarded as a duplicate of `0006` (`TRIAGE.md`, class "out"). A refinement from the
source, an inline reply inside the notification (`0150`), also stayed out of the Cros
series. The lesson recorded in the comparative analysis is that two owners of the same
notification interface is a guaranteed conflict. Never run a competing daemon alongside
the internal host.

**Cros today.** `neolacros/0005` and `neolacros/0006` are in the series (SNI tray and
notifications inside the shell, with no extra daemon).

**Recommendation.** One owner: the internal host. Validate it with real distribution
apps (real SNI, click actions, expiry), including an X11 app through the bridge. The
inline reply enters only if an app on the script needs it and the host has no actions.

**Verification.** A notification from a distribution app appears, can be clicked, and
opens the app. The tray shows an icon for a running app. No second notification interface
is registered in the session.

### 19.7 Screen lock

**Prior art.** The source closes the whole cycle. The lock screen asks for the account
password (§16) instead of accepting the session (`0130`,
`Labs/aurade/patches/0130-the-lock-screen-locks-and-asks-for-the-account-password.patch`).
The lifecycle patch routes lock and quit through the session manager (`0004:43-49,136`
in the hunks: request a lock, and the session's ability to lock). And waking from sleep
comes back **locked** (`0133`, §19.1). The three form one contract. Sleeping, locking and
waking unlocked is a defect, not a preference.

**Cros today.** `0130` and `0133` are in the series. Password checking goes through the
lock's PAM service (§16). The shim's locked-screen marker (§17) covers the case "the shim
dies too," which is still to be exercised.

**Recommendation.** One contract. Every transition out of the active session (locking by
hand, suspend, closing the lid when configured, a shell crash) comes back locked and asks
for the account password. Test all four transitions, not only the lock button.

**Verification.** Lock, suspend, close the lid, kill the shell. All four returns ask for
the password, and none comes back unlocked.

### 19.8 Updates

**Prior art.** The source connects the update interface to **its distribution's** package
manager (`Labs/aurade/patches/0033-pacman-update-ui.patch:124-176` in the hunks: the
update mechanism client is initialized on the system bus, and the update detector is
rescheduled). For Cros this design is the opposite of what is wanted. Triage downgraded
the patch to an honest contract. The package bridge answers "not supported" with an empty
list (`cros-helpers`, contract documented in `reports/t5-helpers.md`; class "cros" in
`TRIAGE.md` for `0033`).

**Cros today.** Updates belong to **the host distribution**, outside the shell. There is no
product update mechanism, and no screen promises what it does not deliver. The pilot
package is replaced whole at each revision (tarball or xbps), as the package reports
record.

**Recommendation.** Stay honest. The interface does not offer "update the system" through
Cros. The package bridge keeps answering "not supported" until there is a design of our
own, decided. If the product ever manages updates itself, it updates the product, and it
never promises to update someone else's distribution.

**Verification.** Settings show no fake or stuck update. Replacing the pilot package with
a new revision installs cleanly and keeps the profile. This is already proven in the test
box with `_1`–`_5`.

### 19.9 Input method (IME)

**Prior art.** A complete divergence. The source has **no** IME. At most it has a simple
input context as a fallback in the installer's previews (comparative analysis §2.10). The
neo-lacros base has the full stack in its design: text input v3 and input method v2 in the
window server (`0002` of its series), an input method panel host (`0009`, `0012`), and its
own virtual keyboard (`0013`). But the decoder that comes with it is a binary extracted from
an image of the source system. The analysis marks it as **must not enter** Cros, for
licensing and provenance reasons.

**Cros today.** The series has `0002`, `0009`, `0012` and `0013`, so the protocol path is
ready. The recorded MVP decision is that a full IME (IBus, fcitx5, CJK) is out. An XKB
layout plus dead keys is enough (§8 seeds the matching XKB method). No distribution IME has
been exercised in the session yet.

**Recommendation.** The protocol is ready, so keep the product minimal. Use the system's XKB
first (§8). A distribution IME comes in when the user installs it. The session only needs to
publish the input environment, and not fight the method the user chose. Never package the
binary decoder of closed provenance.

**Verification.** With the distribution's method installed by the user: candidates appear in
the right app, switching layouts from the keyboard does not break a shell shortcut, and
without an installed IME the XKB dead keys still type correctly (already covered in §8).

### 19.10 Accessibility

**Prior art.** The source connects speech to the distribution's stack. Text-to-speech runs
through the system's speech service (`0020`), exposed as an accessibility provider to the
shell (`0030`). Both are in its patch series. The hardware checklist says to exercise the
whole desktop pass at once: display, audio, network, Bluetooth, suspend, Terminal files,
battery, lid and USB (`Labs/aurade/docs/hardware-test-checklist.md`, desktop pass).

**Cros today.** `0020` and `0030` are in the series. No accessibility pass has been done on
the pilot. No screen reader or feature has been exercised with a real user.

**Recommendation.** Accessibility belongs to the host system (speech service, toolkit
magnifiers). Cros makes sure they are present in the session, and does not replace them with
an engine of its own. The verification is a short, honest pass: speech turns on and off, and
it announces the tray and menus. It is not a certification.

**Verification.** Turn on speech in the interface: menus and tray are announced. Turning it
off silences it completely. System magnification is not reset by the session.

## 20. Prioritized backlog

P0 = blocks use on the device today. P1 = pilot without shortcuts, or a decision that gets
worse with time. P2 = the next known stumble (§19). P3 = when there is capacity. Do not
promise it in pilot material.

| Pri | Item | Action | Exit check |
|---|---|---|---|
| P0 | 14 Native apps | Round 3: full environment on every launch, bridge waiting for connections to be accepted plus a limited restart, publisher on by default scanning `XDG_DATA_DIRS` + Flatpak | Test box: graphical and X11 apps open from the launcher and from Terminal; device: same script, plus a clean bridge log |
| P0 | 7d Files (writing) | Round 3: close the missing half (the session's file service **or** the permission/gate on writing), with a writing script in the test box before the device | Test box and device: create, copy, paste, cut, rename, delete and drag in the personal test folder |
| P0 | 15 Test isolation | The test's own audio server in a private container runtime; the suite fails if it resolves the host's server | A test with audio does not move the host volume; the host session is intact after the suite |
| P0 | 13 Login/TTY (containment) | No patch: document exit through the menu; Task 11 is the fix (see P1) | The pilot script has no `Ctrl+C` on the TTY; no signal stopgap in the loop |
| P1 | 13 Task 11 (greeter) | `greetd` + own graphical greeter + text emergency greeter; session with no controlling TTY, ignoring `SIGINT` | Boot → greeter → session; if the graphical greeter is down, the text one still gets you in |
| P1 | 11 Internal account id | Decision session (hostname × welcome × hash), criteria from §11; do not decide in a patch | Decision recorded with the cost of change; current profile preserved |
| P1 | 2b 3/4-finger gestures | Extend the libinput converter: 3/4-finger swipe and pinch through the existing dispatchers | Device: 3 fingers for the overview, 4 fingers for workspaces, pinch where consumed |
| P1 | 17 Shim/session death | Exercise the three deaths (shell, shim, render node permission) on the device | Locked return in all three cases, with no silent black screen |
| P1 | Cross-cutting cause (audit) | Sweep the series for `IsRunningOnChromeOS`; classify keep vs. re-port; audit orphan `NotFatalUntil` | A list with a destination per use; no new dead gate enters review |
| P2 | 19.1 Sleep/lid | Lid/menu matrix on the device; document the per-init hook where it is missing | Wakes locked and drawing in the three transitions (§19.7) |
| P2 | 19.2–19.3 External monitor/HiDPI | Acceptance with an external monitor: hotplug, scale and rotation per monitor through the shell's configurator | Hot swap without restarting; mixed scale stays readable |
| P2 | 19.4 Bluetooth | Pair mouse, keyboard and headset through the distribution's BlueZ | Reconnects after suspend; audio output switches on connect |
| P2 | 19.6–19.7 Notifications/lock | Script with real distribution apps (action, click, tray); repeat the lock contract of §19.7 | A notification acts; no second owner of the interface |
| P2 | 19.9 Distribution IME | Publish the input environment; exercise with the method the user installs | Candidates in the right app; XKB without an IME still correct |
| P2 | 19.10 Accessibility | Short pass with the distribution's speech and magnification turned on from the interface | Turns on and off cleanly; the session does not reset the system |
| P3 | 19.5 Printing | Short spike: the distribution's print dialog inside the session | Test page printed from a native app |
| P3 | 19.8 Product updates | Own design, when there is one: updates the product, never the distribution | No screen promises what the bridge does not deliver |
| P3 | 7d Desktop services block | Portal ownership design (session × shell host) before re-enabling gates | `ShowFolders`/portal with a single owner proven in the test box |
