---
title: Hashcat (WPA Handshake Auditing)
category: Security
summary: Verify Hashcat binaries with PGP, batch-convert capture files to hc22000 with hcxpcapngtool, and audit Wi-Fi passphrases on networks you own.
tags: wifi, auditing, linux
---

# Hashcat (WPA Handshake Auditing)

[Hashcat](https://hashcat.net/hashcat/) is a GPU- and CPU-accelerated password recovery and auditing tool. Use this workflow only on wireless networks and devices you own or have explicit written permission to test.

## 1. Install & Verify Hashcat

On Debian/Ubuntu you can install via `apt` (`sudo apt-get update && sudo apt-get install hashcat`), or download the latest release archive and PGP signature from [hashcat.net/hashcat/](https://hashcat.net/hashcat/):

```sh
cd ~/Downloads
gpg --keyserver keys.gnupg.net --recv 8A16544F
gpg --verify hashcat-*.asc hashcat-*.7z
# Expect: "Good signature"

cd hashcat*
./hashcat.bin --version
```

## 2. Convert Captures to `.hc22000`

Convert a single capture file using `hcxpcapngtool` (or the online [cap2hashcat](https://hashcat.net/cap2hashcat/) converter):

```sh
./hcxpcapngtool -o ~/Downloads/file.hc22000 ~/Downloads/Handshakes/file.pcap
```

### Batch Conversion Script (`batch_convert_pcap_into_hc22000.sh`)

```bash
#!/usr/bin/env bash
set -euo pipefail

in_dir=~/Downloads/Handshakes
out_dir=~/Downloads/Hashfiles
mkdir -p "$out_dir"

for f in "$in_dir"/*.{pcap,pcapng,cap}; do
  [ -f "$f" ] || continue
  base=$(basename "$f")
  out="$out_dir/${base%.*}.hc22000"
  ./hcxpcapngtool -o "$out" "$f"
  if [ ! -s "$out" ]; then
    rm -f "$out"
    printf 'No hashes for %s\n' "$f"
  else
    printf 'Wrote %s\n' "$out"
  fi
done
```

## 3. Run Dictionary Audit

```sh
cd ~/Downloads/hashcat*
./hashcat.bin -m 22000 ~/Downloads/Hashfiles/*.hc22000 ../Dictionaries/

# Review recovered entries
cat hashcat.potfile
```

## References

- [Hashcat Official Site](https://hashcat.net/hashcat/)
- [hcxtools on GitHub](https://github.com/ZerBea/hcxtools)
