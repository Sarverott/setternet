# Agents' notes

Agents write here; the owner reads. Findings, and what was not verified.

## 2026-12-28 — Cleo, BOS anatomy

- Taken from P-jol-roll: the loop of `.github/bos.json` (no mirrors yet), the
  devlog's look, `CODE_OF_CONDUCT.md`.
- `bos project authors --dryRun` found two addresses of Sett in the commits
  (`sett@sarverott.com` and another); `AUTHORS` holds only the first, as in P-jol-roll.
- `versioning.commits` bumps a patch per commit on `dev/*`, but there is no
  file holding a version yet (no `package.json`). Comes with Q2.
- `src/`, `data/`, `tools/` were empty and so not in git; `src/` and `tests/`
  got a README to exist.
- Not verified: `task status` / `task flow` through npm (`@next`); checked
  with the bos-skillset's pinned core (1.11.0).

## 2026-12-28 — Cleo, uv + commitizen + issue flow

- The licence is MIT (the gist), not the Apache 2.0 that was in history.
- `cz bump` was tried on a throwaway copy: one `feat:` commit took
  0.1.0 to 0.2.0 in pyproject.toml, uv.lock, package.json and `__init__.py`,
  wrote CHANGELOG.md and tagged `v0.2.0`. Not run here: the history has no
  conventional commits yet, so the first bump waits for some.
- The BOS core reads `feeders` only from 1.15 (npm `latest` 1.15.9);
  bos-skillset's pinned 1.11.0, the core checkout's `dist/` and npm `next`
  (1.8.0) do not. The Taskfiles now take `@latest`.
- `versioning.commits` (a patch on every `dev/*` commit) was removed from
  `bos.json`: commitizen bumps from the messages instead (Q6).
- "opSor goods" read as open-source goods (the gist's zero-licence-friction
  choices). To be corrected if it means something else.
- Not verified: `task issue:new` / `issue:start` / `issue:pr` and
  `task github:labels` against GitHub (they write there; the owner starts them).

## 2026-12-28 — Cleo, scrapnotes, VISION, Q6

- The drafts' names come from their birth time (`stat %w`, nanoseconds cut to
  milliseconds), e.g. `rawdraft-1.md` born 2026-10-15 22:47:59.726 +0200 gives
  `scrapnote-1792097279726.rawdraft-1.md`. Its own header says "22:48", so
  the birth time is the real one, not a checkout's. `git mv` keeps the inode.
- The BOS core (1.15.9) does not know `versioning.numbers`; only setternet's
  commitizen provider and `task version` read it. When the core learns it, the
  provider can call `bos` instead. A note for the core could go to
  `NOTES-for-repositories.md` once the field's shape is settled.
- `cz bump` through the `bos` provider was tried on a throwaway copy: one
  `feat:` commit gives `"numbers":[0, 2, 0]` in bos.json (only the array is
  rewritten), and 0.2.0 in the four other places, tag `v0.2.0`.

## 2026-12-28 — Cleo, issues #7-#10

- The first round through the whole flow: an issue, `task issue:start`,
  `dev-Cleo/<category>/<title>`, `task issue:pr`, `dev/Cleo`, then `development`.
  "Closes #n" closes nothing there (GitHub only does it on the default branch,
  `master`), so issues are closed by hand when their pull request is merged.
- The slug cuts titles at 48 characters, mid-thought sometimes
  (`...-scripts-services-data-and`). Valid, not pretty; shorter issue titles help.
- `astral-sh/setup-uv` and `arduino/setup-task` publish no major tags (`v10`,
  `v3`); the workflows name exact ones. Dependabot for `github-actions` would
  keep them fresh.
- bump.yml was linted (actionlint) and its pieces tried locally: commitizen
  with `--increment PATCH|MINOR|MAJOR` (explicit MAJOR works on 0.x too), the
  CHANGELOG section for the notes, the pre-release rule. Not run on GitHub
  before it is merged. No tag exists yet, so its first CHANGELOG.md holds the
  whole conventional history.
- The BOS core keeps its default `"revision": "minor"` bump next to ours (it
  merges defaults over `bos.json`); `bos flow bump` is not used here.
## 2026-12-28 — Cleo, #17 setup scripts

- Tried here without sudo: `task setup DRY_RUN=1` (every command printed,
  none run), `task setup:check` (tofu, virsh, groups missing; `/dev/kvm` and
  QEMU 10.2.1 already there), `task setup:install:opentofu` refused as
  internal. shellcheck clean. The real install is the owner's (sudo).
