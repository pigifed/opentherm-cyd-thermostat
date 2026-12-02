# AGENTS.md — Dual-Mode Smart Thermostat (Dry-Contact Relay + OpenTherm Master)

This file defines the architectural invariants, hardware constraints, safety rules, and verification commands for the **Dual-Mode Smart Thermostat** project. Always read [`HARDWARE_SPEC.md`](HARDWARE_SPEC.md), [`BOM.csv`](BOM.csv), and [`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md) before modifying schematics, PCB layouts, firmware, or mechanical CAD models.

---

## 1. Two-Board Hardware Architecture

The thermostat consists of two distinct modules housed in a custom 3D-printed wall-mounted PETG/ASA enclosure (`mechanical/solidcraft/`):
   - **Enclosure (rev B, built)**: two printed parts — `FrontShell` (bezel, four walls, SHT40 chamber baffle, vents) and `BackPanel` (wall plate, carrier-PCB standoffs, case-screw pads) — **`78.0 × 117.61 × 45.7 mm`**, 0.2 mm part line, joined by 4 side M3 screws. **No openings in the top wall**: the 230 V / relay / OpenTherm wires enter through a 28 × 7.4 mm slot in the wall plate (y 106.8…114.2) and bend into the terminal blocks, which is why the carrier sits 8 mm below the display top (9.3 mm of headroom). Carrier coordinates are **mirrored** (`x = 30.52 − X_pcb`, `y = 114.91 − Y_pcb − 8`) because the component side faces the wall. Parameters, fit table, wiring order, print orientation, known limits: [`docs/ENCLOSURE.md`](docs/ENCLOSURE.md). Source: `mechanical/solidcraft/thermostat_enclosure.sc`; full assembly `mechanical/thermostat_assembly.step` (`mechanical/tools/`).

1. **Front Display & MCU Module (Off-the-shelf)**:
   - **Freenove ESP32-S3 CYD 4.0" (`FNK0104S` / `ES3C40P`)** — 320×480 IPS TFT (`ST7796S` 4-line SPI), capacitive touch (`FT6336U` I2C `0x38`), ESP32-S3R8 (16MB Flash / 8MB Octal PSRAM), audio codec (`ES8311` I2C `0x18`), USB-C.
   - Runs **ESPHome + LVGL** (`firmware/esphome/`) with 20 kHz PWM backlight (`GPIO45`), 0% PWM standby, and wake-on-touch via `FT6336U` interrupt (`GPIO17`).
   - Connects to the rear carrier PCB via its on-board **1.25 mm pitch 4-pin Molex PicoBlade / JST sockets**:
     - `P2` (`UART` 4P 1.25 mm): `5V` (Pin 1) and `GND` (Pin 2) power input.
     - `P3` (`Extended IO` 4P 1.25 mm): `GPIO2` (`RELAY_CTRL`), `GPIO14` (`OT_IN`), `GPIO21` (`OT_OUT`). *(Never use `GPIO3` — JTAG strapping pin).*
     - `P4` (`I2C` 4P 1.25 mm): `3.3V`, `GND`, `GPIO15` (`SCL`), `GPIO16` (`SDA`) feeding the external **Sensirion SHT40** breakout (`0x44`) mounted in an isolated, vented thermal chamber of the enclosure.

2. **Rear Carrier PCB (Custom KiCad Design, `hardware/kicad/`)**:
   - **Dimensions**: **`61.04 mm (W) × 75.00 mm (H)` portrait** (width matches the `FNK0104S` display module; leaves a 37 mm chamber below for the SHT40), 2-layer FR4, 1.6 mm thickness.
   - Provides:
     - Isolated 230V AC -> 5V DC power supply (**Mean Well `IRM-05-5`**).
     - Dry-contact SPDT/SPST-NO boiler relay (**Omron/Aratas `G5LE-1-DC5`**).
     - Galvanically isolated **OpenTherm Master** interface for a Baxi condensing boiler (`B0524S-1WR3` is not fitted in rev A; bench testing uses an external 24 V supply).

---

## 2. Strict 100% Through-Hole (THT) Constraint for Rear Carrier PCB

- **ZERO SMD COMPONENTS**: The rear carrier PCB (`hardware/kicad/`) must use **100% Through-Hole (THT)** footprints exclusively.
- **Manufacturing & Assembly Model**: We order **bare PCBs only** from JLCPCB (no SMD PCBA, no stencil). All components listed in [`BOM.csv`](BOM.csv) are hand-soldered by the user:
  - Optocouplers: `PC817C` in **DIP-4** package.
  - Transistors / MOSFETs: `2N7000`, `2N3904`, `2N3906` in **TO-92** package. KiCad symbols are
    **E-B-C** (pin 1 = E) and match `TO-92_Inline` at 1.27 mm pitch — never substitute a
    `BC547`/`BC557` (C-B-E). The `2N3904` is intentionally unused (the validated OpenTherm master
    stage has no NPN); it stays a spare.
  - Diodes & Zeners: `1N5819` (DO-41), `1N4148` (DO-35), Zener diodes (`4.3V`, `4.7V`, `15V` in DO-35 / DO-41).
  - Passives: 1/4W axial THT resistors and radial THT capacitors.
  - Power & Relay Modules: `IRM-05-5` (THT), `B0524S-1WR3` (SIP-4 THT), `G5LE-1-DC5` (THT), radial T1A fuse (`F1`), radial 275VAC MOV (`07D471K`, `RV1`).
  - Connectors: 3× 2-pin 5.08 mm screw terminals (`J1` `230V_IN`, `J2` `RELAY_NO_COM`, `J3` `OT_BUS`) facing the rear wall cable hole, plus 2.54 mm THT pin header(s) (`J4`) for the 1.25 mm-to-2.54 mm adapter cables to the `FNK0104S`.

---

## 3. NON-NEGOTIABLE 230V AC Safety & Protection Rules

Every schematic and PCB layout change in `hardware/kicad/` must enforce these rules without exception:

1. **Primary Protection Chain**:
   - `230V_IN` (`L`, `N`) must pass through a **T1A 250V slow-blow radial fuse (`F1`)** on `L`, followed by a **275V AC MOV (`07D471K`, `RV1`)** across fused `L` and `N`, before reaching the **Mean Well `IRM-05-5` (`PS1`)**.
2. **Clearance & Creepage**:
   - **`L` to `N` (pre-fuse)**: **>= 3.0 mm** clearance.
   - **Primary (230V AC) to Secondary (SELV 5V/GND & OpenTherm)**: **>= 6.0 mm** clearance and creepage.
   - **Primary (230V AC) to Relay Dry Contacts (`RELAY_NO_COM`)**: **>= 6.0 mm** clearance and creepage (ensuring reinforced isolation for dry-contact boiler switching).
3. **Milled Isolation Slot**:
   - Place a **2.0 mm wide milled isolation slot** on the `Edge.Cuts` layer between the 230V AC primary section and the SELV secondary section.
4. **No Copper Pours in 230V AC Zone**:
   - **Strictly NO copper pours (`GND`, `5V`, or any polygon fill)** on either `F.Cu` or `B.Cu` inside or within 6.0 mm of the 230V AC primary zone.
5. **USB-C Backfeed Protection**:
   - Place a **`1N5819` Schottky diode (`D1`, DO-41)** in series on the `5V_OUT` rail feeding the `FNK0104S` so plugging in USB-C for flashing never back-feeds the `IRM-05-5` output.

---

## 4. OpenTherm Analog Stage Workflow Rule

- **NEVER invent or improvise the OpenTherm analog stage from scratch.**
- Always use the validated 100% THT OpenTherm Master circuit topology copied from
  `references/ot-thing/PCB/OTThing.xml` (input `4× 1N4148` polarity bridge, `2N3906` PNP
  **voltage shunt** TX stage driven through a `PC817C` DIP-4, Zener references `15 V` / `4.3 V` /
  `4.7 V`, and a `PC817C` DIP-4 **current-threshold** RX stage), as tabulated in
  [`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md) §3.2. Copy values, do not re-derive them.
