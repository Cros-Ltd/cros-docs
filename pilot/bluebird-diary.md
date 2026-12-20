# Bluebird pilot journal: packages `_1` to `_5`

Device: Chromebook Bluebird (Celeron N4000, 4 GB, eMMC), Void Linux glibc +
runit, third-party UEFI firmware. Method: the author installs each package on
the Bluebird and uses it for real. The agents fix things in test boxes and read
the device logs over `ssh` only. Nothing here is reconstructed from memory. Each
section cites the report, the commits, and what was proven where. Regressions
and incidents are recorded too. This journal is for transparency, not marketing.

The spec for problems and decisions is in `specs/bluebird-pilot.md`. The
comparison with prior art is in `pilot/labs-lessons.md`.

## `_1`: the first package (18/12 ~21:10)

**What changed.** The first installable delivery:
`cros-160.0.8177.0_1.x86_64.xbps` (~209 MB, 609 MB installed) plus a `.tar.zst`
tarball (~230 MB). It has 19 explicit dependencies resolved from the official
repository, 6 runit services disabled by default, generic PAM (`include login`),
and the **Cros** session in the login manager. Proven in clean boxes: install,
check, and remove, with no leftovers (`cros-packaging@2094940`, report `pkg-void.md`).

**What the author saw on the Bluebird.** The GPU process went into a crash loop
on real DRM, and Ash did not come up in a usable state. The log showed
`Couldn't create Gbm Device at /dev/dri/renderD128`, `Unable to initialize GBM`,
and a fatal CHECK for an empty DRM device list in `ash.log`.

**What we did.** The diagnosis was confirmed in the code. With
`target_os = "chromeos"`, the build fell back to the embedded GBM library, which
has no driver backend. A generic Linux desktop needs the system's Mesa GBM. The
fix is in `cros-shell@af65dcf` (`use_system_minigbm = true`). The incremental
rebuild took 84 s and produced package `_2` (report `fix-gbm.md`).

## `_2`: GPU fixed, touchpad dead (18/12 ~21:21)

**What changed.** Revision `_2`: the binary links the system `libgbm.so.1`
(no embedded GBM), and the template has an explicit `libgbm` dependency
(`cros-packaging@33aee2b`). Portability is kept: loader
`/lib64/ld-linux-x86-64.so.2`, zero `/nix`, GLIBC ≤ 2.31.

**What the author saw on the Bluebird.** The GPU came out of the loop and the
desktop painted. Next test, next defect: the touchpad (Elan I2C) did nothing in
Cros, although the same pad worked normally in any other window manager on the
same machine.

**What we did.** The root cause was confirmed in the code. No converter handled
the multitouch protocol (the reserved converter does not understand MT). The spec
decision was libinput, not the gesture daemon of the source project. The fix has
three parts: `use_libinput = true`, the build patch `cros/0019` (raw pointers to
`raw_ptr`), and the `LibinputHandleTouchpad` flag turned on by default in the
session. The rebuild took 20 to 38 s and produced package `_3` (`ddc6bd6`,
`9836510`, `cad9d0e`, report `fix-touchpad.md`). Tap-to-click is on by default.
Two-finger scrolling and sensitivity work through the libinput path. Recorded as
an open gap: the current converter ignores 3- and 4-finger gestures. That is
future work, not a regression.

## `_3`: touchpad works, and the list of 9 items (18/12 ~21:41)

**What changed.** Revision `_3`: touchpad via libinput, a `libinput` dependency
in the template, and the minimal-system guide updated (`cros-docs@aae73b8`).

**What the author saw on the Bluebird.** The touchpad works (pointer, tap,
scrolling). Using the desktop for real, the author then listed what became
round 2: the mouse wheel did not scroll; there was no battery icon; there was no
volume slider or meter; `sudo` was refused in Terminal (`NO_NEW_PRIVS`); Files
was not using the real `$HOME`; the top keyboard row was incomplete; the
language did not follow the system, and changing it and restarting killed the
session; the store and a built-in browser were in the launcher and shelf; and the
account name leaked the internal id `…@local.cros`.

