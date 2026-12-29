---
title: Meshtastic on RAK WisBlock 4631
category: Hardware
summary: Flash Meshtastic firmware onto a RAKwireless WisCore RAK4631 LoRa board via DFU mode on Linux.
tags: lora, meshtastic, rak4631, firmware
---

# Meshtastic on RAK WisBlock 4631

Flash and configure a standalone LoRa mesh node using a RAKwireless WisCore RAK4631 board.

## Firmware Flashing Steps

1. Open the [Meshtastic Web Flasher](https://flasher.meshtastic.org/) in a Chromium-based browser.
2. Select **RAK WisBlock 4631** and the latest firmware release, then download the `.uf2` file.
3. Connect the board over USB-C using a **data-capable** USB cable (charge-only cables will not enumerate). Verify detection:

```sh
lsusb | grep RAK
# Example: Bus 001 Device 012: ID 239a:8029 Adafruit WisCore RAK4631 Board
```

4. Press the board's **Reset** button twice quickly to enter DFU mode (the green LED will pulse).
5. Confirm the mounted mass-storage / serial device:

```sh
ls /dev/serial/by-id/
```

6. Copy the downloaded `firmware-rak4631-*.uf2` file onto the mounted DFU drive. The board reboots automatically when the transfer finishes.
7. Unplug and reconnect USB-C, then open [client.meshtastic.org](https://client.meshtastic.org/) in Chromium and connect via **Serial** (typically `ttyACM0`).
8. If Serial does not connect, pair over Bluetooth using the Meshtastic mobile app (default PIN: `123456`).

## References

- [RAK4631 Hardware Docs](https://meshtastic.org/docs/hardware/devices/rak-wireless/wisblock/core-module/?rakcore=RAK4631)
- [Meshtastic Web Flasher](https://flasher.meshtastic.org/)
- [Meshtastic Web Client](https://client.meshtastic.org/)
