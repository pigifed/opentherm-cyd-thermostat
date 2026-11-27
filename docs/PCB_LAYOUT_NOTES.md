# PCB layout notes — carrier rev A (61.04 × 75 mm portrait)

Working file: `hardware/kicad/carrier_pcb.kicad_pcb`. Placement is final and courtyard-clean
(`kicad-cli pcb drc`: 0 shorts, 0 courtyard overlaps). **Routing is the remaining task.**

## Board zones (final placement)

| Region | x | y | Contents |
|---|---|---|---|
| 230 V zone | 0–36 | 0–23 | `J1`, `F1`, `RV1`, `PS1` AC pins (19.25 / 30.0 at y = 17) |
| Isolation notch | 0–24 | 21–23 | 2.0 mm milled cut in the left edge (part of the outline contour) |
| Left column | 0–15 | 20–55 | `R3` (y 30), `J4` (y 37.9–50.6) |
| IRM-05-5 body | 15.5–41.5 | 12.9–59.4 | tracks may run underneath (SELV only) |
| Relay + driver | 42–61 | 13–45 | `K1`, `Q1`, `D2`, `R1` |
| **OpenTherm block** | 42–61 | 46–74 | `D3`–`D7` (y 47–55), `U1`+`Q2` (y 58), `D8`,`D9`,`R5`,`R6`,`R7` (y 65–73) |
| Bottom strip | 16–42 | 58–74 | `D1`, `C1`, `C2`, `U2` |

The analog stage is now **one compact column** under the relay: every OT net is a ≤ 15 mm stub
except `OT_IN` and `OT_TX_LED`, which run down the left side on their own lanes.

## Routing status

| Net group | State |
|---|---|
| `AC_L_IN`, `AC_L` (F.Cu 1.0 mm), `AC_N` (B.Cu 1.0 mm) | **routed** |
| GND pour, both layers, 230 V keepout | **done** |
| `+5V`, `+5V_RAW`, relay trio, OT block, `J4` signals | **36 connections open** |

Automated routing of the analog block was attempted three times; each pass reached full
connectivity but left 3–15 same-layer crossings, because the block packs 14 axial parts into an
18 mm column and two layers are not enough for the interleaved `OT_BASE`/`OT_TX_REF`/`OT_SENSE`
paths without vias placed by eye. Interactive routing in KiCad is the right tool for those
remaining stubs.

Useful facts for that pass:
- All OT pads are **through-hole**, so any net may change layer at a pad — no via is needed at a
  diode/resistor/opto pin. Vias are only needed mid-track.
- The `+5V` trunk runs at x = 15.0 (F.Cu) and blocks left↔right runs at that x.
- `K1.3` sits on x = 45.12 and `K1.4` on x = 57.12: avoid long verticals there.
- `J4`'s pads occupy x 12.04–13.74 on **both** layers.