**What we did.** Round 2 (18/12 21:41 to 23:00, `bluebird-r2.md`) made 7 patches
to the shell (`cros/0020` to `0027`). The power daemon serves
`org.chromium.PowerManager`. Language, XKB, and link opening were fixed in the
session. The work also found the **cross-cutting cause**: the base forces
`IsRunningOnChromeOS()` to true, which silently disables every Linux adaptation
inherited from the source project. Each fix re-ported the dead gate to the
local-accounts session switch. The rebuild took 329 s and produced package `_4`
(`cros-packaging@7bcfb6a`).

## `_4`: the regression, a login crash loop (18/12 ~23:00)

**What changed.** Revision `_4`: all of round 2.

**What the author saw on the Bluebird.** A real regression. Login entered a crash
loop (~2 s), and the desktop would not open. `_4` broke what `_3` had working.
`ash.log` showed `Check failed: success` in `volume_manager.cc:1703` while
mounting the downloads volume.

**What we did.** We reproduced it in a box, with the profile both inside and
outside `$HOME`. The first hypothesis, "profile overlap inside `$HOME`", was
**disproved**: the crash was identical in both modes. The trace showed the real
cause. The same dead runtime test from round 2 made `GetHomeDir()` return `/`. So
"My files = `$HOME`" registered the root `/`, which collided with the system
mounts and triggered the CHECK. It was fatal because `NotFatalUntil` in this
version starts crashing there. Behind it was a **second** crash, hidden by the
first (a pin ordering bug, triggered when the embedded browser's pin is missing). Both were fixed
in `cros-shell@93e5419` (`cros/0022` and `cros/0026` amended, without churn in
the series), producing package `_5` (report `fix-myfiles.md`). The lesson
recorded: the box proved the mechanism, but only the device proves the hardware.
A working listing alone does not show that Files accepts actions on items.

## `_5`: the loop is gone, Files lists `$HOME` (19/12 ~00:50)

**What changed.** Revision `_5`: the two crash fixes, a mount that degrades
without crashing, and pins without the embedded browser
(`cros-packaging@e66083c`).

**What the author saw on the Bluebird.** The login loop is gone. With the desktop
back, real use exposed the next layer. Distro GUI apps did not open (`cannot open
display`; the X11 bridge died with `NoCompositor` because it started before the
exo server; a `wayland` group warning). Installed apps did not appear in the
launcher. In Files, the listing worked, but create, copy, and paste failed.

**What we did and proved.** In a box, before the device: a healthy login of
60 to 90 s with zero fatals, the degraded path proven with `HOME=/`, the desktop
painted with the Files, Terminal, and Settings pins, and a screenshot inspected
pixel by pixel showing "My files" listing the 6 folders of the test `$HOME`. This
used an automatic temporary open, which was reverted and rebuilt, so the final
binary does not contain it. Downloads and screenshots go to the acceptance
scripts for the device. The author's three findings became round 3 (brief
`bluebird-r3.md`, items A to C).

## Incident: the test that changed the host's audio (18/12)

During container tests, the runtime directory was shared between the host and
the container (`/run/user/1000` visible on both sides). The Ash under test
connected to the **host's** PipeWire server and changed the author's own audio
session. The author made a ruling the same day, in two steps. First: "a test in
a container NEVER touches the host's audio". Then it was refined to "keep audio,
but on the container's own PipeWire and WirePlumber, with a private runtime
directory". The fix went into round 3, item D (`cros-session@6627e7b`, 19/12
02:15). The test entry now runs the session in a new, private runtime. Only the
host's nested socket is bind-mounted in. The test starts its own PipeWire there,
clears the host's audio variables, and removes everything on exit. Opt-outs are
documented. Until this fix, every test with audio was assumed capable of leaking.

## Round 3: in progress (since 19/12 02:00)

Scope is set in the brief `bluebird-r3.md`: (A) a full environment in every
launched process, plus the X11 bridge waiting for the exo socket and restarting;
(B) the launcher listing `.desktop` files from `XDG_DATA_DIRS` (including
Flatpak), with icons; (C) writing in Files (create, copy, paste, cut, rename,
delete, drag) in the real `$HOME`; (D) test audio isolation, already committed
(see the incident above). Verification in a box with screenshots is required
before the device. Package `_6` was not yet built when this was written. There is
no `bluebird-r3.md` report yet. This section will be updated when the round closes.
