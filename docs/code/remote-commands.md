# Remote commands on the lab's machines

`seiaic-techlab ssh` runs a command on a lab machine through paramiko, without the trust
shortcuts of phase 1's shell scripts.

```sh
uv run seiaic-techlab ssh trust gateway          # shows the host key's fingerprint, pins it
uv run seiaic-techlab ssh run gateway -- wg show # a command, its arguments quoted
uv run seiaic-techlab ssh trust client           # the client is reached through the gateway
uv run seiaic-techlab ssh fingerprint gateway    # what is pinned
uv run seiaic-techlab ssh forget gateway         # after a new image: forget, then trust again
```

## The rules

| Rule | Why |
| ---- | --- |
| the lab's key only (`secrets/lab_ed25519`), never a password, an agent or `~/.ssh` | the command does not depend on who is logged in |
| host keys pinned in `secrets/known_hosts` (0600) | a machine that takes the gateway's address is refused |
| an unknown key is refused until `ssh trust` | trust is a member's act, made knowingly, with the fingerprint shown |
| a changed key is always refused | after `task lab:up` with a new image, `ssh forget` then `ssh trust` |
| arguments quoted one by one (`guard.remote_command`) | `$(reboot)` arrives as text, not as a command |
| a timeout (30 s) and an output cap (1 MiB) | a hung or flooding machine cannot hang the control plane |
| machines on virbr-lab are reached through the gateway | the host has no address there |

Compare a fingerprint with OpenSSH's before trusting:
`ssh-keyscan -t ed25519 192.168.150.2 | ssh-keygen -lf -`.

## Tested

`tests/conftest.py` runs real SSH servers inside the test process: the tests trust, run,
jump, and the red team (`tests/redteam/test_remote_redteam.py`) tries an impostor with
another key, an unknown key, shell injections, hostile machine names, a hung command, a
flood of output, and a missing key.
