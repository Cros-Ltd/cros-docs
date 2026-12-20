# Bluebird pilot: problems, decisions, and status

Device: Chromebook Bluebird (Celeron N4000, 4 GB RAM, 29 GB eMMC), Void Linux
glibc + runit, third-party UEFI firmware. Pilot packages: `_1` initial, `_2` GPU,
`_3` touchpad, `_4` round 2, `_5` the return of `My files`. This document is the
spec for problems found in real use, the decision for each one, and the status.
The comparison with the prior art in `Labs/` and the detailed recommendations are
in `pilot/labs-lessons.md`.

Rules that apply to every item:

- The engine under the shell is not shipped as a user-facing browser. There is no
  built-in app store and no browser icon in the launcher or shelf. Links open in
  the distro's default browser, resolved through `xdg-open`/`xdg-settings` and
  `mimeapps`. Cros does not choose, recommend, or ship a browser.
- System integration uses one generic Linux standard. Per-distro adjustments are
  made only when unavoidable, and they are documented.
- The user account is the distro's ordinary Linux account. The internal id
  `usuario@local.cros` is only a profile key. The displayed name comes from the
  system: the full name from GECOS, or the login if there is none.
- User files live in the system's real folders (`$HOME` and the user's XDG
  directories), never inside the shell profile.

## Cross-cutting cause (round 2)

Five of the round 2 problems had the same root cause. The neo-lacros base forces
`IsRunningOnChromeOS()` to true (patch `neolacros/0014`). That silently disables
every generic Linux adaptation gated on `!IsRunningOnChromeOS()`, which was
inherited from the source project in `Labs/`. The fix was to replace each dead
gate with the local-accounts session switch (`--cros-enable-local-accounts`),
which the session always passes. Affected items: pilot 5 (audio), 6 (Terminal),
7 (files), 8 (Overview, no change), and 10. Any new fix in this area must use the
session switch, never the dead runtime test. It must also check the neighbors,
because the remaining dead gates are the same kind of bug (for example, the
desktop services block in `main_parts`, item 7).

## Status table

Status: **packaged** means the fix is in packages `_2` to `_5` and was proven in a
test box. The Bluebird check is still pending. **Being fixed** means agent
`bluebird-r3` is working on the marked commits now. Do not edit those repos from
outside. **Open** means a decision is pending.

| # | Problem on the pilot | Decision | Status |
|---|---|---|---|
| 1 | GPU crash loop: embedded GBM library with no driver | Use the system Mesa GBM (`use_system_minigbm = true`) | Packaged `_2` (`cros-shell@af65dcf`, `cros-packaging@33aee2b`) |
| 2 | Touchpad dead: no converter handled the multitouch protocol | Touchpad via libinput (`use_libinput`), without the source project's system gesture daemon | Packaged `_3` (`ddc6bd6`, `9836510`, `cad9d0e`). 3- and 4-finger gestures remain open (see below) |
| 3 | Mouse wheel did not scroll | Convert `REL_WHEEL`/`REL_HWHEEL` in the evdev converter reserve (patch `cros/0023`) | Packaged `_4` (`cda42b6`) |
| 4 | Battery icon missing: nothing served `org.chromium.PowerManager` | The Cros power daemon now serves that name (source properties in proto, brightness, lid, suspend via `login1`) | Packaged `_4` (`cros-helpers@9ec9405`) |
| 5 | No volume slider or meter: the embedded audio client never turned on | PipeWire client by default in a local account (patch `cros/0020`). The session makes sure the PipeWire/WirePlumber stack is up before the shell (`cros-audio ensure`) | Packaged `_4` (`3bfd88b`, `170967c`) |
| 6 | `sudo` refused in Terminal (`NO_NEW_PRIVS`) | Local shell without `NO_NEW_PRIVS` in a local account (patch `cros/0021`) | Packaged `_4` (`7dd25e5`) |
| 7 | Files: `My files` should be `$HOME`, XDG directories, and screenshots in `Pictures/Screenshots`. Crash loops (`volume_manager` CHECK, `string_ordinal` CHECK). Create, copy, and paste do not work | `My files` = the real `$HOME` (patch `cros/0022` as fixed in `93e5419`). Downloads go to the real XDG directory. Screenshots go to `Pictures/Screenshots`. A failed mount degrades without crashing. Pins without the embedded browser do not crash. Write operations (create, copy, paste, cut, rename, delete) are being fixed in round 3 | Listing and the end of the loops packaged in `_5` (`93e5419`, `e66083c`), proven in a box. Write is **being fixed (R3)** |
| 8 | Keyboard: top row and search key, system XKB layout | Internal classification by `i8042` kept. Restores the Overview key shortcut (patch `cros/0025`). The session resolves the layout (`CROS_XKB_*` > `XKB_DEFAULT_*` > vconsole > rc.conf > localectl > `LANG`), exports it to native apps, and seeds the input method only on first use | Packaged `_4` (`d363598`, `4dc43a8`) |
| 9 | Language should follow the system. Changing the language and restarting killed the session | The session derives the language from `LC_ALL`/`LC_MESSAGES`/`LANG` (`CROS_LANG` forces it), passes `--lang`, and seeds `intl.app_locale` without overriding a choice made in the UI. The shim's `StopSession` ends the caller, as the real manager does | Packaged `_4` (`6191bb4`, `c37c3d3`) |
| 10 | Built-in app store, store-style discovery, and a built-in browser in the launcher and shelf. Cros cannot choose a browser | Default pins are only files, terminal, and settings. Existing profiles are migrated to unpin the store and the built-in browser. Store-style discovery is hidden along with them. `http(s)` links open in the distro default via `xdg-open`. No Cros browser launcher | Packaged `_4` (`84c0fb4`, `399c6a2`, `56b067d`). Neutrality reaffirmed in `progress.md` (19/12) |
| 11 | The display name leaked the internal id `…@local.cros`. The id format is still open | The displayed name is the full name from GECOS or the login, never the id (patch `cros/0027`). The internal id is kept in the MVP. The final id format (hostname, a choice at welcome, or a stable hash) is **open**, to be decided in a separate brainstorming session | Display name packaged `_4` (`52700f3`). Id format **open** |
| 12 | The welcome flow runs only on first boot of an installed system | Without `CROS_FIRST_BOOT=1`, the welcome is seeded as complete and login goes straight in (`--login-user`/`--login-profile`, no `--login-manager`). With the variable set, the full welcome runs | Packaged (`cros-session@4043ea4`), revalidated in `_4`/`_5` |
| 13 | `Ctrl+C` on the TTY kills the session. Permanent login through a graphical login manager, without systemd | MVP accepted: TTY login with `cros-session`, sign out from the menu. Permanent (Task 11): the session runs under a login manager via `greetd`, with no controlling TTY and `SIGINT` ignored. `turnstile` and per-user services when available | **Open (Task 11)**. Rule recorded in `progress.md` (18/12) |
| 14 | Native apps do not open. Launched processes lack the environment (`WAYLAND_DISPLAY`/`DISPLAY`). The X11 bridge starts before the exo server. Apps are missing from the launcher | Every launched process gets the full session environment. The X11 bridge starts only once the exo socket accepts connections, and restarts if it dies. The XDG publisher lists entries from `XDG_DATA_DIRS` (including Flatpak exports), with icons | **Being fixed (R3)**. A partial base already exists: `cros-session` builds `XDG_DATA_DIRS` with Flatpak and waits for the socket once. Round 3 closes the environment, bridge restart, and listing |
| 15 | Testing in a container silenced the host's audio (shared runtime) | The test keeps audio, but on the container's own PipeWire and WirePlumber stack, with a private runtime dir. Never the host server | **Being fixed (R3)**. Rule refined in `progress.md` (18/12) |
| 16 | Per-distro PAM turned into a matrix of variants | One generic `/etc/pam.d/cros` with `include login` for the four facilities. A distro without `/etc/pam.d/login` gets a documented override from the packager | Packaged (`cros-helpers@5269f81`), proven on Void and on a Debian-based system |
| 17 | Session manager (shim) and black screen | `org.chromium.SessionManager` shim on its own system bus (root). Without a system bus, a nested start brings up a private bus before the shell. GPU and rendering preflight in the session | Packaged (`0ec020a` and the shim, `658039c` nested, `cf715e2`/`aa82423` socket and policy fixes) |
| 18 | Build: the dev build on Nix does not run outside Nix. The release needs a portable sysroot. Batch errors | Dev (Nix, only validates patches) is not the package. The release is built in a container with a portable sysroot (glibc 2.31, loader `/lib64/ld-linux…`), with `ninja -k 0 -j16` in batches | Packaged (`cros-shell@36c1c03` and later; packages `_1` to `_5`) |

