# lab-bastion (add-bastion, #86): Alpine, the lab's entry. Its image and its cloud-init seed are
# made by scripts/builders/alpine/build.sh (task lab:images:bastion); this module only runs them.
#
#   eth0  virbr-lab  10.88.0.10   SSH to the lab's machines (they take SSH from here only),
#                                 their logs (TCP 514) and their time (UDP 123)
#   eth1  virbr-ctl  10.77.0.10   the host (10.77.0.1) only: SSH in, the consoles of mode bastion
#
# Three disks: the system (made again with every new image or seed), the vault and the lab's
# logs (kept: a new bastion mounts them again; cloud-init formats them only when empty).
# The order of the interfaces is the guest's eth0, eth1 (seed/network-config relies on it).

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

variable "pool" {
  type        = string
  description = "the libvirt pool of the lab's disks (from the network module)"
}

variable "lab_network" {
  type        = string
  description = "virbr-lab, behind the gateway (from the network module)"
}

variable "ctl_network" {
  type        = string
  description = "virbr-ctl, the host and the bastion only (from the network module)"
}

variable "memory" {
  type    = number
  default = 1024
}

# the files' contents: a rebuilt image or seed has the same path (almanac case image-url-no-rebuild)
resource "terraform_data" "image" {
  input = filesha256("${var.images}/alpine-bastion.qcow2")
}

resource "terraform_data" "seed" {
  input = filesha256("${var.images}/bastion-seed.iso")
}

resource "libvirt_volume" "base" {
  name   = "alpine-bastion-base.qcow2"
  pool   = var.pool
  target = { format = { type = "qcow2" } }
  create = {
    content = { url = "file://${var.images}/alpine-bastion.qcow2" }
  }
  lifecycle {
    replace_triggered_by = [terraform_data.image]
  }
}

# the seed as a volume: the state keeps its path only, never its content (the host key)
resource "libvirt_volume" "seed" {
  name   = "lab-bastion-seed.iso"
  pool   = var.pool
  target = { format = { type = "iso" } } # almanac case seed-volume-iso-format
  create = {
    content = { url = "file://${var.images}/bastion-seed.iso" }
  }
  lifecycle {
    replace_triggered_by = [terraform_data.seed]
  }
}

resource "libvirt_volume" "disk" {
  name          = "lab-bastion.qcow2"
  pool          = var.pool
  capacity      = 8
  capacity_unit = "GiB"
  target        = { format = { type = "qcow2" } }
  backing_store = {
    path   = libvirt_volume.base.path
    format = { type = "qcow2" }
  }
  lifecycle {
    replace_triggered_by = [libvirt_volume.base, libvirt_volume.seed]
  }
}

# kept across new images: produced secrets, a directory per reader (/srv/vault)
resource "libvirt_volume" "vault" {
  name          = "lab-bastion-vault.qcow2"
  pool          = var.pool
  capacity      = 1
  capacity_unit = "GiB"
  target        = { format = { type = "qcow2" } }
}

# kept across new images: the lab's logs, by sender (/var/log/lab); a flood fills this disk only
resource "libvirt_volume" "logs" {
  name          = "lab-bastion-logs.qcow2"
  pool          = var.pool
  capacity      = 2
  capacity_unit = "GiB"
  target        = { format = { type = "qcow2" } }
}

resource "libvirt_domain" "bastion" {
  name        = "lab-bastion"
  type        = "kvm"
  memory      = var.memory
  memory_unit = "MiB"
  vcpu        = 1
  running     = true
  autostart   = false

  os = {
    type      = "hvm"
    type_arch = "x86_64"
  }

  devices = {
    # files, not pool volumes: AppArmor's virt-aa-helper writes rules for files only
    # (almanac case apparmor-volume-disk)
    disks = [
      {
        source = { file = { file = libvirt_volume.disk.path } }
        target = { dev = "vda", bus = "virtio" }
        driver = { type = "qcow2" }
      },
      {
        source = { file = { file = libvirt_volume.vault.path } }
        target = { dev = "vdb", bus = "virtio" }
        driver = { type = "qcow2" }
      },
      {
        source = { file = { file = libvirt_volume.logs.path } }
        target = { dev = "vdc", bus = "virtio" }
        driver = { type = "qcow2" }
      },
      {
        device    = "cdrom"
        source    = { file = { file = libvirt_volume.seed.path } }
        target    = { dev = "sda", bus = "sata" }
        driver    = { type = "raw" }
        read_only = true
      },
    ]
    interfaces = [
      {
        source = { network = { network = var.lab_network } }
        model  = { type = "virtio" }
      },
      {
        source = { network = { network = var.ctl_network } }
        model  = { type = "virtio" }
      },
    ]
    # the bastion's own console: a pty only libvirt opens, in every mode (the host's way in
    # when the bastion is down: virsh console lab-bastion)
    serials = [{ target = { port = 0 } }]
    rngs    = [{ model = "virtio", backend = { random = "/dev/urandom" } }]
  }

  lifecycle {
    replace_triggered_by = [libvirt_volume.disk]
  }
}

output "domain" {
  value = libvirt_domain.bastion.name
}

output "address" {
  value = { lab = "10.88.0.10", ctl = "10.77.0.10" }
}
