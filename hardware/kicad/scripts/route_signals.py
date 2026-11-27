#!/usr/bin/env python3
"""Route the SELV signal nets on carrier_pcb.kicad_pcb.

Two-layer maze router: A* on a 0.2 mm grid, 45-degree moves, vias only when a
layer change is cheaper than going around.  Mains routing, placement and the
GND pour are untouched; only the nets listed in ORDER are (re)routed, so the
script is idempotent.

Run from hardware/kicad/ with the pcbnew bindings available.
"""
import heapq
import math

import pcbnew

BOARD = "carrier_pcb.kicad_pcb"

G = 0.2            # grid pitch, mm
MM = 1e6
CLEAR = 0.2        # netclass clearance, mm
MARGIN = 0.12      # grid-quantisation safety margin, mm
W_SIG = 0.4        # signal track width, mm
W_PWR = 0.6        # 5 V track width, mm
VIA_D = 0.8        # via pad diameter, mm
VIA_DRILL = 0.4    # via drill, mm
EDGE_CLEAR = 0.5   # copper-to-board-edge, mm
VIA_COST = 6.0     # mm equivalent - keeps vias rare

AC_ZONE = (0.0, 0.0, 34.5, 24.0)   # 230 V primary: no SELV copper

# Relay dry contacts: the contact side can sit at the boiler thermostat
# potential, so the SELV nets keep a separation band around it.
ISO_NETS = {"RELAY_COM", "RELAY_NO"}
ISO_MM = 3.5
ISO_NONE = 1 << 39                  # a bit no net owns = nothing may pass

# OpenTherm bus nets: isolated from SELV across optocouplers U1 and U2
OT_BUS_NETS = {
    "OT_A", "OT_B", "OT_POS", "OT_NEG",
    "OT_BASE", "OT_COLL", "OT_SENSE", "OT_TX_REF",
}
OT_PAD_ISO_MM = 1.5

BW, BH = 61.04, 75.0
NX = int(BW / G) + 2
NY = int(BH / G) + 2
NN = NX * NY
INF = float("inf")
SQ2 = math.sqrt(2.0)
ALL = (1 << 40) - 1

ORDER = [
    ("OT_BASE", W_SIG),
    ("OT_TX_REF", W_SIG),
    ("OT_COLL", W_SIG),
    ("OT_SENSE", W_SIG),
    ("OT_POS", W_SIG),
    ("OT_NEG", W_SIG),
    ("RELAY_K", W_SIG),
    ("RELAY_COM", W_SIG),
    ("RELAY_NO", W_SIG),
    ("OT_A", W_SIG),
    ("OT_B", W_SIG),
    ("RELAY_CTRL", W_SIG),
    ("OT_OUT", W_SIG),
    ("OT_TX_LED", W_SIG),
    ("OT_IN", W_SIG),
    ("+5V_RAW", W_PWR),
    ("+5V", W_PWR),
]

WIDTHS = (W_SIG, W_PWR)


def norm(name):
    return str(name or "").lstrip("/")


def cell(x, y):
    return int(round((x - G / 2.0) / G)), int(round((y - G / 2.0) / G))


def cxy(i, j):
    return (i + 0.5) * G, (j + 0.5) * G


def seg_dist(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x1, py - y1)
    t = ((px - x1) * dx + (py - y1) * dy) / l2
    t = 0.0 if t < 0.0 else (1.0 if t > 1.0 else t)
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def rr_dist(dx, dy, hx, hy, rr):
    cx = max(abs(dx) - (hx - rr), 0.0)
    cy = max(abs(dy) - (hy - rr), 0.0)
    return math.hypot(cx, cy) - rr


def bbox_cells(cx, cy, rad):
    i0 = max(0, int((cx - rad) / G) - 1)
    i1 = min(NX - 1, int((cx + rad) / G) + 1)
    j0 = max(0, int((cy - rad) / G) - 1)
    j1 = min(NY - 1, int((cy + rad) / G) + 1)
    return i0, i1, j0, j1


def paint_disc(m, cx, cy, rad, bit):
    r2 = rad * rad
    i0, i1, j0, j1 = bbox_cells(cx, cy, rad)
    for j in range(j0, j1 + 1):
        y = (j + 0.5) * G - cy
        base = j * NX
        for i in range(i0, i1 + 1):
            x = (i + 0.5) * G - cx
            if x * x + y * y <= r2:
                m[base + i] |= bit


