# PCB generator scripts

`build_board.py` regenerates `../carrier_pcb.kicad_pcb` deterministically from the bare project
template: it places all 28 footprints, assigns the netlist, draws the 61.04 × 75 mm outline with
the isolation notch, adds the mounting holes, routes the 230 V primary and fills the GND pours.

Run it from `hardware/kicad/` **on a board file that contains no footprints** (it appends, it does
not clear). Use it as documentation of the placement, or as a way to redo the board after a
placement change — then re-route the signals in the GUI.

Requires the `pcbnew` Python bindings shipped with KiCad (tested with 10.0.8).
