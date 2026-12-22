# Installing Cros on a real, minimal system

Spec and install guide for Cros on a **minimal** distro (no other desktop),
verified on the pilot: a **Bluebird** (Celeron N4000, 4 GB RAM, 29 GB eMMC) with
**Void Linux glibc + runit**.

## 1. Spec: what the system needs

| Layer | Requirement | Why |
|---|---|---|
| Kernel | Linux ≥ 5.15 with DRM/KMS (i915, amdgpu, …) | Ash draws directly to the screen via DRM |
| libc | glibc ≥ 2.25 | the release binary needs at most `GLIBC_2.25` |
| Init | systemd, runit, or dinit | Cros ships services for all three. Without a manager, `cros-helpers-run` |
| Seat | **elogind** (or systemd-logind) | screen and keyboard access without root (libseat), plus `login1` (suspend, lock) |
| Input | libinput | touchpad via libinput (tap, two-finger scrolling). The binary links `libinput.so.10` |
| Bus | dbus (system and session) | the bridges and session_manager talk over D-Bus |
| Network | NetworkManager | network page, Wi-Fi, and tray |
| Audio | PipeWire + WirePlumber | Ash sound and volume (`cros-audio` sets up the stack) |
| Graphics | mesa-dri (+ the GPU's Vulkan/VA-API) | acceleration. Without a GPU it falls back to SwiftShader |
| X11 apps | xwayland-satellite + Xwayland | older X11 apps |
| Portals | xdg-desktop-portal (+ -gtk) | Flatpak, open and save file dialogs |
| PAM | the distro's `/etc/pam.d/login` | Cros does `include login` and has no PAM stack of its own |
| User | a normal Linux account in the groups `video audio input network` (+ `wheel` for admin) | local account, no Google account |
| Disk | ~700 MB for Cros; 4 GB of RAM is enough | |

**Not needed:** another desktop, a display manager, Weston, systemd, a Google
account, ChromiumOS daemons.

## 1.5. Distros with recorded verification

Verified in clean boxes (native deps, tarball, nested session, GTK app through
exo, clean removal) on 2026-12-20 for the `v0.1.0-alpha` release, and again
on 2026-12-22 through the native packages below (built from the same release
tarball). Full guides are in `arch.md`, `fedora.md`, `debian.md`, `ubuntu.md`,
and `void.md` in this folder. Installation is package-first now; the tarball
path stays as the fallback in each guide.

| Distro | Path | login1/seat | xwayland-satellite | Status |
|---|---|---|---|---|
| Void (glibc, runit) | `.xbps` package | elogind + libseat | packaged | pilot on real hardware (Bluebird) |
| Arch Linux | `cros-bin` package (AUR-ready, build locally until published) | systemd (logind) + seatd | packaged | clean-box check PASS |
| Fedora | `cros-bin` RPM (Copr planned, author account needed) | systemd (logind) + libseat | packaged | clean-box check PASS |
| Debian 13 | `cros-bin` `.deb` | systemd (logind) + seatd/libseat1 | **not packaged** (no X11 bridge) | clean-box check PASS, with that caveat |
| Ubuntu 24.04 | `cros-bin` `.deb` (same file as Debian) | systemd (logind) + seatd/libseat1 | **not packaged** (no X11 bridge) | clean-box check PASS, with that caveat |

The binary is the same in all five cases (glibc, at most `GLIBC_2.25`). Only the
package names for each component change. Without `alsa-lib` (`libasound2t64` on
Debian/Ubuntu), `chrome` does not load. It is required on every distro, and
every native package depends on it, so the package path cannot miss it.

## 2. Prepare a minimal Void (base system)

As root:

```sh
xbps-install -Syu xbps && xbps-install -Syu
xbps-install -Sy elogind libseat libinput dbus NetworkManager \
  pipewire wireplumber xdg-desktop-portal xdg-desktop-portal-gtk \
  xwayland-satellite xorg-server-xwayland nss gtk+3 \
  mesa-dri vulkan-loader mesa-vulkan-intel intel-video-accel alsa-lib \
  python3-dbus python3-gobject upower xrdb \
  dejavu-fonts-ttf noto-fonts-ttf

for s in dbus elogind NetworkManager; do ln -sf /etc/sv/$s /var/service/; done
usermod -aG video,audio,input,network YOUR_USER
```

AMD GPU: replace `mesa-vulkan-intel intel-video-accel` with `mesa-vulkan-radeon mesa-vaapi`.

## 3. Install Cros

**xbps package (recommended):**

```sh
# on the build PC: Build/dist/cros-*.xbps → copy to the target (scp or USB stick)
mkdir -p ~/cros-repo && mv cros-*.xbps ~/cros-repo/
xbps-rindex -a ~/cros-repo/*.xbps
sudo xbps-install -R ~/cros-repo cros
```

**Tarball (any glibc distro):**

```sh
tar xf cros-160.0.8177.0-glibc-x86_64.tar.zst
sudo ./install.sh                 # installs into /usr and records the files
sudo ./install.sh --enable-services   # optional: enables the init services
```

## 4. First session

Without a display manager, log in on a TTY with your user and run:

```sh
cros-session
```

On a system that is already installed, Cros goes straight into your session,
with no welcome flow. To see the first-install experience, run
`CROS_FIRST_BOOT=1 cros-session`.

With a display manager (greetd, SDDM, LightDM), pick **Cros** from the session list.

**Start automatically on TTY1** (optional), in `~/.bash_profile`:

```sh
[ "$(tty)" = /dev/tty1 ] && exec cros-session
```

## 5. Check

```sh
sv status dbus elogind NetworkManager
/usr/lib/cros-shell/chrome --version     # Chromium 160.0.8177.0
cros-audio status
loginctl seat-status seat0 | head
```

Session logs: `~/.local/state/cros/` and `/tmp/cros-*.log`.

## 6. Remove or roll back

```sh
sudo xbps-remove -R cros        # or: sudo ./uninstall.sh
rm -f ~/.bash_profile.cros-backup   # if you changed the autostart
```

System packages (elogind, PipeWire, NetworkManager) stay. They are standard for
any Linux desktop.

## 7. Common problems

| Symptom | Likely cause | Action |
|---|---|---|
| Black screen at startup | no seat | `sv status elogind`; the user is in the `video input` groups |
| "Failed to find drm render node" | mesa driver missing | install `mesa-dri` for your GPU |
| No sound | PipeWire not running | `cros-audio ensure` |
| No Wi-Fi networks | NetworkManager not running | `ln -s /etc/sv/NetworkManager /var/service/` |
| Login rejects the right password | distro has no `/etc/pam.d/login` | create `/etc/pam.d/cros` that includes the distro's login stack |