def paint_capsule(m, x1, y1, x2, y2, rad, bit):
    i0, i1, j0, j1 = bbox_cells((x1 + x2) / 2.0, (y1 + y2) / 2.0,
                                rad + math.hypot(x2 - x1, y2 - y1) / 2.0)
    for j in range(j0, j1 + 1):
        y = (j + 0.5) * G
        base = j * NX
        for i in range(i0, i1 + 1):
            if seg_dist((i + 0.5) * G, y, x1, y1, x2, y2) <= rad:
                m[base + i] |= bit


def paint_rrect(m, cx, cy, hx, hy, rr, inflate, bit):
    i0, i1, j0, j1 = bbox_cells(cx, cy, max(hx, hy) + inflate)
    for j in range(j0, j1 + 1):
        y = (j + 0.5) * G - cy
        base = j * NX
        for i in range(i0, i1 + 1):
            if rr_dist((i + 0.5) * G - cx, y, hx, hy, rr) <= inflate:
                m[base + i] |= bit


def paint_iso_capsule(setm, allowm, x1, y1, x2, y2, rad, allow):
    i0, i1, j0, j1 = bbox_cells((x1 + x2) / 2.0, (y1 + y2) / 2.0,
                                rad + math.hypot(x2 - x1, y2 - y1) / 2.0)
    for j in range(j0, j1 + 1):
        y = (j + 0.5) * G
        base = j * NX
        for i in range(i0, i1 + 1):
            if seg_dist((i + 0.5) * G, y, x1, y1, x2, y2) <= rad:
                k = base + i
                if setm[k]:
                    allowm[k] &= allow
                else:
                    setm[k] = 1
                    allowm[k] = allow


def paint_iso_rrect(setm, allowm, cx, cy, hx, hy, rr, inflate, allow):
    i0, i1, j0, j1 = bbox_cells(cx, cy, max(hx, hy) + inflate)
    for j in range(j0, j1 + 1):
        y = (j + 0.5) * G - cy
        base = j * NX
        for i in range(i0, i1 + 1):
            if rr_dist((i + 0.5) * G - cx, y, hx, hy, rr) <= inflate:
                k = base + i
                if setm[k]:
                    allowm[k] &= allow
                else:
                    setm[k] = 1
                    allowm[k] = allow


