---
title: Speedtest Tracker
category: Monitoring
summary: Track ISP download, upload, and latency performance over time on a cron schedule.
tags: docker, networking, speedtest, isp
---

# Speedtest Tracker

[Speedtest Tracker](https://docs.speedtest-tracker.dev/) runs scheduled Ookla speedtests and charts historical ISP throughput and latency.

## Notes

- Generate `APP_KEY` with `echo -n 'base64:'; openssl rand -base64 32`.
- Default schedule is every 3 hours (`0 */3 * * *`). Pin nearby Ookla server IDs via `SPEEDTEST_SERVERS`.

## References

- [Speedtest Tracker Encryption Docs](https://docs.speedtest-tracker.dev/security/encryption#application-key)
- [Ookla Speedtest Server List](https://c.speedtest.net/speedtest-servers-static.php)
