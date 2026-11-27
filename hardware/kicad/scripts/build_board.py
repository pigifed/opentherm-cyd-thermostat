#!/usr/bin/env python3
"""Build the carrier PCB: outline, isolation slot, mounting holes, footprints,
nets.  Run from the project's hardware/kicad directory.
"""
import math
import re
import uuid

import pcbnew

BOARD = "carrier_pcb.kicad_pcb"
NETFILE = "/tmp/opencode/carrier.net"
FPLIB_ROOT = "/usr/share/kicad/footprints"

# ref: (x, y, rot)
PLACE = {
    "PS1":  (21.00, 17.00, 270),
    "J1":   (3.60, 6.00, 0),
    "F1":   (14.90, 7.80, 0),
    "RV1":  (23.80, 8.50, 0),
    "J2":   (39.07, 6.00, 0),
    "J3":   (52.07, 6.00, 0),
    "K1":   (51.12, 16.07, 0),
    "D2":   (36.50, 38.00, 0),
    "Q1":   (39.00, 42.10, 0),
    "R1":   (35.00, 42.00, 270),
    # OpenTherm analog block: aligned U1/U2 barrier at x=33.65..41.27, axial stage at x=43.70..58.10 (3.60 mm pitch)
    "D3":   (43.70, 54.70, 90),
    "D4":   (47.30, 54.70, 90),
    "D5":   (50.90, 54.70, 90),
    "D6":   (54.50, 54.70, 90),
    "D7":   (58.10, 54.70, 90),
    "U1":   (33.65, 58.50, 0),
    "Q2":   (56.50, 58.50, 0),
    "D8":   (43.70, 72.70, 90),
    "D9":   (47.30, 72.70, 90),
    "R5":   (50.90, 72.70, 90),
    "R6":   (54.50, 72.70, 90),
    "R7":   (58.10, 72.70, 90),
    "U2":   (41.27, 68.54, 180),
    # 5 V output parts (shifted left under PS1's DC pins at x=10.25 / 18.25)
    "D1":   (12.00, 71.83, 90),
    "C1":   (17.00, 63.07, 0),
    "C2":   (23.00, 61.82, 0),
    # MCU connector and TX LED resistor (shifted left into former H2/H4 column)
    "J4":   (3.80, 36.00, 0),
    "R3":   (3.80, 53.00, 270),
}

FPLIB = {
    "J1": "TerminalBlock_CUI:TerminalBlock_CUI_TB007-508-02_1x02_P5.08mm_Horizontal",
    "J2": "TerminalBlock_CUI:TerminalBlock_CUI_TB007-508-02_1x02_P5.08mm_Horizontal",
    "J3": "TerminalBlock_CUI:TerminalBlock_CUI_TB007-508-02_1x02_P5.08mm_Horizontal",
    "F1": "Fuse:Fuseholder_TR5_Littelfuse_No560_No460",
    "RV1": "Varistor:RV_Disc_D7mm_W3.5mm_P5mm",
    "PS1": "Converter_ACDC:Converter_ACDC_MeanWell_IRM-05-xx_THT",
    ##"PS2": "Converter_DCDC:Converter_DCDC_Murata_CRE1xxxxxxSC_THT",
    "D1": "Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal",
    **{f"D{i}": "Diode_THT:D_DO-35_SOD27_P7.62mm_Horizontal" for i in range(2, 10)},
    "C1": "Capacitor_THT:CP_Radial_D5.0mm_P2.00mm",
    "C2": "Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm",
    "K1": "Relay_THT:Relay_SPDT_Omron-G5LE-1",
    "Q1": "Package_TO_SOT_THT:TO-92_Inline",
    "Q2": "Package_TO_SOT_THT:TO-92_Inline",
    **{f"R{i}": "Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P7.62mm_Horizontal"
       for i in (1, 3, 5, 6, 7, 10)},
    "U1": "Package_DIP:DIP-4_W7.62mm",
    "U2": "Package_DIP:DIP-4_W7.62mm",
    "J4": "Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical",
    ##"JP1": "Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical",
}

VALUES = {
    "J1": "230V_IN", "J2": "RELAY_NO_COM", "J3": "OT_BUS", "F1": "T1A 250V",
    "RV1": "07D471K", "PS1": "IRM-05-5", #"PS2": "B0524S-1WR3", "D1": "1N5819",
    "C1": "100uF", "C2": "100nF", "K1": "G5LE-1-DC5", "Q1": "2N7000",
    "Q2": "2N3906", "R1": "10k", "R3": "330", "R5": "330", "R6": "220",
    "R7": "100", #"R10": "1k5", "U1": "PC817C", "U2": "PC817C",
    "J4": "FNK0104S header", #"JP1": "OT_BENCH",
    "D2": "1N4148", "D3": "1N4148", "D4": "1N4148", "D5": "1N4148",
    "D6": "1N4148", "D7": "15V", "D8": "4.3V", "D9": "4.7V",
}

