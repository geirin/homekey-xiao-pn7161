#!/usr/bin/env python3
"""
HomeKey XIAO-C3 + PN7161 window box (for carrier rev E).

Frame used for layout ("F"): seen from the WINDOW looking into the box,
X to the right, Y up, z = depth from the inside of the front plate toward the room.
Front plate (window side) carries the NFC antenna. Lid (room side) carries the
standoffs for board + module and the Wi-Fi antenna.

Board and module are mounted component side TOWARD the window, backs on the lid
standoffs. Both cable plugs point UP into a shared cable bay at the top (USB-C exits DOWN),
so a short (~5 cm) or a 10 cm cable both fit.
"""
import os
import cadquery as cq

# ---------------- parameters (mm) ----------------
t_wall, t_front, t_back = 1.6, 1.2, 1.6
Lin, Win = 53.5, 42.0          # inner cavity (X, Y); NFC antenna 50 x 40 fits
ant_t = 0.4                    # NFC antenna thickness
nfc_gap = 10.0                 # antenna -> nearest component
comp_h = 3.6                   # tallest component on board/module front
pcb_t = 1.6
standoff_h = 8.9               # board back -> lid; sets inner depth so the Wi-Fi antenna fits on the top wall
D = ant_t + nfc_gap + comp_h + pcb_t + standoff_h   # inner depth
Z_FRONT = ant_t + nfc_gap + comp_h                    # board/module front face
Z_BACK = Z_FRONT + pcb_t                              # board/module back face
R_OUT = 2.0

# board (rev E, 29 x 30.85) : rotated 180 deg, USB edge against the BOTTOM wall
B_X0, B_W, B_H = 0.5, 29.0, 30.85
def board_xy(bx, by):                 # KiCad board coords -> F
    return (B_X0 + (B_W - bx), by)
BOARD_HOLES = [board_xy(x, y) for x, y in [(2.2, 2.6), (26.8, 2.6), (2.2, 28.45), (26.8, 28.45)]]
USB_X = board_xy(14.5, 0)[0]
XIAO_PCB_T, USB_H_CENTER = 1.0, 1.6
USB_Z = Z_FRONT - XIAO_PCB_T - USB_H_CENTER
USB_W, USB_HGT, USB_R = 9.6, 3.9, 1.2

# PN7161 MINI (module coordinates from the manufacturer drawing, top view), rotated so its connector points UP
MOD_OX, MOD_OY = 28.763, 12.35
def mod_xy(mx, my):
    return (MOD_OX + my, MOD_OY - mx)
MOD_HOLES = [mod_xy(-5.207, 3.81), mod_xy(9.144, 3.81)]
MOD_SUPPORT = [(MOD_OX + 22.0, MOD_OY)]           # post under the free edge
SCREW_PILOT = 1.7          # M2 self-tapping into PLA/PETG; 1.4 for M1.6
STANDOFF_OD, MOD_STANDOFF_OD = 4.5, 3.6

# lid fixing: one screw through each SIDE wall into blocks on the lid
LID_SCREW_Y = 35.0
LID_SCREW_Z = D - 2.6

# Wi-Fi FPC antenna (Seeed XIAO C3 standard, 40 x 20 x 0.2) on the inside of the TOP wall
WIFI_W, WIFI_H, WIFI_T = 40.0, 20.0, 0.2
WIFI_X0 = (Lin - WIFI_W) / 2       # F frame, centred
WIFI_Z0 = 4.0                      # keep clear of the NFC antenna plane (z = 0..0.4)
POCKET_D, POCKET_M = 0.3, 0.3      # recess depth in the wall, margin around antenna
LID_CLEAR = 0.15
LIP_T, LIP_H = 1.2, 3.0
VENT_X, VENT_Z, VENT_D = [32.0, 39.0, 46.0], 3.0, 2.0

def X(xf):                 # F -> CAD (mirror so window view matches F)
    return Lin - xf

