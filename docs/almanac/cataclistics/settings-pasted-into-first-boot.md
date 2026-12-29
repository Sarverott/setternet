# Settings were pasted into the first boot's shell

- **Met:** 2026-12-29, #80, Sett's review of `scripts/builders/openwrt/gateway/uci-defaults.sh`.
- **Topic:** [security](../solutions/security.md)

## What happened

The OpenWrt images were made by filling a shell script's placeholders (`@WG_DNS@`,
`@WAN_IP@`, ...) with the lab's settings, by text replacement, and baking the script into
the image, where it ran as root on the first boot. A setting holding a quote, for example
`LAB_WG_DNS` set to `1.1.1.1'; reboot; '`, would have become a command on the gateway. The
same script carried a multi-line uci batch as a heredoc, and the Taskfiles and workflows
carried scripts of their own inside YAML, the devlog's scrapnote task pasting its title
into shell.

## Why

Text replacement into a script trusts every value to be harmless, and a script inside YAML
cannot be checked or tested on its own. `.env` is written by people and tools; a value
there is outside input like any other.

## What to do

- The first boot is data, not a script: `<role>/config.uci` (a uci batch) is filled by
  `seiaic-techlab build openwrt`, which checks each value against a strict form (address,
  network, port, key) and refuses quotes, backslashes, dollars, backticks and line breaks;
  `first-boot.sh` is the same for every role and holds no value
  (`src/seiaic-techlab/seiaic_techlab/builders.py`, red-team samples in
  `tests/redteam/test_builders_redteam.py`).
- Scripts live in `scripts/` (AGENTS.md rule 8); Taskfiles and workflows call them and pass
  values through the environment. `tests/test_inline_scripts.py` fails on a multi-line
  script in YAML and on `${{ ... }}` inside a workflow's `run:`.
