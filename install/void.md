# Cros no Void Linux (piloto Bluebird)

Instalação do pacote `cros` (Ash como sessão Wayland) num Void Linux
glibc x86_64 com runit — o piloto roda no Bluebird, que nunca compila:
o `.xbps` chega pronto da máquina de build.

- Pacote: `cros-160.0.8177.0_1.x86_64.xbps` (~209 MB)
- Instalado: ~609 MB em `/usr/lib/cros-shell` + helpers + sessão
- O pacote puxa as dependências do repositório oficial (rede,
  PipeWire, portal, Python, GL, fontes); a máquina de build resolveu
  tudo pelo xbps, sem lista manual.

## 1. Levar o `.xbps` ao Bluebird

Via rede (do Bluebird, troque `build` pelo host de build):

```sh
scp build:Developer/Cros/Build/dist/cros-160.0.8177.0_1.x86_64.xbps /tmp/
```

Via pendrive: copie o arquivo, monte no Bluebird (`/mnt/usb`) e siga
com o caminho do pendrive no lugar de `/tmp/` abaixo.

## 2. Repositório local e instalação

O xbps instala de um repositório, não de arquivo solto:

```sh
mkdir -p ~/crosrepo
cp /tmp/cros-160.0.8177.0_1.x86_64.xbps ~/crosrepo/
cd ~/crosrepo
xbps-rindex -a *.xbps
sudo xbps-install --repository=$HOME/crosrepo -Sy cros
```

Atualizando para um `.xbps` novo com o **mesmo nome de arquivo**:
apague e reindexe — o `xbps-rindex -a` pula arquivos cuja versão já
está no índice:

```sh
rm -rf ~/crosrepo && mkdir ~/crosrepo
cp /tmp/cros-160.0.8177.0_1.x86_64.xbps ~/crosrepo/
cd ~/crosrepo && xbps-rindex -a *.xbps
sudo xbps-install --repository=$HOME/crosrepo -Sy cros
```

Conferência rápida:

```sh
/usr/lib/cros-shell/chrome --version   # Chromium 160.0.8177.0
command -v cros-session
ls /usr/share/wayland-sessions/cros.desktop /etc/pam.d/cros
```

## 3. Habilitar os serviços runit

O pacote instala os seis serviços desligados em `/etc/sv/`; ligar é
um `ln -s` por serviço (padrão do Void, reversível):

```sh
for s in cros-host-bridge cros-powerd cros-session-manager \
         cros-shill-nm-adapter cros-shim-spaced cros-shim-timedate; do
  sudo ln -s /etc/sv/$s /var/service/$s
done
sv status /var/service/cros-*
```

Com os serviços supervisionados, a sessão detecta sozinha (via D-Bus)
e não sobe os helpers duplicados. Para marcar de forma explícita,
adicione `CROS_HELPERS_MANAGED=1` ao `/etc/cros/features.conf`
(opcional — a detecção automática basta).

Sem os links, nada quebra: a sessão sobe os mesmos daemons como
filhos dela. Os links só trocam "filhos da sessão" por "supervisão do
runit".

## 4. Entrar na sessão

No gerenciador de login gráfico, escolha a sessão **Cros** (ícone de
engrenagem na maioria deles) e entre com seu usuário.

Sem ambiente gráfico, de um TTY (Ctrl+Alt+F2): entre com seu usuário
e rode:

```sh
cros-session
```

O primeiro login cai direto na sessão do usuário, sem OOBE (o
sistema já está instalado). Para encerrar, saia pelo menu do Ash
(power) ou feche a janela no modo aninhado.

## 5. Rollback

Desliga a supervisão, remove o pacote e confere que não sobrou nada:

```sh
sudo rm /var/service/cros-*
sudo xbps-remove cros
ls /usr/lib/cros-shell /etc/sv/cros-powerd   # ambos devem falhar
```

As dependências puxadas na instalação ficam (inofensivas, e outros
programas podem usá-las). Para remover pacotes órfãos depois, revise
com cuidado a lista que este comando propõe antes de confirmar:

```sh
sudo xbps-remove -o
```

## Alternativa: tarball

Quando o xbps não serve (outra distro glibc, teste sem pacote), o
tarball `cros-160.0.8177.0-glibc-x86_64.tar.zst` instala com:

```sh
# extrair precisa do zstd: sudo xbps-install -Sy zstd
tar -xf cros-160.0.8177.0-glibc-x86_64.tar.zst -C /tmp/cros
cd /tmp/cros
sudo ./install.sh --enable-services   # sem a flag, serviços ficam desligados
```

As dependências de runtime são as mesmas do pacote e precisam estar
instaladas à mão. Desinstalar: `sudo ./uninstall.sh` (ou
`sudo /usr/share/cros/uninstall.sh` depois de instalado); o script
remove exatamente o que instalou, segundo o manifesto em
`/var/lib/cros/manifest`.

## Problemas comuns

- `chrome: error while loading shared libraries` — faltam
  dependências; no caminho xbps isso não acontece (elas vêm junto),
  no caminho tarball instale a lista do template (`depends` em
  `cros-packaging/void/srcpkgs/cros/template`).
- `--enable-services` reclama de `/var/service` pendente — o runsvdir
  não está rodando (container, chroot); num Void bootado de verdade
  o link resolve. Reinstale a flag depois que resolver.
- Sessão preta sem GPU — a sessão cai sozinha para renderização por
  software (SwiftShader); aguarde a primeira pintura, que é lenta.
