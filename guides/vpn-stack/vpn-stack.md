---
title: VPN-Routed Stack (Gluetun, qBittorrent & Browsers)
category: Networking & VPN
summary: Route qBittorrent and containerized Firefox or Chrome sessions exclusively through a Gluetun WireGuard or OpenVPN kill switch.
tags: docker, wireguard, gluetun, qbittorrent, firefox
---

# VPN-Routed Stack (Gluetun, qBittorrent & Browsers)

Route qBittorrent and isolated browser sessions through [Gluetun](https://github.com/qdm12/gluetun) using `network_mode: "service:vpn"`. If the VPN tunnel drops, Gluetun's firewall blocks all traffic automatically.

## Ports & Access

Because `firefox` and `qbittorrent` share Gluetun's network namespace, all ports are published on the `vpn` service:

- **Firefox Desktop GUI**: `3000` (HTTP) / `3001` (HTTPS), opens `dnsleaktest.com` by default to verify tunnel IP and DNS.
- **qBittorrent Web UI**: `8090`
- **Gluetun HTTP Proxy**: `8888`

## Notes

- Supports both **WireGuard** (for example Mullvad) and **OpenVPN** (for example Private Internet Access) directly in `vpn-stack.yaml`.
- Optional Chrome sidecar: use `vpn-stack.chrome.yaml` to attach a Chrome browser container to the running `vpn-gluetun` container.
- Verify the active tunnel IP with:

```sh
docker exec vpn-gluetun wget -qO- https://ipinfo.io/ip
```

## References

- [Gluetun Wiki](https://github.com/qdm12/gluetun-wiki)
- [DNS Leak Test](https://dnsleaktest.com/)
