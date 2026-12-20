# Roadmap: Cros

**Status: alpha.** Horizons are product order, not dates. Nothing here is a
distro commitment. Cros is a desktop for any current Linux distro. An own
distribution, if it ever comes, would grow on top of the proven desktop. This
document promises no timelines or scope.

Sources: the pilot backlog (`pilot/labs-lessons.md` §20), the product spec
(`specs/product-and-distro.md`), the Linux compatibility matrix
(`docs/superpowers/specs/2026-12-19-compatibilidade-linux.md` in the working
repo), and the rulings ledger (`decisions.md`).

## What works today

- Ash session on DRM/libseat with no host compositor, software fallback,
  **Cros** entry in any login manager or `cros-session` from a TTY.
- Files (stock Chromium UI): folder creation, copy/cut/paste/rename, in-window
  drag, restorable trash, "Open with…" honoring the distro default app.
- Distro-native apps (Wayland, and X11 via satellite where packaged) from the
  launcher or Terminal, with their own shelf item (icon via app_id to .desktop
  match), pin/unpin, and relaunch.
- Distro PipeWire audio, NetworkManager networking, login1/UPower power
  (suspend/lock), plain Linux account with GECOS/login display name, real XDG
  user directories.
- Tarball install proven in clean boxes on Void, Arch Linux, Fedora, and Debian
  13. `.xbps` package on Void. Manifest-based clean uninstall everywhere. Debian
  13 does not package `xwayland-satellite` yet, so there is no X11 bridge there.
- Real hardware: the pilot runs on a Chromebook with free firmware running Linux.
  Cros itself is for any PC. The pilot nickname belongs to the machine.

## Known issues

- Nested test sessions need software rendering. Otherwise the nested GPU context
  fails and Ash aborts creating the display. Real hardware (direct DRM) is
  unaffected. One crash-and-auto-restart at first nested start was observed
  before the session stabilized.
- Cross-window file drag (Files ↔ native app) does not complete. The concrete
  blocker is exo `wl_data_device` transcoding. In-window drag works.
- External filesystem changes appear in Files on navigation only. Own operations
  update immediately. Trash uses the stock UI location (`$HOME/.Trash`).
- No "new file" command in stock Files (documented, stock UI).
- XPM/SVG-only app icons fall back to a placeholder.
- Ctrl+C on a TTY kills the session (no own greeter yet). Always exit through the menu.
- Frozen pin, no automatic upstream security fixes.
- Camera, Ash task manager, and Diagnostics do not see real Linux hardware yet
  (see the groups below).

## MVP polish

Immediate pilot work order.

| Item | How to help | Tags |
|---|---|---|
| De-Googling audit: hide or turn off whatever depends on an external account or service (assistant, Drive in Files, Phone Hub, sync, help apps), and change the "About" page to "About Cros" with the right credits | UI sweep item by item; prefer flags/prefs over new patches | help-wanted |
| Camera via the distro's V4L2 (today Ash looks for a service that does not exist on this target) | Test on UVC webcam hardware; prove Camera app and capture | help-wanted |
| Ash task manager showing Linux processes (CPU/memory/end process), grouped by app when possible | Build the `/proc` process bridge; fallback: the distro's lightweight monitor | help-wanted |
| Drag and drop between windows: fix the exo `wl_data_device` transcoding | Reproduce with two native apps + Files; protocol capture on both sides | help-wanted |
| Documented safe session (`CROS_SESSION=safe`) and an error screen that gives the reason when the shell dies | Test the three deaths (shell, shim, render node); always back to locked | help-wanted |
| Hardware proof beyond the pilot: more machines, more reports (`hardware_report` template) | Install on your machine and report what works or fails | good-first-issue |
| 3- and 4-finger touchpad gestures in the existing libinput converter | Device test with a touchpad; map gestures to existing dispatchers | good-first-issue |
| XPM (and later SVG) app icons in the shelf instead of a placeholder | Implement the missing icon path (already mapped in the compat spec) | good-first-issue |

## Complete desktop

What separates the pilot from a complete daily desktop.

| Item | How to help | Tags |
|---|---|---|
| Own greeter (greetd + graphical greeter + text fallback; session with no controlling TTY, ignoring SIGINT) | Design and sliced implementation; boot → login → session test | help-wanted |
| Decision on the internal account id format (hostname × welcome × stable hash). Author's decision, no rushed patch | Bring criteria and migration cost to the decision session | help-wanted |
| Honest portals: one owner of Settings in the shell, fake facades removed (Screenshot, ScreenCast, and Inhibit reply without delivering today), OpenURI via the distro default | Audit interface by interface against compat spec §4 | help-wanted |
| Real Inhibit: portal + Wayland idle-inhibit → login1 via powerd | One adapter, both sides | help-wanted |
| Real primary selection (paste with the middle button) transferring data | Implement in exo, reusing clipboard machinery; or stop advertising the global until then | help-wanted |
| Init-agnostic XDG autostart runner (the distro's keyring, IME, and agents start in the session) | Implement in the session; prove under runit and plain processes | help-wanted |
| Clipboard matrix X11↔Wayland (text/image/file) and a per-toolkit matrix (GTK3/4, Qt5/6, Electron, SDL) using exo's `wayland-info` | Recorded proof per cell, no new code until it fails | good-first-issue |
| Decoration audit: the dead gate in the Ash frame fixed, no duplicate title (GTK3 × libadwaita × Qt) | One app per toolkit checking the right frame decoration | good-first-issue |
| Complete, single environment on every app launch (theme, session, scale) | Close the single injection point; prove launcher × Terminal | help-wanted |
| Runtime theme: Ash colors for GTK4/Qt inside the session, with a clean way out for the user; default wallpaper bundled | Runtime file design that never clobbers user config | help-wanted |
| Accessibility: the distro's AT-SPI, speech, and magnification turned on from the UI, with no system reset | Short pass with distro accessibility features on | good-first-issue |
| Bluetooth paired through the distro (mouse/keyboard/headphones), reconnect after suspend | Real-hardware test with the distro service | good-first-issue |
| Printing through the distro's dialog inside the session | Short spike: one test page from a native app | help-wanted |

## Later

No scope or date commitments.

| Item | How to help | Tags |
|---|---|---|
| Screen and output capture over a protocol for external tools (today only the shell's internal capture) | Only with a named use case; large implementation | help-wanted |
| Prove the linux-dmabuf that exo already advertises (v3, seen via `wayland-info` on 2026-12-20) in real video and games. Fix only what fails | Measure with a real player or game per toolkit | help-wanted |
| Inline reply in notifications; SVG icon in the shelf | Per item, with proof in a real app | good-first-issue |
| Product update design (updates Cros, never the host distro) and a pre-update snapshot where the filesystem supports it | Design first; promise a way back only where one exists | help-wanted |
| The distro's GeoClue/location service, when there is a use case | Reuse the distro service, no own backend | good-first-issue |

Deliberately out, by ruling: an own or recommended browser, any app store (not
even a distro-store shortcut), other shells' protocols (layer-shell, external
lockers, third-party foreign-toplevel), and embedded proprietary codecs. All of
that belongs to the host distro or its apps.
