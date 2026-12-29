# Phase 1 of milestone 1, the armored pipe (#10):
#
#   virbr-wan   192.168.150.0/24  NAT to the host's uplink; only lab-gateway is on it
#   virbr-lab   10.88.0.0/24      isolated: the host has no address here, the gateway is its router
#   virbr-mgmt  10.99.0.0/24      isolated, host 10.99.0.1: the host <-> dev VM link (phase 3)
#   virbr-ctl   10.77.0.0/24      isolated, host 10.77.0.1: the host <-> lab-bastion link, and
#                                 nothing else on it (add-bastion; tests/test_bastion.py)
#
#   lab-gateway  OpenWrt (scripts/builders/openwrt/gateway): eth0 lan, eth1 wan, wg0 upstream
#   lab-client   OpenWrt (scripts/builders/openwrt/client): a stand-in guest for the checks
#
# Each guest's serial console (its boot log, and a shell for debugging) by console_mode (#33):
#   ssh       a pty only libvirt opens (virsh console; from elsewhere qemu+ssh://), no TCP port
#   password  TCP 127.0.0.1 (gateway 4501, client 4502), root's password asked (set at first boot)
#   bastion   as password, on 10.77.0.1 (virbr-ctl) instead: reached from lab-bastion

terraform {
  required_providers {
    libvirt = {
      source = "dmacvicar/libvirt"
    }
  }
}

variable "images" {
  type        = string
  description = "the directory of the built images (data/images)"
}

variable "pool_path" {
  type        = string
  default     = "/var/lib/libvirt/images/setternet"
  description = "where libvirt keeps the lab's disks; under images/, the only place virt-aa-helper (AppArmor) may read backing chains"
}

variable "console_mode" {
  type        = string
  default     = "ssh"
  description = "how the serial consoles are reached: ssh (a pty, only through libvirt), password (TCP on 127.0.0.1) or bastion (TCP on 10.77.0.1); LAB_CONSOLE_MODE"
  validation {
    condition     = contains(["ssh", "password", "bastion"], var.console_mode)
    error_message = "console_mode is ssh, password or bastion."
  }
}

# where a console's TCP port listens, by mode (seiaic_techlab.console.LISTEN is the same;
# tests/test_bastion.py compares them): never 0.0.0.0, and in mode bastion never the loopback.
# A list of mode and address, not a map: a mode's name next to a value reads to secret
# scanners as a leaked password
locals {
  console_listen = [
    { mode = "password", host = "127.0.0.1" },
    { mode = "bastion", host = "10.77.0.1" },
  ]
  console_host = one([for listen in local.console_listen : listen.host if listen.mode == var.console_mode])
}

variable "with_client" {
  type        = bool
  default     = true
  description = "whether the stand-in guest lab-client runs"
}

resource "libvirt_pool" "lab" {
  name = "setternet"
  type = "dir"
  target = {
    path = var.pool_path
  }
  create = {
    build     = true
    start     = true
    autostart = true
  }
}

resource "libvirt_network" "wan" {
  name      = "setternet-wan"
  autostart = true
  bridge    = { name = "virbr-wan" }
  forward   = { mode = "nat" }
  ips       = [{ address = "192.168.150.1", prefix = 24 }]
}

resource "libvirt_network" "lab" {
  name      = "setternet-lab"
  autostart = true
  bridge    = { name = "virbr-lab" }
}

resource "libvirt_network" "mgmt" {
  name      = "setternet-mgmt"
  autostart = true
  bridge    = { name = "virbr-mgmt" }
  ips       = [{ address = "10.99.0.1", prefix = 24 }]
}

# the host and lab-bastion only: no forward (isolated), no DHCP, no DNS for the guest. The
# consoles of mode bastion listen on the host's address here; only services/bastion/ attaches.
resource "libvirt_network" "ctl" {
  name      = "setternet-ctl"
  autostart = true
  bridge    = { name = "virbr-ctl" }
  ips       = [{ address = "10.77.0.1", prefix = 24 }]
  dns       = { enable = "no" }
}

