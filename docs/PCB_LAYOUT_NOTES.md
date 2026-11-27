# PCB layout notes — carrier rev A (61.04 × 75 mm portrait)

Working file: `hardware/kicad/carrier_pcb.kicad_pcb`. Placement is final and courtyard-clean
(`kicad-cli pcb drc`: 0 shorts, 0 courtyard overlaps). **Routing is the remaining task.**

## Board zones

| Region | x | y | Contents |
|---|---|---|---|
| 230 V zone | 0–36 | 0–23 | `J1`, `F1`, `RV1`, `PS1` AC pins (19.25 / 30.0 at y = 17) |
| Isolation notch | 0–24 | 21–23 | 2.0 mm milled cut in the left edge (part of the outline contour) |
| Left column | 0–15 | 23–55 | `U2`, `R5`, `R6`, `R7`, `R3`, `J4` |
| IRM-05-5 body | 15.5–41.5 | 12.9–59.4 | tracks may run underneath (SELV only) |
| Right column | 42–61 | 13–70 | `K1`, `Q1`, `D2`, `R1`, `D3`–`D9` |
| Bottom strip | 16–42 | 60–75 | `D1`, `C1`, `C2`, `Q2`, `U1` |

## Pad map (x, y in mm)

```
J1.1  ( 3.60, 6.00)  AC_L_IN      F1.1 (16.00, 6.00)
J1.2  ( 8.68, 6.00)  AC_N         F1.2 (21.08, 6.01)
RV1.1 ( 4.00,15.50)  AC_L         RV1.2 ( 9.00,16.80)
PS1.1 (30.00,17.00)  AC_N         PS1.2 (19.25,17.00)  AC_L
PS1.3 (19.25,55.50)  GND          PS1.4 (27.25,55.50)  +5V_RAW
D1.2  (17.62,61.67)  +5V_RAW      D1.1 (17.62,71.83)   +5V
C1.1  (21.86,63.07)  +5V_RAW      C1.2 (23.86,63.07)   GND
C2.1  (27.57,61.82)  +5V          C2.2 (32.57,61.82)   GND
U1.1  (27.59,65.84)  OT_TX_LED    U1.2 (27.59,68.38)   GND
U1.3  (35.21,68.38)  OT_TX_REF    U1.4 (35.21,65.84)   OT_BASE
Q2.1  (21.48,69.55)  OT_BASE      Q2.2 (22.75,69.55)   OT_POS
Q2.3  (24.02,69.55)  OT_COLL
K1.2  (45.12,18.07)  +5V          K1.5 (57.12,18.07)   RELAY_K
K1.1  (51.12,16.07)  RELAY_COM    K1.3 (45.12,30.27)   RELAY_NO
J2.1  (39.07, 6.00)  RELAY_COM    J2.2 (44.15, 6.00)   RELAY_NO
J3.1  (52.07, 6.00)  OT_A         J3.2 (57.15, 6.00)   OT_B
Q1.1  (44.09,39.86)  RELAY_CTRL   Q1.2 (45.36,39.86)   GND      Q1.3 (46.63,39.86) RELAY_K
D2.1  (50.18,38.38)  +5V          D2.2 (57.80,38.38)   RELAY_K
R1.1  (50.18,42.12)  RELAY_CTRL   R1.2 (57.80,42.12)   GND
J4.1  (12.89,37.90)  +5V          J4.2 (12.89,40.44)   GND
J4.3  (12.89,42.98)  RELAY_CTRL   J4.4 (12.89,45.52)   OT_IN
J4.5  (12.89,48.06)  OT_OUT       J4.6 (12.89,50.60)   GND
U2.1  ( 1.69,27.15)  OT_SENSE     U2.2 ( 1.69,29.69)   OT_NEG
U2.3  ( 9.31,29.69)  GND          U2.4 ( 9.31,27.15)   OT_IN
R3.1  (12.62,34.30)  OT_OUT       R3.2 (12.62,26.68)   OT_TX_LED
R5.1  ( 1.67,33.62)  OT_POS       R5.2 ( 9.29,33.62)   OT_BASE
R6.1  ( 1.67,37.62)  OT_COLL      R6.2 ( 9.29,37.62)   OT_SENSE
R7.1  ( 1.67,41.62)  OT_SENSE     R7.2 ( 9.29,41.62)   OT_NEG
D3.1  (43.68,45.88)  OT_POS       D3.2 (51.30,45.88)   OT_A
D4.1  (43.68,49.38)  OT_POS       D4.2 (51.30,49.38)   OT_B
D5.1  (43.68,52.88)  OT_A         D5.2 (51.30,52.88)   OT_NEG
D6.1  (43.68,56.38)  OT_B         D6.2 (51.30,56.38)   OT_NEG
D7.1  (43.68,59.88)  OT_BASE      D7.2 (51.30,59.88)   OT_NEG
D8.1  (43.68,63.38)  OT_TX_REF    D8.2 (51.30,63.38)   OT_NEG
D9.1  (43.68,66.88)  OT_COLL      D9.2 (51.30,66.88)   OT_NEG
```

