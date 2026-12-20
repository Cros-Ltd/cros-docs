# Contributing to cros-docs

`cros-docs` is the Cros documentation hub: install guides per distro,
minimum-system spec, build process, decisions ledger, product/compatibility
specs, pilot lessons, roadmap, and the brand/attribution gates in `tools/`.

General rules (commit style, DCO, gates, ground rules) are at the bottom of
this file.

## Set up

No build needed. The gates and their tests are the moving parts:

```sh
./tools/brand-gate.sh <path...>
./tools/check-attribution.sh <repo...>
python3 -m pytest tools/ -q
```

## Writing rules

- Product tone is pt-BR + EN where the document is bilingual (see
  `ROADMAP.md`); install guides and specs follow the existing language of
  each file.
- Cros is a Linux desktop for any PC. Never call Cros or its users
  "Chromebook"; that word is only for real Chromebook hardware.
- Never name or recommend a browser. Links/files open with the distro
  default app. There is no store. Widevine/codecs are the distro's job.
- Record outcomes honestly: PASS/partial/FAIL with the reason, per distro
  and per check. No distro horizon commitments in the roadmap.
- New paths containing mandated upstream lane names go in
  `.brand-gate-ignore` with a one-line reason, mirroring existing entries.


## Commit style and DCO

One logical change per commit. Prefix with the area, imperative mood, no
period at the end:

```
session: resolve XDG user dirs, pin stock Files UI
patch: fix shelf matching for X11 windows
void: cros rev _9 (refresh tarball checksum)
docs: add Fedora install guide
```

Sign off every commit with the Developer Certificate of Origin:

```
git commit -s
Signed-off-by: Your Name <you@example.com>
```

Use a real name and an email you control (GitHub noreply addresses are fine).
Unsigned commits will be asked to be resent.

## Brand and attribution gates

Cros keeps upstream attribution visible and product naming clean:

- `cros-docs/tools/brand-gate.sh <path>` must pass for your paths.
- `cros-docs/tools/check-attribution.sh <repo>` must pass: LICENSE stays, and
  NOTICE keeps the AuraDE credit (https://github.com/Cam396/aurade).
- Third-party code keeps its original license and NOTICE entries. BSD-3 code
  may be reused with attribution; GPL code from other projects is read as
  design reference only and must not be copied into Cros (all Cros repos are
  BSD-3-Clause).

## Ground rules (all repos)

- Cros is a Linux desktop for any PC. It does not choose, recommend, or ship
  a browser: links and files open with the distro default app (xdg-open /
  mimeapps, never named in Cros docs or UI).
- There is no app store in Cros, not even a shortcut to the distro store.
- Widevine, proprietary codecs and similar are the distro's job; Cros does
  not embed or download proprietary CDM/codecs.
- Integration with the host system uses generic Linux standards (D-Bus,
  logind/elogind, NetworkManager, PipeWire, PAM `include login`). Distro
  specifics only when unavoidable, documented in cros-docs.
- Session/container tests must use a private runtime dir
  (`cros-nested` default) with their own PipeWire — never touch the host
  `/run/user/1000` audio stack.
- Never commit secrets, tokens, passwords, private IPs, personal hostnames,
  or personal home paths.
- Product language: Cros users are Linux desktop users. "Chromebook" refers
  only to real Chromebook hardware (e.g. a de-Googled Chromebook used as a
  test machine), never to Cros itself or its users.