BW, BH = 61.04, 75.0
MM = 1e6


def parse_nets(path):
    s = open(path).read()
    i = s.index("\t(nets")
    nets = {}
    for blk in re.split(r"\n\t\t\(net\n", s[i:])[1:]:
        name = re.search(r'\(name "([^"]*)"\)', blk).group(1)
        for ref, pin in re.findall(r'\(ref "([^"]+)"\)\n\t+\(pin "([^"]+)"\)', blk):
            nets[(ref, pin)] = name
    return nets


def v(x, y):
    return pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM)))


def main():
    raw = open(BOARD).read()
    cuts = [i for tag in ("\n\t(net ", "\n\t(footprint ") if (i := raw.find(tag)) != -1]
    if cuts:
        open(BOARD, "w").write(raw[:min(cuts)] + '\n\t(net 0 "")\n)\n')
    board = pcbnew.LoadBoard(BOARD)

    # ---- nets ----
    netmap = parse_nets(NETFILE)
    by_name = {}
    for name in sorted(set(netmap.values())):
        ni = pcbnew.NETINFO_ITEM(board, name)
        board.Add(ni)
        by_name[name] = ni
    netmap = {k: by_name[n] for k, n in netmap.items()}

    # ---- footprints ----
    for ref, (x, y, rot) in PLACE.items():
        lib, name = FPLIB[ref].split(":")
        fp = pcbnew.FootprintLoad(f"{FPLIB_ROOT}/{lib}.pretty", name)
        fp.SetReference(ref)
        fp.SetValue(VALUES.get(ref, ""))
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetPosition(v(x, y))
        fp.SetOrientationDegrees(rot)
        for pad in fp.Pads():
            key = (ref, pad.GetNumber())
            if key in netmap:
                pad.SetNet(netmap[key])
        board.Add(fp)
        if False:
            fp.Flip(fp.GetPosition(), False)
            fp.SetPosition(v(x, y))
            fp.SetOrientationDegrees(rot)

    # ---- mounting holes (3-point tripod: top-center, bottom-left, bottom-center) ----
    for n, (hx, hy) in enumerate([(33.0, 4.0), (4.0, 68.5), (25.0, 71.5)]):
        fp = pcbnew.FootprintLoad(f"{FPLIB_ROOT}/MountingHole.pretty",
                                  "MountingHole_2.5mm")
        fp.SetReference(f"H{n+1}")
        fp.SetValue("M2.5")
        fp.SetPosition(v(hx, hy))
        board.Add(fp)

    # ---- board outline: single closed contour incl. the isolation notch ----
    def seg(x1, y1, x2, y2):
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
        sh.SetLayer(pcbnew.Edge_Cuts)
        sh.SetStart(v(x1, y1))
        sh.SetEnd(v(x2, y2))
        sh.SetWidth(int(0.1 * MM))
        board.Add(sh)

    R = 2.0
    SY0, SY1, SX = 21.0, 23.0, 24.0     # isolation notch
    SR = (SY1 - SY0) / 2.0
    pts = [(R, 0.0), (BW - R, 0.0)]
    for i in range(1, 10):               # top-right corner
        a = math.radians(-90 + 90 * i / 9)
        pts.append((BW - R + R * math.cos(a), R + R * math.sin(a)))
    pts.append((BW, BH - R))
    for i in range(1, 10):               # bottom-right corner
        a = math.radians(90 * i / 9)
        pts.append((BW - R + R * math.cos(a), BH - R + R * math.sin(a)))
    pts.append((R, BH))
    for i in range(1, 10):               # bottom-left corner
        a = math.radians(90 + 90 * i / 9)
        pts.append((R + R * math.cos(a), BH - R + R * math.sin(a)))
    pts.append((0.0, SY1))               # up the left edge to the notch
    pts.append((SX, SY1))                # notch: in, around the tip, out
    for i in range(1, 9):
        a = math.radians(90 + 180 * i / 9)
        pts.append((SX + SR * math.cos(a), (SY0 + SY1) / 2 + SR * math.sin(a)))
    pts.append((SX, SY0))
    pts.append((0.0, SY0))
    pts.append((0.0, R))                 # continue up the left edge
    for i in range(1, 10):               # top-left corner
        a = math.radians(180 + 90 * i / 9)
        pts.append((R + R * math.cos(a), R + R * math.sin(a)))

    clean = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - clean[-1][0]) > 1e-6 or abs(p[1] - clean[-1][1]) > 1e-6:
            clean.append(p)
    for (x1, y1), (x2, y2) in zip(clean, clean[1:] + [clean[0]]):
        if abs(x1 - x2) < 1e-9 and abs(y1 - y2) < 1e-9:
            continue
        seg(x1, y1, x2, y2)

    # ---- primary (mains) routing ----
    def _ni(netname):
        for cand in (netname, "/" + netname, netname.lstrip("/")):
            if cand in by_name:
                return by_name[cand]
        raise KeyError(netname)

    def trk(netname, x1, y1, x2, y2, w=1.0, layer=pcbnew.F_Cu):
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(v(x1, y1))
        t.SetEnd(v(x2, y2))
        t.SetWidth(int(w * MM))
        t.SetLayer(layer)
        t.SetNet(_ni(netname))
        board.Add(t)

    trk("/AC_L_IN", 3.60, 6.00, 3.60, 11.50)     # below J1, >= 3.80 mm from J1.2
    trk("/AC_L_IN", 3.60, 11.50, 11.20, 11.50)
    trk("/AC_L_IN", 11.20, 11.50, 14.90, 7.80)
    trk("AC_L", 19.98, 7.80, 23.80, 8.50)
    trk("AC_L", 19.98, 7.80, 19.98, 10.20)
    trk("AC_L", 19.98, 10.20, 13.18, 17.00)
    trk("AC_L", 13.18, 17.00, 10.25, 17.00)
    for seg in ((8.68, 6.00, 8.68, 2.20), (8.68, 2.20, 27.30, 2.20),
                (27.30, 2.20, 28.80, 3.70), (28.80, 3.70, 28.80, 10.50),
                (28.80, 10.50, 22.30, 17.00), (22.30, 17.00, 21.00, 17.00)):
        trk("AC_N", *seg, layer=pcbnew.B_Cu)

    def add_keepout(poly_pts, no_vias=True):
        ka = pcbnew.ZONE(board)
        ka.SetIsRuleArea(True)
        ka.SetDoNotAllowZoneFills(True)
        ka.SetDoNotAllowTracks(False)
        ka.SetDoNotAllowVias(no_vias)
        ka.SetDoNotAllowPads(False)
        ka.SetLayerSet(pcbnew.LSET.AllCuMask())
        o = ka.Outline(); o.NewOutline()
        for (x, y) in poly_pts:
            o.Append(v(x, y))
        board.Add(ka)

    # ---- 230 V keepout: no zone fills or vias in primary region ----
    add_keepout(((0.0, 0.0), (34.5, 0.0), (34.5, 24.0), (0.0, 24.0)), no_vias=True)

    # ---- Relay dry-contact & top-right OT corridor keepout ----
    add_keepout((
        (34.5, 0.0), (61.04, 0.0), (61.04, 35.0),
        (40.3, 35.0), (40.3, 25.5), (34.5, 25.5),
    ), no_vias=False)

    # ---- OpenTherm bus keepout: straight galvanic barrier across aligned U1/U2 + OT_A/OT_B corridor ----
    add_keepout((
        (46.5, 35.0), (61.04, 35.0), (61.04, 75.0),
        (37.5, 75.0), (37.5, 44.0), (46.5, 44.0),
    ), no_vias=False)

    # ---- GND pours on both layers (outside the keepouts) ----
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(by_name["GND"])
        z.SetLocalClearance(int(0.3 * MM))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        o = z.Outline(); o.NewOutline()
        for (x, y) in ((0.35, 0.35), (60.69, 0.35), (60.69, 74.65), (0.35, 74.65)):
            o.Append(v(x, y))
        board.Add(z)

    pcbnew.ZONE_FILLER(board).Fill(board.Zones())

    # ---- hide value text on board (values live in the schematic) ----
    for fp in board.GetFootprints():
        fp.Value().SetVisible(False)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(int(0.8 * MM), int(0.8 * MM)))
        fp.Reference().SetTextThickness(int(0.13 * MM))

    board.Save(BOARD)
    print(f"saved {BOARD}: {len(PLACE)} footprints, "
          f"{board.GetNetCount()} nets, {len(list(board.GetDrawings()))} drawings")


if __name__ == "__main__":
    main()
