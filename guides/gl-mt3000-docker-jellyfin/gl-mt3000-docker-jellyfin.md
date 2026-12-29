---
title: Docker & Jellyfin on GL-MT3000 Travel Router
category: Hardware
summary: Install Docker on a GL.iNet Beryl AX (GL-MT3000) travel router using USB storage and run a portable Jellyfin media server.
tags: docker, router, jellyfin, travel, wip
---

# Docker & Jellyfin on GL-MT3000 Travel Router

Turn a GL.iNet GL-MT3000 (Beryl AX) travel router plus a USB flash drive or SSD into a portable offline Jellyfin media server.

## 1. Install Docker Plugins

1. Open the GL-MT3000 admin portal (`https://192.168.11.1/#/login`).
2. Under **Plugins**, search for and install `docker`, `docker-compose`, and `dockerd`.
3. Under **System > Security**, enable SSH access.

## 2. Configure USB Storage as Docker Data Root

SSH into the router and verify your USB drive is mounted:

```sh
ssh root@192.168.11.1
docker ps
ls /tmp/mountd/disk1_part1/
```

Create `share/` (for media) and `docker/` (for container layers):

```sh
cd /tmp/mountd/disk1_part1/
mkdir -p share docker
```

Edit `/etc/config/dockerd` to store Docker data on the USB disk:

```uci
config globals 'globals'
  option data_root '/tmp/mountd/disk1_part1/docker'
  option log_level 'warn'
  option iptables '1'
  option remote_endpoint '0'

config firewall 'firewall'
  option device 'docker0'
  list blocked_interfaces 'wan'
```

Restart `dockerd` (`/etc/init.d/dockerd restart`) and verify `/tmp/mountd/disk1_part1/docker/` is populated.

## 3. Deploy Jellyfin

Confirm the router IP and media path in `gl-mt3000-docker-jellyfin.yaml`, then run:

```sh
docker compose -f gl-mt3000-docker-jellyfin.yaml up -d
```

Open `http://192.168.11.1:8096` from any device connected to the travel router's Wi-Fi.

## References

- [GL-MT3000 Docker Walkthrough (YouTube)](https://www.youtube.com/watch?v=ICkebdbi91k)