# ---------------- shell (front plate + walls) ----------------
shell = (cq.Workplane("XY")
         .box(Lin + 2 * t_wall, Win + 2 * t_wall, D + t_front, centered=False)
         .translate((-t_wall, -t_wall, -t_front))
         .edges("|Z").fillet(R_OUT))
cavity = cq.Workplane("XY").box(Lin, Win, D + 1, centered=False)
shell = shell.cut(cavity)

# USB-C opening in the bottom wall
usb = (cq.Workplane("XZ").center(X(USB_X), USB_Z)
       .rect(USB_W, USB_HGT).extrude(t_wall + 2)
       .edges("|Y").fillet(USB_R)
       .translate((0, 1, 0)))
shell = shell.cut(usb)

# vents in the bottom wall
for xf in VENT_X:
    shell = shell.cut(cq.Workplane("XZ").center(X(xf), VENT_Z).circle(VENT_D / 2)
                      .extrude(t_wall + 2).translate((0, 1, 0)))
# lid screw clearance holes in the left and right walls
shell = shell.cut(cq.Workplane("YZ").workplane(offset=Lin - 1).center(LID_SCREW_Y, LID_SCREW_Z)
                  .circle(1.2).extrude(t_wall + 2))
shell = shell.cut(cq.Workplane("YZ").workplane(offset=-(t_wall + 1)).center(LID_SCREW_Y, LID_SCREW_Z)
                  .circle(1.2).extrude(t_wall + 2))
# shallow pocket for the Wi-Fi antenna on the inside of the top wall
pw, ph = WIFI_W + 2 * POCKET_M, WIFI_H + 2 * POCKET_M
shell = shell.cut(cq.Workplane("XY").box(pw, POCKET_D + 0.01, ph, centered=False)
                  .translate((X(WIFI_X0 - POCKET_M + pw), Win - 0.01, WIFI_Z0 - POCKET_M)))

# ---------------- lid ----------------
lid = (cq.Workplane("XY")
       .box(Lin + 2 * t_wall, Win + 2 * t_wall, t_back, centered=False)
       .translate((-t_wall, -t_wall, D))
       .edges("|Z").fillet(R_OUT))
c = LID_CLEAR
lip = (cq.Workplane("XY").box(Lin - 2 * c, Win - 2 * c, LIP_H, centered=False)
       .translate((c, c, D - LIP_H))
       .cut(cq.Workplane("XY").box(Lin - 2 * c - 2 * LIP_T, Win - 2 * c - 2 * LIP_T, LIP_H + 1, centered=False)
            .translate((c + LIP_T, c + LIP_T, D - LIP_H - 0.5))))
lid = lid.union(lip)
# no lip along the top wall: the Wi-Fi antenna sits there
lid = lid.cut(cq.Workplane("XY").box(Lin + 2, LIP_T + c + 0.5, LIP_H + 0.2, centered=False)
              .translate((-1, Win - c - LIP_T - 0.3, D - LIP_H - 0.1)))

def standoff(xf, yf, od, pilot):
    s = cq.Workplane("XY").center(X(xf), yf).circle(od / 2).extrude(D - Z_BACK).translate((0, 0, Z_BACK))
    if pilot:
        s = s.cut(cq.Workplane("XY").center(X(xf), yf).circle(pilot / 2).extrude(5.0).translate((0, 0, Z_BACK)))
    return s
for (xf, yf) in BOARD_HOLES:
    lid = lid.union(standoff(xf, yf, STANDOFF_OD, SCREW_PILOT))
for (xf, yf) in MOD_HOLES:
    lid = lid.union(standoff(xf, yf, MOD_STANDOFF_OD, SCREW_PILOT))
for (xf, yf) in MOD_SUPPORT:
    lid = lid.union(standoff(xf, yf, 4.0, None))

