#!/usr/bin/env python3
"""
HomeKey XIAO-C3 + PN7161 MINI carrier, rev E.
All components on the top side (JLCPCB single-side assembly):
  U1  Seeed XIAO ESP32C3, SMD castellated (reflowed flat)
  J1  Molex PicoBlade 53048-1010 right-angle THT (53047 vertical fits the same holes)
  C1-C3, R1
PN7161 MINI sits off-board (in the enclosure) on a 1.25 mm 10P cable.
"""
import os

import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
from pcbnew import VECTOR2I, FromMM

FPLIB = "/usr/share/kicad/footprints"
OUT = HERE

# J1 pin 1 -> 10 (verified against module silkscreen)
PN7161_PINOUT = ["+5V", "GND", "+3V3", "VEN", "IRQ", "SCK", "MISO", "MOSI", "NSS", "DWL"]

# XIAO ESP32-C3, top view, USB up
XIAO_LEFT = [("D0", None), ("D1", "IRQ"), ("D2", "SCK"), ("D3", "MISO"),
             ("D4", "MOSI"), ("D5", "NSS"), ("D6", None)]
XIAO_RIGHT = [("VUSB", "+5V"), ("GND", "GND"), ("3V3", "+3V3"), ("D10", "VEN"),
              ("D9", None), ("D8", None), ("D7", None)]

W = 29.0
XC, YC = W / 2, 10.5            # XIAO centre (top edge of XIAO at y=0)
PIN_Y0, PITCH = 2.88, 2.54
J1_YP = 26.4                    # J1 pin row
H = round(J1_YP + 4.45, 2)      # J1 mating face flush with bottom edge
PY = 22.9                       # passives row

board = pcbnew.BOARD()
board.SetCopperLayerCount(2)
ds = board.GetDesignSettings()
ds.m_TrackMinWidth = FromMM(0.2)
ds.m_MinClearance = FromMM(0.2)
ds.m_ViasMinSize = FromMM(0.6)
ds.m_MinThroughDrill = FromMM(0.3)
ds.m_CopperEdgeClearance = FromMM(0.4)
ns = ds.m_NetSettings
dflt = ns.m_DefaultNetClass
dflt.SetClearance(FromMM(0.2)); dflt.SetTrackWidth(FromMM(0.3))
dflt.SetViaDiameter(FromMM(0.6)); dflt.SetViaDrill(FromMM(0.3))
power = pcbnew.NETCLASS("Power")
power.SetClearance(FromMM(0.25)); power.SetTrackWidth(FromMM(0.5))
power.SetViaDiameter(FromMM(0.8)); power.SetViaDrill(FromMM(0.4))
try:
    ns.m_NetClasses["Power"] = power
except Exception:
    pass

NETS = {}
def net(n):
    if n is None:
        return None
    if n not in NETS:
        o = pcbnew.NETINFO_ITEM(board, n); board.Add(o); NETS[n] = o
    return NETS[n]
for n in ["GND", "+5V", "+3V3"]:
    net(n)

def mm(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))
def load(lib, name):
    return pcbnew.FootprintLoad(f"{FPLIB}/{lib}.pretty", name)
def place(fp, ref, value, x, y, rot=0):
    fp.SetReference(ref); fp.SetValue(value)
    fp.SetPosition(mm(x, y))
    if rot:
        fp.SetOrientationDegrees(rot)
    board.Add(fp)
    return fp
def setnet(fp, pad, n):
    for p in fp.Pads():
        if p.GetNumber() == str(pad) and n:
            p.SetNet(net(n))

# ---------------- outline ----------------
R = 1.5
EDGE = []
def seg(x1, y1, x2, y2):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(mm(x1, y1)); s.SetEnd(mm(x2, y2))
    s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(FromMM(0.1)); board.Add(s); EDGE.append(s)
def arc(cx, cy, sx, sy, deg):
    a = pcbnew.PCB_SHAPE(board); a.SetShape(pcbnew.SHAPE_T_ARC)
    a.SetCenter(mm(cx, cy)); a.SetStart(mm(sx, sy))
    a.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(deg, pcbnew.DEGREES_T))
    a.SetLayer(pcbnew.Edge_Cuts); a.SetWidth(FromMM(0.1)); board.Add(a); EDGE.append(a)
def outline(i=0.0):
    r = R - i
    seg(i + r, i, W - i - r, i); seg(W - i, i + r, W - i, H - i - r)
    seg(W - i - r, H - i, i + r, H - i); seg(i, H - i - r, i, i + r)
    arc(i + r, i + r, i, i + r, 90); arc(W - i - r, i + r, W - i - r, i, 90)
    arc(W - i - r, H - i - r, W - i, H - i - r, 90); arc(i + r, H - i - r, i + r, H - i, 90)
outline(0.45)

# ---------------- U1: XIAO ESP32C3, SMD castellated ----------------
xiao = pcbnew.FOOTPRINT(board)
xiao.SetFPID(pcbnew.LIB_ID("HomeKey", "Seeed_XIAO_ESP32C3_SMD"))
xiao.SetReference("U1"); xiao.SetValue("XIAO ESP32C3")
xiao.SetAttributes(pcbnew.FP_SMD)
xiao.Reference().SetVisible(False); xiao.Value().SetVisible(False)
board.Add(xiao)
xiao.SetPosition(mm(XC, YC))
PAD_W, PAD_H, PAD_OFF = 2.4, 1.4, 8.22      # pad spans 7.02..9.42 from centre
def smdpad(num, x, y, n):
    p = pcbnew.PAD(xiao)
    p.SetNumber(str(num))
    p.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
    p.SetShape(pcbnew.PAD_SHAPE_ROUNDRECT)
    p.SetRoundRectRadiusRatio(0.2)
    p.SetSize(mm(PAD_W, PAD_H))
    p.SetLayerSet(pcbnew.PAD.SMDMask())
    xiao.Add(p)
    p.SetPos0(mm(x - XC, y - YC)); p.SetPosition(mm(x, y))
    if n:
        p.SetNet(net(n))
