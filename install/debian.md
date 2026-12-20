# Cros on Debian

Installs from the release tarball (`cros-160.0.8177.0-glibc-x86_64.tar.zst`) on
Debian 13 (trixie) x86_64. Verified on 2026-12-20: native deps, `install.sh`, a
nested session (headless weston + `cros-nested`, private runtime), a GTK app
opening through exo, and a clean `uninstall.sh`. See `releases/v0.1.0-alpha.md`.

Differences on this distro:

- login1 comes from `systemd` (`libsystemd`). The `elogind` package only applies
  to installs without systemd (sysvinit). It conflicts with the default
  `systemd-sysv`, and apt refuses the swap on a standard image.
- The seat is `seatd` + `libseat1`.
- **`xwayland-satellite` is not packaged on Debian 13** (checked on 2026-12-20).
  Native Wayland apps work. Older X11 apps have no bridge until the package
  exists or is built from upstream source. The session degrades gracefully. Its
  log is at `~/.local/state/cros/xwayland-satellite.log`.

## 1. Runtime dependencies

```sh
sudo apt update
sudo apt install \
  dbus libseat1 seatd network-manager \
  pipewire wireplumber \
  libgbm1 libinput10 libnss3 libgtk-3-0 \
  xdg-desktop-portal xdg-desktop-portal-gtk \
  xwayland zstd \
  libasound2t64 polkitd \
  python3-dbus python3-gi \
  xdg-utils xdg-user-dirs x11-xserver-utils \
  fonts-dejavu-core
```

Notes:

- `libasound2t64` is required. Without it, `chrome` dies on load
  (`libasound.so.2` missing) and the session never starts.
- Links and files open in the default app of your installation (mimeapps).
  Cros does not choose or bundle a browser.
- If you have no other desktop, that is enough. If you do, the Cros session
  appears as a **Cros** entry in your login manager.

## 2. Install the tarball

```sh
# after the v0.1.0-alpha release is published:
curl -LO https://github.com/Cros-Ltd/cros-packaging/releases/download/v0.1.0-alpha/cros-160.0.8177.0-glibc-x86_64.tar.zst
sha256sum cros-160.0.8177.0-glibc-x86_64.tar.zst
# expected: 536253a31205a62a6f77fb2b9a80a9336b5268f610d7438b3d6d44ae4ec1d347
tar --zstd -xvf cros-160.0.8177.0-glibc-x86_64.tar.zst -C /tmp/cros
cd /tmp/cros
sudo ./install.sh
/usr/lib/cros-shell/chrome --version   # Chromium 160.0.8177.0
```

`--enable-services` only applies to Void (runit). On other distros the helpers
start as children of the session, or through the systemd units in the
cros-helpers examples, as you prefer.

## 3. First session

From a TTY, as your user (groups `video audio input`):

```sh
sudo usermod -aG video,audio,input "$USER"   # if you are not in them yet
cros-session
```

Or pick **Cros** in your login manager. Sign out from the Ash menu.
`Ctrl+C` on the TTY ends the session. This is a known limitation until the
dedicated greeter is in place (see ROADMAP).

## 4. Remove

```sh
sudo ./uninstall.sh        # or: sudo /usr/share/cros/uninstall.sh
```

This removes exactly what the manifest at `/var/lib/cros/manifest` recorded.
System dependencies stay installed, since any Linux desktop uses them.

## 5. Test without taking over the screen (nested)

To check the session without direct DRM, run it nested under a headless weston
with a private runtime. The host's audio is left alone. The test PipeWire runs
inside the private directory. Debian's weston 13 does not accept `--fake-seat`,
so the command below leaves it out:

```sh
sudo apt install weston wayland-utils
mkdir -p /tmp/cros-west-run && chmod 700 /tmp/cros-west-run
XDG_RUNTIME_DIR=/tmp/cros-west-run weston \
  --backend=headless --socket=weston-headless-0 &
env -u DBUS_SESSION_BUS_ADDRESS \
  CROS_FORCE_SOFTWARE_RENDERING=1 CROS_DISABLE_SANDBOX=1 \
  CROS_ASH_HOST_WINDOW_BOUNDS=1366x768 CROS_SESSION_ON_EXIT=exit \
  XDG_RUNTIME_DIR=/tmp/cros-west-run WAYLAND_DISPLAY=weston-headless-0 \
  cros-nested
```

Without `CROS_FORCE_SOFTWARE_RENDERING=1`, the nested GPU context fails and Ash
aborts during display init. This is a test setup, not part of the installation.
On real hardware (direct DRM) it does not apply.

## Common problems

- `error while loading shared libraries: libasound.so.2`: `libasound2t64` is
  missing (step 1).
- `apt` refuses to install `elogind` alongside the default systemd. This is
  expected on this distro. Use the `systemd-logind` that is already installed.
  `elogind` is only for installs without systemd.
- Black screen or no seat: your user is not in the `video input` groups, or
  `seatd` or `systemd-logind` is not running. Check with
  `systemctl status seatd systemd-logind`.
- No sound: check `cros-audio status` and make sure the system PipeWire is running.
- Older X11 app does not open: expected on Debian 13, since
  `xwayland-satellite` is not packaged. Run the app on the distro's native X11,
  or wait for the package.