# screw blocks against the side walls (CAD x = 0 side and x = Lin side)
for x0, off, sign in [(c, c - 0.1, 1), (Lin - c - 4.0, Lin - c + 0.1, -1)]:
    blk = (cq.Workplane("XY").box(4.0, 6.0, 5.0, centered=False)
           .translate((x0, LID_SCREW_Y - 3.0, D - 5.0)))
    hole = (cq.Workplane("YZ").workplane(offset=off).center(LID_SCREW_Y, LID_SCREW_Z)
            .circle(SCREW_PILOT / 2).extrude(sign * 4.5))
    lid = lid.union(blk).cut(hole)

# ---------------- fit-check dummies (not printed) ----------------
def fbox(x0, y0, z0, dx, dy, dz):          # F-frame box -> CAD
    return cq.Workplane("XY").box(dx, dy, dz, centered=False).translate((X(x0 + dx), y0, z0))
ref = {
    "nfc_antenna_50x40": fbox((Lin - 50) / 2, (Win - 40) / 2, 0, 50, 40, ant_t),
    "board_revE": fbox(B_X0, 0.0, Z_FRONT, B_W, B_H, pcb_t),
    "xiao": fbox(USB_X - 8.75, 0.0, Z_FRONT - 3.3, 17.5, 21.0, 3.3),
    "usb_receptacle": fbox(USB_X - 4.5, -1.3, USB_Z - 1.6, 9.0, 8.3, 3.2),
    "j1_plus_plug": fbox(15.5 - 6.875, B_H - 5.5, Z_FRONT - 3.6, 13.75, 5.5 + 6.0, 3.6),
    "pn7161_module": fbox(MOD_OX + 1.537, MOD_OY - 11.85, Z_FRONT, 22.66, 23.7, pcb_t),
    "module_conn_plug": fbox(35.5, MOD_OY + 11.85 - 5.2, Z_FRONT - 2.8, 13.5, 5.2 + 6.0, 2.8),
    "wifi_antenna_40x20": fbox(WIFI_X0, Win + POCKET_D - WIFI_T - 0.05, WIFI_Z0, WIFI_W, WIFI_T, WIFI_H),
}

# ---------------- export ----------------
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
os.makedirs(OUT, exist_ok=True)
cq.exporters.export(shell, f"{OUT}/HomeKey-box-shell.step")
cq.exporters.export(lid, f"{OUT}/HomeKey-box-lid.step")
cq.exporters.export(shell, f"{OUT}/HomeKey-box-shell.stl", tolerance=0.02, angularTolerance=0.1)
cq.exporters.export(lid, f"{OUT}/HomeKey-box-lid.stl", tolerance=0.02, angularTolerance=0.1)

asm = cq.Assembly(name="HomeKey-box")
asm.add(shell, name="shell", color=cq.Color(0.85, 0.85, 0.85, 0.35))
asm.add(lid, name="lid", color=cq.Color(0.6, 0.6, 0.65, 0.6))
colors = {"nfc_antenna_50x40": (0.9, 0.6, 0.1), "board_revE": (0.1, 0.5, 0.1), "xiao": (0.3, 0.3, 0.35),
          "usb_receptacle": (0.75, 0.75, 0.8), "j1_plus_plug": (0.95, 0.95, 0.9), "pn7161_module": (0.95, 0.95, 0.95),
          "module_conn_plug": (0.95, 0.9, 0.8), "wifi_antenna_40x20": (0.8, 0.5, 0.1)}
for k, v in ref.items():
    asm.add(v, name=k, color=cq.Color(*colors[k], 1.0))
asm.save(f"{OUT}/HomeKey-box-assembly.step")

ob = shell.val().BoundingBox()
print(f"outer: {Lin + 2*t_wall:.1f} x {Win + 2*t_wall:.1f} x {D + t_front + t_back:.1f} mm  (inner depth {D:.1f})")
print("board holes F:", [(round(a, 2), round(b, 2)) for a, b in BOARD_HOLES])
print("module holes F:", [(round(a, 2), round(b, 2)) for a, b in MOD_HOLES], "USB z", round(USB_Z, 2))
