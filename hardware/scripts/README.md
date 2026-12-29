# Board generator (rev E)

Rev E was generated with KiCad 7 `pcbnew` Python scripting and routed with Freerouting.

```
python3 build.py                                   # placement, nets, outline -> placed.kicad_pcb, board.dsn
java -jar freerouting.jar -de board.dsn -do board.ses -mp 80
python3 finish.py                                  # imports routes, silkscreen, GND pours, DRC
```

- `build.py`: `FPLIB` must point to the KiCad footprint libraries
  (default `/usr/share/kicad/footprints`). Pin order of J1 is `PN7161_PINOUT`.
- `finish.py` writes `HomeKey-XIAO-PN7161-revE.kicad_pcb` and `drc.rpt` next to the scripts.
- Rev F is rev E edited in place (C6 silkscreen and an antenna keep-out zone);
  its `.kicad_pcb` is the source of truth.
- Rev G is generated from rev F by `build_revG.py` (8-pin J1 for the PN7161 I2C module, I2C
  pull-ups, re-routed J1 nets): `python3 hardware/scripts/build_revG.py` from the repository.
