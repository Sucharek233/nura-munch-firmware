#!/bin/bash
# Regenerate lib/firmware from a stock munch firmware dump.
#   tools/import-from-dump.sh /path/to/munch-firmware [/path/to/modem/image]
# The second one is the image/ directory of NON-HLOS.bin (a FAT image) from
# the stock ROM, for the video firmware.
# Only files on the allowlist below are imported. Never add per-device
# data: EFS/modemst partitions (IMEI, RF calibration), MAC address files,
# sensor calibration from /mnt/vendor/persist.
set -euo pipefail
DUMP="${1:?usage: $0 /path/to/munch-firmware [/path/to/modem/image]}"
MODEM="${2:-}"
cd "$(dirname "$0")/.."
DST=lib/firmware/qcom/sm8250/xiaomi/munch
mkdir -p "$DST"
squash() { python3 -I tools/squash-mdt.py "$1" "$2"; }

squash "$DUMP/fw-gpu/a650_zap.mdt"     "$DST/a650_zap.mbn"
squash "$DUMP/fw-audio/adsp.mdt"       "$DST/adsp.mbn"
squash "$DUMP/fw-sensors/slpi/slpi.mdt" "$DST/slpi.mbn"
if [ -n "$MODEM" ]; then
	squash "$MODEM/venus.mdt" "$DST/venus.mbn"
	cp "$MODEM"/gfmun.mdt "$MODEM"/gfmun.b0[0-7] lib/firmware/
fi
