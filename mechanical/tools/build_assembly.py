"""Build the complete thermostat assembly as a STEP file (run with freecadcmd).

    freecadcmd mechanical/tools/build_assembly.py

Inputs
    mechanical/solidcraft/carrier_pcb.step           bare carrier board (KiCad)
    mechanical/solidcraft/thermostat_enclosure.step  FrontShell + BackPanel (SolidCraft)
    mechanical/assembly_parts.json                   component bodies (pcb_parts.py)

Output
    mechanical/thermostat_assembly.step              enclosure + boards + parts, in the
                                                     enclosure frame of docs/ENCLOSURE.md:
                                                     x right (0 centre), y up (0 bottom),
                                                     z 0 at the outer front face, +z to the wall.

The carrier is mounted with its component side against the wall plate, so the KiCad
layout is mirrored left/right:  x = 30.52 - X_pcb,  y = 114.91 - Y_pcb - 8  (the carrier
sits 8 mm lower than in rev A to leave headroom above the terminal blocks).
"""

import json
import os

import FreeCAD as App
import Import
import Part

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MECH = os.path.join(ROOT, "mechanical")
SHELF = os.path.join(MECH, "solidcraft")

# --- placement constants (keep in sync with docs/ENCLOSURE.md) -----------------
BOARD_W, BOARD_H = 61.04, 75.0
CASE_W, CASE_H = 78.0, 117.61
CARRIER_DROP = 8.0            # terminals lowered 8 mm -> 9.3 mm above them
PCB_FRONT_Z = 17.59           # the KiCad board solid is 1.51 mm thick
PCB_BACK_Z = 19.10            # F.Cu face = component side, against the wall
BOARD_TOP_Y = 114.91          # board top edge before the drop

# display module (ES3C40P drawing)
DISP_W, DISP_H = 61.04, 112.21
DISP_BOT = 2.7
DISP_PCB_Z0, DISP_PCB_Z1 = 4.25, 5.85
LENS_W, LENS_H, LENS_T = 60.88, 94.57, 1.35
LENS_CY, LENS_Z0 = 58.805, 0.65

# SHT41 breakout (Ulegqin module, ASIN B0HJVTSD1M): 4 corner holes on a
# 12.7 x 20.32 mm grid, 6-pin 2.54 header on one long edge, 4-pin JST sockets
# on both short ends.  Mounted with its long axis along x, on the 4 panel bosses.
SENS_W, SENS_H, SENS_T = 25.4, 17.8, 1.6
SENS_CY = 16.0                    # board centre height in the chamber
SENS_Z0 = 38.2                    # boss tops (panel face 43.2 minus 5 mm)

Y_OFF = BOARD_TOP_Y - CARRIER_DROP - 0.0   # device y of KiCad y = 0
X_OFF = BOARD_W / 2.0                      # device x of KiCad x = 0 (mirrored)


