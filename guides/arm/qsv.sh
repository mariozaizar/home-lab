#!/bin/sh
set -e

# Verify whether HandBrakeCLI detects Intel QuickSync Video (qsv_h264 / qsv_h265)
HandBrakeCLI --help | grep -A12 "Select video encoder"

# Install Intel VA-API and MediaSDK drivers if QSV encoders are missing:
# apt-get update
# apt-get install -qqy intel-media-va-driver-non-free vainfo libmfx1 libmfx-tools
