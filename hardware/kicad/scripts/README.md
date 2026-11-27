# PCB generator scripts

The board is produced deterministically by three scripts, run from `hardware/kicad/`:

```sh
python3 scripts/build_board.py       # placement, outline, mains, pours
python3 scripts/route_signals.py     # the 17 SELV nets (A* maze router)
python3 scripts/fix_silkscreen.py    # reference designators, slot-safe silk
kicad-cli pcb drc carrier_pcb.kicad_pcb
```

`build_board.py` regenerates the board from the bare project template: it places all 28
footprints, assigns the netlist, draws the 61.04 × 75 mm outline with the isolation notch, adds
the mounting holes, routes the 230 V primary and fills the GND pours. Run it **on a board file
that contains no footprints** (it appends, it does not clear).

`route_signals.py` is a two-layer A* maze router (0.2 mm grid, 45° moves, vias only when a layer
change is cheaper than going around). It is idempotent: it removes any existing tracks on the
nets it owns before routing them, so it can be re-run on an already-routed board. It enforces the
0.2 mm netclass clearance, the 0.5 mm board-edge clearance, the 230 V keepout, and the 3.5 mm
relay dry-contact isolation band.

`fix_silkscreen.py` puts every reference designator on its own body, moves the connector
references inside the board, and pushes the converter outline off the milled isolation slot onto
`F.Fab`.

Requires the `pcbnew` Python bindings shipped with KiCad (tested with 10.0.8).
