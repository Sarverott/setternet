#!/bin/sh
# lab-client, first boot: a throwaway guest on virbr-lab that stands in for the dev VM
# while the gateway is tested (task lab:net-check). The placeholders between at-signs are filled in by ../build.sh.
#
#   eth0  lan  10.88.0.50/24, its only way out is lab-gateway (10.88.0.1)

uci -q batch << 'UCI'
set system.@system[0].hostname='lab-client'

set network.lan.proto='static'
set network.lan.ipaddr='10.88.0.50'
set network.lan.netmask='255.255.255.0'
set network.lan.gateway='10.88.0.1'
delete network.lan.dns
add_list network.lan.dns='10.88.0.1'
delete network.lan.ip6assign
delete network.wan
delete network.wan6

set dhcp.lan.ignore='1'

set dropbear.@dropbear[0].PasswordAuth='off'
set dropbear.@dropbear[0].RootPasswordAuth='off'
UCI
uci commit

@CONSOLE_FIRST_BOOT@

printf '%s\n' '@SSH_PUBLIC_KEY@' > /etc/dropbear/authorized_keys
chmod 0600 /etc/dropbear/authorized_keys
exit 0
