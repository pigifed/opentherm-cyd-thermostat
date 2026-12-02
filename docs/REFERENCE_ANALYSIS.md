# Reference Repositories & Hardware Technical Analysis (`docs/REFERENCE_ANALYSIS.md`)

This document synthesizes verified electrical, firmware, and mechanical specifications extracted from the six cloned reference repositories in `references/` and the official OEM documentation for the **Freenove ESP32-S3 CYD 4.0" (`FNK0104S` / `ES3C40P`)**.

---

## 1. Freenove ESP32-S3 CYD 4.0" (`FNK0104S`) — Schematic, Connectors & Mechanical Dimensions

**Sources**:
- `references/freenove-display/Schematic/4.0inch_ESP32-S3_Display_Schematic.pdf`
- `references/freenove-display/Picture/FNK0104S_Bottom.png` & `FNK0104S_Top.png`
- `references/freenove-display/Datasheet/ES3C28P_ES2N28P_Specification_V1.0.pdf` (and OEM `ES3C40P_Specification_V1.0.pdf`)

### 1.1 Expansion Headers & Exact Pinout

The rear of the `FNK0104S` features **Molex PicoBlade 1.25 mm pitch** (often referred to as `MX1.25mm` or `JST-GH 1.25mm` compatible in Chinese documentation) SMD right-angle receptacles:

#### A. `P2` — `UART` (4-Pin 1.25 mm Pitch Socket — **PRIMARY 5V POWER & GND ENTRY**)
- **Location**: Bottom edge (in landscape orientation, near the `BAT` connector and MicroSD slot).
- **Silkscreen Labels** (left-to-right viewing the back of the PCB): `5V` | `GND` | `TXD` | `RXD`
- **Schematic Pin Mapping**:
  - **Pin 1 (`5V` / `VBUS`)**: Connected directly to the internal `+5V` / `VBUS` rail before the `U3` (`ME6217C33M5G`) 3.3V LDO. Note that in the schematic, `Q5` (`SL2305` P-MOSFET) switches `VBUS` to `P2` Pin 1 with gate tied to `GND` via `R40` (10 kΩ), allowing bidirectional 5V power flow.
  - **Pin 2 (`GND`)**: System Ground.
  - **Pin 3 (`TXD` / `TXD0`)**: Connected via `R39` (100 Ω) to `U0TXD` (`GPIO43`).
  - **Pin 4 (`RXD` / `RXD0`)**: Connected via `R38` (100 Ω) to `U0RXD` (`GPIO44`).
- **Thermostat Usage**: We use **Pin 1 (`5V`)** and **Pin 2 (`GND`)** on `P2` to power the `FNK0104S` from the rear carrier PCB's `5V_OUT` rail (protected by the series `1N5819` Schottky diode). Pins 3 & 4 (`TXD`/`RXD`) are left unconnected.

#### B. `P3` — `Extended IO` (4-Pin 1.25 mm Pitch Socket — **THERMOSTAT CONTROL SIGNALS**)
- **Location**: Top-right edge (in landscape orientation).
- **Silkscreen Labels** (left-to-right viewing the back of the PCB): `IO21` | `IO14` | `IO3` | `IO2`
- **Schematic Pin Mapping**:
  - **Pin 1 (`IO2`)**: Direct to `ESP32-S3` `GPIO2` (Pin 7). Used as **`RELAY_CTRL`**.
  - **Pin 2 (`IO3`)**: Direct to `ESP32-S3` `GPIO3` (Pin 8). **DO NOT USE** (`GPIO3` is an ESP32-S3 JTAG strapping pin).
  - **Pin 3 (`IO14`)**: Direct to `ESP32-S3` `GPIO14` (Pin 19). Used as **`OT_IN`** (OpenTherm RX from boiler).
  - **Pin 4 (`IO21`)**: Direct to `ESP32-S3` `GPIO21` (Pin 27). Used as **`OT_OUT`** (OpenTherm TX to boiler).
- **Important Observation**: `P3` has **NO `GND` or `VCC` pin** — it carries only the 4 raw GPIOs (`IO2`, `IO3`, `IO14`, `IO21`). Power and ground must enter via `P2` (`UART`).

