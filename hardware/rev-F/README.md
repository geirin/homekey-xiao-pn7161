# HomeKey XIAO-C6 + PN7161 MINI – carrier board rev F

Same board as rev E (29 × 30.85 mm, everything on the top side), but for the
**Seeed XIAO ESP32-C6**. It has an onboard ceramic Wi-Fi antenna, so no external
antenna is needed, and a Thread radio for a possible Matter/Thread move later.

Changes from rev E:
- U1 is a XIAO ESP32C6 (113991254, JLCPCB C27675191). Same footprint and pinout positions.
- Copper-free area (both layers) under the end opposite USB, out to the right edge
  (D7/D8 side), where the ceramic antenna sits (confirmed from product photo),
  so the ground plane does not detune Wi-Fi.
- Back silkscreen with the C6 GPIO numbers. Copper traces unchanged.

## Ordering at JLCPCB
Files:
- `jlcpcb/HomeKey-XIAO-PN7161-revF-JLCPCB-gerbers.zip`
- `jlcpcb/HomeKey-XIAO-PN7161-revF-BOM-JLCPCB.csv`
- `jlcpcb/HomeKey-XIAO-PN7161-revF-CPL-JLCPCB.csv`

PCB: 2 layers, 1.6 mm, LeadFree HASL, green, Remove Mark.
PCB Assembly: Top Side, Confirm Parts Placement: Yes.

| Ref | Part | JLCPCB # | Notes |
|---|---|---|---|
| U1 | Seeed XIAO ESP32C6 (113991254) | C27675191 | Extended, check stock |
| J1 | Molex 53048-1010 | C564032 | Extended, through-hole |
| C1 | 22 µF 1206 | C12891 | Basic |
| C2 | 10 µF 0805 | C15850 | Basic |
| C3 | 100 nF 0603 | C14663 | Basic |
| R1 | 10 kΩ 0603 | C25804 | Basic, DWL pull-down |

In the placement view: USB connector towards the top edge (where "USB" is printed),
J1 pins over the holes. JLCPCB's 3D model may differ slightly from the C3 model.

## Firmware (Web UI → Hardware)
Standard HomeKey-ESP32 firmware for ESP32-C6.
Reader type PN7161, Preset: Custom:

| Signal | XIAO pin | GPIO on C6 |
|---|---|---|
| SS (NSS) | D5 | 23 |
| SCK | D2 | 2 |
| MISO | D3 | 21 |
| MOSI | D4 | 22 |
| IRQ | D1 | 1 |
| VEN | D10 | 18 |

None of these are ESP32-C6 strapping pins (4, 5, 8, 9, 15) or USB pins (12, 13).
Verified: the C6 firmware accepts all six pins (tested on a DFRobot DFR1117).
The device reboots after saving.

VDD = 3V3, VANT = VUSB (5 V from USB). Use a USB charger rated at least 1 A, not a laptop port.

## J1 pin order
VANT, GND, VDD, VEN, IRQ, SCK, MISO, MOSI, NSS, DWL (marked VANT/DWL).
Use the cable variant that connects VANT to VANT. Measure before applying power.

## Antenna
The default is the onboard ceramic antenna (GPIO14 low). Leave U.FL unconnected.
In the enclosure: keep the XIAO's antenna end away from metal, ideally facing into the room.
The enclosure can drop the Wi-Fi antenna recess and go back to `standoff_h = 6` in `enclosure/box.py`.

## Status
Not built yet. Copper is identical to rev E (only silkscreen and an antenna keep-out differ); the C6 pin configuration was verified in the firmware.
