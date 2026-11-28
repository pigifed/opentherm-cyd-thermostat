#!/usr/bin/env python3
"""Dump the carrier PCB's footprints as simple solid bodies for the assembly model.

Reads hardware/kicad/carrier_pcb.kicad_pcb with pcbnew and writes JSON:

    {"board": {...}, "parts": [{"ref", "lib", "shape", "cx", "cy", "dx", "dy",
                                "d", "len", "axis", "h", "z0"}, ...]}

Coordinates are *board* millimetres (origin top-left, +y down), matching the
KiCad layout.  The enclosure frame is derived from these in build_assembly.py:

    x_dev = 30.52 - x        (the carrier is mounted component-side to the wall,
                              so the layout view is mirrored left/right)
    y_dev = 114.91 - y - 8   (board top edge at the case top, carrier lowered
                              8 mm to leave headroom above the terminal blocks)

Every body is a box or a cylinder; heights are datasheet values, so the result is
a dimensionally honest envelope model, not a cosmetic 3D replica.
"""

import json
import sys

import pcbnew

MM = 1e6

# lib id fragment -> (shape, height above the board, extra params)
#   box  : uses the F.Fab outline (plan) and the height
#   cyl  : round part standing up, diameter d
#   axial: cylinder lying along the footprint's long axis, body len x diameter
SPEC = {
    "Converter_ACDC_MeanWell_IRM-05": ("box", 21.5),          # BOM: 45.7 x 25.4 x 21.5
    "Relay_SPDT_Omron-G5LE-1":        ("box", 16.5),
    "TerminalBlock_CUI_TB007-508":    ("box", 14.0),          # datasheet: 14.00 above the PCB
    "Fuseholder_TR5":                 ("box", 13.5),
    "PinHeader_1x06_P2.54mm":         ("box", 8.5),
    "DIP-4_W7.62mm":                  ("box", 4.5),
    "TO-92_Inline":                   ("box", 5.0),
    "CP_Radial_D5.0mm":               ("cyl", 11.0, 5.0),
    "C_Disc_D5.0mm":                  ("box", 5.0),
    "RV_Disc_D7mm":                   ("box", 9.0),
    "D_DO-41_SOD81":                  ("axial", 0.0, 5.2, 2.6),
    "D_DO-35_SOD27":                  ("axial", 0.0, 4.0, 1.9),
    "R_Axial_DIN0207":                ("axial", 0.0, 6.3, 2.5),
}


def fab_bbox(fp):
    """F.Fab outline bbox in board mm, or None."""
    xs, ys = [], []
    for it in fp.GraphicalItems():
        if it.GetLayer() != pcbnew.F_Fab:
            continue
        bb = it.GetBoundingBox()
        xs += [bb.GetLeft() / MM, bb.GetRight() / MM]
        ys += [bb.GetTop() / MM, bb.GetBottom() / MM]
    if not xs:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def main(board_path, out_path):
    board = pcbnew.LoadBoard(board_path)
    parts = []
    skipped = []
    for fp in board.GetFootprints():
        lib = str(fp.GetFPID().GetLibItemName())
        ref = fp.GetReference()
        if "MountingHole" in lib:
            continue
        key = next((k for k in SPEC if lib.startswith(k)), None)
        if key is None:
            skipped.append(f"{ref}:{lib}")
            continue
        bb = fab_bbox(fp)
        if bb is None:
            skipped.append(f"{ref}:{lib} (no F.Fab)")
            continue
        cx, cy = (bb[0] + bb[2]) / 2.0, (bb[1] + bb[3]) / 2.0
        dx, dy = bb[2] - bb[0], bb[3] - bb[1]
        spec = SPEC[key]
        kind = spec[0]
        p = {"ref": ref, "lib": lib, "shape": kind, "cx": cx, "cy": cy, "dx": dx, "dy": dy}
        if kind == "box":
            p["h"] = spec[1]
        elif kind == "cyl":
            p["h"], p["d"] = spec[1], spec[2]
        else:  # axial: body lies along the longer side of the fab outline
            body_len, body_d = spec[2], spec[3]
            p["h"] = body_d
            p["len"], p["d"] = body_len, body_d
            p["axis"] = "x" if dx >= dy else "y"
        parts.append(p)

    data = {
        "board": {"w": 61.04, "h": 75.0},
        "parts": parts,
        "skipped": skipped,
    }
    with open(out_path, "w") as f:
        json.dump(data, f, indent=1)
    print(f"{len(parts)} parts -> {out_path}")
    if skipped:
        print("skipped:", ", ".join(skipped))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "hardware/kicad/carrier_pcb.kicad_pcb",
         sys.argv[2] if len(sys.argv) > 2 else "mechanical/assembly_parts.json")
