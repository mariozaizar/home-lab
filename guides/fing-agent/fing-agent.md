---
title: Fing Agent
category: Monitoring
summary: Continuous local network discovery and device inventory agent for Fing.
tags: docker, networking, lan, scanner
---

# Fing Agent

[Fing Agent](https://www.fing.com/) monitors devices on your local network and reports outages and new hardware to the Fing mobile or desktop app.

## Notes

- Requires `network_mode: host` and `NET_ADMIN` capability to scan the local subnet. Pair the agent from the Fing app after deployment.

## References

- [Fing Agent Documentation](https://www.fing.com/)
