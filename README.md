# Dual-Mode Smart Thermostat — Dry-Contact Relay + OpenTherm Master

A wall-mounted smart thermostat that can drive a boiler **either** through a clean dry
contact **or** as a full **OpenTherm v2.2 master** — built from an off-the-shelf ESP32-S3
display module and a custom, **100 % through-hole** carrier PCB.

The display half is a [Freenove ESP32-S3 CYD 4.0" (`FNK0104S`)](https://github.com/Freenove/Freenove_ESP32_S3_Display)
running ESPHome + LVGL. The rear half is a hand-solderable KiCad board that takes 230 V AC in,
produces an isolated 5 V rail, switches the boiler relay, and talks OpenTherm over a
galvanically isolated interface. Both live in a two-part 3D-printed PETG/ASA case with a
vented, thermally baffled chamber for the room sensor.

<p align="center">
  <img src="docs/images/carrier_pcb_layout.png" width="420" alt="Rear carrier PCB layout (F.Cu red, B.Cu blue)">
</p>

## Status

| Part | State |
|---|---|
| Rear carrier PCB (rev A) | Routed, ERC 0 violations, DRC 0 unconnected items, 1 warning (see [`docs/PCB_LAYOUT_NOTES.md`](docs/PCB_LAYOUT_NOTES.md)) |
| Enclosure (rev B) | Printed and built; parametric SolidCraft source + assembly STEP builder |
| BOM | Complete, all parts purchasable ([`BOM.csv`](BOM.csv)) |
| Firmware (ESPHome + LVGL) | **Not yet in this repository** — `firmware/esphome/` is reserved for it |
| Bench validation of the OpenTherm stage | Checklist written, not yet recorded ([`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md) §4) |

> This is a working prototype, not a certified product. See [Safety](#safety--legal).

## Architecture

```
  230 V AC (J1) ──► F1 T1A ──► RV1 275 VAC MOV ──► PS1 IRM-05-5 ──► +5 V
                                                                     │
                                                  D1 1N5819 ◄────────┘
                                                       │
                                                       └──► J4 5V_OUT ──► FNK0104S

  dry contact (J2) ◄── K1 G5LE-1-DC5 ◄── Q1 2N7000 ◄── RELAY_CTRL (GPIO2)

  OT bus (J3) ◄──► 4×1N4148 bridge ──► PC817C RX (current threshold) ──► OT_IN  (GPIO14)
                                       PC817C TX ──► 2N3906 shunt  ◄──── OT_OUT (GPIO21)
```

61.04 × 75.00 mm, 2-layer, 100 % through-hole.

* **Power** — `IRM-05-5` (85–264 VAC → 5 V / 1 A, Class II) behind a T1A slow-blow fuse and a
  275 VAC MOV. A `1N5819` in series on `5V_OUT` prevents USB-C flashing from back-feeding the
  converter.
* **Relay** — `G5LE-1-DC5` SPDT 10 A dry contact, driven through a `2N7000` with a `1N4148`
  flyback diode and a 10 kΩ pull-down, so the coil is off while the ESP32 boots.
* **OpenTherm master** — the validated `OT-Thing v2` THT topology, used verbatim: polarity
  bridge on the bus, PNP voltage shunt for TX, optocoupler current-threshold sensing for RX.
  The boiler is the current source; the thermostat modulates voltage and senses current.
* **Isolation** — 2.0 mm milled slot between the mains section and SELV, ≥ 6.0 mm
  clearance/creepage primary↔secondary and primary↔relay contacts, and **no copper pours**
  inside the 230 V zone.

### Wiring to the display module

| Freenove socket | Signal | Use |
|---|---|---|
| `P2` (UART, 1.25 mm 4P) | `5V`, `GND` | Power into the display (pins 3–4 unused) |
| `P3` (Extended IO) | `GPIO2` | `RELAY_CTRL` |
| `P3` | `GPIO14` | `OT_IN` — open-collector RX, needs the ESP32-S3 internal pull-up, reads **LOW** on boiler `Ihigh` |
| `P3` | `GPIO21` | `OT_OUT` — **inverting**: HIGH = shunt on = bus idle. Hold HIGH when not transmitting |
| `P4` (I2C) | `GPIO15`/`GPIO16` | External `SHT40`/`SHT41` room sensor at `0x44` |

`GPIO3` on `P3` is deliberately left unconnected (JTAG strapping pin).

## Schematic

<p align="center">
  <img src="docs/images/carrier_schematic.png" width="900" alt="Rear carrier PCB schematic (rev A)">
</p>

Full-resolution schematic: [`hardware/kicad/carrier_pcb.kicad_sch`](hardware/kicad/carrier_pcb.kicad_sch).

## Repository layout

```
hardware/kicad/          KiCad 10 project: schematic, PCB, project-local symbol lib
  scripts/               deterministic board generator (placement, A* router, silkscreen)
mechanical/solidcraft/   parametric enclosure source (thermostat_enclosure.sc)
mechanical/tools/        STEP assembly builder (enclosure + PCBs + component bodies)
docs/                    enclosure dimensions, PCB layout notes, reference analysis
docs/datasheets/         Freenove ES3C40P specification and mechanical drawing
BOM.csv                  bill of materials with prices and supplier links
AGENTS.md                enforceable project invariants (safety rules, conventions)
HARDWARE_SPEC.md         early spec draft — superseded by docs/REFERENCE_ANALYSIS.md
```

## Build

### PCB

Requires **KiCad 10** (tested with 10.0.8). The board is generated reproducibly from scripts:

```sh
cd hardware/kicad
python3 scripts/build_board.py       # placement, outline, mains routing, pours
python3 scripts/route_signals.py     # the 17 SELV nets (A* maze router)
python3 scripts/fix_silkscreen.py    # reference designators, slot-safe silkscreen
kicad-cli pcb drc --exit-code-violations carrier_pcb.kicad_pcb
```

The Python scripts need the `pcbnew` bindings shipped with KiCad. Order a **bare 2-layer
PCB** (no assembly service) — every part is hand-soldered.

### Verification

```sh
kicad-cli sch erc --exit-code-violations hardware/kicad/carrier_pcb.kicad_sch
kicad-cli pcb drc --exit-code-violations hardware/kicad/carrier_pcb.kicad_pcb
kicad-cli pcb export step --subst-models \
  -o mechanical/solidcraft/carrier_pcb.step hardware/kicad/carrier_pcb.kicad_pcb
```

### Enclosure

The case is defined parametrically in
[`mechanical/solidcraft/thermostat_enclosure.sc`](mechanical/solidcraft/thermostat_enclosure.sc)
— two parts, **78.0 × 117.61 × 45.7 mm**, 0.2 mm part line, four M3 side screws, 230 V and
bus wiring entering through a rear wall-plate slot. Dimensions, fit table, print orientation
and known limits are in [`docs/ENCLOSURE.md`](docs/ENCLOSURE.md).

Generated artefacts (`.step`, `.stl`, `.3mf`, `.gcode`) are intentionally **not** committed —
regenerate them from the sources:

```sh
python3 mechanical/tools/pcb_parts.py hardware/kicad/carrier_pcb.kicad_pcb \
        mechanical/assembly_parts.json          # component envelopes (needs pcbnew)
freecadcmd mechanical/tools/build_assembly.py   # → mechanical/thermostat_assembly.step
```

The `.stl`/`.step` exports of the case itself come from SolidCraft CLI; see
[`docs/ENCLOSURE.md`](docs/ENCLOSURE.md) §10–11.

## Bill of materials

[`BOM.csv`](BOM.csv) — about **€50.75** for one unit, split into two ready-made modules (the
ESP32-S3 display and the SHT40 breakout) and a set of hand-soldered THT parts. There are no
SMD components anywhere on the carrier board.

## Documentation

| Document | Contents |
|---|---|
| [`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md) | Verified pinouts, ESPHome blocks, the OpenTherm master netlist and polarity invariants, bench test checklist |
| [`docs/PCB_LAYOUT_NOTES.md`](docs/PCB_LAYOUT_NOTES.md) | Final board zoning, routing statistics, mounting-hole geometry |
| [`docs/ENCLOSURE.md`](docs/ENCLOSURE.md) | Full mechanical drawing, carrier-to-case coordinate mapping, cabling, ventilation |
| [`AGENTS.md`](AGENTS.md) | Non-negotiable safety/design invariants for anyone editing the design |

## Prior art

This design stands on openly published work. The OpenTherm analogue stage is copied — not
re-derived — from the **OT-Thing v2** hardware; the ESP32-S3 display configuration follows
the **Freenove** reference material and community ESPHome projects (including the
**HomeMaster** and **thrm-one** designs). Those upstream repositories are cloned locally for
reference only and are **not** part of this repository; their own licenses continue to apply
to them.

## License

Dual-licensed so that both the hardware and any software added later are covered:

| Scope | License |
|---|---|
| Hardware design — `hardware/`, `mechanical/`, `docs/`, `BOM.csv`, `HARDWARE_SPEC.md` | **CERN-OHL-P v2** (permissive) — [`LICENSE-hardware`](LICENSE-hardware) |
| Software — generator scripts, tools and any future firmware | **MIT** — [`LICENSE`](LICENSE) |

In short: you may build, modify, sell and redistribute this design; keep the copyright and
license notices, and note that modified hardware/software is provided without warranty.

## Safety & legal

> **This design switches mains voltage (230 V AC) and connects to a boiler.**
>
> * Mains wiring is lethal. Work on it only if you are competent to do so, and only with the
>   circuit isolated and verified dead.
> * The board has not been certified for safety, EMC or building-code compliance and has not
>   been type-tested. If it is installed permanently, have the installation inspected by a
>   qualified electrician and check it against your local regulations.
> * The OpenTherm interface is an untested-on-real-hardware prototype: bench-test it against a
>   current-limited supply **before** connecting a boiler (see the checklist in
>   [`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md) §4).
> * The relay contact is intended for SELV/low-voltage boiler control inputs. Do not use it to
>   switch mains loads.
>
> The authors accept no liability for damage, injury or boiler faults resulting from use of
> this design. It is provided **as is**, without warranty of any kind.
