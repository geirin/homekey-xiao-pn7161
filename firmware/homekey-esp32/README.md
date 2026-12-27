# HomeKey-ESP32: custom build for this reader

`homekey-custom.patch` is the change set used to build the firmware that runs on the
rev E reader today: [HomeKey-ESP32](https://github.com/rednblkx/HomeKey-ESP32) by rednblkx,
trimmed for this hardware and with P-384 certificates for MQTT over TLS.

It applies to HomeKey-ESP32 commit `e73fbe9` (2026-11-09, `main`).

## What it changes

| Area | Change |
|---|---|
| NFC | PN7161 (SPI) is the only reader; PN532 and ST25R3916 support is left out of the build. Default reader type is PN7160/PN7161 |
| Ethernet | Removed (the XIAO has none) |
| TLS (MQTT) | ECDSA only: EC P-256 and P-384 certificates and keys; RSA key exchange and RSA keys are rejected. P-384 is enabled in mbedTLS |
| Web UI | Texts updated to match (certificate requirements, hardware options) |

## Build

ESP-IDF 5.5 (the build VM uses 5.5.5), same as upstream HomeKey-ESP32.

```bash
git clone --recursive https://github.com/rednblkx/HomeKey-ESP32
cd HomeKey-ESP32
git checkout e73fbe9
git submodule update --init --recursive
git apply /path/to/homekey-custom.patch
idf.py set-target esp32c3
idf.py build
```

For an OTA update upload both `build/HomeKey-ESP32.bin` and `build/spiffs.bin` (the web UI);
uploading only the app leaves the old web UI in place.

The binaries of the build that is installed on the reader are kept outside git
(`~/homekey-build/rollback/` on the Mac), for flashing back if needed.
