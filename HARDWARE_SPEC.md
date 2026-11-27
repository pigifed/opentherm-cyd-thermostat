# Smart Thermostat Dual-Mode (Relay + OpenTherm) — Hardware & Mechanical Spec (Freenove 4.0" FNK0104S)

> **Document status — superseded draft (2026-11-27).**
> This spec was drafted with an LLM chat that had **no access to the actual datasheets or
> reference designs**, purely to give the project a starting shape. It is retained for the
> mechanical/power intent only. Where it disagrees with
> [`docs/REFERENCE_ANALYSIS.md`](docs/REFERENCE_ANALYSIS.md), **the analysis document wins**,
> and [`AGENTS.md`](AGENTS.md) holds the enforceable invariants.
> Known corrections already identified:
> - OpenTherm signal roles were inverted (§4): the **boiler** is the current source
>   (17–23 mA / 5–9 mA) and the **thermostat** modulates **voltage** (15–18 V / ≤7 V) while
>   sensing current. See analysis §3.1.
> - The `B0524S-1WR3` is **not** the OpenTherm supply (§4 note). It is a bench-emulator option
>   behind an open-by-default jumper; the boiler powers the bus. See analysis §3.1.
> - Expansion connector split (§2/§4): `P2` (UART) carries 5 V/GND, `P3` (Extended IO) carries
>   only `GPIO2`/`GPIO3`/`GPIO14`/`GPIO21` with **no** power pins, `P4` (I2C) carries 3.3 V/GND
>   plus `GPIO15`/`GPIO16`. Two 4-pin cables are therefore required, not one.

## 1. Architecture Overview
Two-board wall-mounted smart thermostat / Home Assistant mini-dashboard:
- **Front Module (Off-the-shelf)**: **Freenove ESP32-S3 CYD 4.0" (`FNK0104S`)** — 320×480 IPS (`ST7796` SPI), capacitive touch (`FT6336` I2C), ESP32-S3 (16MB Flash / 8MB Octal PSRAM), USB-C, audio (`ES8311`). Runs ESPHome + LVGL with 0% PWM standby and wake-on-touch.
- **Rear Carrier PCB (Custom KiCad, 100% Through-Hole / THT)**: Provides isolated 230V AC -> 5V DC power, dry-contact boiler Relay, and galvanically isolated OpenTherm Master interface for a Baxi condensing boiler.
- **Sensor**: External **Sensirion SHT40** I2C breakout connected to the Freenove shared I2C port (`GPIO15`/`GPIO16`) via a short 4-pin cable and mounted inside an isolated vented chamber in the 3D-printed enclosure.
- **Assembly**: Order bare 2-layer PCBs only from JLCPCB (NO SMD PCBA); user hand-solders all THT components.

## 2. Rear Carrier PCB Constraints (KiCad)
- **PCB Dimensions**: **75.0 mm (W) × 55.0 mm (H)** max (independent of the 4.0" screen size; well below 100×100 mm JLCPCB tier), 2-layer FR4, 1.6 mm.
- **100% Through-Hole (THT) Components**:
  - Optocouplers: `PC817C` in **DIP-4** package.
  - Transistors / MOSFETs: `2N7000`, `2N3904`, `2N3906` in **TO-92** package.
  - Diodes: `1N5819` (Schottky, DO-41), `1N4148` (DO-35).
  - Passives: standard 1/4W axial resistors & radial capacitors.
  - Screw Terminals (`230V_IN`, `RELAY_NO_COM`, `OT_BUS`): 3× 2-pin 5.08 mm pitch facing the rear wall cable hole.
  - Interconnect Header (`J4`): 2.54 mm header (or matching JST) carrying `5V_OUT`, `GND`, `RELAY_CTRL`, `OT_IN`, `OT_OUT` to the Freenove expansion ports.

## 3. Power & Safety Rules (CRITICAL — 230V AC DRC)
- Mains Input: 2-pin 5.08 mm screw terminal (`L`, `N`) -> T1A 250V radial slow-blow fuse -> 275VAC MOV (`07D471K`) -> **Mean Well IRM-05-5** (5V 1A, Class II isolated).
- **Clearance & Creepage**:
  - `L` to `N` (pre-fuse): >= 3.0 mm.
  - Primary (230V AC) to Secondary (SELV 5V) & Relay dry contact: **>= 6.0 mm** creepage/clearance.
  - **NO copper pours (GND/VCC)** in the 230V AC zone on both layers.
  - Add a **2.0 mm wide milled isolation slot** (`Edge.Cuts`) between the 230V AC section and the SELV section.
- **USB-C Backfeed Protection**: Place a **1N5819** Schottky diode in series on the `5V_OUT` line feeding the Freenove expansion 5V pin so USB-C flashing never back-feeds the IRM-05-5 (and vice versa).

## 4. Freenove FNK0104S Verified Pin Mapping
*(Internal Freenove fixed pins — do NOT reuse)*:
- Display (`ST7796` SPI): CLK=`GPIO12`, MOSI=`GPIO11`, DC=`GPIO46`, CS=`GPIO10`, Backlight PWM=`GPIO45` (20 kHz).
- Touch (`FT6336` I2C): SDA=`GPIO16`, SCL=`GPIO15`, INT=`GPIO17`, RST=`GPIO18`.

*(External Expansion Mapping — our thermostat connections)*:
- **I2C Expansion (`GPIO16` SDA, `GPIO15` SCL)**: **SHT40** breakout (`0x44`, no conflict with FT6336 `0x38` or ES8311 `0x18`).
- **`GPIO2`**: `RELAY_CTRL` -> 10 kΩ pull-down + `2N7000` N-MOSFET + `1N4148` flyback -> 5V relay coil (`G5LE-1`).
- **`GPIO14`**: `OT_IN` (RX from Baxi boiler via `PC817C` DIP-4 optocoupler).
- **`GPIO21`**: `OT_OUT` (TX to Baxi boiler via `PC817C` DIP-4 + `2N3904`/`2N3906` current-source driver).
- *Note: Avoid `GPIO3` (JTAG strapping pin) and `GPIO43`/`GPIO44` (UART0) unless needed.*
- **OpenTherm 24V Supply**: Isolated THT DC-DC **B0524S-1WR3** (SIP-4, optional population for future OpenTherm upgrade).

## 5. Mechanical & Enclosure Spec (SolidCraft / 3D Print)
- Target material: PETG or ASA (wall-mounted over raw wall cable hole — no 503 box).
- **Stacked 2-Piece Enclosure**:
  1. **Wall Backplate (3–4 mm)**: Fixed to wall with 2× countersunk holes for 5–6 mm wall plugs; central cable entry cutout aligned with rear PCB screw terminals; recess for foam/TPU draft seal.
  2. **Main Shell / Front Bezel**: Holds the **Freenove 4.0" (`FNK0104S`)** flush at the front (landscape 480×320) with bottom cutout for its USB-C port, and mounts the **75 × 55 mm rear carrier PCB** behind it on M2.5 standoffs/inserts. Slides/clips onto backplate + 1× M3 bottom locking screw.
- **Isolated SHT40 Chamber**: Dedicated bottom-corner pocket for the SHT40 breakout with internal thermal baffle wall and top/bottom convection vents, completely separated from the IRM-05-5 and Freenove backlight.
- **Z-Stack Verification**: Export `carrier_pcb.step` from KiCad and verify physical dimensions of the `FNK0104S` from Freenove's official repo (`references/freenove-display`) before finalizing SolidCraft dimensions.