# security

Secrets, scanners, and the blue team's own slips.

- [gitguardian-password-wording](../cataclistics/gitguardian-password-wording.md): gitGuardian took a task description for a password
- [test-canaries-flagged](../cataclistics/test-canaries-flagged.md): test canaries were flagged as hardcoded passwords
- [settings-pasted-into-first-boot](../cataclistics/settings-pasted-into-first-boot.md): settings were pasted into the first boot's shell
- [copy-in-keeps-host-uid](../cataclistics/copy-in-keeps-host-uid.md): files baked into an image belonged to the dev user inside it
- [alpine-sshd-makes-every-host-key](../cataclistics/alpine-sshd-makes-every-host-key.md): lab-bastion offered three host keys besides the pinned one
- [ctl-address-on-every-interface](../cataclistics/ctl-address-on-every-interface.md): the consoles of mode bastion answered lab-gateway too
