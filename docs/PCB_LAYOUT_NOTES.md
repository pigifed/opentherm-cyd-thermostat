# PCB layout notes — carrier rev A (61.04 × 75 mm portrait)

Working file: `hardware/kicad/carrier_pcb.kicad_pcb`. Placement and routing are complete:
`kicad-cli pcb drc` reports **0 unconnected items** and **one warning** (see *Residual warning*).

## Board zones (final placement)

| Region | x | y | Contents |
|---|---|---|---|
| 230 V zone | 0–34.5 | 0–24 | `J1` (3.6, 6.0), `F1` (14.9, 7.8), `RV1` (23.8, 8.5), `PS1` AC pins (10.25 / 21.0 at y = 17) |
| Isolation notch | 0–24 | 21–23 | 2.0 mm milled cut in the left edge (covers both 230 V AC pins of `PS1`) |
| Left column | 0–6.5 | 25–74 | `J4` (3.8, 36.0), `R3` (3.8, 53.0, vertical below `J4`), `H2` (4.0, 68.5) |
| IRM-05-5 body | 6.5–32.5 | 12.9–59.4 | `PS1` shifted 9.0 mm left (`x = 21.0`); SELV tracks run underneath (below y = 24) |
| Bottom 5 V strip | 10–30 | 59.5–74 | `D1` (12.0, 71.83), `C1` (17.0, 63.07), `C2` (23.0, 61.82), `H3` (25.0, 71.5) |
| Relay + driver | 33.5–59.7 | 13–49.6 | `K1` (51.12, 16.07), `D2` (36.5, 38.0), `Q1` (39.0, 42.1), `R1` (35.0, 42.0, vertical) |
| **Opto barrier** | 32.6–42.4 | 56.9–70.1 | `U1` (33.65, 58.5, 0°) and `U2` (41.27, 68.54, 180°) aligned in a dedicated vertical column (`SELV` pins at `x = 33.65`, `OT` pins at `x = 41.27`, barrier at `x = 37.5`) |
| **OpenTherm block** | 42.4–60.5 | 46–74 | `D3`–`D7` (x = 43.7..58.1 at 3.6 mm pitch, y = 54.7), `Q2` (56.5, 58.5), `D8`,`D9`,`R5`,`R6`,`R7` (x = 43.7..58.1 at 3.6 mm pitch, y = 72.7) |

## Routing summary

| Item | Value |
|---|---|
| Signal nets routed | 17 (all of them) + 1 `GND` stitch (`Q1.2`↔`R1.2`) |
| Segments / vias | 284 / 4 (`+5V` ×2, `+5V_RAW`, `OT_NEG`) |
| Total copper length | ≈ 683.5 mm |
| Track widths | 0.4 mm signals, 0.6 mm `+5V`/`+5V_RAW`, 1.0 mm mains |
| Vias | 0.8 mm pad / 0.4 mm drill |
| GND | poured on **both** layers, filled, with rule-area keepouts under 230 V, Relay Contacts, and OpenTherm Bus |
| Connectivity | **0 unconnected** |
| ERC | **0 violations** |
| Netlist vs schematic | matches pin-for-pin, all 22 nets |

Routing is generated deterministically by `hardware/kicad/scripts/route_signals.py`
(two-layer A\* maze router, 0.2 mm grid, 45° moves, vias only where a layer change beats
going around). The mains routing, placement and pours come from `build_board.py` (which is
also idempotent). Silkscreen placement is `hardware/kicad/scripts/fix_silkscreen.py`.

Full order: `build_board.py` → `route_signals.py` → `fix_silkscreen.py`.

## Mounting holes (3-point tripod)

Three M2.5 holes in a wide triangle across the board (the redundant bottom-left cluster holes
were removed to allow `J4`/`R3` and `PS1` to shift 9.0 mm left):

| Ref | Position | Material to edge |
|---|---|---|
| `H1` | (33.0, 4.0) | 2.75 mm |
| `H2` | (4.0, 68.5) | 2.75 mm |
| `H3` | (25.0, 71.5) | 2.25 mm |

## Domain isolation & safety clearances

The board is partitioned into four electrical domains with explicit keepout rule areas (suppressing
the `GND` copper pour on both layers) and router isolation masks:

1. **230 V AC Primary (`AC_L_IN`, `AC_L`, `AC_N`)**:
   - `PS1` sits at `(21.0, 17.0, 270°)` so **both** of its 230 V AC pins (`AC_L` at `10.25 mm`,
     `AC_N` at `21.00 mm`) sit completely behind the `24.0 mm` milled isolation slot.
   - `F1` (`(14.9, 7.8)`) and `RV1` (`(23.8, 8.5)`) form a left-to-right protection chain from `J1`
     to `PS1` with **zero layer crossovers**.
   - **Pre-fuse `L` to `N` (`AC_L_IN` ↔ `AC_N`)**: **`3.38 mm`** min track-to-pad gap (`≥ 3.0 mm` requirement).
   - **Post-fuse `L` to `N` (`AC_L` ↔ `AC_N`)**: **`3.53 mm`** min track-to-pad gap.
   - **Across Fuse (`AC_L_IN` ↔ `AC_L`)**: **`3.08 mm`**.
   - **Primary to SELV (`GND` pour / signals)**: **`≥ 6.90 mm`** min copper gap (`≥ 6.0 mm` requirement),
     plus the 2.0 mm milled isolation slot on `Edge.Cuts`.
   - **Primary to Relay Contacts (`J2`)**: **`8.57 mm`** min copper gap (`≥ 6.0 mm` requirement).
   - **Primary to OpenTherm Bus (`J3`)**: **`21.57 mm`** min copper gap.

2. **Relay Dry Contacts (`RELAY_COM`, `RELAY_NO`, `K1.4 NC`)**:
   - Treated as an isolated domain with both a router isolation band (`ISO_MM = 3.5 mm`) and a
     `GND` pour keepout zone covering `J2` and the contact half of `K1`.
   - **Contact copper to SELV (same layer) / `GND` pour**: **`3.30 mm`** / **`≥ 3.60 mm`**.
   - **Contact copper to OpenTherm Bus**: **`4.02 mm`** min gap (`OT_A`/`OT_B` through the
     `K1.3`–`K1.4` corridor).

3. **OpenTherm Bus (`OT_*`) vs. SELV (`+5V`, `GND`, MCU IO)**:
   - Both optocouplers (`U1` at `(33.65, 58.5, 0°)` and `U2` at `(41.27, 68.54, 180°)`) are aligned
     in a dedicated vertical column between `PS1` (`x ≤ 32.5`) and the OpenTherm diode/resistor block
     (`x ≥ 42.4`), with all SELV pins at `x = 33.65` and all OpenTherm pins at `x = 41.27`.
   - The relay driver (`D2`, `Q1`, `R1`) sits in `x = 35.0..44.1` completely to the left of the
     `OT_A`/`OT_B` vertical corridor (`x = 50.9`), and a rule-area keepout suppresses the `GND` pour
     across the entire OpenTherm analog section (`x ≥ 37.5`) and the `OT_A`/`OT_B` corridor (`x ≥ 46.5`).

## Residual warning

`lib_footprint_mismatch` on `PS1`: the `IRM-05-5` module outline crosses the 2.0 mm milled
isolation slot, so those two silkscreen segments were pushed to `F.Fab`. The board is right; the
footprint no longer matches the library copy. Everything else is clean.
