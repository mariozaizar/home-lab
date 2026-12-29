---
title: RomM (ROM Manager)
category: Retro Gaming
summary: Self-hosted retro game library and ROM manager backed by MariaDB with automated artwork and metadata scraping.
tags: docker, roms, mariadb
---

# RomM (ROM Manager)

[RomM](https://romm.app/) organizes your retro game collection with box art, metadata scraping, achievements, and in-browser emulation.

## Notes

- Generate unique secrets for `ROMM_DB_PASSWORD`, `ROMM_DB_ROOT_PASSWORD`, and `ROMM_AUTH_SECRET_KEY` (`openssl rand -hex 32`).
- Optional metadata scrapers (ScreenScraper, RetroAchievements, SteamGridDB) can be enabled by filling in their credentials in `romm.yaml`. Hasheous is enabled by default.
- Both containers communicate over a dedicated bridge network (`romm_net`) so MariaDB stays isolated from the host.

## References

- [RomM Documentation](https://docs.romm.app/)
