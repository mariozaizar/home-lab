---
title: Custom Linux MOTD
category: Linux
summary: Replace default Debian and Ubuntu login banners with a custom ANSI-colored ASCII Message of the Day.
tags: ssh, terminal, ascii
---

# Custom Linux MOTD

Add a clean custom ASCII banner to SSH logins on Debian/Ubuntu servers by adding an executable script to `/etc/update-motd.d/`.

## 1. Create a Custom MOTD Script

Create `/etc/update-motd.d/99-custom` and make it executable:

```sh
sudo nano /etc/update-motd.d/99-custom
sudo chmod +x /etc/update-motd.d/99-custom
```

Example script:

```sh
#!/bin/sh

GRAY="\033[38;5;244m"
WHITE="\033[1;37m"
RESET="\033[0m"

printf "%b\n" "${WHITE}"
cat << 'EOF'
  _   _                         _          _
 | | | | ___  _ __ ___   ___   | |    __ _| |__
 | |_| |/ _ \| '_ ` _ \ / _ \  | |   / _` | '_ \
 |  _  | (_) | | | | | |  __/  | |__| (_| | |_) |
 |_| |_|\___/|_| |_| |_|\___|  |_____\__,_|_.__/
EOF
printf "%b\n" "${RESET}"
```

## 2. Disable Default Banners

Clear the static `/etc/motd` file and remove execute permissions from the default dynamic scripts you do not need:

```sh
sudo truncate -s 0 /etc/motd
sudo chmod -x /etc/update-motd.d/10-* /etc/update-motd.d/50-* /etc/update-motd.d/80-*
```

Log in over SSH (or run `run-parts /etc/update-motd.d/`) to preview your banner.