def main():
    doc = App.newDocument("thermostat_assembly")
    objs = []

    def feature(name, shape):
        f = doc.addObject("Part::Feature", name)
        f.Shape = shape
        objs.append(f)
        return f

    # ---- carrier board (mirrored into the enclosure frame) --------------------
    board = Part.read(os.path.join(SHELF, "carrier_pcb.step"))
    board = board.mirror(App.Vector(0, 0, 0), App.Vector(1, 0, 0))   # x -> -x
    board.translate(App.Vector(X_OFF, Y_OFF, PCB_FRONT_Z))
    feature("CarrierPCB", board)

    # ---- components ----------------------------------------------------------
    with open(os.path.join(MECH, "assembly_parts.json")) as fh:
        data = json.load(fh)

    for p in data["parts"]:
        x, y = X_OFF - p["cx"], Y_OFF - p["cy"]
        if p["shape"] == "box":
            s = Part.makeBox(p["dx"], p["dy"], p["h"],
                             App.Vector(x - p["dx"] / 2.0, y - p["dy"] / 2.0, PCB_BACK_Z))
        elif p["shape"] == "cyl":
            s = Part.makeCylinder(p["d"] / 2.0, p["h"],
                                  App.Vector(x, y, PCB_BACK_Z), App.Vector(0, 0, 1))
        else:  # axial body lying on the board, along x or y
            r = p["d"] / 2.0
            if p["axis"] == "x":
                base, d = App.Vector(x - p["len"] / 2.0, y, PCB_BACK_Z + r), App.Vector(1, 0, 0)
            else:
                base, d = App.Vector(x, y - p["len"] / 2.0, PCB_BACK_Z + r), App.Vector(0, 1, 0)
            s = Part.makeCylinder(r, p["len"], base, d)
        feature(p["ref"], s)

    # ---- display module ------------------------------------------------------
    feature("Display_PCB", Part.makeBox(DISP_W, DISP_H, DISP_PCB_Z1 - DISP_PCB_Z0,
                                        App.Vector(-DISP_W / 2.0, DISP_BOT, DISP_PCB_Z0)))
    feature("Display_Lens", Part.makeBox(LENS_W, LENS_H, LENS_T,
                                         App.Vector(-LENS_W / 2.0, LENS_CY - LENS_H / 2.0, LENS_Z0)))

    # ---- SHT41 breakout in the sensor chamber --------------------------------
    # board on the 4 panel bosses, component side facing the cavity (-z)
    feature("SensorBoard", Part.makeBox(SENS_W, SENS_H, SENS_T,
                                        App.Vector(-SENS_W / 2.0, SENS_CY - SENS_H / 2.0, SENS_Z0)))
    for sx, name in ((1, "SensorJST_R"), (-1, "SensorJST_L")):
        # 4-pin JST socket on a short edge: body 4.6 x 8.5 x 5.0, standing on the front face
        base_x = sx * SENS_W / 2.0 - (4.6 if sx > 0 else 0.0)
        feature(name, Part.makeBox(4.6, 8.5, 5.0,
                                   App.Vector(base_x, SENS_CY - 4.25, SENS_Z0 - 5.0)))
    feature("Sensor_SHT41", Part.makeBox(1.5, 1.5, 0.85,          # DFN-4
                                         App.Vector(-0.75, SENS_CY - 0.75, SENS_Z0 - 0.85)))
    feature("Sensor_SOIC", Part.makeBox(5.0, 4.0, 1.6,            # level shifter
                                        App.Vector(3.5, SENS_CY + 2.0, SENS_Z0 - 1.6)))
    feature("Sensor_SOT23", Part.makeBox(3.0, 1.8, 1.1,           # regulator
                                         App.Vector(-5.6, SENS_CY - 5.5, SENS_Z0 - 1.1)))

    # ---- printed parts -------------------------------------------------------
    # the shell reaches the front plate (z = 0); the panel sits at z 19.1..45.7
    solids = sorted(Part.read(os.path.join(SHELF, "thermostat_enclosure.step")).Solids,
                    key=lambda s: s.BoundBox.ZMin)
    for i, solid in enumerate(solids):
        feature(("FrontShell", "BackPanel")[i] if i < 2 else f"Printed{i}", solid)

    doc.recompute()

    out = os.path.join(MECH, "thermostat_assembly.step")
    Import.export(objs, out)

    bb = App.BoundBox()
    for o in objs:
        bb.add(o.Shape.BoundBox)
    print(f"wrote {out}")
    print(f"{len(objs)} solids, bbox {bb.XMin:.2f}..{bb.XMax:.2f} x {bb.YMin:.2f}..{bb.YMax:.2f}"
          f" x {bb.ZMin:.2f}..{bb.ZMax:.2f}")
    for o in objs:
        b = o.Shape.BoundBox
        print(f"  {o.Label:14s} v={o.Shape.Volume/1000:8.2f} cm3  "
              f"x {b.XMin:7.2f}..{b.XMax:7.2f}  y {b.YMin:7.2f}..{b.YMax:7.2f}  z {b.ZMin:6.2f}..{b.ZMax:6.2f}")


main()
