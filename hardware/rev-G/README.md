# HomeKey XIAO-C6 + PN7161 (I2C module) – carrier board rev G

Rev F changed for the **standard ELECHOUSE PN7161 NFC module (I2C)**, the one with the antenna
on the module (42.70 × 40.10 mm, MX1.25 8P connector), instead of the PN7161 MINI (SPI) with a
separate antenna. Same board size (29 × 30.85 mm), everything on the top side, XIAO ESP32-C6.

Changes from rev F:
- J1 is an 8-pin PicoBlade (Molex 53048-0810) in the module's pin order:
  DWL, SDA, SCL, IRQ, VEN, VDD, GND, VANT (pin 1 → 8; marked DWL/VANT).
- SPI replaced by I2C. The module has no I2C pull-ups, so R2/R3 (2.2 kΩ to 3V3) sit next to
  the XIAO.
- R1 (DWL pull-down) removed: the module has its own 10 kΩ pull-down, and DWL is not connected.
- 3V3 to J1 runs along the right and bottom edge.

Generated from rev F by [`../scripts/build_revG.py`](../scripts/build_revG.py) (KiCad 7).
DRC: no errors, no unconnected pads (only the warnings rev F also has).

![Rev G, top](preview.png)

## Status

Not built. **Check before ordering:**
- The cable variant: it must connect pin 1 to pin 1 (DWL to DWL, VANT to VANT). The module's
  silkscreen confirms the order next to its connector, DWL at one end and VANT at the other
  (DWL, SDA, SCL, IRQ, VEN, VDD, GND, VANT), the same as J1. Check with a multimeter.
- The chip marking: the module board ("PN7160/1 MODULE V2") is shared by the PN7160 and the
  PN7161; only the PN7161 has ECP (Express mode).
- A JLCPCB part number for J1 (Molex 53048-0810); not filled in yet.
- The XIAO pins: SDA D1 (GPIO1), SCL D2 (GPIO2), IRQ D3 (GPIO21), VEN D10 (GPIO18). None are
  ESP32-C6 strapping pins (4, 5, 8, 9, 15) or USB pins (12, 13).

## Ordering at JLCPCB

Files:
- `jlcpcb/HomeKey-XIAO-PN7161-revG-JLCPCB-gerbers.zip`
- `jlcpcb/HomeKey-XIAO-PN7161-revG-BOM-JLCPCB.csv`
- `jlcpcb/HomeKey-XIAO-PN7161-revG-CPL-JLCPCB.csv`

PCB: 2 layers, 1.6 mm, LeadFree HASL, green, Remove Mark.
PCB Assembly: Top Side, Confirm Parts Placement: Yes.

| Ref | Part | JLCPCB # | Notes |
|---|---|---|---|
| U1 | Seeed XIAO ESP32C6 (113991254) | C27675191 | Extended, check stock |
| J1 | Molex 53048-0810 | (look up) | Through-hole |
| C1 | 22 µF 1206 | C12891 | Basic |
| C2 | 10 µF 0805 | C15850 | Basic |
| C3 | 100 nF 0603 | C14663 | Basic |
| R2, R3 | 2.2 kΩ 0603 | C4190 | Basic, I2C pull-ups |

In the placement view: USB connector towards the top edge, J1 pins over the holes.

## Firmware

[HAP-ESPHome](https://github.com/geirin/HAP-ESPHome): `examples/homekey-reader-revG-c6.yaml`
(`pn7160_i2c`, address 0x28).

VDD = 3V3, VANT = 5 V from USB. Use a USB charger rated at least 1 A.

## J1 pin order

DWL, SDA, SCL, IRQ, VEN, VDD, GND, VANT (marked DWL/VANT). Measure VANT–VANT and GND–GND
with a multimeter before applying power: with the wrong cable variant, 5 V reaches DWL.

## Module

Two Ø 3.05 mm mounting holes (7.20 mm from the left and 7.90 mm from the top edge; 7.70 mm from
the right and 7.20 mm from the bottom edge). The enclosure has not been changed for this module yet.
