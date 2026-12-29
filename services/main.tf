# The lab as code (ROADMAP, milestone 1): `task lab:up` from the repository's root.
# State stays on this host (terraform.tfstate, gitignored): the lab belongs to its host.

terraform {
  required_version = ">= 1.10"
  required_providers {
    libvirt = {
      source  = "dmacvicar/libvirt"
      version = "0.9.9"
    }
  }
}

variable "console_mode" {
  type        = string
  default     = "ssh"
  description = "the serial consoles: ssh or password (LAB_CONSOLE_MODE, given by task lab:up)"
}

provider "libvirt" {
  uri = "qemu:///system"
}

# phase 1, the armored pipe: the networks and the gateway (#10)
module "network" {
  source       = "./network"
  images       = abspath("${path.root}/../data/images")
  console_mode = var.console_mode
}

output "network" {
  value = module.network
}
