# Almanac

What was learnt the hard way, as in BOS and save-my-chat. A problem met and solved
gets its case here, so the next one is recognised faster. A problem an agent cannot
solve alone gets its case too, marked **open**, with the question that blocks it.

| Where | What |
| ----- | ---- |
| `cataclistics/<case>.md` | one case per page: what happened, why, what to do; ready to become an issue or a discussion |
| `solutions/<topic>.md` | one page per topic, a line per case that belongs to it |

## Topics

- [lab](solutions/lab.md): The lab on its host: libvirt, OpenTofu, OpenWrt images, the test peer.
- [flow](solutions/flow.md): Branches, hooks, pull requests and checks.
- [security](solutions/security.md): Secrets, scanners, and the blue team's own slips.
- [code](solutions/code.md): The project's code: Python, the core, their builds.

## Cases

- [apparmor-volume-disk](cataclistics/apparmor-volume-disk.md): QEMU was denied a disk given as a pool volume
- [ubus-etc-0700](cataclistics/ubus-etc-0700.md): the boot stopped at "procd: - ubus -"
- [diskless-probe-ate-first-boot](cataclistics/diskless-probe-ate-first-boot.md): a probe without a disk used up the overlay's first boot
- [provider-pool-cannot-update](cataclistics/provider-pool-cannot-update.md): "Storage pools cannot be updated"
- [pty-path-drift](cataclistics/pty-path-drift.md): a pty serial console broke the apply: "inconsistent result after apply"
- [image-url-no-rebuild](cataclistics/image-url-no-rebuild.md): a rebuilt image did not make new machines
- [mode-in-shell-no-rebuild](cataclistics/mode-in-shell-no-rebuild.md): a setting given only in the shell did not rebuild the images
- [docker-conntrack-stale-peer](cataclistics/docker-conntrack-stale-peer.md): a new test peer was not found by the old tunnel
- [gitguardian-password-wording](cataclistics/gitguardian-password-wording.md): gitGuardian took a task description for a password
- [pipe-hid-failing-check](cataclistics/pipe-hid-failing-check.md): a pipe hid a failing check, and the PR was merged
- [rebase-exec-empty-branch](cataclistics/rebase-exec-empty-branch.md): the pre-commit hook refused commits during a rebase
- [hyphen-package-not-importable](cataclistics/hyphen-package-not-importable.md): a Python package folder with a hyphen
- [test-canaries-flagged](cataclistics/test-canaries-flagged.md): test canaries were flagged as hardcoded passwords
- [staged-leftovers-after-failed-commit](cataclistics/staged-leftovers-after-failed-commit.md): a failed commit left its files staged, and the next commit took them
- [shell-settings-leak-into-tests](cataclistics/shell-settings-leak-into-tests.md): the shell's lab settings leaked into the tests
- [settings-pasted-into-first-boot](cataclistics/settings-pasted-into-first-boot.md): settings were pasted into the first boot's shell
- [copy-in-keeps-host-uid](cataclistics/copy-in-keeps-host-uid.md): files baked into an image belonged to the dev user inside it
- [seed-volume-iso-format](cataclistics/seed-volume-iso-format.md): the seed's volume broke the apply: "was raw, but now iso"
- [adb-key-headless-emulator](cataclistics/adb-key-headless-emulator.md): an ADB key cannot be allowed on a headless emulator (open)
