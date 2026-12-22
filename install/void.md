# Cros on Void Linux (Bluebird pilot)

Installs the `cros` package (Ash as a Wayland session) on Void Linux glibc x86_64
with runit. The pilot runs on the Bluebird, which never compiles anything. The
`.xbps` arrives ready from the build machine.

- Package: `cros-160.0.8177.0_8.x86_64.xbps` (~230 MB; `build-all.sh`
  in cros-packaging rebuilds it from the release tarball into `dist/`)
- Installed size: ~609 MB in `/usr/lib/cros-shell`, plus helpers and the session
- The package pulls its dependencies from the official repository (network,
  PipeWire, portal, Python, GL, fonts). The build machine resolved everything
  through xbps, with no manual list.

## 1. Get the `.xbps` to the Bluebird

Over the network (run this on the Bluebird, and replace `build` with your build host):

```sh
scp build:Developer/Cros/Build/dist/cros-160.0.8177.0_8.x86_64.xbps /tmp/
```

From a USB stick: copy the file, mount the stick on the Bluebird (`/mnt/usb`),
and use the stick's path in place of `/tmp/` in the steps below.

## 2. Local repository and install

xbps installs from a repository, not from a loose file:

```sh
mkdir -p ~/crosrepo
cp /tmp/cros-160.0.8177.0_8.x86_64.xbps ~/crosrepo/
cd ~/crosrepo
xbps-rindex -a *.xbps
sudo xbps-install --repository=$HOME/crosrepo -Sy cros
```

To update to a new `.xbps` with the **same file name**, delete the repository
and reindex it. `xbps-rindex -a` skips files whose version is already in the index:

```sh
rm -rf ~/crosrepo && mkdir ~/crosrepo
cp /tmp/cros-160.0.8177.0_8.x86_64.xbps ~/crosrepo/
cd ~/crosrepo && xbps-rindex -a *.xbps
sudo xbps-install --repository=$HOME/crosrepo -Sy cros
```

Quick check:

```sh
/usr/lib/cros-shell/chrome --version   # Chromium 160.0.8177.0
command -v cros-session
ls /usr/share/wayland-sessions/cros.desktop /etc/pam.d/cros
```

## 3. Enable the runit services

The package installs six disabled services under `/etc/sv/`. Enabling one is a
single `ln -s` per service. This is standard for Void and easy to reverse:

```sh
for s in cros-host-bridge cros-powerd cros-session-manager \
         cros-shill-nm-adapter cros-shim-spaced cros-shim-timedate; do
  sudo ln -s /etc/sv/$s /var/service/$s
done
sv status /var/service/cros-*
```

When the services are supervised, the session detects them on its own (over
D-Bus) and does not start duplicate helpers. To set this explicitly, add
`CROS_HELPERS_MANAGED=1` to `/etc/cros/features.conf`. This is optional, since
automatic detection is enough.

Without the links, nothing breaks. The session starts the same daemons as its
own children. The links only change them from "session children" to "supervised
by runit".

## 4. Sign in to the session

In a graphical login manager, pick the **Cros** session (a gear icon on most of
them) and sign in with your user.

Without a graphical environment, log in on a TTY (Ctrl+Alt+F2) with your user and run:

```sh
cros-session
```

The first login goes straight into the user's session, with no OOBE, because
the system is already installed. To exit, sign out from the Ash power menu, or
close the window in nested mode.

## 5. Rollback

This turns off supervision, removes the package, and checks that nothing is left over:

```sh
sudo rm /var/service/cros-*
sudo xbps-remove cros
ls /usr/lib/cros-shell /etc/sv/cros-powerd   # both should fail
```

Dependencies pulled in at install time stay (they are harmless, and other
programs may use them). To remove orphaned packages later, review the list that
this command proposes before you confirm:

```sh
sudo xbps-remove -o
```

## Alternative: tarball

When xbps does not fit (another glibc distro, or a test without the package),
install the tarball `cros-160.0.8177.0-glibc-x86_64.tar.zst`:

```sh
# extracting needs zstd: sudo xbps-install -Sy zstd
tar -xf cros-160.0.8177.0-glibc-x86_64.tar.zst -C /tmp/cros
cd /tmp/cros
sudo ./install.sh --enable-services   # without the flag, services stay disabled
```

The runtime dependencies are the same as for the package. You have to install
them by hand. To uninstall, run `sudo ./uninstall.sh` (or
`sudo /usr/share/cros/uninstall.sh` after installing). The script removes
exactly what it installed, as listed in the manifest at `/var/lib/cros/manifest`.

## Common problems

- `chrome: error while loading shared libraries`: dependencies are missing. The
  xbps path does not hit this, since the dependencies come with the package. On
  the tarball path, install the list from the template (`depends` in
  `cros-packaging/void/srcpkgs/cros/template`).
- `--enable-services` complains that `/var/service` is missing: runsvdir is not
  running (container or chroot). On a Void system booted for real, the link
  works. Run the flag again once that is fixed.
- Black screen with no GPU: the session falls back to software rendering on its
  own (SwiftShader). Wait for the first paint, which is slow.
