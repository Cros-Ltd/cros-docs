# How orchestration works

Who does what in the Cros project, and where the evidence for each step lives.
In effect since 2026-12-17. No exception recorded through 2026-12-19.

## Roles

- **Opus (orchestrator).** Plans, writes the briefs, reviews each delivery,
  verifies the result, and pushes. It is the only one that publishes. Every
  agent commit is created unpushed and goes to the remote only after Opus
  verifies it.
- **Muse Spark 1.3 (max effort).** Writes code and docs: patches, session,
  helpers, packaging, and these process documents. One agent per task, each
  with its own brief.
- **Muse Ember 1.1 (max effort).** Analyzes the prior art in `Labs/` before any
  design decision: hybrid base, KibaOS/Lumen, pilot vs. prior art,
  product/distro, compatibility. Analysis reads everything and writes only to
  its report.
- **Author.** Makes product decisions (dated rulings in `progress.md`), installs
  and tests on the Bluebird, and gives final acceptance. Checking on the device
  is always the acceptance criterion. A test box proves the mechanism, not the
  hardware.

## Trail per task

Every task leaves four traces, always in the same places:

1. Brief in `.superpowers/sdd/<plan>/briefs/<task>.md` (scope, required
   verification, "no stash, no subagents").
2. `START`/`END` line with model and effort in `logs/runs.log` (times in UTC-3;
   this is the source for `timeline.md`).
3. Report in `reports/<task>.md`: cause, fix, real execution evidence, and what
   to check on the device.
4. Small commits on `main` in each repo (one per component or item), with a
   clean tree at the end.

Product and orchestrator decisions go to the ledger (`progress.md`, `Ruling:`
lines) and from there to `decisions.md`.

## Hard rules

- Agents never push. Opus verifies and publishes.
- No stash and no subagents in execution tasks. The agent works inline in the
  given repo and hands back a clean tree.
- Disposable boxes for risky work: `cros-void` (build, packaging, testing),
  `cros-build` (release), and clean boxes per round (`cros-void-clean`,
  `cros-void-tar`) for the install, verify, remove check.
- The pilot device belongs to the author. In this round the author installed and
  tested on the Bluebird. The agents worked in boxes and read device logs over
  `ssh` (read-only). The author authorized installing `_N` overnight (ruling
  19/12), but in practice no agent needed it.
- Quality gates per task: repo suites, `shellcheck`, `brand-gate.sh`, and
  `check-attribution.sh`. Real output is pasted into the report. Nothing is
  reported as "should pass".
