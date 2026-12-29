## v0.2.8 (2026-12-29)

### Feat

- **setup**: the host's own rules for virbr-ctl (task setup:firewall)
- **lab**: every SSH through the bastion; the lab's logs to it and its time from it
- **lab**: lab-bastion, Alpine on virbr-lab and virbr-ctl, its host key pinned before boot

## v0.2.7 (2026-12-29)

### Feat

- **lab**: lab-services in OpenTofu on virbr-lab, named by the gateway, reached as lab through it; net-check from it
- **lab**: lab-services' host key made on the host and pinned before it boots
- **builders**: lab-services' image - Debian 13 checked against its pinned SHA-512, baked by virt-customize in a container, a checked cloud-init seed

## v0.2.6 (2026-12-29)

### Fix

- **builders**: the OpenWrt first boot is data, not a script - every setting checked before it goes into the image

### Refactor

- **ci**: the workflows' steps moved into scripts/ci/, the bump's plan made of expressions
- **tasks**: the Taskfiles' scripts moved into scripts/ - anatomy, scrapnote (its title by environment), setup:check

## v0.2.5 (2026-12-29)

## v0.2.4 (2026-12-29)

## v0.2.3 (2026-12-29)

## v0.2.2 (2026-12-29)

## v0.2.1 (2026-12-29)

## v0.2.0 (2026-12-29)

## v0.1.5 (2026-12-28)

### Feat

- **android**: Android devices over ADB in pure Python, private addresses only (#63)
- **browser**: a headless Chromium for the lab's own pages, through Puppeteer (#61)
- **mcp**: the lab's tools for AI agents over MCP, read-only unless allowed (#59)
- **ai**: an AI bridge to OpenAI-compatible endpoints, with an SSRF guard (#57)
- **containers**: Podman runs from a closed spec, hardened, every part checked (#55)
- **api**: the lab's state over HTTP on the loopback, behind a token (#53)
- **remote**: commands on the lab's machines over SSH, host keys pinned (#51)
- **guard**: the blue team's shared checks of outside input (#49)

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
