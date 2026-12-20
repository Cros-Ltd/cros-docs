# Decisions: Cros (ledger and spec)

Every `Ruling:` line in the ledger (`progress.md`) and every author decision in
the spec, with date and reason. "Orchestrator" means Opus (plans, orchestrates,
reviews). "Author" is the project owner. "User" means the same person when the
decision is about the product.

| Date | Decision | Who | Why | Cost if wrong |
|---|---|---|---|---|
| 17/12 | Workspace = 5 git repos; T1+T2 in one agent, directly in Repos/ | orchestrator | Tiny, sequential tasks | Redo small files |
| 17/12 | Hybrid base: neo-lacros 160 (DRM/libseat, no Weston) + AuraDE add-ons | user (A) | Newer, lighter, complete | 158→160 rebase wasted |
| 17/12 | Host compositor (Smithay/Weston/labwc) allowed as plan B | user | Exit if direct DRM fails on essentials | None (it is an option) |
| 17/12 | MVP = glibc; musl after MVP | author | Ship the critical path first | Reorder tasks |
| 17/12 | Cros theme active only in the Cros session | author | Leave other sessions alone | Reorder tasks |
| 17/12 | Nothing precompiled; everything built from source | orchestrator | Reproducibility and trust in the pin | Reorder tasks |
| 17/12 | Only `xwayland-satellite`; no sommelier | orchestrator | One process, simple, tested | Reorder tasks |
| 17/12 | No platform2 daemons; QoL "works on install" | orchestrator | Priority on install-and-use | Reorder tasks |
| 17/12 | NetworkManager and PipeWire are required dependencies | author | Real network and audio through bridges | Rewrite bridges for another backend |
| 17/12 | Accounts = standard Linux users; own greeter after MVP | author | Session already works with any display manager | Login and OOBE rework |
| 17/12 | IBus/fcitx5/CJK out of MVP | author | Layout and compose are enough | Reopen IME scope |
| 17/12 | neo-lacros declared license (BSD-3) is fine, no blocker | author | PKGBUILDs declare BSD-3; credit in NOTICE | Remove code if the author objects |
| 17/12 | Continue on `t3-triage` without a new worktree (T3 and T4) | orchestrator | Line already off main; keep going | Move 1 commit / commits to their own branch |
| 17/12 | Shell scripts without a committed TDD suite | orchestrator | Verification = real runs; repo has no harness | No automatic regression check |
| 17/12 | Map extended with AuraDe/auraDe/Aurade/AURADE variants | orchestrator | The corpus needs them; the map was "minimal" | Inconsistent future rename (low) |
| 17/12 | Temporary `.brand-gate-ignore` for 0032+0034 and `SERIES*` | orchestrator | DROP hunks cannot be edited; the manifest lists the range | Gate blind for 2 files / SERIES (low) |
| 17/12 | Out dir outside src (`Build/out-glibc`) | orchestrator | neo-lacros PKGBUILD pattern | Re-gen inside src |
| 17/12 | Toolchain = Chromium's prebuilt clang and rust + nix deps | orchestrator | Hermetic where it matters, system where it does not | Switch to nixpkgs clang |
| 18/12 | Fixes as `.patch` files (1 commit per patch) + `cros-fix` on top of src | orchestrator | Append-only; build.sh tolerates extras; check-series would destroy src | Manual rebase of the 8 |
| 18/12 | Skrifa FAILED treated as transient under `-j20` | orchestrator | Isolated rebuild passes with no change | 1 pass lost if it reappears |
| 18/12 | Dev build only validates patches; the package requires a release with a portable sysroot | orchestrator | Dev binary has a /nix/store interpreter | Binary that does not run outside NixOS |
| 18/12 | Ash + browser = single `cros-shell` package (no Lumen surgery) | author | Splitting would require a Chromium fork | Maintain our own fork to split |
| 18/12 | Shell-only mode on by default (`CROS_SHELL_ONLY=1`) | author | Ash neither opens nor restores the browser | Change the default in session |
| 18/12 | Links and files open in the distro's default app (`xdg-open`) | author | Browsers as native apps | Port our own handlers |
| 18/12 | First-class apps including Flatpak (`XDG_DATA_DIRS` + portals) | author | Launcher and shelf cover everything installed | Incomplete launcher |
| 18/12 | KibaOS/Lumen = plan B, only if the pilot exceeds 4 GB | author | The cut removes the exo/WebUI that Cros keeps | Switch base and lose Files/login |
| 18/12 | Delete dev trees (`out-glibc`, `dest-glibc`, `src-160`) after the release passes | user | Disk; dev has served its purpose | Recreate from tarball (~1h) |
| 18/12 | Integration with the system = one generic Linux pattern; PAM does `include login` | user | One rule for all distros | A distro without `/etc/pam.d/login` needs a documented override |
| 18/12 | OOBE only on first boot; an installed system goes straight to the session | author (spec) | An installed system is not new; `CROS_FIRST_BOOT=1` shows the full flow | Re-enable OOBE where needed |
| 18/12 | Hide Play Store/ARC and store-style discovery when ARC is off | user | No Google Play, no store storefront | Show it again if ARC ever comes in |
| 18/12 | Display name = GECOS or login, never `@local.cros` visible; internal id kept | user | The id is a profile key, not a person's name | Rename wherever the id leaks |
| 18/12 | Account id = `USER@hostname`, written on first login (revoked the same day) | user | Readable id tied to the machine | New profile if the file disappears |
| 18/12 | Account id format OPEN (hostname × choice at welcome × stable hash) | user | A rushed decision goes bad; decide in brainstorming | Changing the format migrates the profile |
| 18/12 | No autostart via `~/.bash_profile`; direct boot only through the greeter (Task 11) | user | A dotfile workaround is not a login | MVP = TTY + `cros-session` until then |
| 18/12 | Cros does not ship a browser: hide it from launcher/shelf; links go to the distro default via xdg | user | An engine without codecs is a poor browser; the shell base stays | Port our own handlers |
| 18/12 | User files = real XDG/FHS folders; screenshots in `Pictures/Screenshots` | user | Nothing of the user's is stuck in the profile | Migrate whatever is left behind |
| 18/12 | Task 11: session without a controlling TTY, `SIGINT` ignored, exit only from the menu | user | `Ctrl+C` on the TTY kills the session today | Keep the documented containment until then |
| 18/12 | Test in a container with its own PipeWire and WirePlumber (private runtime), never the host's | user | The Ash test session changed the host's Plasma | Assume a leak until the fix is in |
| 19/12 | Neutrality reaffirmed: no choosing, no recommending, no bundled browser; docs and UI without brands | user | Avoids license and codec problems | Review any text that names a brand |
| 19/12 | Permission to test freely while the user sleeps (includes installing `_N` on the Bluebird) | user | The pilot does not stop overnight | Revert the package if it breaks use |
| 19/12 | Scope = "MVP polish" and "Full desktop" horizons; Distro later; account id decided by the author | user | The distro needs the author's opinion | Reopen the Distro horizon immediately |
| 19/12 | NO store of any kind (not even a "Software" shortcut); hardware report on demand | user | A store is not the shell's job | Revoke the roadmap P2 line that planned the shortcut |
