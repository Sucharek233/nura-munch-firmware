#!/bin/bash
# Regenerate lib/firmware from a stock munch firmware dump.
#   tools/import-from-dump.sh /path/to/munch-firmware
# Only files on the allowlist below are imported. Never add per-device
# data: EFS/modemst partitions (IMEI, RF calibration), MAC address files,
# sensor calibration from /mnt/vendor/persist.
set -euo pipefail
DUMP="${1:?usage: $0 /path/to/munch-firmware}"
cd "$(dirname "$0")/.."
DST=lib/firmware/qcom/sm8250/xiaomi/munch
mkdir -p "$DST"
squash() { python3 -I tools/squash-mdt.py "$1" "$2"; }

squash "$DUMP/fw-gpu/a650_zap.mdt"     "$DST/a650_zap.mbn"
squash "$DUMP/fw-audio/adsp.mdt"       "$DST/adsp.mbn"
squash "$DUMP/fw-sensors/slpi/slpi.mdt" "$DST/slpi.mbn"
