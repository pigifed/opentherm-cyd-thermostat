# OpenTherm stage — SPICE check

`opentherm_master.cir` models the analog half of the carrier board: the input
polarity bridge, the PNP voltage shunt, both optocouplers and the current-sense
chain, with the boiler represented by a two-state current source. `check.py`
compares the results with OpenTherm v2.2 and prints PASS/FAIL.

```sh
cd hardware/kicad/sim
ngspice -b opentherm_master.cir     # writes idle.dat, mark.dat, tran.dat
python3 check.py
```

## Why not KiCad's own simulator

KiCad's simulator lives in the GUI and drives the netlist through `Sim.*` symbol
fields. This schematic has none — `kicad-cli sch export netlist --format spice`
comes back with `D5 __D5`, i.e. the diodes and transistors as unconnected stubs —
and `kicad-cli sch` has no `simulate` subcommand, so it cannot be run headless.
The deck therefore takes its **connectivity and values from the schematic**
(`kicad-cli sch export netlist --format kicadxml`, tabulated in
[`docs/REFERENCE_ANALYSIS.md`](../../../docs/REFERENCE_ANALYSIS.md) §5.2) and adds
generic models on top. It is a check of the design values, not a simulation of the
KiCad file.

## What is checked, and what is not

| Modelled | Not modelled |
|---|---|
| D3–D6 polarity bridge, Q2 shunt, R5/R6/R7, D7/D8/D9 zeners | IRM-05-5 (a switching module) |
| U1/U2 as LED + sense resistor + NPN at CTR ≈ 1 (low end of PC817C) | Q1/K1 relay driver (a trivial MOSFET switch) |
| Boiler: current source, 5–9 mA (Ilow) and 17–23 mA (Ihigh) | Cable capacitance, boiler compliance limit, temperature |

## Results

Boiler current swept 2–25 mA in both keying states, `OT_OUT` HIGH = shunt on:

| Quantity | Spec (OT v2.2) | Simulated |
|---|---|---|
| Vlow, shunt on, Ilow 5–9 mA | ≤ 7 V | **6.54–6.63 V** |
| Vlow, worst case (any current up to 23 mA) | ≤ 7 V | **6.80 V** |
| Vhigh, shunt released, Ihigh 17–23 mA | 15–18 V | **17.32–17.38 V** |
| RX threshold (U2 LED at 1 mA) | 11.5–14.5 mA (nom. 13) | **13.8 mA** |
| RX output at Ihigh 20 mA | must read current-high | U2 LED **4.8 mA** → `OT_IN` LOW ✔ |
| RX output at Ilow 5–9 mA | must read current-low | U2 LED **< 1 µA** → `OT_IN` HIGH ✔ |
| Keying, 1 kHz square wave | settling ≪ 1 ms bit | Vlow/Vhigh **6.76 / 17.35 V**, edges **0.7 / 0.8 µs** |

The inversion of `OT_OUT` is visible in the numbers: driving the pin HIGH
(3.3 V) turns the shunt on and the bus drops to 6.6 V; LOW releases it and the
15 V zener sets 17.3 V. `OT_IN` is likewise inverted, as the firmware expects.

## Margins worth knowing

1. **Vhigh sits at 17.35 V against an 18 V ceiling.** The level is
   Vz(15 V) + Veb(Q2) + I·R5, so it tracks the zener's tolerance: a +5 % part
   (15.75 V) lands at ≈ 18.1 V, out of spec. Use a **1 %** 15 V zener (e.g.
   BZX55B15) and verify on the bench.
2. **Vlow sits at 6.6 V against a 7 V ceiling**, set by D8 (4.3 V) + Veb +
   the two bridge drops. Hot 1N4148s (0.9 V each) push it to ≈ 7 V. If the
   measured Vlow is marginal, a 3.9 V zener at D8 buys ~0.4 V — but check the
   RX end first, because D8 also limits how hard Q2 turns on.
3. The threshold is set by R7 (100 Ω) and the LED's forward voltage, as
   intended: 13.8 mA with the LED voltage this model gives (≈ 1.2 V at 1 mA).
   That is inside the window but on the high side; PC817 spread moves it ±1 mA.
4. These are simplified models (±10–15 %). They are good enough to catch a
   wrong value or a reversed zener, not to certify the board — the bench
   procedure in `docs/REFERENCE_ANALYSIS.md` §4 still applies.

Two real errors were found and fixed *while writing this deck*, which is the
point of keeping it: every zener was drawn with the KiCad pin-1-cathode
convention but entered into SPICE anode-first (D7 conducting as a forward
diode), and the RX opto's LED was returned to logic GND instead of `OT_NEG`,
destroying the isolation in the model.