## Items that came back as new defects after the package

Two findings from the author on the device after `_5` were not regressions of the
items above. They were gaps the test box did not exercise:

- **Native apps (item 14).** In Terminal, a distro GUI app exited with a display
  error. The X11 bridge died with `NoCompositor`, because it started before the
  exo server accepted connections. A warning about a missing `wayland` group
  showed up in the log. The launcher list did not show the distro's installed apps.
- **Files without write access (item 7).** The `$HOME` listing was proven in a
  box (`_5`), but creating a folder or file and copy/paste fail on the device.
  Round 3 treats both as an environment or service defect, not a mount defect.

## What to check on the Bluebird

None of the checks below were run on the device in this documentation round. They
are the acceptance criteria for the next package:

1. Update to the current package and reboot. There is no login crash loop, and
   the shelf has only files, terminal, and settings.
2. Files shows `$HOME`. Downloads go to `~/Downloads`. Screenshots go to
   `~/Pictures/Screenshots`.
3. Battery and percentage show in the tray. The brightness keys and slider, and
   the volume keys and slider, actually work. The power menu suspends, and the
   session comes back locked.
4. In Terminal, `sudo true` works and the shell shows `NoNewPrivs: 0`.
5. The top row works fully. `br-abnt2` (or the system layout) types ç and dead
   keys in the shell and in apps.
6. Change the system language and reboot. The UI follows the system. Change it
   from the settings menu and restart: the session comes back working, with no
   manual recovery.
7. Account names shown are the full name or the login, never the internal id
   `@local.cros`.
8. (Round 3) A distro GUI app opens from the launcher and from Terminal. An X11
   app opens through the bridge. In Files you can create a folder and a file,
   copy, paste, cut, rename, and delete in the test home folder.

## Out of scope for this spec

- 3- and 4-finger touchpad gestures (item 2b in `pilot/labs-lessons.md`). The
  current libinput converter ignores swipe and pinch gestures. The fix is new
  work in the converter, not a regression in `_3`.
- Permanent graphical login and `Ctrl+C` on the TTY (item 13): Task 11.
- The internal account id format (item 11): open decision.
- Suspend and resume, lid, external monitors, HiDPI, Bluetooth, printing,
  notifications, lock, updates, IME, and accessibility. The prior art has run
  into all of these. The map of what comes next is in `pilot/labs-lessons.md` §19.
