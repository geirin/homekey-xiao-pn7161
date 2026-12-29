#!/usr/bin/env python3
"""Rev G: rev F (XIAO ESP32-C6) changed for the ELECHOUSE PN7161 I2C module (MX1.25 8P).
J1 becomes an 8-pin PicoBlade in the module's pin order; SDA/SCL get 2.2 kOhm pull-ups."""
import os
import pcbnew
from pcbnew import VECTOR2I, FromMM

# Run with KiCad 7's Python from the repository: python3 hardware/scripts/build_revG.py
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SRC = os.path.join(HW, "rev-F", "HomeKey-XIAO-PN7161-revF.kicad_pcb")
OUT = os.path.join(HW, "rev-G", "HomeKey-XIAO-PN7161-revG.kicad_pcb")
FPLIB = os.environ.get("KICAD7_FOOTPRINT_DIR", "/usr/share/kicad/footprints")

b = pcbnew.LoadBoard(SRC)
mm = lambda x, y: VECTOR2I(FromMM(x), FromMM(y))

def net(name):
    n = b.FindNet(name)
    if n is None:
        n = pcbnew.NETINFO_ITEM(b, name)
        b.Add(n)
    return n

# --- footprints ----------------------------------------------------------------------------
for ref in ("J1", "R1"):
    b.Delete(b.FindFootprintByReference(ref))
for t in list(b.GetTracks()):
    b.Delete(t)

def add_fp(lib, name, ref, value, x, y, rot=0):
    fp = pcbnew.FootprintLoad(f"{FPLIB}/{lib}.pretty", name)
    fp.SetReference(ref)
    fp.SetValue(value)
    fp.SetPosition(mm(x, y))
    fp.SetOrientationDegrees(rot)
    b.Add(fp)
    return fp

# J1 in the module's pin order (pin 1 left): DWL SDA SCL IRQ VEN VDD GND VANT
j1 = add_fp("Connector_Molex", "Molex_PicoBlade_53048-0810_1x08_P1.25mm_Horizontal", "J1", "Molex 53048-0810",
            10.125, 26.4)
J1_NETS = {"1": None, "2": "SDA", "3": "SCL", "4": "IRQ", "5": "VEN", "6": "+3V3", "7": "GND", "8": "+5V"}
for p in j1.Pads():
    n = J1_NETS[p.GetNumber()]
    if n:
        p.SetNet(net(n))
r2 = add_fp("Resistor_SMD", "R_0603_1608Metric", "R2", "2.2k", 3.22, 6.4)
r3 = add_fp("Resistor_SMD", "R_0603_1608Metric", "R3", "2.2k", 3.22, 8.4)
for r, sig in ((r2, "SDA"), (r3, "SCL")):
    r.Reference().SetVisible(False)  # too little room for the reference; named on the back silkscreen
    for p in r.Pads():
        p.SetNet(net("+3V3" if p.GetNumber() == "1" else sig))

# XIAO pads: D1 SDA, D2 SCL, D3 IRQ, D10 VEN; D4/D5 no longer used
u1 = b.FindFootprintByReference("U1")
U1_NETS = {"2": "SDA", "3": "SCL", "4": "IRQ", "5": None, "6": None}
for p in u1.Pads():
    if p.GetNumber() in U1_NETS:
        n = U1_NETS[p.GetNumber()]
        p.SetNet(net(n) if n else b.GetNetInfo().OrphanedItem())

# --- tracks --------------------------------------------------------------------------------
F, B = pcbnew.F_Cu, pcbnew.B_Cu
def path(name, pts, w, layer=F):
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(mm(*a)); t.SetEnd(mm(*c)); t.SetWidth(FromMM(w)); t.SetLayer(layer); t.SetNet(net(name))
        b.Add(t)
def via(name, x, y):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(mm(x, y)); v.SetWidth(FromMM(0.6)); v.SetDrill(FromMM(0.3)); v.SetNet(net(name))
    b.Add(v)

S, P = 0.3, 0.5  # signal and power widths
# signals from the XIAO's left side, nested under J1 so they do not cross
path("SDA", [(6.28, 5.42), (9.38, 8.52), (9.38, 20.94), (7.92, 22.4), (7.92, 26.98), (8.39, 27.46),
             (10.90, 27.46), (11.375, 26.985), (11.375, 26.4)], S)
