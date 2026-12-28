## v0.1.4 (2026-12-28)

## v0.1.3 (2026-12-28)

### Feat

- **core**: the C part, and CMake linking both into libsetternet_core.a (#34)
- **core**: the Rust part of the core, a C ABI in src/setternet/lib.rs (#34)
- **lab**: the images and the machines follow the console's mode (#33)
- **techlab**: the console's modes, ssh and password, and the command seiaic-techlab (#33)
- **techlab**: the settings from .env.example, .env and the shell (#33)

### Fix

- **lab**: no "password: <value>" wording for GitGuardian to take as a secret (#38)
- **lab**: a new image makes new machines (#36)

### Refactor

- **python**: the Python package becomes seiaic-techlab (#32)

## v0.1.2 (2026-12-28)

## v0.1.1 (2026-12-28)

### Feat

- **tasks**: include services as lab, read .env for every task
- **services**: tasks lab:secrets, lab:images, lab:up, lab:plan, lab:down
- **network**: tasks peer, peer:down, net-check, ssh
- **network**: net-check.sh, the kill-switch checked from lab-client
- **network**: lab-ssh.sh, into the gateway and through it to the client
- **network**: the local WireGuard test peer as a container
- **network**: pool, virbr-wan, virbr-lab, virbr-mgmt, lab-gateway and lab-client
- **services**: the OpenTofu root of the lab, libvirt provider 0.9.9, the network module
- **client**: first boot of lab-client, a stand-in guest on virbr-lab
- **gateway**: first boot of lab-gateway, lan, wan, wg0 and the kill-switch zones
- **builders**: OpenWrt images through the Image Builder in Docker, first boot baked in
- **setup**: lab-secrets.sh, the lab's SSH and WireGuard keys in secrets/, only those missing
- **tasks**: include scripts/setup as setup; the clone's own setup is task init
- **setup**: task setup runs the internal installs, task setup:check says what is there
- **setup**: install-libvirt.sh, QEMU/KVM, libvirt, its daemon and groups
- **setup**: install-opentofu.sh, OpenTofu from its official APT repository
- **setup**: common-tools.sh, the host's package manager, sudo and a dry run for the install scripts
- **devflow**: check-branch reads the pull request's head and base, and refuses a wrong base
- **devflow**: version check covers bos.json and uv.lock
- **version**: commitizen provider bos, .github/bos.json numbers as the version's source (Q6)
- **devlog**: scrapnote and state tasks
- **tasks**: BOS core, issue flow, versions and checks as tasks
- **devflow**: issue to branch to pull request, branch and version checks
- **core**: package setternet with its __version__ and entry point

### Fix

- **network**: lab:peer starts the gateway's wg0 again, for a new flow past Docker's NAT
- **network**: net-check waits for a WireGuard handshake before a reach fails
- **network**: the test peer only on virbr-wan, and not again after a reboot
- **checks**: exact tags of setup-uv and setup-task, which publish no major tag

### Refactor

- **devflow**: tools/devflow.py moved to scripts/devtools/flow.py