- **Signal roles (OpenTherm v2.2):** the boiler is the **current** source (TX: `Ihigh` 17–23 mA,
  `Ilow` 5–9 mA); the thermostat is the **voltage** modulator (TX: `Vhigh` 15–18 V, idle `Vlow` ≤ 7 V)
  and senses current at ≈ 13 mA. **No 24 V rail exists in the boiler path** — the `B0524S-1WR3` is not fitted
  in rev A; the bench test uses an external isolated 24 V supply.
- **Firmware polarity:** `OT_OUT` (`GPIO21`) is **inverting** (HIGH = shunt on = line idle `Vlow`);
  hold it HIGH whenever not transmitting. `OT_IN` (`GPIO14`) is **also inverting** in this build:
  the RX optocoupler is wired open-collector (emitter→`GND`, collector→`GPIO14`), so the pin needs
  the ESP32-S3 **internal pull-up** and reads **LOW** when the boiler is in `Ihigh`. This deviates
  from the reference (which needs a 3.3 V rail) and is deliberate — see analysis §3.2 B.
- Treat `references/` as a **read-only** reference library.

---

## 5. Automated Verification Commands

Before considering any KiCad schematic or PCB task complete, run the following headless verification commands and resolve all errors:

```bash
# 1. Schematic Electrical Rules Check (ERC)
kicad-cli sch erc --exit-code-violations hardware/kicad/carrier_pcb.kicad_sch

# 2. PCB Design Rules Check (DRC) — verifies >= 6.0 mm HV clearances & track constraints
kicad-cli pcb drc --exit-code-violations hardware/kicad/carrier_pcb.kicad_pcb

# 3. Export 3D STEP model of the rear carrier PCB for SolidCraft Z-stack & enclosure fit verification
kicad-cli pcb export step --subst-models -o mechanical/solidcraft/carrier_pcb.step hardware/kicad/carrier_pcb.kicad_pcb
```

```bash
# 4. OpenTherm analog stage against the v2.2 limits (ngspice; see hardware/kicad/sim/README.md)
cd hardware/kicad/sim && ngspice -b opentherm_master.cir >/dev/null && python3 check.py
```

## 6. Repository & Commit Conventions

- Public remote: `origin` → `github.com/pigifed/opentherm-cyd-thermostat`, branch `main`.
- Commits are authored and committed by the maintainer
  (`Pierluigi Federici <pigifed@gmail.com>`).
- Never use `@users.noreply.github.com` addresses for agent attribution: GitHub resolves
  the local part to a real account and lists that person as a contributor. The only
  permitted agent trailer is `Co-authored-by: Hoid <hoid@opencode.dev>` (unlinked).
- History rewrites on the published branch are pushed with `git push --force-with-lease`;
  never force-push a branch others may have based work on.
