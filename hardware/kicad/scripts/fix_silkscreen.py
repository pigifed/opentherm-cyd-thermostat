#!/usr/bin/env python3
"""Tidy the silkscreen: put every reference designator on its own body, keep the
connector references inside the board, and cut the converter outline where it
crosses the milled isolation slot.

Run from hardware/kicad/ with the pcbnew bindings available.
"""
import pcbnew

BOARD = "carrier_pcb.kicad_pcb"
MM = 1e6

# explicit reference positions (absolute mm)
POS = {
    "J1": (6.14, 9.20),   "J2": (41.61, 9.20),  "J3": (54.61, 9.20),
    "K1": (48.00, 31.50),
    "F1": (17.90, 4.50),  "RV1": (26.30, 9.15),
    "Q1": (40.27, 45.10), "Q2": (57.77, 62.00),
    "D2": (40.31, 38.00), "R1": (35.00, 45.81),
    "D3": (43.70, 50.89), "D4": (47.30, 50.89), "D5": (50.90, 50.89),
    "D6": (54.50, 50.89), "D7": (58.10, 50.89),
    "D8": (43.70, 68.89), "D9": (47.30, 68.89), "R5": (50.90, 68.89),
    "R6": (54.50, 68.89), "R7": (58.10, 68.89),
    "U1": (38.10, 59.77), "U2": (38.10, 67.27),
    "C1": (17.00, 66.60), "C2": (25.50, 65.00),
    "D1": (12.00, 66.75), "R3": (1.80, 56.81),
    "J4": (1.50, 42.35),
    "H1": (33.00, 6.20), "H2": (4.00, 71.30), "H3": (25.00, 68.00),
}

# polarity marks that need to move out of a neighbour's outline
POLARITY = {
    "D2": (36.50, 36.50),
}

# marks that stay on the fabrication layer: D3 is boxed in by the converter and
# the optocoupler, so its cathode mark has no printable silkscreen spot
TO_FAB = {"D3": ("K",)}

# the milled isolation slot: cut the converter outline here
SLOT = (0.0, 20.8, 24.6, 23.2)


def v(x, y):
    return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


def centroid(fp):
    xs = [p.GetPosition().x / MM for p in fp.Pads()]
    ys = [p.GetPosition().y / MM for p in fp.Pads()]
    if not xs:
        return fp.GetPosition().x / MM, fp.GetPosition().y / MM
    return sum(xs) / len(xs), sum(ys) / len(ys)


def in_slot(bb):
    x0, y0, x1, y1 = SLOT
    return not (bb.GetRight() / MM < x0 or bb.GetLeft() / MM > x1
                or bb.GetBottom() / MM < y0 or bb.GetTop() / MM > y1)


def main():
    b = pcbnew.LoadBoard(BOARD)
    for fp in b.GetFootprints():
        ref = fp.GetReference()
        t = fp.Reference()
        t.SetTextSize(pcbnew.VECTOR2I(int(0.8 * MM), int(0.8 * MM)))
        t.SetTextThickness(int(0.12 * MM))
        x, y = POS.get(ref, centroid(fp))
        t.SetPosition(v(x, y))
        t.SetVisible(True)
        # polarity marks
        if ref in POLARITY:
            px, py = POLARITY[ref]
            for it in fp.GraphicalItems():
                if hasattr(it, "GetText") and it.GetText() == "K":
                    it.SetPosition(v(px, py))
        for want in TO_FAB.get(ref, ()):
            for it in fp.GraphicalItems():
                if hasattr(it, "GetText") and it.GetText() == want:
                    if it.GetLayer() == pcbnew.F_SilkS:
                        it.SetLayer(pcbnew.F_Fab)

    # second pass: the converter outline crosses the milled isolation slot, so
    # it is pushed to the fabrication layer (deleting items inside a footprint
    # corrupts the SWIG type table for later footprints)
    for fp in b.GetFootprints():
        if fp.GetReference() != "PS1":
            continue
        for it in fp.GraphicalItems():
            if it.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS) and in_slot(it.GetBoundingBox()):
                it.SetLayer(pcbnew.F_Fab)
    b.Save(BOARD)
    print("silkscreen tidied")


if __name__ == "__main__":
    main()
