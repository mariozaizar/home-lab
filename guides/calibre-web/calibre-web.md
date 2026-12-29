---
title: Calibre-Web Automated
category: Media & Books
summary: Self-hosted e-book library with automatic format conversion, folder ingestion, and optional Hardcover metadata sync.
tags: docker, epub, calibre
---

# Calibre-Web Automated

[Calibre-Web Automated (CWA)](https://github.com/crocodilestick/Calibre-Web-Automated) extends Calibre-Web with automatic folder ingestion (`./ingest`), format conversion, and metadata enforcement.

## Notes

- Keep `NETWORK_SHARE_MODE=true` when your Calibre library resides on an NFS or SMB share (disables SQLite WAL locking).
- Optionally set `HARDCOVER_TOKEN` to sync metadata with Hardcover.
- Use `calibre-web.classic.yaml` if you prefer the standard LinuxServer.io `calibre-web` image with the universal Calibre mod.

## References

- [Calibre-Web Automated Repository](https://github.com/crocodilestick/Calibre-Web-Automated)
- [Hardcover API Getting Started](https://docs.hardcover.app/api/getting-started/)
