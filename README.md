# nura-munch-firmware

Proprietary firmware for the Xiaomi POCO F4 (`munch`), laid out as it is
installed (`lib/firmware/...`). Consumed by the `firmware-xiaomi-munch`
package of [nura-munch](https://github.com/Sucharek233/nura-munch), which
pins a commit of this repo.

All files come from munch's stock firmware (Qualcomm / Xiaomi). Split
`.mdt` + `.bNN` images are joined into single `.mbn` files with
`tools/squash-mdt.py` (output verified byte-identical to the stock joined
`a650_zap.elf`). Regenerate everything with:

    tools/import-from-dump.sh /path/to/munch-firmware-dump /path/to/modem/image

| File | From | Used by |
|---|---|---|
| `qcom/sm8250/xiaomi/munch/a650_zap.mbn` | `a650_zap.mdt` | GPU (zap shader) |
| `qcom/sm8250/xiaomi/munch/adsp.mbn` | `adsp.mdt` | audio DSP remoteproc |
| `qcom/sm8250/xiaomi/munch/slpi.mbn` | `slpi.mdt` | sensors DSP remoteproc |
| `qcom/sm8250/xiaomi/munch/venus.mbn` | `venus.mdt` | video decoder and encoder |

Source: the stock fastboot ROM
`munch_global_images_OS1.0.12.0.ULMMIXM_14.0`. `adsp`, `slpi` and `venus` are
identical to the ones in its `images/NON-HLOS.bin` (`image/` directory).
`a650_zap` isn't in that image and came from a dump of munch's firmware.

### Fingerprint application (`lib/firmware/gfmun.*`)

The signed Goodix application that runs in the phone's secure world and does
all the scanning and matching. Unchanged files from `NON-HLOS.bin` (`image/`)
of `munch_global_images_OS1.0.12.0.ULMMIXM_14.0`, the same for every phone.
They stay split and in this place because the loader looks for them there, and
their segments can't be joined like the ones above. Calibration and enrolled
fingers belong to a single phone and are never put here.

### Camera sensor tables (`lib/firmware/xiaomi/munch/camera/`)

Register tables for the `munch-camera` kernel driver, made from the sensor
module files of munch's stock camera stack
(`/vendor/lib64/camera/com.qti.sensormodule.munch_*.bin`) with
`tools/camsensor.py` of the
[hakios](https://github.com/Akhdaa/hakios-xiaomi-munch) port. The module files
came from a dump of munch's firmware. They are the same for every phone, the
per-phone calibration is in the camera modules' EEPROMs and isn't used.

| File | From | Camera |
|---|---|---|
| `ov64b40.tab` | `munch_sunny_ov64b40_wide` | main (Sunny module) |
| `imx582.tab` | `munch_ofilm_imx582_wide` | main (Ofilm module) |
| `imx596.tab` | `munch_sunny_imx596_front` (the Ofilm one gives the same table) | front |
| `gc02m1.tab` | `munch_sunny_gc02m1_macro` (the Ofilm one gives the same table) | macro |

### Sensor DSP files (`usr/share/qcom/sm8250/Xiaomi/munch/`)

Served to the SLPI by `hexagonrpcd`, which finds this directory from the
device tree (model "Xiaomi ...", compatible "xiaomi,munch").

| Path | From (stock) |
|---|---|
| `dsp/sdsp/` | `/vendor/dsp/sdsp` (fastrpc shell, sensor libraries) |
| `sensors/config/` | `/vendor/etc/sensors/config` (sensor JSON configs) |
| `sensors/sns_reg.conf` | `/vendor/etc/sensors/sns_reg_config` |
| `socinfo/` | 5 generic `/sys/devices/soc0` values (no serial number) |

`sensors/registry/` is deliberately absent: it holds each phone's factory
calibration. The device package fills it at boot from the phone's own
`persist` partition (mounted read-only).

## Never committed here

Per-device data stays off this repo: EFS / modemst partition dumps (IMEI,
RF calibration), Wi-Fi/Bluetooth MAC address files, and sensor calibration
from `persist`.
