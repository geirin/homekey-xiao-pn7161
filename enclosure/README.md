# Window enclosure (board rev E/F + PN7161 MINI)

Outside dimensions: 56.7 × 45.2 × 27.3 mm (sized for rev E with the external Wi-Fi antenna). Two parts: **shell** (window side + walls) and **lid** (room side). Print both
flat side down. PETG or ASA recommended (PLA softens behind a sunny window).

## Files
- `HomeKey-box-v2-shell.step` / `.stl` – the shell
- `HomeKey-box-v2-lid.step` / `.stl` – the lid with standoffs
- `HomeKey-box-v2-assembly.step` – shell, lid and simplified dummies of board, XIAO,
  module, plugs and both antennas, for fit checks in Fusion
- `box.py` – parametric CadQuery model (all dimensions at the top of the file)

## Layout (seen from the window)
- NFC antenna (50 × 40) taped to the inside of the front plate (1.2 mm).
- Board on the left, module on the right, both component side TOWARDS the window,
  10 mm behind the antenna.
- USB-C through the BOTTOM wall, so the cable hangs straight down. Opening 9.6 × 3.9 mm,
  connector flush with the wall.
- Both plugs (J1 and module) point up into a shared cable bay at the top.
  A 5 cm cable runs almost straight; a 10 cm cable loops in the bay.
- Wi-Fi antenna (Seeed standard, 40 × 20 mm) glued into a 0.3 mm recess on the inside
  of the TOP wall, above the cable bay. It starts 4 mm behind the front plate, clear of
  the NFC antenna and well away from the board's ground plane. The 80 mm cable reaches
  the U.FL on the XIAO; put the cable end on the left (seen from the window).
- Three small vent holes in the bottom wall against condensation.

## Assembly
1. Screw the board to the lid: 4 × M2 × 6 mm self-tapping, from the component side.
2. Screw the module to the lid: 2 × M2 × 6 mm. The third post supports the free edge.
3. Connect the cable, NFC antenna and Wi-Fi antenna.
4. Slide the lid into the shell (the lip guides on three sides) and fix with
   2 × M2 × 6 mm through the side walls.
5. VHB tape on the front plate, against the window.

## Parameters to check before printing (in box.py)
| Parameter | Default | Meaning |
|---|---|---|
| Lin, Win | 53.5, 42 | Inner size; must fit the NFC antenna |
| SCREW_PILOT | 1.7 | Pilot hole for M2 self-tapping; 1.4 if the module holes only take M1.6 |
| nfc_gap | 10 | Antenna → components distance |
| comp_h | 3.6 | Tallest component on board/module (XIAO/USB) |
| USB_Z, USB_W, USB_HGT | auto, 9.6, 3.9 | USB opening position and size |
| standoff_h | 8.9 | Board → lid distance; sets the depth so the Wi-Fi antenna fits |
| WIFI_W, WIFI_H, WIFI_Z0 | 40, 20, 4 | Wi-Fi antenna size and distance from the front plate |

Print the lid first and test-fit board and module on the standoffs before printing the shell.

## Rev F (XIAO ESP32-C6)
The C6 has an onboard antenna. Set `standoff_h = 6.0` and remove the Wi-Fi antenna
pocket in `box.py` to make the enclosure 2.9 mm shallower. Keep the XIAO's antenna
corner away from metal.

Regenerate with `python3 box.py` (CadQuery 2.x); output goes to `out/`.