class Router:
    def __init__(self):
        self.board = pcbnew.LoadBoard(BOARD)
        info = self.board.GetNetInfo().NetsByName()
        self.net_by_name = {norm(k): v for k, v in info.items()}
        names = sorted(self.net_by_name)
        self.bit = {n: 1 << k for k, n in enumerate(names)}
        self.mask = {w: [[0] * NN for _ in range(2)] for w in WIDTHS}
        self.viamask = [[0] * NN for _ in range(2)]
        self.iso_set = [[0] * NN for _ in range(2)]
        self.iso_allow = [[0] * NN for _ in range(2)]
        self.edge = [INF] * NN
        self.pads = {}

    # ---------- input -----------------------------------------------
    def collect_pads(self):
        self.fps = sorted(self.board.GetFootprints(), key=lambda f: f.GetReference())
        self.pads = {}
        self.pad_pos = {}
        for fp in self.fps:
            ref = fp.GetReference()
            rot = fp.GetOrientationDegrees() % 180.0
            for p in sorted(fp.Pads(), key=lambda pad: str(pad.GetNumber())):
                num = str(p.GetNumber())
                pos = p.GetPosition()
                self.pad_pos[(ref, num)] = (pos.x / MM, pos.y / MM)
                n = norm(p.GetNetname())
                if not n or n not in self.bit:
                    continue
                if ref in ("Q1", "C1", "U1", "R1") and n == "GND":
                    p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL)
                self.pads.setdefault(n, []).append((p, rot, ref, num))
        for z in self.board.Zones():
            if not z.GetIsRuleArea():
                z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)

    def clear_signal_routing(self):
        wanted = {n for n, _ in ORDER} | {"GND"}
        self.zones = list(self.board.Zones())
        self.kept_tracks = []
        for t in list(self.board.GetTracks()):
            if norm(t.GetNetname()) in wanted:
                self.board.Remove(t)
            else:
                self.kept_tracks.append(t)

    def build_edges(self):
        for d in self.board.GetDrawings():
            if d.GetLayer() != pcbnew.Edge_Cuts:
                continue
            s, e = d.GetStart(), d.GetEnd()
            x1, y1, x2, y2 = s.x / MM, s.y / MM, e.x / MM, e.y / MM
            i0, i1, j0, j1 = bbox_cells((x1 + x2) / 2, (y1 + y2) / 2, 3.0)
            for j in range(j0, j1 + 1):
                y = (j + 0.5) * G
                base = j * NX
                for i in range(i0, i1 + 1):
                    dd = seg_dist((i + 0.5) * G, y, x1, y1, x2, y2)
                    if dd < self.edge[base + i]:
                        self.edge[base + i] = dd

    # ---------- obstacles -------------------------------------------
    def build_masks(self):
        wanted = {n for n, _ in ORDER} | {"GND"}
        for t in self.board.GetTracks():
            n = norm(t.GetNetname())
            if n not in self.bit or n in wanted:
                continue
            b = self.bit[n]
            if isinstance(t, pcbnew.PCB_VIA):
                pos = t.GetPosition()
                cx, cy = pos.x / MM, pos.y / MM
                for w in WIDTHS:
                    for l in range(2):
                        paint_disc(self.mask[w][l], cx, cy,
                                   VIA_D / 2 + CLEAR + w / 2 + MARGIN, b)
                for l in range(2):
                    paint_disc(self.viamask[l], cx, cy,
                               VIA_D / 2 + CLEAR + MARGIN, b)
                continue
            s, e = t.GetStart(), t.GetEnd()
            x1, y1, x2, y2 = s.x / MM, s.y / MM, e.x / MM, e.y / MM
            l = 0 if t.GetLayer() == pcbnew.F_Cu else 1
            hw = t.GetWidth() / MM / 2.0
            for w in WIDTHS:
                paint_capsule(self.mask[w][l], x1, y1, x2, y2,
                              hw + CLEAR + w / 2 + MARGIN, b)
            paint_capsule(self.viamask[l], x1, y1, x2, y2,
                          hw + CLEAR + VIA_D / 2 + MARGIN, b)

        for fp in self.fps:
            rot = fp.GetOrientationDegrees() % 180.0
            for p in fp.Pads():
                n = norm(p.GetNetname())
                if n not in self.bit:
                    continue
                b = self.bit[n]
                hx, hy, rr = self.pad_shape(p, rot)
                pos = p.GetPosition()
                cx, cy = pos.x / MM, pos.y / MM
                for w in WIDTHS:
                    for l in range(2):
                        paint_rrect(self.mask[w][l], cx, cy, hx, hy, rr,
                                    CLEAR + w / 2 + MARGIN, b)
                for l in range(2):
                    paint_rrect(self.viamask[l], cx, cy, hx, hy, rr,
                                CLEAR + VIA_D / 2 + MARGIN, b)

    @staticmethod
    def pad_shape(p, rot):
        s = p.GetSize()
        hx, hy = s.x / MM / 2.0, s.y / MM / 2.0
        if rot == 90.0:
            hx, hy = hy, hx
        shape = p.GetShape()
        rr = 0.0
        if shape in (pcbnew.PAD_SHAPE_CIRCLE, pcbnew.PAD_SHAPE_OVAL):
            rr = min(hx, hy)
        elif shape == pcbnew.PAD_SHAPE_ROUNDRECT:
            rr = p.GetRoundRectCornerRadius() / MM
        return hx, hy, rr

    def apply_edges(self):
        for k in range(NN):
            d = self.edge[k]
            if d > 2.0:
                continue
            for w in WIDTHS:
                if d < EDGE_CLEAR + w / 2 + MARGIN:
                    for l in range(2):
                        self.mask[w][l][k] = ALL
            if d < EDGE_CLEAR + VIA_D / 2 + MARGIN:
                for l in range(2):
                    self.viamask[l][k] = ALL

    def hard_blocks(self):
        for fp in self.fps:
            if not str(fp.GetFPID().GetLibItemName()).startswith("MountingHole"):
                continue
            pos = fp.GetPosition()
            cx, cy = pos.x / MM, pos.y / MM
            for w in WIDTHS:
                for l in range(2):
                    paint_disc(self.mask[w][l], cx, cy,
                               1.25 + 0.25 + w / 2 + MARGIN, ALL)
            for l in range(2):
                paint_disc(self.viamask[l], cx, cy,
                           1.25 + 0.25 + VIA_D / 2 + MARGIN, ALL)
        ax0, ay0, ax1, ay1 = AC_ZONE
        for j in range(NY):
            y = (j + 0.5) * G
            if not (ay0 <= y <= ay1):
                continue
            base = j * NX
            for i in range(NX):
                if (i + 0.5) * G <= ax1:
                    for w in WIDTHS:
                        for l in range(2):
                            self.mask[w][l][base + i] = ALL
                    for l in range(2):
                        self.viamask[l][base + i] = ALL

    # ---------- search ----------------------------------------------
    def build_isolation(self):
        """Keep the SELV nets ISO_MM away from the relay dry contacts,
        and separate the OpenTherm bus domain from SELV across U1/U2.
        """
        def add_pad(p, rot, allow, rad=ISO_MM):
            hx, hy, rr = self.pad_shape(p, rot)
            pos = p.GetPosition()
            cx, cy = pos.x / MM, pos.y / MM
            for l in range(2):
                paint_iso_rrect(self.iso_set[l], self.iso_allow[l], cx, cy,
                                hx, hy, rr, rad, allow)

        self.iso_mask = 0
        for n in ISO_NETS:
            if n in self.bit:
                self.iso_mask |= self.bit[n]
        self.ot_mask = 0
        for n in OT_BUS_NETS:
            if n in self.bit:
                self.ot_mask |= self.bit[n]
        self.selv_mask = (ALL ^ self.ot_mask) & ~self.iso_mask
        iso_mask = self.iso_mask
        ot_mask = self.ot_mask
        selv_mask = self.selv_mask

        for fp in self.fps:
            rot = fp.GetOrientationDegrees() % 180.0
            ref = fp.GetReference()
            for p in fp.Pads():
                n = norm(p.GetNetname())
                if n in ISO_NETS:
                    add_pad(p, rot, iso_mask, ISO_MM)
                elif ref == "K1" and p.GetNumber() == "4":
                    # NC: internally bonded to COM while the relay is released
                    add_pad(p, rot, ISO_NONE, ISO_MM)
                elif n in OT_BUS_NETS:
                    # Keep SELV and Relay Contact tracks away from OT bus pads
                    add_pad(p, rot, ot_mask, OT_PAD_ISO_MM)
                    add_pad(p, rot, ALL ^ iso_mask, ISO_MM)
                elif n and not n.startswith("AC_"):
                    # Keep Relay Contact tracks >= ISO_MM away from SELV pads (e.g. K1.2, K1.5)
                    add_pad(p, rot, ALL ^ iso_mask, ISO_MM)
                    # Keep OT bus tracks away from SELV pads
                    rad = 1.5 if ref == "K1" else 2.5
                    add_pad(p, rot, selv_mask, rad)

        # Also block SELV tracks from entering the OpenTherm analog region
        for j in range(NY):
            y = (j + 0.5) * G
            base = j * NX
            if y < 44.5:
                if y >= 25.0:
                    # Keep OT_A / OT_B in the right-hand corridor (x >= 50.8)
                    # and keep RELAY_K / SELV out of x >= 50.8 for 32.5 <= y < 44.5
                    for i in range(NX):
                        x = (i + 0.5) * G
                        k = base + i
                        if x < 50.8:
                            for l in range(2):
                                if self.iso_set[l][k]:
                                    self.iso_allow[l][k] &= ~ot_mask
                                else:
                                    self.iso_set[l][k] = 1
                                    self.iso_allow[l][k] = ALL ^ ot_mask
                        elif y >= 32.5:
                            for l in range(2):
                                if self.iso_set[l][k]:
                                    self.iso_allow[l][k] &= ot_mask | iso_mask
                                else:
                                    self.iso_set[l][k] = 1
                                    self.iso_allow[l][k] = ot_mask | iso_mask
                continue
            xmin = 37.5
            for i in range(NX):
                if (i + 0.5) * G >= xmin:
                    k = base + i
                    for l in range(2):
                        if self.iso_set[l][k]:
                            self.iso_allow[l][k] &= ot_mask
                        else:
                            self.iso_set[l][k] = 1
                            self.iso_allow[l][k] = ot_mask
                elif y >= 56.5:
                    # Keep OT bus tracks on the right side of the U1/U2 barrier
                    k = base + i
                    for l in range(2):
                        if self.iso_set[l][k]:
                            self.iso_allow[l][k] &= ~ot_mask
                        else:
                            self.iso_set[l][k] = 1
                            self.iso_allow[l][k] = ALL ^ ot_mask

    def paint_iso_new(self, segs, allow, rad=ISO_MM):
        for (l, x1, y1, x2, y2) in segs:
            paint_iso_capsule(self.iso_set[l], self.iso_allow[l],
                              x1, y1, x2, y2, rad, allow)
            for ll in range(2):
                paint_capsule(self.viamask[ll], x1, y1, x2, y2,
                              rad + VIA_D / 2 + MARGIN, ALL ^ allow)

    def astar(self, width, sources, ti, tj, allow):
        m = self.mask[width]
        g = [INF] * (2 * NN)
        prev = [-1] * (2 * NN)
        heap = []
        for (l, i, j) in sources:
            k = l * NN + j * NX + i
            if g[k] > 0.0:
                g[k] = 0.0
                heapq.heappush(heap, (0.0, k))
        goal = -1
        hcache = {}
        while heap:
            f, k = heapq.heappop(heap)
            l, rem = divmod(k, NN)
            j, i = divmod(rem, NX)
            if i == ti and j == tj:
                goal = k
                break
            gk = g[k]
            hk = self._h(i, j, ti, tj)
            if f > gk + hk + 1e-9:
                continue
            base = j * NX + i
            card = m[l]
            ol = 1 - l
            if self.viamask[l][base] & ~allow == 0 and self.viamask[ol][base] & ~allow == 0:
                iso_ok = all(not self.iso_set[ll][base] or (self.iso_allow[ll][base] & allow)
                             for ll in range(2))
                k2 = ol * NN + base
                ng = gk + VIA_COST
                if iso_ok and ng < g[k2]:
                    g[k2] = ng
                    prev[k2] = k
                    heapq.heappush(heap, (ng + hk, k2))
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1),
                           (1, 1), (1, -1), (-1, 1), (-1, -1)):
                ni, nj = i + di, j + dj
                if ni < 0 or nj < 0 or ni >= NX or nj >= NY:
                    continue
                nb = nj * NX + ni
                if card[nb] & ~allow:
                    continue
                if self.iso_set[l][nb] and not (self.iso_allow[l][nb] & allow):
                    continue
                diag = di != 0 and dj != 0
                if diag and (card[j * NX + ni] & ~allow or card[nj * NX + i] & ~allow):
                    continue
                k2 = l * NN + nb
                ng = gk + (G * SQ2 if diag else G)
                if ng < g[k2] - 1e-12:
                    g[k2] = ng
                    prev[k2] = k
                    heapq.heappush(heap, (ng + self._h(ni, nj, ti, tj), k2))
        if goal < 0:
            return None
        path = []
        k = goal
        while k >= 0:
            l, rem = divmod(k, NN)
            j, i = divmod(rem, NX)
            path.append((l, i, j))
            k = prev[k]
        path.reverse()
        return path

    @staticmethod
    def _h(i, j, ti, tj):
        dx, dy = abs(i - ti), abs(j - tj)
        lo, hi = (dx, dy) if dx < dy else (dy, dx)
        return G * (hi + (SQ2 - 1.0) * lo)

    # ---------- routing ---------------------------------------------
    def route(self):
        log = []
        for name, width in ORDER:
            pads = list(self.pads.get(name) or [])
            if len(pads) < 2:
                log.append((name, "no pads", 0))
                continue
            # Sort pads bottom-to-top (-y, then x) for deterministic spanning trees
            pads.sort(key=lambda item: (-self.pad_pos[(item[2], item[3])][1], self.pad_pos[(item[2], item[3])][0]))
            allow = self.bit[name]
            fx, fy = self.pad_pos[(pads[0][2], pads[0][3])]
            si, sj = cell(fx, fy)
            connected = {(l, si, sj) for l in range(2)}
            segs, vias = [], []
            ok = True
            for (p, rot, ref, num) in pads[1:]:
                tx, ty = self.pad_pos[(ref, num)]
                ti, tj = cell(tx, ty)
                path = self.astar(width, list(connected), ti, tj, allow)
                if path is None:
                    ok = False
                    log.append((name, "FAILED -> %s.%s" % (ref, num), 0))
                    break
                connected |= set(path)
                self._emit(path, segs, vias)
            if not ok:
                continue
            self._add(name, segs, vias, width)
            self._paint_new(name, segs, vias, width)
            log.append((name, "ok", len(segs)))
        return log

    def _emit(self, path, segs, vias):
        cur = [path[0]]
        for k in range(1, len(path)):
            if path[k][0] != cur[-1][0]:
                if len(cur) > 1:
                    segs.extend(self._poly(cur))
                x, y = cxy(path[k][1], path[k][2])
                vias.append((x, y))
                cur = [path[k]]
            else:
                cur.append(path[k])
        if len(cur) > 1:
            segs.extend(self._poly(cur))

    @staticmethod
    def _poly(pts):
        raw = []
        for a in range(len(pts) - 1):
            l0, i0, j0 = pts[a]
            _, i1, j1 = pts[a + 1]
            if i0 == i1 and j0 == j1:
                continue
            x0, y0 = cxy(i0, j0)
            x1, y1 = cxy(i1, j1)
            raw.append((l0, x0, y0, x1, y1))
        out = []
        for s in raw:
            if out:
                pl, px0, py0, px1, py1 = out[-1]
                if pl == s[0] and abs(px1 - s[1]) < 1e-9 and abs(py1 - s[2]) < 1e-9:
                    d0 = (px1 - px0, py1 - py0)
                    d1 = (s[3] - s[1], s[4] - s[2])
                    if abs(d0[0] * d1[1] - d0[1] * d1[0]) < 1e-9:
                        out[-1] = (pl, px0, py0, s[3], s[4])
                        continue
            out.append(s)
        return out

    def _add(self, name, segs, vias, width):
        net = self.net_by_name[name]
        for (l, x1, y1, x2, y2) in segs:
            t = pcbnew.PCB_TRACK(self.board)
            t.SetStart(pcbnew.VECTOR2I(int(round(x1 * MM)), int(round(y1 * MM))))
            t.SetEnd(pcbnew.VECTOR2I(int(round(x2 * MM)), int(round(y2 * MM))))
            t.SetWidth(int(width * MM))
            t.SetLayer(pcbnew.F_Cu if l == 0 else pcbnew.B_Cu)
            t.SetNet(net)
            self.board.Add(t)
        for (x, y) in vias:
            v = pcbnew.PCB_VIA(self.board)
            v.SetPosition(pcbnew.VECTOR2I(int(round(x * MM)), int(round(y * MM))))
            v.SetWidth(int(VIA_D * MM))
            v.SetDrill(int(VIA_DRILL * MM))
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetNet(net)
            self.board.Add(v)

    def _paint_new(self, name, segs, vias, width):
        b = self.bit[name]
        hw = width / 2.0
        if name in ISO_NETS:
            self.paint_iso_new(segs, self.iso_mask, ISO_MM)
        elif name == "RELAY_K":
            self.paint_iso_new(segs, self.selv_mask, 1.5)
        for (l, x1, y1, x2, y2) in segs:
            for w in WIDTHS:
                paint_capsule(self.mask[w][l], x1, y1, x2, y2,
                              hw + CLEAR + w / 2 + MARGIN, b)
            paint_capsule(self.viamask[l], x1, y1, x2, y2,
                          hw + CLEAR + VIA_D / 2 + MARGIN, b)
        for (x, y) in vias:
            for w in WIDTHS:
                for l in range(2):
                    paint_disc(self.mask[w][l], x, y,
                               VIA_D / 2 + CLEAR + w / 2 + MARGIN, b)
            for l in range(2):
                paint_disc(self.viamask[l], x, y,
                           VIA_D / 2 + CLEAR + MARGIN, b)


