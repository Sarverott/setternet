# The tool that bakes the lab's cloud images (Debian for lab-services, Alpine for lab-bastion):
# libguestfs (virt-customize) with its own kernel, so the host needs neither libguestfs nor a
# readable /boot/vmlinuz (Ubuntu keeps it 0600). Built by ../debian/build.sh and
# ../alpine/build.sh as setternet-guestfs; run with /dev/kvm. The base is pinned by digest.
FROM debian:trixie-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
RUN apt-get update \
	&& DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
		libguestfs-tools linux-image-amd64 qemu-system-x86 qemu-utils \
	&& rm -rf /var/lib/apt/lists/*
