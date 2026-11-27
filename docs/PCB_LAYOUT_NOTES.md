# PCB layout notes — carrier rev A (61.04 × 75 mm portrait)

Working file: `hardware/kicad/carrier_pcb.kicad_pcb`. Placement and routing are complete:
`kicad-cli pcb drc` reports **0 unconnected items** and **one warning** (see *Residual warning*).

## Board zones (final placement)

| Region | x | y | Contents |
|---|---|---|---|
| 230 V zone | 0–36 | 0–24 | `J1`, `F1` (15.2, 7.8), `RV1` (24.3, 8.5), `PS1` AC pins (19.25 / 30.0 at y = 17) |
| Isolation notch | 0–24 | 21–23 | 2.0 mm milled cut in the left edge (part of the outline contour) |
| Left column | 0–15 | 25–74 | `J4` (y 37.9–50.6), `R3` (12.89, 54.0, vertical below `J4`) |
| IRM-05-5 body | 15.5–41.5 | 12.9–59.4 | tracks run underneath (SELV only, below y = 24) |
| Relay + driver | 42–61 | 13–44 | `K1`, `Q1`, `D2`, `R1` |
| **OpenTherm block** | 37–61 | 44–74 | `D3`–`D7` (y 47–55), `U1`+`Q2` (y 58.5), `U2` (rot 180°, y 66–68.5), `D8`,`D9`,`R5`,`R6`,`R7` (y 65–73) |
| Bottom strip | 16–36 | 58–74 | `D1`, `C1`, `C2` |

## Routing summary

| Item | Value |
|---|---|
| Signal nets routed | 17 (all of them) + 1 `GND` stitch (`Q1.2`↔`R1.2`) |
| Segments / vias | 307 / 3 |
| Total copper length | ≈ 648 mm |
| Track widths | 0.4 mm signals, 0.6 mm `+5V`/`+5V_RAW`, 1.0 mm mains |
| Vias | 0.8 mm pad / 0.4 mm drill (only 3 vias on the entire board: `+5V`, `OT_SENSE`, `GND`) |
| GND | poured on **both** layers, filled, with rule-area keepouts under 230 V, Relay Contacts, and OpenTherm Bus |
| Connectivity | **0 unconnected** |
| ERC | **0 violations** |
| Netlist vs schematic | matches pin-for-pin, all 22 nets |

Routing is generated deterministically by `hardware/kicad/scripts/route_signals.py`
(two-layer A\* maze router, 0.2 mm grid, 45° moves, vias only where a layer change beats
going around). The mains routing, placement and pours come from `build_board.py`.
Silkscreen placement is `hardware/kicad/scripts/fix_silkscreen.py`.

Full order: `build_board.py` → `route_signals.py` → `fix_silkscreen.py`.

## Mounting holes

Five M2.5 holes, each leaving at least 2.25 mm of board material to the nearest edge
(≈ one hole diameter, to stop the laminate cracking under screw torque):

| Ref | Position | Material to edge |
|---|---|---|
| `H1` | (33.2, 4.0) | 2.75 mm |
| `H2` | (4.0, 46.0) | 2.75 mm |
| `H3` | (4.0, 68.5) | 2.75 mm |
| `H4` | (8.0, 58.0) | 6.75 mm |
| `H5` | (28.0, 71.5) | 2.25 mm |

## Domain isolation & safety clearances

The board is partitioned into four electrical domains with explicit keepout rule areas (suppressing
the `GND` copper pour on both layers) and router isolation masks:

1. **230 V AC Primary (`AC_L_IN`, `AC_L`, `AC_N`)**:
   - `F1` (`(15.2, 7.8)`) and `RV1` (`(24.3, 8.5)`) sit in a clean left-to-right protection chain
     from `J1` to `PS1` with **zero layer crossovers**.
   - **Pre-fuse `L` to `N` (`AC_L_IN` ↔ `AC_N`)**: **`3.38 mm`** min track-to-pad gap (`≥ 3.0 mm` requirement).
   - **Post-fuse `L` to `N` (`AC_L` ↔ `AC_N`)**: **`3.70 mm`** min track-to-pad gap.
   - **Across Fuse (`AC_L_IN` ↔ `AC_L`)**: **`3.58 mm`**.
   - **Primary to SELV (`GND` pour / signals)**: **`6.90 mm`** min copper gap (`≥ 6.0 mm` requirement),
     plus the 2.0 mm milled isolation slot on `Edge.Cuts`.
   - **Primary to Relay Contacts (`J2`)**: **`8.07 mm`** min copper gap (`≥ 6.0 mm` requirement).
   - **Primary to OpenTherm Bus (`J3`)**: **`20.82 mm`** min copper gap.

2. **Relay Dry Contacts (`RELAY_COM`, `RELAY_NO`, `K1.4 NC`)**:
   - Treated as an isolated domain with both a router isolation band (`ISO_MM = 3.5 mm`) and a
     `GND` pour keepout zone covering `J2` and the contact half of `K1`.
   - **Contact copper to `GND` pour**: **`3.60 mm`** min gap (`B.Cu`) / **`3.78 mm`** (`F.Cu`).
   - **Contact copper to OpenTherm Bus**: **`3.32 mm`** min gap (`OT_A`/`OT_B` through the
     `K1.3`–`K1.4` corridor).
   - This is basic-insulation spacing on the PCB; the reinforced barrier is the `G5LE-1` relay itself.

3. **OpenTherm Bus (`OT_*`) vs. SELV (`+5V`, `GND`, MCU IO)**:
   - Both optocouplers (`U1` at `(43.0, 58.5, 0°)` and `U2` at `(40.62, 68.54, 180°)`) are oriented
     with their SELV pins on the left and their OpenTherm bus pins on the right.
   - A stepped rule-area keepout suppresses the `GND` pour across the entire OpenTherm analog
     section right of the `U1`/`U2` optocoupler barrier, and the router blocks SELV tracks from
     entering the OpenTherm analog region.
   - `RELAY_K` is routed directly inside the relay coil zone (`13 segments`, **`0 vias`**, ~31 mm)
     and never enters the OpenTherm diode bridge.

## Residual warning

`lib_footprint_mismatch` on `PS1`: the `IRM-05-5` module outline crosses the 2.0 mm milled
isolation slot, so those two silkscreen segments were pushed to `F.Fab`. The board is right; the
footprint no longer matches the library copy. Everything else is clean.
