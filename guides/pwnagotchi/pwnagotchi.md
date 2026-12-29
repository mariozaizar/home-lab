---
title: Pwnagotchi USB Connection Sharing
category: Security
summary: Share a Linux host's internet connection with a Pwnagotchi over a USB ethernet gadget interface using iptables NAT.
tags: wifi, pwnagotchi, usb, iptables
---

# Pwnagotchi USB Connection Sharing

Share an upstream internet connection from a Linux host to a Pwnagotchi connected over USB ethernet gadget mode (`10.0.0.0/24`) so it can install updates or sync plugins.

## Connection Sharing Script (`linux_connection_share.sh`)

Save the script and make it executable (`chmod +x linux_connection_share.sh`):

```bash
#!/usr/bin/env bash
set -e

# Ethernet gadget interface on the host (check with `ip link`)
USB_IFACE=${1:-usb0}
USB_IFACE_IP=10.0.0.1
USB_IFACE_NET=10.0.0.0/24

# Upstream internet interface on the host
UPSTREAM_IFACE=${2:-eth0}

ip addr add "$USB_IFACE_IP/24" dev "$USB_IFACE"
ip link set "$USB_IFACE" up

iptables -A FORWARD -o "$UPSTREAM_IFACE" -i "$USB_IFACE" -s "$USB_IFACE_NET" -m conntrack --ctstate NEW -j ACCEPT
iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -t nat -F POSTROUTING
iptables -t nat -A POSTROUTING -o "$UPSTREAM_IFACE" -j MASQUERADE

echo 1 > /proc/sys/net/ipv4/ip_forward
```

Run with your host's actual interface names:

```sh
sudo ./linux_connection_share.sh <usb-iface> <upstream-iface>
```

## Copying Captures Over SSH

Once connected on `10.0.0.2`:

```sh
scp pi@10.0.0.2:~/handshakes/* ~/Downloads/Handshakes/
```

## References

- [Pwnagotchi Documentation](https://pwnagotchi.ai/)
