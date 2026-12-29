---
title: ntfy (Push Notifications)
category: Monitoring
summary: Self-hosted HTTP-based pub-sub push notification server for scripts, Docker alerts, and Apprise.
tags: docker, notifications, push, webhooks
---

# ntfy (Push Notifications)

[ntfy](https://ntfy.sh/) sends push notifications to phones and desktops via simple HTTP requests, webhooks, or Apprise.

## Notes

- Test publishing a message:

```sh
curl -d "Home lab backup finished" http://<host-ip>:1010/homelab
```

- To enforce user login, uncomment `NTFY_AUTH_FILE` and `NTFY_AUTH_DEFAULT_ACCESS=deny-all` in `ntfy.yaml` and add an admin user:

```sh
docker exec -it ntfy ntfy user add --role=admin admin
```

## References

- [ntfy Configuration Reference](https://docs.ntfy.sh/config/)