## Rules to apply before routing

1. **Clearance**: default 0.25 mm; `AC_L`, `AC_N`, `AC_L_IN` ≥ 1.0 mm wide, and **≥ 6 mm to any
   non-AC net** (3.0 mm between `AC_L` and `AC_N` is enough per the spec, but they are already
   5.08 mm apart at `J1`).
2. **No copper** (tracks, vias, pours) inside x 0–36, y 0–23, and keep 2 mm clear of the notch —
   this is the 230 V zone plus the 6 mm margin around the AC pads.
3. `+5V`, `+5V_RAW`, `RELAY_K` at 0.6–0.8 mm; logic and OT signals 0.3–0.4 mm.
4. GND: pour on B.Cu over the SELV area, stitched to F.Cu where space allows.

## Routing plan (net by net)

1. **AC_L_IN** (F.Cu, 1.0 mm): `J1.1 → F1.1`, straight at y = 6.
2. **AC_L** (F.Cu, 1.0 mm): `F1.2 → (21.08, 14.5) → (4, 14.5) → RV1.1`; branch
   `(19.25, 14.5) → PS1.2`. Stays above `RV1.2` (y = 16.8) with ≥ 1 mm margin.
3. **AC_N** (B.Cu, 1.0 mm): `J1.2 → (8.68, 16.8) → RV1.2` then `(9, 20) → (30, 20) → PS1.1`.
   Both ends are THT pads, so **no vias** are needed; y = 20 keeps 1 mm to the notch at y = 21.
4. **+5V_RAW** (F.Cu, 0.6 mm): `PS1.4 → (27.25, 59) → (17.62, 59) → D1.2`, branch to `C1.1`.
5. **+5V** (F.Cu, 0.6 mm): trunk at x = 14.8 from `D1.1` up to y ≈ 38, across to `J4.1`; continue
   under the module at y ≈ 37.9 to x = 43, up to `K1.2`, and a stub to `D2.1`. Avoid the
   `x = 45.12` line (K1.3 = RELAY_NO sits on it).
6. **GND**: pour (all nine pads land in it).
7. **RELAY_CTRL**, **RELAY_K**, **RELAY_COM**, **RELAY_NO**: right column, short.
8. **OT analog** (see the note below).

## Routing status and the blocker (measured, not guessed)

The 230 V primary and the GND pour are routed and DRC-clean. A full signal-routing pass was
attempted: connectivity reached **1 unconnected**, but DRC reported **15 same-layer crossings and
8 shorts**, so it was reverted rather than shipped.

Root cause is the **split OpenTherm cluster**:

- `D3`–`D9` sit in the right column (x 43–52), `U2`/`R5`/`R6`/`R7` in the left column (x 0–9).
- Five nets therefore have to traverse the whole bottom-left quadrant: `OT_POS`, `OT_NEG`,
  `OT_BASE`, `OT_SENSE`, `OT_COLL`.
- That quadrant has only two usable lanes (`x ≈ 11` and `x ≈ 14.2–15.6`) because `J4`'s 1.7 mm pads
  block x 12.0–13.7 on **both** layers, and the bottom edge is occupied by `D1`, `U1`, `Q2`.
- Two layers × two lanes is not enough for five nets, hence the crossings.

### Fix (next placement pass)

Compact the analog stage instead of routing around the split:

1. Move `U2`, `R5`, `R6`, `R7`, `R3` into the **right column**, continuing the `D3`–`D9` stack
   downward. They are 9.77 mm wide, so one per row at 4 mm pitch needs ~20 mm — the column has it
   if `U1`/`Q2` stay in the bottom strip.
2. Move `J4` into the **left column**, where it only carries `+5V`, `GND`, `RELAY_CTRL`, `OT_IN`,
   `OT_OUT` — all of which already live on that side.
3. Re-route: every OT net then becomes a ≤ 10 mm stub, and the five long crossings disappear.

The generator scripts are deterministic (`build_board.py` rebuilds the whole board from the empty
template), so this is a repeatable change, not a manual edit.