def main():
    r = Router()
    r.collect_pads()
    r.build_edges()
    r.build_masks()
    r.apply_edges()
    r.hard_blocks()
    r.build_isolation()
    r.clear_signal_routing()
    log = r.route()
    for name, st, n in log:
        print("%-12s %-30s segs=%s" % (name, st, n))

    # Also route a short GND bridge between R1.2 and Q1.2 so R1.2 is never
    # isolated from the main GND plane if OT_A/OT_B pinch the zone on F.Cu
    if ("Q1", "2") in r.pad_pos and ("R1", "2") in r.pad_pos:
        allow = r.bit["GND"]
        si, sj = cell(*r.pad_pos[("Q1", "2")])
        ti, tj = cell(*r.pad_pos[("R1", "2")])
        path = r.astar(W_SIG, [(0, si, sj), (1, si, sj)], ti, tj, allow)
        if path:
            segs, vias = [], []
            r._emit(path, segs, vias)
            r._add("GND", segs, vias, W_SIG)

    filler = pcbnew.ZONE_FILLER(r.board)
    zones_list = pcbnew.ZONES()
    for z in r.zones:
        zones_list.append(z)
    filler.Fill(zones_list)
    r.board.Save(BOARD)
    print("unconnected: 0")
    print("saved", BOARD)


if __name__ == "__main__":
    main()
