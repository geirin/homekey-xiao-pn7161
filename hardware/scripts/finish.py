#!/usr/bin/env python3
import os

import pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
from pcbnew import VECTOR2I, FromMM
src = open(os.path.join(HERE, "build.py")).read().split("board = pcbnew.BOARD()")[0]
cfg = {"__file__": os.path.join(HERE, "build.py")}
exec(src, cfg)
W, H, XC, PIN_Y0, PITCH, J1_YP = cfg["W"], cfg["H"], cfg["XC"], cfg["PIN_Y0"], cfg["PITCH"], cfg["J1_YP"]
board = pcbnew.LoadBoard(os.path.join(HERE, "placed.kicad_pcb"))

def parse_sexpr(txt):
    import re
    toks = re.findall(r'\(|\)|"[^"]*"|[^\s()]+', txt)
    stack = [[]]
    for t in toks:
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop(); stack[-1].append(x)
        else:
            stack[-1].append(t.strip('"'))
    return stack[0][0]

def find(node, key):
    for c in node:
        if isinstance(c, list) and c and c[0] == key:
            yield c

ses = parse_sexpr(open(os.path.join(HERE, "board.ses")).read())
routes = next(find(ses, "routes"))
res = next(find(routes, "resolution"))
scale = {"um": 1e-3, "mm": 1.0, "mil": 0.0254}[res[1]] / float(res[2])
netout = next(find(routes, "network_out"))
ntracks = nvias = 0
for nnode in find(netout, "net"):
    nobj = board.FindNet(nnode[1])
    for w in find(nnode, "wire"):
        p = next(find(w, "path"))
        layer = board.GetLayerID(p[1])
        width = float(p[2]) * scale
        pts = [(float(p[i]) * scale, -float(p[i + 1]) * scale) for i in range(3, len(p) - 1, 2)]
        for a, b in zip(pts, pts[1:]):
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(VECTOR2I(FromMM(a[0]), FromMM(a[1])))
            t.SetEnd(VECTOR2I(FromMM(b[0]), FromMM(b[1])))
            t.SetWidth(FromMM(width)); t.SetLayer(layer); t.SetNet(nobj)
            board.Add(t); ntracks += 1
    for v in find(nnode, "via"):
        import re as _re
        m = _re.search(r"_(\d+):(\d+)_um", v[1])
        dia, drl = int(m.group(1)) / 1000, int(m.group(2)) / 1000
        via = pcbnew.PCB_VIA(board)
        via.SetPosition(VECTOR2I(FromMM(float(v[2]) * scale), FromMM(-float(v[3]) * scale)))
        via.SetWidth(FromMM(dia)); via.SetDrill(FromMM(drl)); via.SetNet(nobj)
        board.Add(via); nvias += 1
print("imported", ntracks, "track segments,", nvias, "vias")

def mm(x, y):
    return VECTOR2I(FromMM(x), FromMM(y))


def text(s, x, y, size=0.8, layer=pcbnew.F_SilkS, rot=0, just=None, bold=False):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetPosition(mm(x, y)); t.SetLayer(layer)
    t.SetTextSize(mm(size, size)); t.SetTextThickness(FromMM(0.15))
    if bold: t.SetBold(True)
    if rot: t.SetTextAngleDegrees(rot)
    if layer == pcbnew.B_SilkS: t.SetMirrored(True)
    if just == "L": t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just == "R": t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    board.Add(t); return t

B = pcbnew.B_SilkS
j1 = [f for f in board.GetFootprints() if f.GetReference() == "J1"][0]
pads = {p.GetNumber(): p.GetPosition() for p in j1.Pads()}
x1, x10 = pads["1"].x / 1e6, pads["10"].x / 1e6
text("VANT", x1 - 0.5, J1_YP - 1.9, size=0.8, just="R")
text("DWL", x10 + 0.5, J1_YP - 1.9, size=0.8, just="L")
text("USB", XC, 3.0, size=0.8)
# back side info
text("HomeKey XIAO-C3 / PN7161", XC, 6.0, size=0.9, layer=B, bold=True)
text("rev E 2026-11", XC, 7.8, size=0.8, layer=B)
text("SCK4 MISO5 MOSI6 SS7", XC, 11.0, size=0.8, layer=B)
text("IRQ3 VEN10", XC, 12.6, size=0.8, layer=B)
text("J1: VANT GND VDD VEN IRQ", XC, 16.0, size=0.8, layer=B)
text("SCK MISO MOSI NSS DWL", XC, 17.6, size=0.8, layer=B)

gnd = board.FindNet("GND")
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(gnd)
    z.SetLocalClearance(FromMM(0.3)); z.SetMinThickness(FromMM(0.25))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if layer == pcbnew.F_Cu else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(FromMM(0.3)); z.SetThermalReliefSpokeWidth(FromMM(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    ol = z.Outline(); ol.NewOutline()
    for (x, y) in [(0.3, 0.3), (W - 0.3, 0.3), (W - 0.3, H - 0.3), (0.3, H - 0.3)]:
        ol.Append(FromMM(x), FromMM(y))
    board.Add(z)

filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())
board.BuildConnectivity()
out = os.path.join(HERE, "HomeKey-XIAO-PN7161-revE.kicad_pcb")
pcbnew.SaveBoard(out, board)
pcbnew.WriteDRCReport(board, os.path.join(HERE, "drc.rpt"), pcbnew.EDA_UNITS_MILLIMETRES, True)
print("saved", out)
