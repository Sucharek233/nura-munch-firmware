# nura-munch-firmware

Proprietary firmware for the Xiaomi POCO F4 (`munch`), laid out as it is
installed (`lib/firmware/...`). Consumed by the `firmware-xiaomi-munch`
package of [nura-munch](https://github.com/Sucharek233/nura-munch), which
pins a commit of this repo.

All files come from munch's stock firmware (Qualcomm / Xiaomi). Split
`.mdt` + `.bNN` images are joined into single `.mbn` files with
`tools/squash-mdt.py` (output verified byte-identical to the stock joined
`a650_zap.elf`). Regenerate everything with:

    tools/import-from-dump.sh /path/to/munch-firmware-dump

| File | From | Used by |
|---|---|---|
| `qcom/sm8250/xiaomi/munch/a650_zap.mbn` | `a650_zap.mdt` | GPU (zap shader) |
| `qcom/sm8250/xiaomi/munch/adsp.mbn` | `adsp.mdt` | audio DSP remoteproc |
| `qcom/sm8250/xiaomi/munch/slpi.mbn` | `slpi.mdt` | sensors DSP remoteproc |

## Never committed here

Per-device data stays off this repo: EFS / modemst partition dumps (IMEI,
RF calibration), Wi-Fi/Bluetooth MAC address files, and sensor calibration
from `persist`.
