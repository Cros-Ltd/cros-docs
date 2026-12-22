# Cros on Fedora

Installs the `cros-bin` package (the Ash shell as a Wayland session)
on current Fedora x86_64. The tarball path below installs the same
files. Verified on 2026-12-20 (tarball) and 2026-12-22 (package):
install, a nested session (headless weston + `cros-nested`, private
runtime) with a GTK app opening through exo, and a clean removal.
See `releases/v0.1.0-alpha.md`.

login1 comes from the distro's own `systemd`.
`xwayland-satellite` is packaged officially. Some package names
differ from what you might expect: the Xwayland package is
`xorg-x11-server-Xwayland`, and the `xrdb` package is just `xrdb`.

## 1. Install the package

```sh
curl -LO https://github.com/Cros-Ltd/cros-packaging/releases/download/v0.1.0-alpha/cros-bin-160.0.8177.0-1.fc45.x86_64.rpm
sudo dnf install ./cros-bin-160.0.8177.0-1.fc45.x86_64.rpm
/usr/lib/cros-shell/chrome --version   # Chromium 160.0.8177.0
```

(A Copr repository is planned; it needs the author's Copr account,
so for now the `.rpm` file above is the way in. The exact Copr
steps are in `fedora/README.md` in cros-packaging.)

The package pulls everything it needs from the Fedora repositories:
PipeWire and WirePlumber, NetworkManager, the portal, Python, GL,
fonts, and `alsa-lib`. That last one is required — without it,
`chrome` dies on load (`libasound.so.2` missing) and the session
never starts. No manual list is needed on this path.

Links and files open in the default app of your installation
(mimeapps). Cros does not choose or bundle a browser.

The package installs the systemd helper units disabled. Helpers run
as children of the session by default, which is enough; enabling the
units is optional (see the packaging README in cros-packaging).

## 2. First session

From a TTY, as your user (groups `video audio input`):

```sh
sudo usermod -aG video,audio,input "$USER"   # if you are not in them yet
cros-session
```

Or pick **Cros** in your login manager. Sign out from the Ash menu.
`Ctrl+C` on the TTY ends the session. This is a known limitation until
the dedicated greeter is in place (see ROADMAP).

## 3. Remove

```sh
sudo dnf remove cros-bin
```

System dependencies stay installed, since any Linux desktop uses
them. For a tarball install, use `sudo ./uninstall.sh` instead
(below).

## Alternative: install the tarball by hand

When the package does not fit, the release tarball installs the
same files with a script. You then install the runtime dependencies
yourself:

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

```sh
curl -LO https://github.com/Cros-Ltd/cros-packaging/releases/download/v0.1.0-alpha/cros-160.0.8177.0-glibc-x86_64.tar.zst
sha256sum cros-160.0.8177.0-glibc-x86_64.tar.zst
# expected: 536253a31205a62a6f77fb2b9a80a9336b5268f610d7438b3d6d44ae4ec1d347
tar --zstd -xvf cros-160.0.8177.0-glibc-x86_64.tar.zst -C /tmp/cros
cd /tmp/cros
sudo ./install.sh
```

`--enable-services` only applies to Void (runit). On other distros
the helpers start as children of the session, or through the systemd
units in the cros-helpers examples, as you prefer. Remove a tarball
install with `sudo ./uninstall.sh`; it removes exactly what the
manifest at `/var/lib/cros/manifest` recorded.

## 4. Test without taking over the screen (nested)

To check the session without direct DRM, run it nested under a
headless weston with a private runtime. The host's audio is left
alone. The test PipeWire runs inside the private directory.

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

Without `CROS_FORCE_SOFTWARE_RENDERING=1`, the nested GPU context
fails and Ash aborts during display init. This is a test setup, not
part of the installation. On real hardware (direct DRM) it does not
apply.

## Common problems

- `error while loading shared libraries: libasound.so.2`: `alsa-lib`
  is missing. On the package path that cannot happen (it is a
  dependency); on the tarball path, install the list above.
- Black screen or no seat: your user is not in the `video input`
  groups, or `systemd-logind` is not running. Check with
  `systemctl status systemd-logind`.
- No sound: check `cros-audio status` and make sure the system
  PipeWire is running.
- X11 apps do not open: confirm `xwayland-satellite` is installed
  and check the session log in `~/.local/state/cros/`.
