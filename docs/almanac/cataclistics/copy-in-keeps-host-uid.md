# Files baked into an image belonged to the dev user inside it

- **Met:** 2026-12-29, #83, the first boot of lab-services.
- **Topic:** [security](../solutions/security.md)

## What happened

`sudo` on lab-services refused to work: `sudo: /etc/sudoers.d/lab is owned by uid 1000,
should be 0`. The same was true of every file `virt-customize` had put in with `copy-in`:
sshd's configuration, the firewall's rules, the sysctl file.

## Why

`copy-in` keeps the owner the file has on the host. On this host the files belong to uid
1000, and inside the machine uid 1000 is `lab`. So `lab` could have edited sshd's and the
firewall's configuration without sudo; only sudo noticed, because it checks its own files.

## What to do

- Every `copy-in` in `scripts/builders/debian/customize.txt` is followed by a
  `chown root:root` and a `chmod`; `tests/test_services_vm.py` fails on a `copy-in` without one.
- Check ownership on the machine after a bake: `stat -c "%U %a %n" <file>`.
