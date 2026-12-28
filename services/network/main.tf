# Phase 1 of milestone 1, the armored pipe (#10):
#
#   virbr-wan   192.168.150.0/24  NAT to the host's uplink; only lab-gateway is on it
#   virbr-lab   10.88.0.0/24      isolated: the host has no address here, the gateway is its router
#   virbr-mgmt  10.99.0.0/24      isolated, host 10.99.0.1: the host <-> dev VM link (phase 3)
#
#   lab-gateway  OpenWrt (scripts/builders/openwrt/gateway): eth0 lan, eth1 wan, wg0 upstream
#   lab-client   OpenWrt (scripts/builders/openwrt/client): a stand-in guest for the checks
#
# Each guest's serial console listens on 127.0.0.1 (gateway 4501, client 4502): its log
# and a root shell for debugging, reachable only from this host.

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

# the built image, as it came out of the builder; a guest only writes its own overlay
resource "libvirt_volume" "base" {
  for_each = local.guests
  name     = "openwrt-${each.key}-base.img"
  pool     = libvirt_pool.lab.name
  target   = { format = { type = "raw" } }
  create = {
    content = { url = "file://${var.images}/openwrt-${each.key}.img" }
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
    serials = [{
      source   = { tcp = { host = "127.0.0.1", service = each.value.serial, mode = "bind" } }
      protocol = { type = "raw" }
      target   = { port = 0 }
    }]
    rngs = [{ model = "virtio", backend = { random = "/dev/urandom" } }]
  }

  lifecycle {
    replace_triggered_by = [libvirt_volume.disk[each.key]]
  }
}

output "guests" {
  value = { for name, guest in local.guests : name => { domain = "lab-${name}", serial = "127.0.0.1:${guest.serial}" } }
}
