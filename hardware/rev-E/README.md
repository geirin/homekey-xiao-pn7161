# HomeKey XIAO-C3 + PN7161 MINI – carrier board rev E

2 layers, 29 × 30.85 mm, 1.6 mm FR4. All components on the TOP side so JLCPCB can
assemble everything in one pass. The PN7161 MINI sits off-board (in the enclosure)
and connects to J1 with a 1.25 mm 10-pin cable.

Changes from rev D:
- XIAO ESP32-C3 as an SMD part (castellated pads), assembled by JLCPCB.
- J1 is a Molex 53048-1010 (right-angle through-hole) on the top side, opening
  towards the bottom edge. Same hole pattern as 53047, so a vertical one also fits.
- The module is no longer mounted on the board: standoffs, H3/H4 and module outline removed.
- J2 and J3 removed.
- Four M2 holes in the corners for mounting in the enclosure.

## Ordering at JLCPCB
Files:
- `jlcpcb/HomeKey-XIAO-PN7161-revE-JLCPCB-gerbers.zip`
- `jlcpcb/HomeKey-XIAO-PN7161-revE-BOM-JLCPCB.csv`
- `jlcpcb/HomeKey-XIAO-PN7161-revE-CPL-JLCPCB.csv`

PCB: 2 layers, 1.6 mm, LeadFree HASL, green, Remove Mark.
PCB Assembly: Top Side, Confirm Parts Placement: Yes.

| Ref | Part | JLCPCB # | Notes |
|---|---|---|---|
| U1 | Seeed XIAO ESP32C3 (113991054) | C18212168 | Check stock; if unavailable use global sourcing/pre-order, or remove the line and solder the XIAO yourself |
| J1 | Molex 53048-1010 | C564032 | Through-hole, Extended |
| C1 | 22 µF 1206 | C12891 | Basic |
| C2 | 10 µF 0805 | C15850 | Basic |
| C3 | 100 nF 0603 | C14663 | Basic |
| R1 | 10 kΩ 0603 | C25804 | Basic, DWL pull-down |

The XIAO and J1 are not Basic parts and add a loading fee. J1 is through-hole; the
quote shows whether JLCPCB solders it with the selected assembly type.

Check in the placement view:
- XIAO: the USB connector points to the top board edge (where "USB" is printed).
  Fix the rotation before approval if it is turned.
- J1: opening faces the bottom edge, pins centred on the J1 pads.

## Firmware (Web UI → Hardware)
Standard HomeKey-ESP32 firmware for ESP32-C3.
Reader type PN7161, Preset: Custom.
SS 7, SCK 4, MISO 5, MOSI 6, IRQ 3, VEN 10. The device reboots after saving.
VDD = 3V3, VANT = VUSB (5 V from USB).

## J1 pin order
Pin 1 (marked VANT) → 10 (marked DWL):
VANT, GND, VDD, VEN, IRQ, SCK, MISO, MOSI, NSS, DWL.
Use the cable variant (same/reverse) that connects VANT on the module to VANT on J1.
Check VANT–VANT and GND–GND with a multimeter before applying power.

## Placement in the enclosure
- NFC antenna flat against the window-facing wall.
- Board 10 mm behind the antenna, not directly against it.
- Wi-Fi antenna on the inside of the top wall (see `enclosure/`).
- Keep cables away from the NFC antenna.

## Status
Built and in daily use (XIAO ESP32-C3, Apple Watch/iPhone Express mode).
