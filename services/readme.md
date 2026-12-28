

inspired by that structure:

```

dev-lab-iac/
├── Taskfile.yml              # Entrypoints: task lab:init, task lab:up, task lab:net-check
├── pyproject.toml            # Managed by `uv` (requests/zeep for vboxwebsrv, paramiko/fabric, pyyaml)
├── scripts/
│   ├── vbox_provision.py     # Creates OpenWrt, Parrot, & Container-host VMs + internal networks
│   └── openwrt_bootstrap.py  # Pushes UCI network/firewall/WireGuard configs over SSH
├── openwrt/
│   └── uci-defaults.sh       # Declarative interfaces, WireGuard peer, firewall zones, & MSS clamping
└── containers/
    ├── compose.yaml          # Podman Compose stack (Traefik + Excalidraw + Planka/Wekan)
    └── traefik/
        └── dynamic.yml       # Local TLS / *.lab.internal routing rules



```