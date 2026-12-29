# HomeKey XIAO + PN7161

A small carrier board and window-mount enclosure for an Apple HomeKey door reader: a Seeed
XIAO ESP32 and an ELECHOUSE PN7161 MINI (SPI) NFC module with native ECP (Express mode).
Runs either [HAP-ESPHome with PN7161 support](https://github.com/geirin/HAP-ESPHome) (ESPHome, Home Assistant API) or
[HomeKey-ESP32](https://github.com/rednblkx/HomeKey-ESP32) (MQTT).

- Fully assembled by JLCPCB, no soldering: plug in the cable and screw it into the enclosure.
- Firmware: [HAP-ESPHome](https://github.com/geirin/HAP-ESPHome) (ready-made YAML for rev E and rev F in
  [examples/](https://github.com/geirin/HAP-ESPHome/tree/pn7161/examples)), or the standard HomeKey-ESP32 firmware
  (Reader PN7161, Preset Custom).
- Apple Watch and iPhone in Express mode, a tap takes about 70 ms
  (measured in the firmware log, rev E).
- NFC works through a window pane; the enclosure is taped to the inside of the glass.

![Connections](docs/wiring.png)

## Status

| Revision | MCU | Status |
|---|---|---|
| [rev E](hardware/rev-E) | XIAO ESP32-C3 (external Wi-Fi FPC antenna) | Built and in daily use (HAP-ESPHome) |
| [rev F](hardware/rev-F) | XIAO ESP32-C6 (onboard antenna, Thread radio) | Not built yet. Same copper as rev E; C6 pin configuration verified in the firmware |
| [rev G](hardware/rev-G) | XIAO ESP32-C6, for the PN7161 **I2C** module (antenna on the module) | Draft, not built. Pin order confirmed from the module's silkscreen |

## Firmware

**[HAP-ESPHome](https://github.com/geirin/HAP-ESPHome) (in daily use).** An ESPHome fork with HomeKey on the PN7161. The reader
is a HomeKit lock accessory and talks to Home Assistant over the ESPHome API; a tap fires an
event, and a Home Assistant automation operates the real lock, so the reader needs no
permission to perform Home Assistant actions. Configuration, flow diagram and test results:
[PN7161.md](https://github.com/geirin/HAP-ESPHome/blob/pn7161/PN7161.md).

**[HomeKey-ESP32](https://github.com/rednblkx/HomeKey-ESP32).** The original firmware, with
MQTT over TLS to Home Assistant. A small patch for this board is in
[firmware/homekey-esp32](firmware/homekey-esp32). Flow with HomeKey-ESP32, with transport
security and the secrets each device holds:

![HomeKey flow](docs/homekey-flow.png)

## What you need

| Item | Notes |
|---|---|
| Carrier board | Order from JLCPCB with the files in `hardware/rev-*/jlcpcb` (PCB + assembly, top side) |
| ELECHOUSE PN7161 MINI V1 (SPI) | With its supplied NFC antenna. Chip marking `71612` = PN7161B1HN (SPI) |
| Cable | 1.25 mm (PicoBlade / MX1.25) 10-pin, double-ended. Use the variant that connects VANT on the module to VANT on J1 |
| Wi-Fi antenna (rev E only) | The FPC antenna supplied with the XIAO ESP32-C3 |
| Enclosure | 3D-printed, see [enclosure](enclosure). M2 screws, VHB tape |
| Power | 5 V USB-C charger, at least 1 A |

## Pins

HAP-ESPHome: already set in the example YAML files. HomeKey-ESP32 (Web UI → Hardware):
Reader Type **PN7161**, Preset **Custom**:

| Signal | XIAO pin | GPIO C3 (rev E) | GPIO C6 (rev F) |
|---|---|---|---|
| SS | D5 | 7 | 23 |
| SCK | D2 | 4 | 2 |
| MISO | D3 | 5 | 21 |
| MOSI | D4 | 6 | 22 |
| IRQ | D1 | 3 | 1 |
| VEN | D10 | 10 | 18 |

No strapping or USB pins are used. On the C3, GPIO 12–21 are restricted by HomeKey-ESP32,
which is why IRQ is on D1. HomeKey-ESP32 reboots after saving.

## Notes

- **ESP32-C3 RAM (HomeKey-ESP32):** the firmware does not allow MQTT over TLS and an HTTPS
  web UI at the same time on the C3. Choose one (MQTT TLS recommended).
- **Wi-Fi:** the XIAO ESP32-C3 needs the external FPC antenna. The ESP32-C6 (rev F) has an
  onboard antenna; the board has a copper keep-out under it.
- **J1 pin order** (pin 1 → 10): VANT, GND, VDD, VEN, IRQ, SCK, MISO, MOSI, NSS, DWL.
  Check VANT–VANT and GND–GND with a multimeter before applying power.

## Repository layout

```
hardware/
  rev-E/      KiCad PCB, JLCPCB gerbers/BOM/CPL, BOM, preview   (XIAO ESP32-C3)
  rev-F/      KiCad PCB, JLCPCB gerbers/BOM/CPL, BOM, preview   (XIAO ESP32-C6)
  rev-G/      KiCad PCB, JLCPCB gerbers/BOM/CPL, BOM, preview   (XIAO ESP32-C6, PN7161 I2C module)
  scripts/    KiCad 7 pcbnew scripts that generated rev E and rev G
enclosure/    STEP/STL for the window enclosure + parametric CadQuery model
firmware/
  homekey-esp32/  Patch for HomeKey-ESP32 used on this board, build steps
docs/         Connection diagram, flow diagram, photos
```

The board was generated with KiCad 7 scripting and has no schematic file; the
[connection diagram](docs/wiring.svg) documents the circuit.

## Licenses

- Hardware (PCB, enclosure): [CERN-OHL-P-2.0](LICENSE)
- Scripts (`hardware/scripts`, `enclosure/box.py`): [MIT](LICENSE-SCRIPTS)

## Acknowledgements

- [HomeKey-ESP32](https://github.com/rednblkx/HomeKey-ESP32), [HAP-ESPHome](https://github.com/rednblkx/HAP-ESPHome)
  and [DigitalDoorKey](https://github.com/rednblkx/DigitalDoorKey) by rednblkx, including the PN7161 driver with ECP.
- ELECHOUSE PN7161 MINI module and Seeed Studio XIAO ESP32.

This project is not affiliated with Apple, rednblkx, ELECHOUSE or Seeed Studio.
