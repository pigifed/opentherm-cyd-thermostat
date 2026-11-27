# PCB layout notes — carrier rev A (61.04 × 75 mm portrait)

Working file: `hardware/kicad/carrier_pcb.kicad_pcb`. Placement and routing are complete:
`kicad-cli pcb drc` reports **0 unconnected items** and **one warning** (see *Residual warning*).

## Board zones (final placement)

| Region | x | y | Contents |
|---|---|---|---|
| 230 V zone | 0–36 | 0–23 | `J1`, `F1`, `RV1`, `PS1` AC pins (19.25 / 30.0 at y = 17) |
| Isolation notch | 0–24 | 21–23 | 2.0 mm milled cut in the left edge (part of the outline contour) |
| Left column | 0–15 | 20–55 | `R3` (y 30), `J4` (y 37.9–50.6) |
| IRM-05-5 body | 15.5–41.5 | 12.9–59.4 | tracks run underneath (SELV only) |
| Relay + driver | 42–61 | 13–45 | `K1`, `Q1`, `D2`, `R1` |
| **OpenTherm block** | 42–61 | 46–74 | `D3`–`D7` (y 47–55), `U1`+`Q2` (y 58), `D8`,`D9`,`R5`,`R6`,`R7` (y 65–73) |
| Bottom strip | 16–42 | 58–74 | `D1`, `C1`, `C2`, `U2` |

## Routing summary

| Item | Value |
|---|---|
| Signal nets routed | 17 (all of them) |
| Segments / vias | 374 / 5 |
| Total copper length | ≈ 769 mm |
| Layers | F.Cu 471 mm, B.Cu 298 mm |
| Track widths | 0.4 mm signals, 0.6 mm `+5V`/`+5V_RAW`, 1.0 mm mains |
| Vias | 0.8 mm pad / 0.4 mm drill |
| GND | poured on **both** layers, filled |
| 230 V zone | rule area, no pour, and the router hard-blocks it for every SELV net |
| Connectivity | **0 unconnected** |
| ERC | **0 violations** |
| Netlist vs schematic | matches pin-for-pin, all 22 nets |

Routing is generated deterministically by `hardware/kicad/scripts/route_signals.py`
(two-layer A\* maze router, 0.2 mm grid, 45° moves, vias only where a layer change beats
going around). The mains routing, placement and pours come from `build_board.py`.
Silkscreen placement is `hardware/kicad/scripts/fix_silkscreen.py`.

Full order: `build_board.py` → `route_signals.py` → `fix_silkscreen.py`.

## Mounting holes

Five M2.5 holes, each now leaving at least 2.25 mm of board material to the nearest edge
(≈ one hole diameter, the usual rule to stop the laminate cracking under screw torque):

| Ref | Position | Material to edge |
|---|---|---|
| `H1` | (28.0, 4.0) | 2.75 mm |
| `H2` | (4.0, 46.0) | 2.75 mm |
| `H3` | (4.0, 68.5) | 2.75 mm |
| `H4` | (8.0, 58.0) | 6.75 mm |
| `H5` | (28.0, 71.5) | 2.25 mm |

## Relay dry-contact isolation

`K1`'s contact terminals (`COM` = pad 1, `NO` = pad 3, `NC` = pad 4) are treated as a separate
isolation domain, because a boiler thermostat input may be mains-referenced. Pad 4 is unconnected
on the board but is internally bonded to `COM` while the relay is released, so it is included.

`route_signals.py` keeps a **3.5 mm** band around that copper (`ISO_NETS` / `ISO_MM`):

| Measurement | Result |
|---|---|
| closest SELV copper to a contact **pad** | **3.2 mm** (`+5V` to `NO`) |
| closest SELV copper to a contact **track** | **5.0 mm** (`+5V` to `RELAY_COM`) |

This is basic-insulation spacing, not reinforced: the geometry between `K1.3` and `K1.4` is only
6.0 mm, so a wider band closes the corridor the OT bus has to use and the router fails at
`ISO_MM = 4.0`. The reinforced barrier is the relay itself (contact-to-coil inside the G5LE-1).
If the boiler's thermostat input is confirmed to be 230 V, treat this as a review item — moving
`J3` off the top edge or `K1` would be needed for a true 6 mm contact-to-SELV gap.

## Residual warning

`lib_footprint_mismatch` on `PS1`: the `IRM-05-5` module outline crosses the 2.0 mm milled
isolation slot, so those two silkscreen segments were pushed to `F.Fab`. The board is right; the
footprint no longer matches the library copy. Everything else is clean.

## Routing facts worth keeping

- All OT pads are **through-hole**, so a net may change layer at a pad — no via needed at a
  diode/resistor/opto pin.
- `J4`'s pads occupy x 12.04–13.74 on **both** layers; only x ≈ 11 and x ≈ 14.2–15.6 are free.
- `+5V` uses 5 vias to get from `K1.2` round to `D1`/`C2`/`J4.1`; it shares the mid-board
  corridor with `RELAY_K` on the opposite layer.
- `OT_A`/`OT_B` run from `J3` down the right edge, then squeeze through the **3.5 mm corridor
  between `K1.3` and `K1.4`** — that corridor is the tightest feature on the board.
- The board is asymmetric on purpose: the 230 V side is copper-free, the SELV side carries the
  pours.