#### C. `P4` — `I2C` (4-Pin 1.25 mm Pitch Socket — **EXTERNAL SHT40 SENSOR**)
- **Location**: Top-middle edge (between `SPEAKER` and `Extended IO`).
- **Silkscreen Labels** (left-to-right viewing the back of the PCB): `IO16(SDA)` | `IO15(SCL)` | `GND` | `3.3V`
- **Schematic Pin Mapping**:
  - **Pin 1 (`VCC3V3` / `3.3V`)**: 3.3V output from `U3` (`ME6217C33M5G`).
  - **Pin 2 (`GND`)**: System Ground.
  - **Pin 3 (`IIC_SCL` / `IO15(SCL)`)**: Connected to `ESP32-S3` `GPIO15` (Pin 18), shared with `FT6336U` touch (`CTP_SCL`) and `ES8311` audio codec (`AU_SCL`), pulled up to `3.3V` on-board via `R30` (10 kΩ).
  - **Pin 4 (`IIC_SDA` / `IO16(SDA)`)**: Connected to `ESP32-S3` `GPIO16` (Pin 17), shared with `FT6336U` touch (`CTP_SDA`) and `ES8311` audio codec (`AU_SDA`), pulled up to `3.3V` on-board via `R29` (10 kΩ).
- **Thermostat Usage**: Connects directly to the **Sensirion SHT40** breakout (`0x44`) via a 4-pin 1.25 mm to 2.54 mm cable. No I2C address conflict exists (`FT6336U` = `0x38`, `ES8311` = `0x18`, `SHT40` = `0x44`).

