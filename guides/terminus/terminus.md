---
title: Terminus (TRMNL BYOS)
category: Utilities
summary: Self-hosted Bring Your Own Server (BYOS) backend for TRMNL e-ink dashboards using Hanami, Sidekiq, PostgreSQL, and Valkey.
tags: docker, trmnl, eink, dashboard, postgres, valkey
---

# Terminus (TRMNL BYOS)

[Terminus](https://github.com/usetrmnl/terminus/) is the open-source Bring Your Own Server (BYOS) backend for TRMNL e-ink displays (Hanami web, Sidekiq worker, PostgreSQL, and Valkey).

## Notes

- Generate distinct 32-byte hex secrets (`openssl rand -hex 32`) for `APP_SECRET`, `POSTGRES_PASSWORD`, and `VALKEY_PASSWORD`.
- PostgreSQL (`6432`) and Valkey (`7379`) use non-default host ports to avoid conflicts with local databases.
- The `init-certificates` helper container installs Cloudflare Origin CA root certificates into the shared volume before `web` starts.

## References

- [Terminus GitHub Repository](https://github.com/usetrmnl/terminus/)
- [TRMNL BYOS Documentation](https://docs.trmnl.com/go/diy/byos)
