---
title: ClockworkPi uConsole All-in-One Board
category: Hardware
summary: Configure RTC, RTL-SDR (SDR++), GPS (gpsd + Viking), and Meshtasticd LoRa on the HackerGadgets uConsole extension board (CM4 & CM5).
tags: uconsole, lora, sdr, gps, meshtastic
---

# ClockworkPi uConsole All-in-One Board

Complete setup guide for the HackerGadgets RTL-SDR / LoRa / GPS / RTC / USB Hub All-in-One extension board on a ClockworkPi uConsole running Rex's ported Debian Bookworm image.

> **Hardware Warning:** Always connect the corresponding antenna before powering on or transmitting with SDR or LoRa. Operating a transmitter without an antenna can reflect RF energy back into the radio frontend and damage it.

## 1. OS Installation

1. Download Rex's ported Bookworm image (`ClockworkPi-Bookworm-6.12.y` or `6.6.y`) from the ClockworkPi forum.
2. Flash it to a microSD card using Raspberry Pi Imager (select Raspberry Pi 4 for CM4).

## 2. Real Time Clock (RTC)

Edit `/boot/firmware/config.txt` and add the matching block:

**For CM4:**

```ini
# RTC
dtparam=i2c_arm=on
dtoverlay=i2c-rtc,pcf85063a
```

**For CM5:**

```ini
# RTC (disable CM5 internal RTC and remap i2c0 to GPIO38/39)
dtparam=rtc=off
dtoverlay=i2c-rtc,pcf85063a,i2c_csi_dsi0
```

Reboot and verify:

```sh
sudo hwclock -r
```

If no output appears, verify the coin-cell battery orientation (some kits ship with the battery inserted backwards).

## 3. Software Defined Radio (RTL-SDR & SDR++)

Connect the antenna to the `SDR` IPEX connector, then install SDR++:

```sh
sudo apt install sdrpp
sudo reboot
```

Launch `sdrpp` from the terminal or application menu:

1. Under **Source**, choose `RTL-SDR` and verify your device (`Generic RTL OEM`) is selected.
2. Under **Radio**, choose `WFM` for FM broadcast testing.
3. Tune to a local FM station (for example `97.300` or `106.900` MHz) and click **Play**.

## 4. GPS, gpsd & Viking Maps

Enable UART in `/boot/firmware/config.txt`:

- **CM4:** `enable_uart=1`
- **CM5:** `dtparam=uart0`

On **CM4**, also edit `/boot/firmware/cmdline.txt` and remove `console=serial0,115200` so the serial console does not interfere with NMEA GPS output. Reboot and connect the GPS antenna.

Test raw NMEA output (use `/dev/ttyAMA0` on CM5):

```sh
sudo apt install minicom
sudo minicom -D /dev/ttyS0 -b 9600
# Exit minicom: Ctrl+A, then Q
```

### Run gpsd as a systemd Service for Viking

```sh
sudo apt install gpsd gpsd-clients
sudo systemctl stop gpsd.socket
sudo systemctl disable gpsd.socket
```

Create `/etc/systemd/system/gpsd-serial0.service`:

```ini
[Unit]
Description=GPSD service for /dev/serial0
Requires=sys-devices-serial0.device
After=network.target

[Service]
ExecStart=/usr/sbin/gpsd -N -n /dev/serial0 -F /var/run/gpsd.sock
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Enable and verify:

```sh
sudo systemctl daemon-reexec
sudo systemctl enable --now gpsd-serial0.service
cgps -s
```

In **Viking**, go to **Layers > New Layer > GPS > gpsd** and connect to `localhost` port `2947`.

## 5. Meshtasticd (LoRa SX1262)

Enable SPI1 in `/boot/firmware/config.txt`:

```ini
# Meshtastic LoRa
dtparam=spi=on
dtoverlay=spi1-1cs
```

Connect the 433/915 MHz LoRa antenna and disable the conflicting DevTerm printer service on Rex's image:

```sh
sudo systemctl disable --now devterm-printer.service
```

Install dependencies and `meshtasticd`:

```sh
sudo apt install libgpiod-dev libyaml-cpp-dev libbluetooth-dev libusb-1.0-0-dev libi2c-dev openssl libssl-dev libulfius-dev liborcania-dev

echo 'deb http://download.opensuse.org/repositories/network:/Meshtastic:/beta/Debian_12/ /' | sudo tee /etc/apt/sources.list.d/network:Meshtastic:beta.list
curl -fsSL https://download.opensuse.org/repositories/network:/Meshtastic:/beta/Debian_12/Release.key | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/network_Meshtastic_beta.gpg > /dev/null
sudo apt update && sudo apt install meshtasticd
```

Update `/etc/meshtasticd/config.yaml`:

```yaml
Lora:
  Module: sx1262
  DIO2_AS_RF_SWITCH: true
  DIO3_TCXO_VOLTAGE: true
  IRQ: 26
  Busy: 24
  Reset: 25
  spidev: spidev1.0

GPS:
  # Use /dev/ttyAMA0 on CM5
  SerialPath: /dev/ttyS0

Webserver:
  Port: 443
  RootPath: /usr/share/meshtasticd/web
```

Enable the daemon and connect via `https://localhost` in your browser (accept the self-signed certificate, add a **New Connection** pointing to `localhost`, and set your LoRa region under **Config > LoRa**):

```sh
sudo systemctl enable --now meshtasticd
sudo systemctl status meshtasticd
```

## References

- [HackerGadgets uConsole Extension Board Guide](https://hackergadgets.com/pages/hackergadgets-uconsole-rtl-sdr-lora-gps-rtc-usb-hub-all-in-one-extension-board-setup-guide)
- [Rex's Bookworm 6.12 Image for uConsole](https://forum.clockworkpi.com/t/bookworm-6-12-y-for-the-uconsole-and-devterm/15847)
- [Meshtastic Linux Native Hardware Docs](https://meshtastic.org/docs/hardware/devices/linux-native-hardware/)
