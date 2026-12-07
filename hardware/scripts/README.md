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