#### D. Other On-Board Connectors & Peripherals (Reference Only)
- `JP1` (`BAT`): 2-pin 1.25 mm battery socket (`BAT+`, `GND`) with `TP4054` charger (`U2`) and `GPIO9` ADC voltage divider (`R14`=100k, `R15`=100k).
- `JP3` (`SPEAKER`): 2-pin 1.25 mm speaker output (`SP+`, `SP-`) driven by `SC8002B` (`U6`), enabled via `AUDIO_EN` (`GPIO1`, active LOW).
- `LED2` (`RGB_LED`): `WS2812B-V5` RGB LED driven by `GPIO42`.
- `QD1` (4.0" Display Panel): 48-pin FPC, `ST7796S` in 4-line SPI mode (`IM2=1, IM1=1, IM0=1` tied to `VCC3V3`):
  - `LCD_CS` = `GPIO10`
  - `LCD_RS` (DC) = `GPIO46` (strapping pin)
  - `LCD_SCK` = `GPIO12`
  - `LCD_MOSI` (SDI) = `GPIO11`
  - `LCD_MISO` (SDO) = `GPIO13`
  - `RESET` = `CHIP_PU` (shared with ESP32-S3 hardware reset)
  - `LCD_BL` = `GPIO45` (strapping pin) -> `R32` (10 kΩ pull-down) + `R33` (10 Ω gate resistor) -> `Q4` (`BSS138` N-MOSFET) sinking `LEDK` to `GND`.

### 1.2 Mechanical Dimensions of `FNK0104S` (`ES3C40P`)

From the OEM `ES3C40P` specification and outline drawing, archived in this repo as
`docs/datasheets/ES3C40P_Specification_V1.0.pdf` and `docs/datasheets/ES3C40P_Size.pdf`
(`references/freenove-display/Datasheet/` only shipped the 2.8" `ES3C28P` PDF, while
`FNK0104S` is the 4.0" `ES3C40P` board — the 4.0" drawings are the authoritative source
for the enclosure):
- **Overall PCB Outline**: **112.21 mm × 61.04 mm** (Landscape: 112.21 mm W × 61.04 mm H; Portrait: 61.04 mm W × 112.21 mm H). Corner radius: `R3.5 mm`.
- **Mounting Holes (4×)**:
  - Hole diameter: **Ø 3.2 mm** (fits M3 or M2.5 screws; center inset 4.0 mm from PCB edges).
  - Center-to-center spacing: **104.21 mm × 53.04 mm**.
- **Glass / Cover Lens Dimensions (`LENS OD`)**: **94.57 ± 0.1 mm × 60.88 ± 0.1 mm** (centered vertically, offset 8.82 mm from each short PCB edge where the mounting tabs and MIC sit).
- **Active Display Area (`LCD AA`)**: **83.52 mm × 55.68 mm** (Viewing Area `LENS VA`: 83.82 × 55.98 mm).
- **Thickness / Z-Stack**:
  - Cover Lens + OCA + Capacitive Touch Panel (`CTP`): `1.35 ± 0.1 mm` + `0.5 mm` back tape.
  - LCD Panel (`ST7796S`): `2.5 ± 0.1 mm`.
  - FR4 PCB: `1.6 mm`.
  - Rear SMD components + 1.25 mm connectors + USB-C: max height ~`5.5 mm` behind PCB.
  - **Total Module Thickness**: **`10.8 ± 0.1 mm` to `11.45 mm`** (including rear connectors).

---

## 2. Verified ESPHome Configuration (`homeassistant-espscreen`)

**Sources**:
- `references/homeassistant-espscreen/docs/FREENOVEFNK0104S.md`
- `references/homeassistant-espscreen/packages/boards/freenove-fnk0104s.yaml`
- `references/homeassistant-espscreen/packages/features/backlight.yaml`

### 2.1 Core ESPHome Hardware & Display/Touch Blocks

```yaml
esp32:
  board: esp32-s3-devkitc-1
  variant: esp32s3
  flash_size: 16MB
  cpu_frequency: 240MHz
  framework:
    type: esp-idf
    version: recommended

psram:
  mode: octal
  speed: 80MHz

# SPI Bus for ST7796 Display
spi:
  id: lcd
  clk_pin: GPIO12
  mosi_pin: GPIO11
  # Note: GPIO13 is wired to SDO (MISO) on schematic, optional if write-only

# Shared I2C Bus (FT6336U Touch 0x38 + ES8311 Audio 0x18 + External SHT40 0x44)
i2c:
  id: touch_bus
  sda: GPIO16
  scl: GPIO15
  scan: true

# PWM Backlight on GPIO45 (Strapping Pin -> ignore_strapping_warning: true)
output:
  - platform: ledc
    pin:
      number: GPIO45
      ignore_strapping_warning: true
    id: gpio_backlight_pwm
    frequency: 20000Hz

light:
  - platform: monochromatic
    output: gpio_backlight_pwm
    name: "Display Backlight"
    id: back_light
    restore_mode: ALWAYS_ON
    default_transition_length: 150ms

# FT6336U Capacitive Touchscreen
touchscreen:
  - platform: ft63x6
    id: ts_touch
    i2c_id: touch_bus
    display: my_display
    interrupt_pin: GPIO17
    reset_pin: GPIO18
    update_interval: 20ms

# ST7796 Display via mipi_spi (GPIO46 is a strapping pin -> ignore_strapping_warning: true)
display:
  - platform: mipi_spi
    id: my_display
    model: ST7796
    spi_id: lcd
    dimensions:
      width: 320
      height: 480
    color_order: bgr
    invert_colors: true
    dc_pin:
      number: GPIO46
      ignore_strapping_warning: true
    cs_pin: GPIO10
    spi_mode: MODE0
    data_rate: 10MHz # Can be increased up to 40MHz if signal integrity is clean
    update_interval: never
    auto_clear_enabled: false
```

### 2.2 Key Firmware Takeaways for `FNK0104S`
1. **Strapping Pins**: Both `GPIO45` (Backlight PWM) and `GPIO46` (LCD DC) are ESP32-S3 strapping pins. ESPHome requires `ignore_strapping_warning: true` on both pins.
2. **Color Order & Inversion**: The 4.0" IPS panel requires `color_order: bgr` and `invert_colors: true` under `mipi_spi` (`model: ST7796`).
3. **0% PWM Backlight Standby & Wake-on-Touch**: Because the `FT6336U` capacitive touch controller is powered continuously from `VCC3V3` and has its own hardware interrupt (`GPIO17`), setting `back_light` to 0% brightness (`id(back_light).turn_off()`) turns off `Q4` (`BSS138`) for 0 mA backlight draw while `ts_touch` remains active to wake the screen on touch.

---

## 3. OpenTherm Master Analog Topology (100% THT Adaptation) & 230V AC Safety Rules

**Sources**:
- OpenTherm Protocol Specification v2.2 (The OpenTherm Association, 2003) — §3 physical layer.
- `references/ot-thing/PCB/OTThing.xml` (netlist, master stage) and `otinterface.kicad_sch` (v9,
  non-isolated variant — **not** used).
- `references/homemaster-dev/OpenthermGateway/Schematics/MCUBoard.pdf`.
- `references/arduino-opentherm-shield/Arduino_OpenTherm_shield.kicad_sch` (netlist exported
  with `kicad-cli sch export netlist`) + `README.md` bench procedure.

### 3.1 Physical Layer: What the Master Stage Must Do

Source: **OpenTherm Protocol Specification v2.2**, §3.2 "Signal Transmission Definition" and
§3.3 "Power Feeding" — quoted directly because this is the point the earlier draft of this
document got backwards:

> "The system operates by sending **current signals from the boiler unit to the room unit** and
> **voltage signals in the reverse direction**."

| Direction | Signal | Levels | Receiver threshold |
|---|---|---|---|
| Boiler (slave) → room unit (master) | **current** | `Ihigh` 17–23 mA, `Ilow` 5–9 mA (idle), max open-circuit 42 V | room unit: **11.5–14.5 mA**, nominal 13 mA |
| Room unit (master) → boiler (slave) | **voltage** | `Vhigh` 15–18 V, `Vlow` ≤ 7 V (idle) | boiler: **9.5–12.5 V**, nominal 11 V |
| Power | — | boiler feeds the room unit; room unit draws ≤ 5 mA from the line | — |
| Framing | — | Manchester, 1000 bit/s (1 ms bit); master polls ≥ 1×/s, slave answers in 20–800 ms | — |

Consequences for the rear carrier PCB (this is the **Master / thermostat** end):

- Our stage is a **bus-powered passive load**: a switchable **voltage shunt** for TX (pulling the
  line to `Vlow` / releasing it to `Vhigh`) and a **current-threshold detector** for RX (does the
  boiler draw > ~12 mA?). The boiler supplies all the power — **there is no 24 V rail in the
  boiler path**, and no current source on our side.
- The two `PC817C` optocouplers carry the SELV↔bus boundary: `U_TX` drives the shunt from
  `OT_OUT` (`GPIO21`), `U_RX` returns the current-threshold state on `OT_IN` (`GPIO14`).
- The **`B0524S-1WR3` (`PS2`) is not part of the boiler interface.** Its only legitimate use is a
  **bench slave emulator** (24 V + switchable series resistor) so the master stage can be tested
  without a boiler — see §4. It must sit behind an open-by-default jumper (`JP_OTBENCH`).

### 3.2 Canonical 100% THT Master Stage — Copy Verbatim, Do Not Re-Derive

This is a **characterised** circuit: resistor and Zener values set the `Vlow`/`Vhigh` switching and
the ~12 mA current threshold. Re-computing them from first principles is exactly the failure mode
this project forbids.

**Source of truth**: `references/ot-thing/PCB/OTThing.xml` (OT-Thing v2/25). It is the only
reference in `references/` that is a *master-only, 5 V, fully opto-isolated* single-port board —
structurally identical to the boiler-facing half of `arduino-opentherm-shield` (its `BOILER` /
`SLAVE-*` side) and to `homemaster-dev`'s MCU board, but with an exported netlist we can copy
exactly.

**Value cross-check across the three references** (same topology; the `arduino-opentherm-shield`
is a *gateway* and also contains the complementary slave-side circuit, do not copy that half):

| Element | OT-Thing `OTThing.xml` (chosen) | `homemaster-dev` MCUBoard | `arduino-opentherm-shield` (boiler side) |
|---|---|---|---|
| Bridge | `4× LL4148` | `BAV99S` + Zeners | `4× 1N4148W` |
| Base bias (`OT_POS` → base) | `R5` 330 Ω | 330 Ω | `R3` 330 Ω |
| Base clamp Zener | `D2` 15 V | 15 V | `D7` **13 V** |
| Opto-emitter Zener | `D1` 4.3 V | 4.3 V | `D8` 4.3 V |
| Collector clamp Zener | `D3` 4.7 V | 4.7 V | `D6` 4.7 V |
| Collector → sense node | `R6` 220 Ω | 220 Ω | `R4` 220 Ω |
| Sense node → `OT_NEG` | `R7` 100 Ω | 100 Ω | `R5` 100 Ω |
| TX LED series resistor | `R3` 330 Ω | 182 Ω | `R6` 560 Ω |
| RX pull-down | `R4` 1.5 kΩ | 1.5 kΩ | 10 kΩ (+ 5.1 kΩ indicator LED) |

#### A. Net table to implement (`OTThing.xml`, master stage)

Rails: `OT_POS` = bridge positive, `OT_NEG` = bridge negative (isolated OT side).
`N_B` = shunt base node, `N_C` = shunt collector node, `N_X` = current-sense node.

| Net | Members (verified from the exported netlist) | Function |
|---|---|---|
| `OT_A` (`J3` pin 1) | `D4.A`, `D5.K` | bus terminal, polarity-free |
| `OT_B` (`J3` pin 2) | `D6.A`, `D7.K` | bus terminal, polarity-free |
| `OT_POS` | `D4.K`, `D6.K`, `Q1.E`, `R5.1` | rectified positive rail (boiler +) |
| `OT_NEG` | `D1.A`, `D2.A`, `D3.A`, `D5.A`, `D7.A`, `R7.2`, `U_RX.2` | rectified negative rail |
| `N_B` | `Q1.B`, `R5.2` (330 Ω to `OT_POS`), `D2.K` (15 V, A→`OT_NEG`), `U_TX.4` | shunt base node |
| `N_B` (opto leg) | `U_TX.3` → `D1.K` (4.3 V, A→`OT_NEG`) | TX opto pulls the base reference down |
| `N_C` | `Q1.C`, `D3.K` (4.7 V, A→`OT_NEG`), `R6.1` (220 Ω) | clamped shunt collector |
| `N_X` | `R6.2`, `R7.1` (100 Ω → `OT_NEG`), `U_RX.1` (anode) | current-sense node (≈12 mA threshold) |
| MCU TX | `OT_OUT` (`GPIO21`) → `R3` 330 Ω → `U_TX.1` (anode); `U_TX.2` → `GND` | LED drive, SELV side |
| MCU RX | `U_RX.4` → `+3.3 V`; `U_RX.3` → `OT_IN` (`GPIO14`) with `R4` 1.5 kΩ → `GND` | sense output, SELV side |

#### B. Polarity invariants (firmware must respect these)

1. **TX is inverting.** `OT_OUT` (GPIO21) **HIGH** → `U_TX` LED on → shunt on → line at
   `Vlow` (≤ 7 V) = **idle**. GPIO21 **LOW** → shunt released → line at `Vhigh` (15–18 V).
   Confirmed by the reference bench procedure: driving the TX pin high drops the line to 5–7 V.
2. **The idle state is `Vlow`,** so firmware must hold `OT_OUT` HIGH whenever it is not sending.
   `GPIO21` is not an ESP32-S3 strapping pin, but it is floating until ESPHome configures it —
   configure it as an output **high** in the first boot step.
3. **RX polarity depends on the rail available.** The reference puts `U_RX`'s collector on a 3.3 V
   rail and its emitter on the GPIO with a pull-down (non-inverting, `OT_IN` HIGH = `Ihigh`). That
   needs a 3.3 V rail, which this board does not have (5 V only; the Freenove's 3.3 V on `P4` is not
   wired here). **Implemented instead (see `hardware/kicad/carrier_pcb.kicad_sch`): open-collector** —
   emitter to `GND`, collector to `OT_IN` (`GPIO14`), relying on the ESP32-S3 **internal pull-up**.
   No 5 V can reach the pin, and the logic is **inverted**: **`OT_IN` LOW = boiler `Ihigh`**.
   ESPHome must set `GPIO14` to `INPUT_PULLUP`.
4. Both lines are `PC817C`-isolated from the SELV side; the OT side shares no net with `GND`.

#### C. THT part substitution (identical electrical behaviour, `BOM.csv` parts only)

| Reference part | Package in reference | THT substitute from `BOM.csv` |
|---|---|---|
| `BC858` (PNP shunt) | SOT-23 | **`2N3906`** TO-92 |
| `BC847` (NPN, optional driver) | SOT-23 | **`2N3904`** TO-92 |
| `LTV-356T` / `LTV-817S` | SO-4 / SMDIP-4 | **`PC817C`** DIP-4 |
| `LL4148` / `1N4148W` bridge | MELF / SOD-123 | **`1N4148`** DO-35 |
| `ZMM15` (15 V) | MiniMELF | 15 V Zener, DO-41 (`1N4744A` class) |
| `ZMM4,7` (4.7 V) | MiniMELF | 4.7 V Zener, DO-35 |
| `TZMC4V3` (4.3 V) | MiniMELF | 4.3 V Zener, DO-35 |
| `R` 0805 (330/220/100/1.5 k) | SMD | 1/4 W axial THT |

Use **CTR bin C** (`PC817C`, 200–400 %); an `A`/`B` bin opto shifts the threshold and must be
measured before use.

#### D. Outstanding decision before schematic capture

The base-clamp Zener is **15 V** in OT-Thing and `homemaster-dev` but **13 V** in
`arduino-opentherm-shield`. Build **15 V** (majority, and the variant with published bench
results), then confirm the line levels in §4. If `Vlow` does not settle below 7 V, try 13 V — change
only that one Zener, never the resistors.

### 3.3 Relay Driver (BOM-driven, not an OpenTherm stage)

`BOM.csv` fixes the parts: `G5LE-1-DC5` 5 V coil, `2N7000` TO-92 low-side switch, `1N4148`
flyback, `10 kΩ` gate pull-down. Standard low-side drive from `RELAY_CTRL` (`GPIO2`):
`GPIO2` → gate (with 10 kΩ gate→`GND`), source→`GND`, drain→coil (−), coil (+)→`5V`, `1N4148`
cathode to coil (+), anode to coil (−). `GPIO2` must be low at reset/boot so the coil is de-energised
until firmware explicitly drives it; the ESP32-S3 strapping state of `GPIO2` is not a boot hazard
(it is not a strapping pin), and the relay contacts stay dry and isolated from the 5 V side.
### 3.4 230V AC Primary-to-Secondary Isolation & Clearance Rules

Extracted from `HARDWARE_SPEC.md` and `homemaster-dev/OpenthermGateway`:
1. **Primary Input Protection Chain**:
   - `J1` (`230V_IN`, 5.08 mm 2-pin screw terminal: `L`, `N`) -> **`F1` (T1A 250V slow-blow radial THT fuse)** on `L` -> **`RV1` (MOV `07D471K` 275VAC radial THT)** across fused `L` and `N` -> **`PS1` (Mean Well `IRM-05-5`, 5V 1A Class II isolated AC-DC module)**.
2. **Clearance & Creepage**:
   - **`L` to `N` (pre-fuse)**: **>= 3.0 mm** clearance.
   - **Primary (230V AC) to Secondary (SELV 5V/GND & OpenTherm)**: **>= 6.0 mm** clearance and creepage (Reinforced Insulation).
   - **Primary (230V AC) to Relay Dry Contacts (`K1` `G5LE-1-DC5` COM/NO)**: **>= 6.0 mm** clearance and creepage so the relay contacts remain 100% dry/isolated for Baxi low-voltage or 230V thermostat inputs (avoiding the V1.0 basic-insulation limitation noted in `homemaster-dev`).
3. **Physical Isolation Barrier**:
   - **2.0 mm wide milled isolation slot** on `Edge.Cuts` separating the 230V AC primary section (and relay contact high-voltage creepage path) from the SELV 5V section.
   - **Zero Copper Pours**: Strictly **NO `GND` or `5V` copper zones** on `F.Cu` or `B.Cu` under or within 6.0 mm of the 230V AC primary area.
4. **USB-C Anti-Backfeed Protection**:
   - **`D1` (`1N5819` DO-41 Schottky diode)** in series on the `5V` output of `IRM-05-5` before `J4` (`5V_OUT` to `FNK0104S` `P2` Pin 1) so USB-C flashing never backfeeds `IRM-05-5`.

---

## 4. Bench Verification Checklist (Master stage, before the boiler is connected)

Derived from `references/arduino-opentherm-shield/README.md` and the OTGW troubleshooting
procedure, re-ordered for a **master-only** board (our case). Fixture: an isolated 24 V source —
the `B0524S-1WR3` bench emulator behind `JP_OTBENCH`, or a bench PSU — in series with a
selectable resistor that emulates the boiler's two current states: **`4k7` ≈ 5 mA** (idle) and
**`1k2` ≈ 20 mA** (active). Connect across `J3` (`OT_BUS`); polarity is irrelevant thanks to the
bridge.

> The same quantities are already checked in SPICE before soldering:
> `hardware/kicad/sim/` runs the shunt, both optocouplers and the sense chain against a
> 5–23 mA boiler emulator and compares the levels with the v2.2 limits
> (`ngspice -b opentherm_master.cir && python3 check.py`). Simulated:
> Vlow 6.54–6.63 V (≤ 7), Vhigh 17.32–17.38 V (15–18), RX threshold 13.8 mA (11.5–14.5),
> keying edges 0.7–0.8 µs. Vhigh and Vlow are within ~0.6 V of their limits — see the
> margins section of that README before choosing the zener tolerance.

1. **Isolation, power off (must read OL, > 10 MΩ).**
   - `J1` (`230V_IN`, L and N) ↔ `GND`.
   - `J2` (`RELAY_NO_COM`, both pins) ↔ `GND`.
   - `J3` (`OT_BUS`, both pins) ↔ `GND`.
   - OT-side return (`OT_NEG`) ↔ `GND` — the two optocouplers are the only crossing point.
2. **5 V rail and anti-backfeed drop.** `IRM-05-5` output `5.00 V ± 0.1 V`; at `J4` (`5V_OUT`,
   after `D1` `1N5819`) `4.65–4.80 V`. With USB-C plugged in, the rail must not rise.
3. **Idle line state.** Fixture at 5 mA, `OT_OUT` (GPIO21) held HIGH: voltage across `J3` must be
   **≤ 7 V** (`Vlow`). This is the idle state and the state every non-transmitting instant must
   return to.
4. **TX (voltage modulation).** Drive `OT_OUT` LOW → line rises to **15–18 V**; drive HIGH → back
   to **≤ 7 V**. Toggle at 500 ms and confirm the levels repeat without drift or latch-up.
5. **RX (current threshold).** Fixture at 20 mA → `OT_IN` (GPIO14) reads **HIGH**; at 5 mA →
   **LOW**. The transition must occur inside the spec window `11.5–14.5 mA` (nominal 13 mA). If a
   pot is available, sweep the fixture and record the actual threshold on the board.
6. **Bridge symmetry.** Reverse the two `J3` leads and repeat steps 3–5; all three observations
   must be identical.
7. **Boiler pre-check (before first connection).** On the boiler's OT terminals, measure the
   open-circuit DC voltage: expect below 42 V (typically ~20–24 V), no AC. Load them with `1k8`;
   the voltage must fall to 9–18 V. If it stays high or is AC, the terminal is not OpenTherm —
   do not connect the board.
8. **Protocol smoke test.** With the boiler connected, run the ESPHome/OpenTherm master at
   1000 bit/s Manchester and confirm (a) the bus does not collapse below `Vlow` while idle,
   (b) `OT_IN` shows clean 1 ms transitions, (c) the boiler answers a status request within
   20–800 ms.

---

## 5. Implemented Carrier Schematic (`hardware/kicad/carrier_pcb.kicad_sch`)

Schematic and PCB (`hardware/kicad/carrier_pcb.kicad_pcb`) are complete and verified:
`kicad-cli sch erc --exit-code-violations` returns **0 violations**, and `kicad-cli pcb drc --exit-code-violations`
returns **0 errors, 0 unconnected items** (see [`docs/PCB_LAYOUT_NOTES.md`](PCB_LAYOUT_NOTES.md) for the
full placement, routing, and domain clearance summary).

### 5.1 Interconnect header `J4` (2.54 mm, 1×6) and its cable mapping

| `J4` pin | Net | Connect to `FNK0104S` |
|---|---|---|
| 1 | `+5V` | `P2` (UART) pin 1 — `5V` (after `D1` anti-backfeed Schottky) |
| 2 | `GND` | `P2` (UART) pin 2 |
| 3 | `RELAY_CTRL` | `P3` (Extended IO) pin 1 — `GPIO2` |
| 4 | `OT_IN` | `P3` pin 3 — `GPIO14` |
| 5 | `OT_OUT` | `P3` pin 4 — `GPIO21` |
| 6 | `GND` | second return, same `P2` pin 2 |

`P3` pin 2 (`GPIO3`, JTAG strapping) is **left unconnected at both ends**. `P4` (I2C) stays reserved
for the SHT40 breakout.

### 5.2 Verified netlist (from `kicad-cli sch export netlist`)

| Net | Pins |
|---|---|
| `AC_L_IN` | `J1.1`, `F1.1` |
| `AC_L` | `F1.2`, `RV1.1`, `PS1.2` |
| `AC_N` | `J1.2`, `RV1.2`, `PS1.1` |
| `+5V_RAW` | `PS1.4`, `D1.2`, `C1.1` |
| `+5V` | `D1.1`, `C2.1`, `D2.1`, `J4.1`, `K1.2` |
| `GND` | `PS1.3`, `C1.2`, `C2.2`, `Q1.2`, `R1.2`, `J4.2`, `J4.6`, `U1.2`, `U2.3` |
| `RELAY_CTRL` | `J4.3`, `Q1.1`, `R1.1` |
| `RELAY_K` | `K1.5`, `Q1.3`, `D2.2` |
| `RELAY_COM` | `J2.1`, `K1.1` |
| `RELAY_NO` | `J2.2`, `K1.3` |
| `OT_A` | `J3.1`, `D3.2`, `D5.1` |
| `OT_B` | `J3.2`, `D4.2`, `D6.1` |
| `OT_POS` | `D3.1`, `D4.1`, `Q2.2`, `R5.1` |
| `OT_NEG` | `D5.2`, `D6.2`, `D7.2`, `D8.2`, `D9.2`, `R7.2`, `U2.2` |
| `OT_BASE` | `Q2.1`, `R5.2`, `D7.1`, `U1.4` |
| `OT_TX_REF` | `U1.3`, `D8.1` |
| `OT_COLL` | `Q2.3`, `D9.1`, `R6.1` |
| `OT_SENSE` | `R6.2`, `R7.1`, `U2.1` |
| `OT_TX_LED` | `R3.2`, `U1.1` |
| `OT_OUT` | `J4.5`, `R3.1` |
| `OT_IN` | `J4.4`, `U2.4` |

`K1.4` (NC contact) is intentionally unused and carries a no-connect marker.

### 5.3 Deviations from the reference, and why

1. **RX optocoupler is open-collector** (`U2` emitter→`GND`, collector→`GPIO14`, internal pull-up),
   because the board has no 3.3 V rail. Result: `OT_IN` is **inverted** — LOW = boiler `Ihigh`.
   *Alternative if a 3.3 V rail is ever added: revert to the reference's non-inverting wiring.*
2. **`2N3904` intentionally unused.** The validated master stage contains **no NPN** — only the
   `2N3906` PNP shunt, two optos, the bridge and three Zeners — so there is nothing to substitute;
   it stays a BOM spare (DNP). Do not add an NPN current-sense stage "to use the part": the
   reference senses across `R7` (100 Ω) and lets the opto LED set the ~12 mA threshold.
3. **TO-92 pin order (verified 2026-11-27).** KiCad `Transistor_BJT:2N3904`/`2N3906` extend
   `Q_*_EBC` (**pin 1 = E, 2 = B, 3 = C**) and `Package_TO_SOT_THT:TO-92_Inline` pads 1/2/3 sit at
   0 / 1.27 / 2.54 mm — symbol and footprint agree, at **1.27 mm** pitch (middle lead must be
   straightened, or switch to the staggered `TO-92` footprint). A `BC547`/`BC557` (C-B-E) must
   never be substituted without swapping both symbol and footprint.
4. **The bench slave emulator (`PS2`/`JP1`/`R10`) was removed in rev A.** It is not part of the
   boiler interface, and the board was resized to **`61.04 × 75.00 mm` portrait** (matching the
   `FNK0104S` display width, with a 37 mm chamber below for the SHT40). Use an external isolated
   24 V supply for the §4 bench test; the `B0524S-1WR3` in `BOM.csv` is therefore not fitted.
5. **Relay pinout as used**: `K1` pins 2–5 coil, 1 COM, 3 NO, 4 NC — verify with an ohmmeter before
   assembly, since a reversed COM/NC assignment would energise the boiler contact at rest.
