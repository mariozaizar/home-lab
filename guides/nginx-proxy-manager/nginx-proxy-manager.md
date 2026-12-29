---
title: Nginx Proxy Manager
category: Networking & VPN
summary: Manage reverse proxy hosts and automatic Let's Encrypt SSL certificates through a web dashboard.
tags: docker, proxy, ssl, nginx
---

# Nginx Proxy Manager

[Nginx Proxy Manager (NPM)](https://nginxproxymanager.com/) manages reverse proxy hosts, access lists, and automatic Let's Encrypt SSL certificates through a web UI.

## Notes

- If ports `80`, `81`, or `443` are already used by your NAS or host OS, remap `NPM_HTTP_PORT`, `NPM_ADMIN_PORT`, and `NPM_HTTPS_PORT` (for example `800`, `811`, `4433`).

## References

- [Nginx Proxy Manager Guide](https://nginxproxymanager.com/guide/)
