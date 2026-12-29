# Phase 1 of milestone 1, the armored pipe (#10):
#
#   virbr-wan   192.168.150.0/24  NAT to the host's uplink; only lab-gateway is on it
#   virbr-lab   10.88.0.0/24      isolated: the host has no address here, the gateway is its router
#   virbr-mgmt  10.99.0.0/24      isolated, host 10.99.0.1: the host <-> dev VM link (phase 3)
#
#   lab-gateway  OpenWrt (scripts/builders/openwrt/gateway): eth0 lan, eth1 wan, wg0 upstream
#   lab-client   OpenWrt (scripts/builders/openwrt/client): a stand-in guest for the checks
#
# Each guest's serial console (its boot log, and a shell for debugging) by console_mode (#33):
#   ssh       a pty only libvirt opens (virsh console; from elsewhere qemu+ssh://), no TCP port
#   password  TCP 127.0.0.1 (gateway 4501, client 4502), root's password asked (set at first boot)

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
  description = "how the serial consoles are reached: ssh (a pty, only through libvirt) or password (TCP on 127.0.0.1); LAB_CONSOLE_MODE"
  validation {
    condition     = contains(["ssh", "password"], var.console_mode)
    error_message = "console_mode is ssh or password."
  }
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
      source   = var.console_mode == "password" ? { tcp = { host = "127.0.0.1", service = each.value.serial, mode = "bind" } } : null
      protocol = var.console_mode == "password" ? { type = "raw" } : null
      target   = { port = 0 }
    }]
    rngs = [{ model = "virtio", backend = { random = "/dev/urandom" } }]
  }

  lifecycle {
    replace_triggered_by = [libvirt_volume.disk[each.key]]
  }
}

output "guests" {
  value = { for name, guest in local.guests : name => {
    domain  = "lab-${name}"
    console = var.console_mode == "password" ? "127.0.0.1:${guest.serial} (root's password in secrets/console-root.password)" : "virsh console lab-${name}"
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
