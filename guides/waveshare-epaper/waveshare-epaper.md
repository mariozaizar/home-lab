---
title: Waveshare 2.13" E-Paper HAT
category: Hardware
summary: Drive a Waveshare 2.13-inch e-Paper HAT (v4) from a Raspberry Pi using vendored Python libraries and Pillow.
tags: raspberry-pi, eink, python, display
---

# Waveshare 2.13" E-Paper HAT

Render custom status text on a [Waveshare 2.13-inch e-Paper HAT (v4)](https://www.waveshare.com/2.13inch-e-Paper-HAT.htm) attached to a Raspberry Pi.

## 1. Install System Dependencies

Ensure SPI is enabled via `raspi-config`, then install Python imaging packages:

```sh
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y python3-pip python3-pil python3-numpy
```

## 2. Vendor the Official Waveshare Driver

Clone the official driver repository and copy only the `waveshare_epd` module into a local `./vendor` folder:

```sh
git clone https://github.com/waveshareteam/e-Paper.git
mkdir -p vendor
cp -r e-Paper/RaspberryPi_JetsonNano/python/lib/waveshare_epd ./vendor/
rm -rf e-Paper
```

## 3. Display Update Script (`update_display.py`)

```python
import os
import sys

vendor_path = os.path.join(os.path.dirname(__file__), "vendor")
sys.path.insert(0, vendor_path)

from waveshare_epd import epd2in13_V4
from PIL import Image, ImageDraw, ImageFont


def update_screen(text_content: str) -> None:
    try:
        epd = epd2in13_V4.EPD()
        epd.init()
        epd.Clear(0xFF)

        # 2.13" resolution is 250x122; swap height/width for landscape orientation
        image = Image.new("1", (epd.height, epd.width), 255)
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default()

        draw.text((10, 40), text_content, font=font, fill=0)
        epd.display(epd.getbuffer(image))

        # Put the panel to deep sleep to protect the e-ink display
        epd.sleep()
    except IOError as err:
        print(f"Hardware communication error: {err}")
        sys.exit(1)


if __name__ == "__main__":
    input_text = sys.argv[1] if len(sys.argv) > 1 else "No text provided"
    update_screen(input_text)
```

Run the script:

```sh
python3 update_display.py "HELLO"
```

## References

- [Waveshare 2.13inch e-Paper HAT](https://www.waveshare.com/2.13inch-e-Paper-HAT.htm)
- [Waveshare e-Paper GitHub Repository](https://github.com/waveshareteam/e-Paper)