locals {
  guests = merge(
    {
      gateway = {
        memory   = 256
        serial   = "4501"
        networks = [libvirt_network.lab.name, libvirt_network.wan.name] # eth0 lan, eth1 wan
      }
    },
    var.with_client ? {
      client = {
        memory   = 128
        serial   = "4502"
        networks = [libvirt_network.lab.name]
      }
    } : {}
  )
}

# the image's content: the volume below names it only by its URL, which stays the same when
# the image is built again, so without this a new image would not make new machines
resource "terraform_data" "image" {
  for_each = local.guests
  input    = filesha256("${var.images}/openwrt-${each.key}.img")
}

# the built image, as it came out of the builder; a guest only writes its own overlay
resource "libvirt_volume" "base" {
  for_each = local.guests
  name     = "openwrt-${each.key}-base.img"
  pool     = libvirt_pool.lab.name
  target   = { format = { type = "raw" } }
  create = {
    content = { url = "file://${var.images}/openwrt-${each.key}.img" }
  }
  lifecycle {
    replace_triggered_by = [terraform_data.image[each.key]]
  }
}

resource "libvirt_volume" "disk" {
  for_each      = local.guests
  name          = "lab-${each.key}.qcow2"
  pool          = libvirt_pool.lab.name
  capacity      = 512
  capacity_unit = "MiB"
  target        = { format = { type = "qcow2" } }
  backing_store = {
    path   = libvirt_volume.base[each.key].path
    format = { type = "raw" }
  }
  # a new image means a new first boot: the overlay starts again from it
  lifecycle {
    replace_triggered_by = [libvirt_volume.base[each.key]]
  }
}

resource "libvirt_domain" "guest" {
  for_each    = local.guests
  name        = "lab-${each.key}"
  type        = "kvm"
  memory      = each.value.memory
  memory_unit = "MiB"
  vcpu        = 1
  running     = true
  autostart   = false

  os = {
    type      = "hvm"
    type_arch = "x86_64"
  }

  devices = {
    # a file, not a pool volume: virt-aa-helper (AppArmor) writes no rule for disks given
    # as pool/volume, and QEMU is then denied the image (seen on Ubuntu 26.04, libvirt 12)
    disks = [{
      source = { file = { file = libvirt_volume.disk[each.key].path } }
      target = { dev = "vda", bus = "virtio" }
      driver = { type = "qcow2" }
    }]
    interfaces = [for net in each.value.networks : {
      source = { network = { network = net } }
      model  = { type = "virtio" }
    }]
    # by the mode: password, a TCP port on the loopback; ssh, no source at all, so libvirt makes
    # it a pty (no port to connect to: only libvirt opens it). A pty given here would not do:
    # libvirt picks its /dev/pts/N itself, and the provider takes that for a change
    serials = [{
      source   = local.console_host != null ? { tcp = { host = local.console_host, service = each.value.serial, mode = "bind" } } : null
      protocol = local.console_host != null ? { type = "raw" } : null
      target   = { port = 0 }
    }]
    rngs = [{ model = "virtio", backend = { random = "/dev/urandom" } }]
  }

  # a console of mode bastion binds 10.77.0.1, which exists once virbr-ctl is up
  depends_on = [libvirt_network.ctl]

  lifecycle {
    replace_triggered_by = [libvirt_volume.disk[each.key]]
  }
}

output "guests" {
  value = { for name, guest in local.guests : name => {
    domain  = "lab-${name}"
    console = local.console_host != null ? "${local.console_host}:${guest.serial} (root's password in secrets/console-root.password)" : "virsh console lab-${name}"
  } }
}

# for the machines of later phases (services/services-vm/): where their disks go, which
# network is the lab behind the gateway
output "pool" {
  value = libvirt_pool.lab.name
}

output "lab_network" {
  value = libvirt_network.lab.name
}

# the bastion's second network (services/bastion/); no other module may attach to it
output "ctl_network" {
  value = libvirt_network.ctl.name
}
