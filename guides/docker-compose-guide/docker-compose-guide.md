---
title: Docker & Docker Compose Quick Start
category: Docker
summary: How to deploy these stacks on UGREEN NAS (UGOS Pro) or any Linux host using self-contained Docker Compose files.
tags: compose, ugreen, nas
---

# Docker & Docker Compose Quick Start

Every Docker recipe in this repository includes a self-contained `<recipe>.yaml` designed for copy-and-paste deployment. All recipes have been tested on a **UGREEN NAS** and also work on any standard Linux host running Docker Compose v2.

## Deploying on UGREEN NAS (UGOS Pro)

1. Open the **Docker** app in UGOS Pro and go to **Project > Create**.
2. Give the project a name and select a local folder for persistent config/data volumes.
3. Paste the recipe's YAML directly into the Compose editor.
4. Update any placeholder paths, ports, or secrets (such as `./books` or `change_me_db_password`) with your own values.
5. Click **Deploy**.

## Deploying via CLI (Linux / macOS)

If you clone this repository onto a server, each recipe lives in its own folder under `guides/<recipe>/`:

```sh
cd guides/<recipe>
# Edit <recipe>.yaml locally with your paths, ports, and secrets
docker compose -f <recipe>.yaml up -d
```

Common lifecycle commands:

```sh
# Pull latest images and recreate containers
docker compose -f <recipe>.yaml pull && docker compose -f <recipe>.yaml up -d

# Tail container logs
docker compose -f <recipe>.yaml logs -f

# Stop and remove containers (preserves mounted volumes)
docker compose -f <recipe>.yaml down
```

## Keeping Secrets Out of Git

- `.env`, `*.secret.yaml`, and service config files containing API keys (such as `guides/arm/config.yaml` and `guides/arm/apprise.yaml`) are listed in `.gitignore`.
- Generate strong random secrets locally whenever a stack asks for a password or secret key:

```sh
# 32-byte hex secret (RomM, Terminus, database passwords)
openssl rand -hex 32

# Base64 app key (Speedtest Tracker)
echo -n 'base64:'; openssl rand -base64 32
```

## Common Environment Variables

- `PUID` / `PGID`: Host user and group IDs for file ownership on mounted volumes (run `id` on Linux to check yours; defaults to `1000`).
- `TZ`: IANA timezone name (for example `America/Los_Angeles` or `Etc/UTC`).
- Volume paths: Relative paths like `./config` store container state alongside the project folder; replace media paths like `BOOKS_PATH`, `MUSIC_PATH`, or `ROMS_PATH` with your NAS shared folder paths.
