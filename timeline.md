# Timeline: Cros 2026-12-17 to 2026-12-19

Muse agents run through `muse exec` (Opus orchestration). Times come from
`logs/runs.log` (UTC-3). Code and docs were written by Spark 1.3, analyses by
Ember 1.1, all at max effort. See `orchestration.md` for how orchestration works
and `pilot/bluebird-diary.md` for the pilot journal.

| When | What | Agent | Result |
|---|---|---|---|
| 17/12 | Spec rev. 2 (hybrid) and SDD plan approved | Opus + author | MVP = glibc; 11 tasks |
| 17/12 17:46–17:54 | T1+T2: 5 repos + rename-map/brand-gate | Spark (t1-t2, t2-fix) | pytest 13/13; gate 0 |
| 17/12 18:00–18:09 | T3 triage: 177 patches in 4 classes | Spark (t3-triage) | TRIAGE.md (`cdfb3b3`) |
| 17/12 18:02–18:07 | AuraDE × neo-lacros analysis | Ember | Neo base + AuraDE add-ons |
| 17/12 18:15–18:42 | T3 glibc series, no rebase | Spark (t3-series) | 87 OK / 49 FAIL |
| 17/12 18:48–19:18 | R1 rebase up to aurade/0034 + cros/0015 | Spark (r1) | 104 OK / 33 FAIL |
| 17/12 19:22–19:57 | R2 rebase 0034→0076 + cros/0051 | Spark (r2) | 120 OK / 18 FAIL |
| 17/12 20:02–20:35 | R3 rebase 0077→end + cros/0024 | Spark (r3) | 139 OK / 0 FAIL |
| 17/12 20:40–18/12 ~10:38 | T4 build v1 (plain ninja) | Spark (t4-build) | Interrupted at [16399/63018] |
| 18/12 02:24–02:31 | KibaOS/Lumen analysis | Ember | Rejected for MVP; plan B |
| 18/12 09:51 | check-series confirmation run | none | 143 OK / 0 FAIL |
| 18/12 10:38–14:33 | T4 build v2 (`-k 0` passes) | Spark (t4-build-v2) | chrome linked; smoke 7/7 |
| 18/12 14:33–14:38 | docs-process: 4 process docs | Spark | timeline/decisions/build/patches |
| 18/12 14:37–14:45 | fix-nested: SEGV without a display delegate | Spark | `cros/0017`; nested Ash gets past init |
| 18/12 14:51–15:30 | T6 session (launcher, themes, portals) | Spark (t6-session) | suite 14/14; meson + DESTDIR OK |
| 18/12 14:51–15:46 | T5 neutral helpers (12 commits) | Spark (t5-helpers) | pytest 66 host + 66 musl |
| 18/12 14:51–19:56 | T4 portable release (cros-build + sysroot) | Spark (t4-release) | chrome linked; strip 700→400 MB; smoke 7/7 |
| 18/12 15:35–15:49 | T6 OOBE only on first boot | Spark (t6-oobe) | direct login; suite 15/15 |
| 18/12 16:27–16:51 | T5b gaps (audio, session-control, PAM, runit) | Spark (t5b-gaps) | pytest 95; PAM per distro |
| 18/12 16:52–17:00 | T5c generic PAM (`include login`) | Spark (t5c-pam) | 1 file; proven on Void and Debian |
| 18/12 19:57–20:33 | Void e2e: first round in cros-void | Spark (void-e2e) | GREEN headless; 7 defects; `teste-void.sh` |
| 18/12 20:37–21:10 | pkg-void: tarball + `.xbps` `_1` | Spark (pkg-void) | 230 M + 209 M; proven in clean boxes |
| 18/12 ~21:10 | `_1` on Bluebird | author | GPU crash loop on real DRM |
| 18/12 21:15–21:21 | fix-gbm: GBM from system Mesa | Spark (fix-gbm) | rebuild 84 s; package `_2` |
| 18/12 21:28–21:41 | fix-touchpad: libinput + flag | Spark (fix-touchpad) | rebuild 20–38 s; package `_3` |
| 18/12 21:41–23:00 | bluebird-r2: 9 pilot items | Spark (bluebird-r2) | shared root cause; package `_4` |
| 18/12 23:14–19/12 00:50 | fix-myfiles: login loop on `_4` | Spark (fix-myfiles2) | 2 crash fixes; package `_5` |
| 19/12 02:00– | bluebird-r3: native apps, writing, audio (in progress) | Spark (bluebird-r3) | item D committed 02:15; `_6` pending |
| 19/12 02:07–02:13 | Pilot × prior art analysis | Ember (analysis-pilot) | `pilot/labs-lessons.md` |
| 19/12 02:11–02:16 | Product/distro analysis (KibaOS/Lumen) | Ember (analysis-distro) | `specs/product-and-distro.md` |
| 19/12 02:53– | analysis-compat and this docs-process2 | Ember + Spark | Compat in progress; this commit |

State at 19/12 ~03:00: the series has 154 patches, packages `_1` to `_5` are on
the Bluebird, and round 3 is in progress (`_6` pending). Still to check on the
device: the end of the login loop, Files in `$HOME`, battery and volume,
`sudo`, keyboard, language, and the R3 items.
