# Instalar o Cros num sistema real e mínimo

Spec e guia de instalação do Cros numa distro **mínima** (sem outro desktop),
validado no piloto: **Bluebird** (Celeron N4000, 4 GB, eMMC 29 GB) com
**Void Linux glibc + runit**.

## 1. Spec: o que o sistema precisa ter

| Camada | Requisito | Por quê |
|---|---|---|
| Kernel | Linux ≥ 5.15 com DRM/KMS (i915, amdgpu, …) | o Ash desenha direto na tela via DRM |
| libc | glibc ≥ 2.25 | o binário de release exige no máximo `GLIBC_2.25` |
| Init | systemd, runit ou dinit | o Cros traz serviços para os três; sem gerenciador, `cros-helpers-run` |
| Seat | **elogind** (ou systemd-logind) | acesso a tela/teclado sem root (libseat) + `login1` (suspender, bloquear) |
| Entrada | libinput | touchpad via libinput (tap, rolagem de 2 dedos); o binário linka `libinput.so.10` |
| Barramento | dbus (sistema e sessão) | pontes e session_manager falam D-Bus |
| Rede | NetworkManager | página de rede, Wi-Fi e bandeja |
| Áudio | PipeWire + WirePlumber | som e volume do Ash (`cros-audio` garante o stack) |
| Gráficos | mesa-dri (+ Vulkan/VA-API da GPU) | aceleração; sem GPU cai em SwiftShader |
| Apps X11 | xwayland-satellite + Xwayland | apps X11 antigos |
| Portais | xdg-desktop-portal (+ -gtk) | Flatpak, abrir/salvar arquivos |
| PAM | `/etc/pam.d/login` da distro | o Cros faz `include login`, sem pilha própria |
| Usuário | conta Linux normal nos grupos `video audio input network` (+ `wheel` p/ admin) | conta local, sem conta Google |
| Disco | ~700 MB para o Cros; 4 GB de RAM é suficiente | |

**Não precisa:** outro desktop, display manager, Weston, systemd, conta Google,
daemons do ChromiumOS.

## 1.5. Distros com prova registrada

Provas em caixa limpa (deps nativas + tarball + sessão aninhada +
app GTK pelo exo + remoção limpa), em 2026-12-20, para o release
`v0.1.0-alpha`. Guias completos em `arch.md`, `fedora.md`, `debian.md`
e `void.md` nesta pasta.

| Distro | Caminho | login1/seat | xwayland-satellite | Estado |
|---|---|---|---|---|
| Void (glibc, runit) | pacote `.xbps` | elogind + libseat | empacotado | piloto em hardware real (Bluebird) |
| Arch Linux | tarball | systemd (logind) + seatd | empacotado | prova de caixa PASS |
| Fedora | tarball | systemd (logind) + libseat | empacotado | prova de caixa PASS |
| Debian 13 | tarball | systemd (logind) + seatd/libseat1 | **não empacotado** (X11 sem ponte) | prova de caixa PASS com essa ressalva |

O binário é o mesmo nos quatro casos (glibc, `GLIBC_2.25` no máximo);
o que muda é o nome do pacote de cada peça. Sem `alsa-lib`
(`libasound2t64` no Debian) o `chrome` não carrega — item obrigatório
em qualquer distro.

## 2. Preparar uma Void mínima (base-system)

Como root:

```sh
xbps-install -Syu xbps && xbps-install -Syu
xbps-install -Sy elogind libseat libinput dbus NetworkManager \
  pipewire wireplumber xdg-desktop-portal xdg-desktop-portal-gtk \
  xwayland-satellite xorg-server-xwayland nss gtk+3 \
  mesa-dri vulkan-loader mesa-vulkan-intel intel-video-accel alsa-lib \
  python3-dbus python3-gobject upower xrdb \
  dejavu-fonts-ttf noto-fonts-ttf

for s in dbus elogind NetworkManager; do ln -sf /etc/sv/$s /var/service/; done
usermod -aG video,audio,input,network SEU_USUARIO
```

GPU AMD: troque `mesa-vulkan-intel intel-video-accel` por `mesa-vulkan-radeon mesa-vaapi`.

## 3. Instalar o Cros

**Pacote xbps (recomendado):**

```sh
# no PC de build: Build/dist/cros-*.xbps → copie para o alvo (scp ou pendrive)
mkdir -p ~/cros-repo && mv cros-*.xbps ~/cros-repo/
xbps-rindex -a ~/cros-repo/*.xbps
sudo xbps-install -R ~/cros-repo cros
```

**Tarball (qualquer distro glibc):**

```sh
tar xf cros-160.0.8177.0-glibc-x86_64.tar.zst
sudo ./install.sh                 # instala em /usr, registra os arquivos
sudo ./install.sh --enable-services   # opcional: ativa os serviços do init
```

## 4. Primeira sessão

Sem display manager, entre no TTY com seu usuário e rode:

```sh
cros-session
```

Em sistema já instalado o Cros entra direto na sua sessão (sem boas-vindas).
Para a experiência de primeira instalação: `CROS_FIRST_BOOT=1 cros-session`.

Com display manager (greetd, SDDM, LightDM): escolha **Cros** na lista de sessões.

**Começar sozinho no TTY1** (opcional), no `~/.bash_profile`:

```sh
[ "$(tty)" = /dev/tty1 ] && exec cros-session
```

## 5. Conferir

```sh
sv status dbus elogind NetworkManager
/usr/lib/cros-shell/chrome --version     # Chromium 160.0.8177.0
cros-audio status
loginctl seat-status seat0 | head
```

Logs da sessão: `~/.local/state/cros/` e `/tmp/cros-*.log`.

## 6. Remover / voltar atrás

```sh
sudo xbps-remove -R cros        # ou: sudo ./uninstall.sh
rm -f ~/.bash_profile.cros-backup   # se tiver mexido no autostart
```

Os pacotes do sistema (elogind, PipeWire, NetworkManager) ficam; são padrão de
qualquer desktop Linux.

## 7. Problemas comuns

| Sintoma | Causa provável | Ação |
|---|---|---|
| Tela preta ao iniciar | sem seat | `sv status elogind`; usuário nos grupos `video input` |
| "Failed to find drm render node" | driver mesa ausente | instale `mesa-dri` da sua GPU |
| Sem som | PipeWire parado | `cros-audio ensure` |
| Wi-Fi sem redes | NetworkManager parado | `ln -s /etc/sv/NetworkManager /var/service/` |
| Login recusa senha certa | distro sem `/etc/pam.d/login` | crie `/etc/pam.d/cros` incluindo a pilha de login da distro |