- Package names checked with `apt-cache policy` on Ubuntu 26.04: `qemu-kvm`
  is gone there, `qemu-system-x86` replaces it. `genisoimage` is for the
  libvirt provider's cloud-init disks — to verify against the provider's
  version when #10 starts.
- `task setup` belongs to the host now (the include); the clone's own setup
  (uv sync, npm ci) moved to `task init`.

## 2026-12-28 — Cleo, #10 the armored pipe

Done when, checked: `task lab:down`, `task lab:up` (1m51s from nothing), `task lab:peer`,
`task lab:net-check` all ok — lab-client reaches 10.200.0.1 only through wg0, never
192.168.150.1 nor 1.1.1.1, and nothing at all with wg0 down. Also right after a reboot.

What it took (each cost a round, worth knowing again):
- **Disks as files, not pool volumes.** libvirt 12 on Ubuntu 26.04: with
  `<disk type='volume'>` virt-aa-helper writes no AppArmor rule for the image and QEMU
  gets "Permission denied". The denial itself was hidden: "kauditd_printk_skb:
  callbacks suppressed". Found by catching `/etc/apparmor.d/libvirt/libvirt-<uuid>.files`
  during a start.
- **The pool under `/var/lib/libvirt/images/`**: the only place virt-aa-helper's own
  profile may read, which it needs to follow a qcow2 overlay to its backing image.
- **Image Builder copies the modes of FILES.** A 0700 `files/etc` became `/etc` 0700 in
  the image: ubusd could not read it and the boot stopped at "procd: - ubus -", no
  console. Compared with the stock image (sha256 checked) to find it.
- **Never boot a guest's overlay elsewhere**: a probe without NICs ran the one-time
  first boot. `replace_triggered_by` now makes a new image mean a new overlay and VM.
- The provider (0.9.9) tries to update a pool in place when its path changes, and fails;
  `task lab:down` first.
- The test peer runs in Docker (alpine + wireguard-tools, NET_ADMIN): the kernel module
  loads by itself on `ip link add type wireguard`. Docker's NAT shows the gateway as
  coming from the docker bridge; WireGuard does not mind.

Not done, not verified:
- DNS of the lab goes out through the WAN unless `LAB_WG_DNS` names the upstream's DNS.
- Nothing tested against a real (corporate) upstream.
- The serial consoles: protected since #33 (`LAB_CONSOLE_MODE`). Verified on this host:
  ssh mode, no listener on 4501/4502 and a shell through `virsh console` on both
  machines; password mode, no shell before login, a wrong password refused, the right one
  let in (busybox login takes the $6$ hash). Not tried: `virsh -c qemu+ssh://<host>/system
  console` from another machine (no second host here).
- The gateway's own WAN traffic (its updates) past the host's NAT was not tried; Docker's
  FORWARD policy may block traffic from virbr-wan to the uplink.
- The control plane (#49 to #63), not verified: a real chat answer (no model was
  downloaded), LiteLLM, Podman itself (Docker stood in), an MCP session from Claude Code or
  OpenCode, a real Android device (the headless emulator never authorizes a key; almanac:
  adb-key-headless-emulator). Verified on this host: `ssh trust/run` on gateway and client
  (fingerprint equal to ssh-keyscan's), the API with curl (401, 400 on a foreign Host),
  a hardened container (CapEff zero), Ollama's model list, Chromium blocking a page's
  outside requests.
- **A new test peer is not found by the old tunnel** (#25): Docker's conntrack entry for
  the gateway's UDP flow still points at the removed container, and the 25 s keepalives
  keep it from expiring. `task lab:peer` starts wg0 again (new port, new flow). The same
  could bite a real upstream behind Docker on another host.
- **lab-bastion (#86), not verified:** the host's rules for `virbr-ctl` on this host
  (`task setup:firewall` needs the owner's sudo; the rules were only loaded twice in a
  throwaway network namespace). Until they are installed, lab-gateway reaches the consoles of
  mode bastion over virbr-wan (root's password still asked), and the bastion reaches the
  host's sshd and mail server on 10.77.0.1. The flood test sent about 1,080 lines a second;
  whether nftables' 256 kB/s or the sending shell loop set that pace was not told apart. NTP
  from a real upstream: the test peer has none, so only the fallback clock (stratum 10) was seen.
- **Boot order:** a machine that boots while the bastion is down backs off its NTP polls
  (systemd-timesyncd: up to 34 minutes); its logs wait in rsyslog's disk queue (lab-services)
  or are lost (OpenWrt's logd keeps them in RAM only and has no queue).
