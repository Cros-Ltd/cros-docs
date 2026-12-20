# Cros on Fedora

Installs from the release tarball (`cros-160.0.8177.0-glibc-x86_64.tar.zst`) on
current Fedora x86_64. Verified on 2026-12-20: native deps, `install.sh`, a
nested session (headless weston + `cros-nested`, private runtime), a GTK app
opening through exo, and a clean `uninstall.sh`. See `releases/v0.1.0-alpha.md`.

login1 comes from the distro's own `systemd`. `xwayland-satellite` is packaged
officially. Some package names differ from what you might expect: the Xwayland
package is `xorg-x11-server-Xwayland`, and the `xrdb` package is just `xrdb`.

## 1. Runtime dependencies

```sh
sudo dnf install \
  dbus-daemon NetworkManager \
  pipewire wireplumber \
  mesa-libgbm libinput nss gtk3 gtk4 \
  xdg-desktop-portal xdg-desktop-portal-gtk \
  xwayland-satellite xorg-x11-server-Xwayland \
  alsa-lib libseat polkit \
  python3-dbus python3-gobject \
  xdg-utils xdg-user-dirs xrdb \
  dejavu-sans-fonts zstd
```

Notes:

- `alsa-lib` is required. Without it, `chrome` dies on load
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
inside the private directory.

```sh
sudo dnf install weston wayland-utils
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

- `error while loading shared libraries: libasound.so.2`: `alsa-lib` is missing
  (step 1).
- Black screen or no seat: your user is not in the `video input` groups, or
  `systemd-logind` is not running. Check with `systemctl status systemd-logind`.
- No sound: check `cros-audio status` and make sure the system PipeWire is running.
- X11 apps do not open: confirm `xwayland-satellite` is installed and check the
  session log in `~/.local/state/cros/`.