path("SCL", [(6.28, 7.96), (8.87, 10.55), (8.87, 20.65), (7.37, 22.16), (7.37, 27.18), (8.16, 27.96),
             (12.06, 27.96), (12.625, 27.395), (12.625, 26.4)], S)
path("IRQ", [(6.28, 10.5), (8.37, 12.59), (8.37, 19.84), (6.87, 21.35), (6.87, 27.39), (7.95, 28.47),
             (13.32, 28.47), (13.875, 27.915), (13.875, 26.4)], S)
# pull-ups next to the XIAO pads
path("SDA", [(4.04, 6.4), (5.02, 5.42), (6.28, 5.42)], S)
path("SCL", [(4.04, 8.4), (4.48, 7.96), (6.28, 7.96)], S)
path("+3V3", [(2.4, 6.4), (2.4, 9.7)], S)
via("+3V3", 2.4, 9.7)
path("+3V3", [(2.4, 9.7), (24.46, 9.7)], S, B)
via("+3V3", 24.46, 9.7)
# VEN: XIAO D10 -> back side -> J1 pin 5
path("VEN", [(22.72, 10.5), (22.12, 11.1), (22.12, 11.83)], S)
via("VEN", 22.12, 11.83)
path("VEN", [(22.12, 11.83), (15.125, 18.825), (15.125, 26.4)], S, B)
# 5 V: XIAO 5V -> C1 -> J1 pin 8 (VANT)
path("+5V", [(22.72, 2.88), (19.02, 6.58), (19.02, 22.9), (19.02, 25.6), (18.875, 25.745), (18.875, 26.4)], P)
# 3.3 V: XIAO 3V3 -> along the right and bottom edge -> J1 pin 6 -> C2 -> C3
path("+3V3", [(22.72, 7.96), (24.46, 9.7), (24.46, 29.4), (23.86, 30.0), (16.975, 30.0), (16.375, 29.4),
              (16.375, 24.13), (15.15, 22.9)], P)
path("+3V3", [(15.15, 22.9), (14.16, 23.89), (12.52, 23.89), (12.52, 23.49), (11.93, 22.9)], P)
# GND: XIAO GND -> C1; C3 -> C2 -> J1 pin 7 -> back side -> XIAO GND
path("GND", [(22.72, 5.42), (21.0, 7.14), (21.0, 22.9), (21.98, 22.9)], P)
path("GND", [(13.47, 22.9), (13.47, 22.78), (14.61, 21.64), (15.79, 21.64), (17.05, 22.9), (17.625, 23.475),
             (17.625, 26.4)], P)
path("GND", [(21.0, 22.9), (21.0, 24.3)], P)
via("GND", 21.0, 24.3)
path("GND", [(21.0, 24.3), (21.0, 27.7), (17.625, 27.7), (17.625, 26.4)], P, B)

# --- texts ---------------------------------------------------------------------------------
REPL = {
    "SCK MISO MOSI NSS DWL": "",
    "SCK2 MISO21 MOSI22 SS23": "SDA1 SCL2 IRQ21 VEN18",
    "HomeKey XIAO-C6 / PN7161": "HomeKey XIAO-C6 / PN7161 I2C",
    "J1: VANT GND VDD VEN IRQ": "J1: DWL SDA SCL IRQ VEN VDD GND VANT",
    "IRQ1 VEN18": "R2/R3: 2k2 I2C pull-ups",
    "rev F 2026-12": "rev G 2026-12",
}
for d in list(b.GetDrawings()):
    if d.GetClass() == "PCB_TEXT":
        txt = d.GetText()
        if txt in REPL:
            if REPL[txt]:
                d.SetText(REPL[txt])
            else:
                b.Delete(d)
        elif txt == "VANT":          # front labels at the ends of J1: pin 1 is now DWL
            d.SetText("DWL"); d.SetPosition(mm(8.9, 24.6))
        elif txt == "DWL":
            d.SetText("VANT"); d.SetPosition(mm(20.1, 24.6))

filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
b.Save(OUT)
print("saved", OUT)
