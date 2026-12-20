# Cros no Arch Linux

Instalação pelo tarball release (`cros-160.0.8177.0-glibc-x86_64.tar.zst`)
num Arch Linux x86_64 com glibc atual. Prova registrada em 2026-12-20:
deps nativos + `install.sh` + sessão aninhada (weston headless +
`cros-nested`, runtime privado) + app GTK abrindo pelo exo +
`uninstall.sh` limpo. Ver `releases/v0.1.0-alpha.md`.

Nesse dia, o Arch não tinha pacote `elogind` nos repositórios oficiais:
o login1 vem do `systemd` (pacote base) e o seat do `seatd` (que fornece
a libseat). O `xwayland-satellite` é empacotado oficialmente.

## 1. Dependências de runtime

```sh
sudo pacman -Syu --needed \
  dbus systemd seatd networkmanager \
  pipewire wireplumber \
  mesa libinput nss gtk3 gtk4 \
  xdg-desktop-portal xdg-desktop-portal-gtk \
  xwayland-satellite xorg-xwayland \
  alsa-lib libgbm polkit \
  python-dbus python-gobject \
  xdg-utils xdg-user-dirs xorg-xrdb \
  ttf-dejavu zstd
```

Notas:

- `alsa-lib` é obrigatório: sem ele o `chrome` morre ao carregar
  (`libasound.so.2` ausente) e a sessão nem sobe.
- Links e arquivos abrem no app padrão da sua instalação (mimeapps);
  o Cros não escolhe nem embarca navegador.
- Sem outro desktop é o bastante; com outro desktop, a sessão Cros
  aparece como entrada **Cros** no gerenciador de login.

## 2. Instalar o tarball

```sh
# depois que o release v0.1.0-alpha estiver publicado:
curl -LO https://github.com/Cros-Ltd/cros-packaging/releases/download/v0.1.0-alpha/cros-160.0.8177.0-glibc-x86_64.tar.zst
sha256sum cros-160.0.8177.0-glibc-x86_64.tar.zst
# esperado: 536253a31205a62a6f77fb2b9a80a9336b5268f610d7438b3d6d44ae4ec1d347
tar --zstd -xvf cros-160.0.8177.0-glibc-x86_64.tar.zst -C /tmp/cros
cd /tmp/cros
sudo ./install.sh
/usr/lib/cros-shell/chrome --version   # Chromium 160.0.8177.0
```

`--enable-services` só faz sentido no Void (runit); nas outras distros
os helpers sobem como filhos da sessão (ou via unidades systemd dos
exemplos em cros-helpers, a seu critério).

## 3. Primeira sessão

Num TTY, já como seu usuário (grupos `video audio input`):

```sh
usermod -aG video,audio,input "$USER"   # se ainda não estiver neles
cros-session
```

Ou escolha **Cros** no gerenciador de login. Saia pelo menu do Ash —
`Ctrl+C` no TTY encerra a sessão (limitação conhecida até o greeter
próprio; ver ROADMAP).

## 4. Remover

```sh
sudo ./uninstall.sh        # ou: sudo /usr/share/cros/uninstall.sh
```

Remove exatamente o que o manifesto em `/var/lib/cros/manifest`
registrou. As dependências do sistema ficam (são padrão de qualquer
desktop Linux).

## 5. Testar sem ocupar a tela (aninhado)

Para provar a sessão sem DRM direto, rode aninhada com weston headless
e runtime privado (áudio do host intocado — o PipeWire do teste é
próprio, dentro do diretório privado):

```sh
sudo pacman -S --needed weston wayland-utils
mkdir -p /tmp/cros-west-run && chmod 700 /tmp/cros-west-run
XDG_RUNTIME_DIR=/tmp/cros-west-run weston \
  --backend=headless --socket=weston-headless-0 &
env -u DBUS_SESSION_BUS_ADDRESS \
  CROS_FORCE_SOFTWARE_RENDERING=1 CROS_DISABLE_SANDBOX=1 \
  CROS_ASH_HOST_WINDOW_BOUNDS=1366x768 CROS_SESSION_ON_EXIT=exit \
  XDG_RUNTIME_DIR=/tmp/cros-west-run WAYLAND_DISPLAY=weston-headless-0 \
  cros-nested
```

Sem `CROS_FORCE_SOFTWARE_RENDERING=1` o contexto de GPU aninhado
falha e o Ash aborta na inicialização de display — é o ambiente de
teste, não a instalação. Em hardware real (DRM direto) isso não se
aplica.

## Problemas comuns

- `error while loading shared libraries: libasound.so.2` — faltou
  `alsa-lib` (passo 1).
- Tela preta/sem seat — usuário fora dos grupos `video input`, ou
  `seatd`/logind parados: `systemctl status systemd-logind seatd`.
- Sem som — `cros-audio status` e o PipeWire do sistema em pé.
- Apps X11 não abrem — confira `xwayland-satellite` instalado e o log
  da sessão em `~/.local/state/cros/`.
