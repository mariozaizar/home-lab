# Home Lab

A curated collection of self-hosted Docker Compose recipes, Linux server notes, and SBC/edge hardware guides.

Browse the static documentation site at **[mariozaizar.github.io/home-lab/](https://mariozaizar.github.io/home-lab/)**.

## Repository Layout

- `guides/<recipe>/`: Self-contained folder per recipe containing `<recipe>.md` and any companion Docker Compose files (`<recipe>.yaml`), example configs, or helper scripts.
- `docs/`: Zero-dependency static GitHub Pages site matching [mariozaizar.com](https://www.mariozaizar.com/).
- `scripts/build_docs.py`: Zero-dependency Python 3 script that compiles `guides/` into `docs/`.

## Quick Start & Secret Handling

Personal credentials, API keys, private domains, and local volume paths are intentionally excluded from Git. Every recipe YAML is self-contained with safe placeholder values so you can copy-paste directly into a NAS UI (such as UGREEN UGOS Pro) or run locally via CLI:

```sh
cd guides/<recipe>
docker compose -f <recipe>.yaml up -d
```

Local `.env` files, `*.secret.yaml`, and service-specific config files containing keys (such as `guides/arm/config.yaml` and `guides/arm/apprise.yaml`) are listed in `.gitignore` so you can test recipes locally without exposing secrets.

## Rebuilding the `docs/` Site

After editing any file in `guides/`, regenerate the static HTML pages using Python 3 (standard library only, no external packages required):

```sh
python3 scripts/build_docs.py
```

## Categories

1. **Docker**: Docker & Docker Compose Quick Start (UGREEN NAS & Linux CLI)
2. **Local AI**: Ollama & Open WebUI
3. **Media & Books**: Automatic Ripping Machine (ARM), Calibre-Web Automated, Kavita, Navidrome, FreshRSS, Kiwix
4. **Retro Gaming**: RomM, EmulatorJS
5. **Networking & VPN**: Nginx Proxy Manager, VPN-Routed Stack (Gluetun, qBittorrent & Browsers)
6. **Monitoring**: Glances, PeaNUT, Speedtest Tracker, Fing Agent, ntfy
7. **Utilities**: Stirling-PDF, Terminus (TRMNL BYOS)
8. **Hardware**: ClockworkPi uConsole All-in-One Board, Meshtastic on RAK WisBlock 4631, Waveshare 2.13" E-Paper HAT, Docker & Jellyfin on GL-MT3000 Travel Router, PiTemplar
9. **Linux**: Custom Linux MOTD
10. **Security**: Hashcat, Pwnagotchi USB Connection Sharing
