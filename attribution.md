# Attribution to AuraDE

Cros is derived from [AuraDE](https://github.com/Cam396/aurade), by Cam396 and
the AuraDE Contributors (BSD-3-Clause license). Every repo with code, patches,
or recipes from AuraDE ships a `LICENSE` (BSD-3, "Cros Contributors") and a
`NOTICE` with the original AuraDE BSD-3 text in full.

Rules:

- Inherited patches keep their original `From:`/author header.
- Environment variables use the `CROS_` prefix; D-Bus names use `org.cros.*`.
- Binary packages install their licenses under `/usr/share/licenses/cros*/`.
- No name or icon uses Google, ChromeOS, or Chrome trademarks.

Verification: `tools/check-attribution.sh` (in this repo) and `tools/brand-gate.sh`.
