# Cros on Debian

Installs the `cros-bin` package (the Ash shell as a Wayland session)
on Debian 13 (trixie) x86_64. The tarball path below installs the
same files. Verified on 2026-12-20 (tarball) and 2026-12-22
(package): dependencies, a nested session (headless weston +
`cros-nested`, private runtime), a GTK app opening through exo, and
a clean removal. See `releases/v0.1.0-alpha.md`. The same `.deb`
also installs on Ubuntu 24.04+; see `ubuntu.md`.

Differences on this distro:

- login1 comes from `systemd` (`libsystemd`). The `elogind` package
  only applies to installs without systemd (sysvinit). It conflicts
  with the default `systemd-sysv`, and apt refuses the swap on a
  standard image.
- The seat is `seatd` + `libseat1`.
- **`xwayland-satellite` is not packaged on Debian 13** (checked on
  2026-12-20). The package only recommends it, so the install
  proceeds with a warning. Native Wayland apps work. Older X11 apps
  have no bridge until the package exists or is built from upstream
  source. The session degrades gracefully. Its log is at
  `~/.local/state/cros/xwayland-satellite.log`.

## 1. Install the package

```sh
curl -LO https://github.com/Cros-Ltd/cros-packaging/releases/download/v0.1.0-alpha/cros-bin_160.0.8177.0-1_amd64.deb
sudo apt install ./cros-bin_160.0.8177.0-1_amd64.deb
/usr/lib/cros-shell/chrome --version   # Chromium 160.0.8177.0
```

The package pulls everything it needs from the Debian archive:
PipeWire and WirePlumber, NetworkManager, the portal, Python, GL,
fonts, and `libasound2t64`. That last one is required — without it,
`chrome` dies on load (`libasound.so.2` missing) and the session
never starts. No manual list is needed on this path; where Debian
and Ubuntu renamed a package, the dependency accepts either name.

Links and files open in the default app of your installation
(mimeapps). Cros does not choose or bundle a browser.

## 2. First session

From a TTY, as your user (groups `video audio input`):

```sh
sudo usermod -aG video,audio,input "$USER"   # if you are not in them yet
cros-session
```

Or pick **Cros** in your login manager. Sign out from the Ash menu.
`Ctrl+C` on the TTY ends the session. This is a known limitation until
the dedicated greeter is in place (see ROADMAP).

The package installs the systemd helper units disabled. Helpers run
as children of the session by default, which is enough; enabling
the units is optional (see the packaging README in cros-packaging).

## 3. Remove

```sh
sudo apt purge cros-bin
```

`remove` keeps the three configuration files in `/etc`
(`/etc/cros/features.conf`, `/etc/pam.d/cros`, `/etc/pam.d/cros-lock`);
`purge` deletes them too. System dependencies stay either way, since
any Linux desktop uses them.

## Alternative: install the tarball by hand

When the `.deb` does not fit, the release tarball installs the same
files with a script. You then install the runtime dependencies
yourself:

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
alone. The test PipeWire runs inside the private directory. Debian's
weston 13 does not accept `--fake-seat`, so the command below leaves
it out:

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

Without `CROS_FORCE_SOFTWARE_RENDERING=1`, the nested GPU context
fails and Ash aborts during display init. This is a test setup, not
part of the installation. On real hardware (direct DRM) it does not
apply.

## Common problems

- `error while loading shared libraries: libasound.so.2`:
  `libasound2t64` is missing. On the package path that cannot
  happen (it is a dependency); on the tarball path, see the list
  above.
- `apt` refuses to install `elogind` alongside the default systemd.
  This is expected on this distro. Use the `systemd-logind` that is
  already installed. `elogind` is only for installs without systemd.
- Black screen or no seat: your user is not in the `video input`
  groups, or `seatd` or `systemd-logind` is not running. Check with
  `systemctl status seatd systemd-logind`.
- No sound: check `cros-audio status` and make sure the system
  PipeWire is running.
- Older X11 app does not open: expected on Debian 13, since
  `xwayland-satellite` is not packaged. Run the app on the distro's
  native X11, or wait for the package.
