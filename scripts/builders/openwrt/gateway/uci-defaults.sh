#!/bin/sh
# lab-gateway, first boot: run once by OpenWrt from /etc/uci-defaults/ and then deleted.
# The placeholders between at-signs are filled in by ../build.sh from the lab's settings and secrets.
#
#   eth0  lan  10.88.0.1/24     virbr-lab, the lab behind the gateway; DHCP, DNS *.lab.internal
#   eth1  wan  @WAN_IP@/24    virbr-wan, the host's NAT; nothing of the lab goes out here
#   wg0   vpn  @WG_ADDRESS@     the only way out for the lab: the kill-switch is that lan
#                               forwards to vpn and never to wan, so no tunnel, no traffic

uci -q batch << 'UCI'
set system.@system[0].hostname='lab-gateway'

set network.lan.proto='static'
set network.lan.ipaddr='10.88.0.1'
set network.lan.netmask='255.255.255.0'
delete network.lan.ip6assign

set network.wan.device='eth1'
set network.wan.proto='static'
set network.wan.ipaddr='@WAN_IP@'
set network.wan.netmask='255.255.255.0'
set network.wan.gateway='@WAN_GATEWAY@'
delete network.wan.dns
add_list network.wan.dns='@WAN_GATEWAY@'
delete network.wan6

set network.wg0='interface'
set network.wg0.proto='wireguard'
set network.wg0.private_key='@WG_PRIVATE_KEY@'
add_list network.wg0.addresses='@WG_ADDRESS@'
add network wireguard_wg0
set network.@wireguard_wg0[-1].description='upstream'
set network.@wireguard_wg0[-1].public_key='@WG_PEER_PUBLIC_KEY@'
set network.@wireguard_wg0[-1].endpoint_host='@WG_ENDPOINT_HOST@'
set network.@wireguard_wg0[-1].endpoint_port='@WG_ENDPOINT_PORT@'
set network.@wireguard_wg0[-1].persistent_keepalive='25'
set network.@wireguard_wg0[-1].route_allowed_ips='1'

set dhcp.lan.start='100'
set dhcp.lan.limit='100'
set dhcp.@dnsmasq[0].domain='lab.internal'
set dhcp.@dnsmasq[0].local='/lab.internal/'

add firewall zone
set firewall.@zone[-1].name='vpn'
add_list firewall.@zone[-1].network='wg0'
set firewall.@zone[-1].input='REJECT'
set firewall.@zone[-1].output='ACCEPT'
set firewall.@zone[-1].forward='REJECT'
set firewall.@zone[-1].masq='1'
set firewall.@zone[-1].mtu_fix='1'

delete firewall.@forwarding[0]
add firewall forwarding
set firewall.@forwarding[-1].src='lan'
set firewall.@forwarding[-1].dest='vpn'

add firewall rule
set firewall.@rule[-1].name='Allow-SSH-from-host'
set firewall.@rule[-1].src='wan'
set firewall.@rule[-1].src_ip='@WAN_GATEWAY@'
set firewall.@rule[-1].proto='tcp'
set firewall.@rule[-1].dest_port='22'
set firewall.@rule[-1].target='ACCEPT'

set dropbear.@dropbear[0].PasswordAuth='off'
set dropbear.@dropbear[0].RootPasswordAuth='off'
UCI

# the peer's allowed networks, one list entry each (comma-separated in the settings)
for net in $(echo '@WG_ALLOWED_IPS@' | tr ',' ' '); do
	uci add_list network.@wireguard_wg0[-1].allowed_ips="$net"
done
# the upstream's DNS, when given: then the lab's names are asked through the tunnel only
if [ -n '@WG_DNS@' ]; then
	uci set dhcp.@dnsmasq[0].noresolv='1'
	uci add_list dhcp.@dnsmasq[0].server='@WG_DNS@'
fi
uci commit

@CONSOLE_FIRST_BOOT@

printf '%s\n' '@SSH_PUBLIC_KEY@' > /etc/dropbear/authorized_keys
chmod 0600 /etc/dropbear/authorized_keys
exit 0
