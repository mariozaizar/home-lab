---
title: Glances
category: Monitoring
summary: Real-time system, CPU, memory, disk, and Docker container monitoring dashboard.
tags: docker, metrics, system
---

# Glances

[Glances](https://nicolargo.github.io/glances/) provides a real-time web dashboard and API for host hardware metrics and Docker container stats.

## Notes

- Runs with `network_mode: host` and `pid: host` so it can read host network interfaces and process trees.
- Mounts `/var/run/docker.sock` read-only (`:ro`) for container telemetry.

## References

- [Glances Documentation](https://glances.readthedocs.io/)