for i, (lbl, n) in enumerate(XIAO_LEFT):
    smdpad(i + 1, XC - PAD_OFF, PIN_Y0 + i * PITCH, n)
for i, (lbl, n) in enumerate(XIAO_RIGHT):
    smdpad(14 - i, XC + PAD_OFF, PIN_Y0 + i * PITCH, n)
def fpline(x1, y1, x2, y2, layer, w=0.12):
    s = pcbnew.FP_SHAPE(xiao); s.SetShape(pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(mm(x1, y1)); s.SetEnd(mm(x2, y2)); s.SetLayer(layer); s.SetWidth(FromMM(w))
    xiao.Add(s); s.SetLocalCoord()
xl, xr = XC - 8.9, XC + 8.9
for (a, b, c, d) in [(xl, 0, xr, 0), (xr, 0, xr, 21), (xr, 21, xl, 21), (xl, 21, xl, 0)]:
    fpline(a, b, c, d, pcbnew.F_Fab, 0.1)
cl, cr = XC - 9.6, XC + 9.6
for (a, b, c, d) in [(cl, -0.2, cr, -0.2), (cr, -0.2, cr, 21.2), (cr, 21.2, cl, 21.2), (cl, 21.2, cl, -0.2)]:
    fpline(a, b, c, d, pcbnew.F_CrtYd, 0.05)
fpline(xl + 1.6, 21.25, xr - 1.6, 21.25, pcbnew.F_SilkS)
fpline(XC - 4.5, 0.3, XC + 4.5, 0.3, pcbnew.F_SilkS)
fpline(XC - 4.5, 0.3, XC - 4.5, 2.0, pcbnew.F_SilkS)
fpline(XC + 4.5, 0.3, XC + 4.5, 2.0, pcbnew.F_SilkS)

# ---------------- J1: Molex 53048-1010 right angle, top side ----------------
j1 = load("Connector_Molex", "Molex_PicoBlade_53048-1010_1x10_P1.25mm_Horizontal")
place(j1, "J1", "Molex 53048-1010", XC - 5.625, J1_YP)
j1.Reference().SetVisible(False); j1.Value().SetVisible(False)
for i, n in enumerate(PN7161_PINOUT):
    setnet(j1, i + 1, n)

# ---------------- passives ----------------
c1 = place(load("Capacitor_SMD", "C_1206_3216Metric"), "C1", "22uF", XC + 6.0, PY)
setnet(c1, 1, "+5V"); setnet(c1, 2, "GND")
c2 = place(load("Capacitor_SMD", "C_0805_2012Metric"), "C2", "10uF", XC + 1.6, PY)
setnet(c2, 1, "+3V3"); setnet(c2, 2, "GND")
c3 = place(load("Capacitor_SMD", "C_0603_1608Metric"), "C3", "100nF", XC - 1.8, PY)
setnet(c3, 1, "+3V3"); setnet(c3, 2, "GND")
r1 = place(load("Resistor_SMD", "R_0603_1608Metric"), "R1", "10k", XC - 5.0, PY)
setnet(r1, 1, "DWL"); setnet(r1, 2, "GND")
for fp in (c1, c2, c3, r1):
    fp.Value().SetVisible(False)
    fp.Reference().SetVisible(False)

# ---------------- mounting holes M2 ----------------
HOLES = [(2.2, 2.6), (W - 2.2, 2.6), (2.2, H - 2.4), (W - 2.2, H - 2.4)]
for i, (x, y) in enumerate(HOLES):
    h = place(load("MountingHole", "MountingHole_2.2mm_M2"), f"H{i+1}", "M2", x, y)
    h.Reference().SetVisible(False); h.Value().SetVisible(False)

board.BuildConnectivity()
pcbnew.ExportSpecctraDSN(board, f"{OUT}/board.dsn")
for e in EDGE:
    board.Remove(e)
EDGE.clear()
outline(0.0)
pcbnew.SaveBoard(f"{OUT}/placed.kicad_pcb", board)

# move power nets to the Power class in the DSN
import re
d = open(f"{OUT}/board.dsn").read()
m = re.search(r'\(class kicad_default ""(.*?)\n\s*\(circuit', d, re.S)
names = m.group(1).split()
keep = [n for n in names if n not in ("+3V3", "+5V", "GND")]
d = d.replace(m.group(0), '(class kicad_default "" ' + " ".join(keep) + "\n      (circuit")
d = d.replace("(class Power\n", "(class Power +3V3 +5V GND\n")
open(f"{OUT}/board.dsn", "w").write(d)
print("board", W, "x", H, "nets", sorted(NETS))
for p in sorted(j1.Pads(), key=lambda p: int(p.GetNumber())):
    print("J1", p.GetNumber(), round(p.GetPosition().x / 1e6, 3), round(p.GetPosition().y / 1e6, 3), p.GetNetname())
