# lab-services (add-services-vm): Debian 13 with rootless Podman, on virbr-lab only, behind the
# gateway's kill-switch. Its image and its cloud-init seed are made by
# scripts/builders/debian/build.sh (task lab:images); this module only runs them.
#
#   eth0 (enp1s0)  virbr-lab  LAB_SERVICES_IP (10.88.0.20), gateway and DNS 10.88.0.1 (the seed)
#
# No second NIC: the machine reaches nothing but the lab and, through the gateway, the tunnel.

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
  description = "the libvirt network behind the gateway, virbr-lab (from the network module)"
}

variable "memory" {
  type    = number
  default = 4096
}

variable "disk_gib" {
  type    = number
  default = 20
}

# the files' contents: a rebuilt image or seed has the same path, so without these a new
# build would not make a new machine (almanac case image-url-no-rebuild)
resource "terraform_data" "image" {
  input = filesha256("${var.images}/debian-services.qcow2")
}

resource "terraform_data" "seed" {
  input = filesha256("${var.images}/services-seed.iso")
}

resource "libvirt_volume" "base" {
  name   = "debian-services-base.qcow2"
  pool   = var.pool
  target = { format = { type = "qcow2" } }
  create = {
    content = { url = "file://${var.images}/debian-services.qcow2" }
  }
  lifecycle {
    replace_triggered_by = [terraform_data.image]
  }
}

# the seed as a volume: the state keeps its path only, never its content (the host key)
resource "libvirt_volume" "seed" {
  name   = "lab-services-seed.iso"
  pool   = var.pool
  # libvirt reads the file and calls it iso; "raw" here makes the provider see a change
  target = { format = { type = "iso" } }
  create = {
    content = { url = "file://${var.images}/services-seed.iso" }
  }
  lifecycle {
    replace_triggered_by = [terraform_data.seed]
  }
}

resource "libvirt_volume" "disk" {
  name          = "lab-services.qcow2"
  pool          = var.pool
  capacity      = var.disk_gib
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

resource "libvirt_domain" "services" {
  name        = "lab-services"
  type        = "kvm"
  memory      = var.memory
  memory_unit = "MiB"
  vcpu        = 2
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
        device    = "cdrom"
        source    = { file = { file = libvirt_volume.seed.path } }
        target    = { dev = "sda", bus = "sata" }
        driver    = { type = "raw" }
        read_only = true
      },
    ]
    interfaces = [{
      source = { network = { network = var.lab_network } }
      model  = { type = "virtio" }
    }]
    # the serial console: a pty only libvirt opens (console mode ssh); the bastion's
    # console mode comes with add-bastion
    serials = [{ target = { port = 0 } }]
    rngs    = [{ model = "virtio", backend = { random = "/dev/urandom" } }]
  }

  lifecycle {
    replace_triggered_by = [libvirt_volume.disk]
  }
}

output "domain" {
  value = libvirt_domain.services.name
}
