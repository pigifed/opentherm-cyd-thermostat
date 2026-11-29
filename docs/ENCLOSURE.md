# Enclosure — wall-mounted thermostat, two-part print

Parametric SolidCraft design: [`mechanical/solidcraft/thermostat_enclosure.sc`](../mechanical/solidcraft/thermostat_enclosure.sc).
Exports (gitignored, regenerate from the `.sc`): `front_shell.stl`, `back_panel.stl`,
`thermostat_enclosure.step`. Complete assembly (enclosure + boards + components):
[`mechanical/thermostat_assembly.step`](../mechanical/thermostat_assembly.step), built by
`mechanical/tools/build_assembly.py` — see §11.

## 1. Overall

| Item | Value |
|---|---|
| Outer size | **78.0 mm (W) × 117.61 mm (H) × 45.7 mm (D)** |
| Parts | `FrontShell` (bezel + 4 walls + chamber baffle), `BackPanel` (wall plate + PCB standoffs) |
| Shell volume / mass | 47.9 cm³ / ≈ 61 g at 1.27 g/cm³ (PETG) |
| Panel volume / mass | 25.6 cm³ / ≈ 33 g |
| Part line | 0.2 mm gap between the shell rim (z = 43.0) and the panel face (z = 43.2) |
| Walls / front plate | 2.5 mm / 2.4 mm |
| Outer corners | R4 vertical, R1.2 on the front rim |
| Material | PETG or ASA (near the 230 V modules) |
| Cable entry | **Rear**: 28 × 7.4 mm opening in the wall plate (§5). No openings in the top wall. |

**Coordinate convention** (used in the `.sc` and in this document): `x` = width (0 at
centre, +x to the right seen from the front), `y` = height (**0 at the bottom edge,
+y up**), `z` = depth (**0 at the outer front face, +z toward the wall**). So the display
is at small `z`, the back panel at `z = 43.2…45.7`.

**Not a right-handed frame**: with +x right, +y up and +z into the wall, the carrier
board's own coordinates map by `x = 30.52 − X_pcb`, `y = 114.91 − Y_pcb`. The carrier is
mounted with its component side against the wall, so the KiCad layout appears
mirrored left/right (§4).

## 2. Front shell

| Feature | Geometry |
|---|---|
| Front plate | 2.4 mm thick, z 0…2.4 |
| Cavity | 73.0 × 112.61 mm, y 2.5…115.11, z 2.4…43.0 |
| Display window | 60.3 × 94.0 mm, R1 corners, centred at y = 58.805 (lens is 60.88 × 94.57 → a 0.29 mm bezel lip all round) |
| Display collars | 4 × Ø5.5 × 1.85 at (±26.52, 6.70) and (±26.52, 110.91); Ø2.5 × 3.6 blind self-tap pilot from z = 0.65 (4.25 mm of thread engagement, does not break through the front) |
| Chamber baffle | 1.5 mm wall at **y 29.5…31.0**, z 14.5…43.0, full width |
| Sensor cable notch | 4 mm wide (**x 26…30**) through the baffle, z 13.5…19.0 |
| USB-C slot | 9.2 × 3.8 mm through the bottom wall, x ±4.6, z 5.5…9.3 |

The display module is pushed in from the back until the glass rests on the plate's rear
face; the 4 collars are behind the display PCB, so the screws go in from behind. The
lens thickness (1.35 + 0.5 mm tape) sets the PCB at z = 4.25…5.85.

## 3. Back panel

| Feature | Geometry |
|---|---|
| Plate | 2.5 mm thick, z 43.2…45.7 |
| Wall screws | 4 × Ø4.5 with an 8.5 mm 90° **countersink on the inner face (z = 43.2)** at (±25, 22) and (±25, 96) — the head sits inside the case, the screw goes into the wall |
| Carrier standoffs | 3 × Ø6 from z 19.1 to 43.2 at **(−2.48, 102.91), (26.52, 38.41), (5.52, 35.41)**; Ø2.1 × 6 pilot |
| Case pads | 4 × 6 × 9 × 6.2 at x ±(30.3…36.3), y 39.5…48.5 / 89.5…98.5, z 37…43.2; Ø2.5 × 5 pilot along x |
| SHT41 bosses | 4 × Ø4.5 × 5 at (±10.16, 9.65) and (±10.16, 22.35), Ø2.05 × 5 pilot — matches the module's 12.7 × 20.32 mm hole pattern |
| Cable entry | 28 × 7.4 mm slot at **x −14…14, y 106.8…114.2** (§5) |

## 4. Carrier PCB placement

Board (61.04 × 75.0) maps to **x −30.52…30.52, y 31.91…106.91**, solder side at
z = 17.59, component side (F.Cu) at z = 19.1.

The carrier's top edge (KiCad `Y = 0`) is at the **case top**, but because the component
side faces the wall, the layout is **mirrored in x**: `x = 30.52 − X_pcb`. Consequences
worth knowing:

* `J1` (230 V in) is on the **right** (x 18.6…29.6), `J2` (relay) at x −16.9…−5.9,
  `J3` (OpenTherm) on the left (x −30.0…−18.9).
* `J4` (display header) is at x ≈ +26.7, i.e. on the same side as the display's I2C and
  extended-IO sockets (they exit the display's right long edge, 5.98 mm of wall
  clearance each side).
* The 3 mounting holes land at (−2.48, 102.91), (26.52, 38.41), (5.52, 35.41) — the
  standoff positions above.

The carrier sits **8 mm lower** than the display's top edge (rev B change) so the wires
that come in through the wall plate have room to turn into the terminal blocks; see §5.

### 4.1 Fit to the routed board

Component heights are datasheet/BOM values (the KiCad 3D library is not installed, so
`carrier_pcb.step` is the bare board; the assembly model in §11 builds the parts from
the footprint outlines):

| Part | Height (mm) | Top z |
|---|---|---|
| `PS1` IRM-05-5 | **21.5** (BOM: 45.7 × 25.4 × 21.5) | **40.6** |
| `K1` G5LE-1 | 16.5 | 35.6 |
| `J1`–`J3` TB007-508 | **14.0** (datasheet, above the PCB) | 33.1 |
| `F1` TR5 holder | 13.5 | 32.6 |
| `C1` 100 µF | 11.0 | 30.1 |
| `RV1` 07D471K | 9.0 | 28.1 |
| `J4` header | 8.5 | 27.6 |
| `C2`, `Q1`/`Q2` | 5.0 | 24.1 |
| `U1`/`U2` DIP-4 | 4.5 | 23.6 |
| Axial diodes / resistors | 1.9–2.6 Ø on leads | 21.0–21.8 |

Verified against the routed board with the mirrored mapping: no component box
intersects a standoff, a case pad or the cable-entry slot; the component envelope is
x −29.95…29.64, y 33.58…105.99; the tallest part (`PS1`) clears the panel by **2.6 mm**.

**Screw order**: the carrier's 3 × M2.5 screws go through the PCB from the **front**
(display side), so the carrier must be screwed to the panel **before** the display goes
into the shell. Use button-head M2.5 × 8.

### 4.2 SHT41 breakout in the chamber

The sensor is the Ulegqin SHT41 module (ASIN `B0HJVTSD1M`): 4 corner holes, a 6-pin
2.54 mm header on one long edge, a 4-pin JST socket on each short end.

| Item | Value |
|---|---|
| Board | 25.4 × 17.8 × 1.6 mm (photo measurement: 17.3 × 24.7; the hole pattern is what matters) |
| Holes | 4 × Ø3.2, **12.7 × 20.32 mm** grid (0.5" × 0.8"), 2.54 mm in from the edges |
| Orientation | long axis along x, sockets facing ±x, component side toward the cavity |
| Z | front face at 38.2 (on the 4 × 5 mm bosses), 3.4 mm behind it to the wall plate |
| Clearance | 7.1…24.9 mm in y inside the 2.5…29.5 chamber; 23.8 mm from the board's right edge to the side wall for the plug |
| Header | **not fitted** — its pin tails would reach the wall plate; the I2C cable goes to the JST socket |

The bosses sit under the four holes; the front face is far enough off the plate that a
soldered 2.54 header tail (≈3 mm) still clears, if you ever want to fit it.

## 5. Cabling — rear entry

The `TB007-508` terminal blocks put their wire entry on the face 4.9 mm from the pin
row, i.e. facing the board's **top edge** (+y), 14 mm tall, wire entry ≈ 4–5 mm above
the PCB. A wire therefore has to arrive from **above** the block, travelling in −y.

That is why the carrier sits 8 mm low: the band between the terminal entry faces
(y = 105.81) and the cavity top (115.11) is **9.3 mm**, enough to turn a 3–5 mm cable
through a ≈ 4 mm radius after it comes through the wall plate.

| Route | Opening |
|---|---|
| 230 V, relay and OpenTherm wires | **28 × 7.4 mm slot in the wall plate**, x −14…14, y 106.8…114.2, i.e. directly above the three terminal blocks |
| Display USB-C (bottom short edge of the display) | 9.2 × 3.8 mm slot through the bottom wall, x ±4.6, z 5.5…9.3 |
| Display `P2`/`P3`/`P4` 1.25 mm sockets (right long edge) | 5.98 mm of free width between the display board and the wall on each side (plugs need ≈ 5 mm); `J4` on the carrier's right edge lines up behind them |
| SHT41 module | 4-pin JST lead from the display's I2C socket, down the right side of the cavity, through the notch in the chamber baffle, into the module's right-hand socket (plug needs 23.8 mm of side room; it has it) |

Wire path from the wall: out of the wall box, through the plate slot, forward in the
9.3 mm band above the terminal blocks, then a ~4 mm radius bend down into the block.
Assemble in this order: feed the wires through the plate → screw the plate to the wall
(4 × M4 from inside) → screw the carrier onto the standoffs → wire the terminals →
fit the display into the shell → plug the `J4` adapter cables → close with the 4 side
screws.

## 6. Ventilation

* **SHT40 chamber** (y 2.5…29.5, z 14.5…43.2): air in through 2 × 14 × 9 mm slots in the
  **bottom wall** (z 18…27), out through 3 slots per side (3.5 × 8 mm, y 25…28.5,
  z 16…24 / 25…33 / 34…42) — a chimney below the electronics, with the PCB end face and
  the baffle above it.
* **Electronics**: 2 slots per side wall, 3.5 × 12 mm, at y 101…104.5 and 106…109.5,
  z 24…36, plus the rear cable slot.
* No mains parts and no display backlight sit below y = 33.5 (the chamber top is 29.5).

## 7. Hardware

| Use | Screw | Qty |
|---|---|---|
| Display → front plate | M3 × 8–10 self-tapping, pan head | 4 |
| Carrier PCB → panel standoffs | M2.5 × 8 button head | 3 |
| Shell → back panel (through the side walls) | M3 × 8–10 countersunk (ISO 10642) | 4 |
| Back panel → wall | M4 × 30–40 countersunk, wall plugs | 4 |
| SHT41 breakout → panel | M2.5 × 6 self-tapping, pan head | 4 |

Tighten the display screws *gently* — they clamp the glass.

## 8. Printing

Both parts print **without support material**.

* `FrontShell`: export orientation is already the print orientation — front face on the
  bed, walls growing up. One caution: the chamber baffle spans z 14.5…43.0 in mid-air,
  so it prints as a **73 mm long, 1.5 mm wide bridge** anchored in both side walls. It
  carries only air, so a small sag is harmless; if your printer struggles, add supports
  under that strip or lay the shell on its back instead.
* `BackPanel`: **rotate 180° about X** so the flat wall face is on the bed and the
  standoffs point up. The M4 countersinks then print as 45° cones on the top face —
  no overhang.
* Suggested: 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 30 % infill, 4 top/bottom
  layers, and a brim — both parts have a large flat base (78 × 117.6 mm) and PETG/ASA
  warps. No smoothing needed.

## 9. Known limitations (rev B)

1. The chamber's front boundary is the **display's rear surface**, not a printed wall
   (a printed plate there would be an unprintable overhang), and the baffle stops at
   z = 14.5. The chamber is therefore not hermetically sealed from the electronics
   cavity: air can pass over the baffle's front edge. The chimney flow (bottom in →
   side out) dominates, so the sensor is decoupled in practice, but do not expect
   laboratory isolation.
2. The SHT41 module sits just below the display's lower edge, ~9 mm from the LCD,
   because the 29.5 mm chamber is inside the display footprint. If the reading tracks
   the backlight, either add a compensation in ESPHome or extend the case with a bottom
   chin in rev C (a fully printed, front-vented pocket).
3. The rear cable slot leaves the terminal wiring reachable but **unclamped** — add a
   cable tie or a printed strain-relief bridge over the wires if the installation is
   exposed to pulling. The 230 V side especially.
4. The module's dimensions come from the listing photo (the board's outline is
   measured to ±0.5 mm, the 12.7 × 20.32 hole grid to ±0.2). Check the four boss
   coordinates against the real board when it arrives — they are four numbers in the
   `.sc` (`SensorBoss1…4`), and the board only hangs on them.
5. Case screws sit near the back edge (z = 40), ~5.7 mm from the wall, so a stubby
   screwdriver is needed with the unit mounted.
6. The two upper wall screws (y = 96) are behind the carrier once it is fitted; drive
   them (or remove the device) only with the shell off.

## 10. Regenerating / editing

The `.sc` is a parametric SolidCraft design (63 features). Edit the named parameters
(`W`, `H`, `WT`, `TF`, `D`, `DS`, `PZ`, `CW`, `CH`, `CY`, `OW`, `OH`, `CR`, `FCR`,
`PCBF`, `PCBR`) and rebuild; all features are driven from them. The carrier-dependent
features (standoffs, baffle, vents, cable slot) carry literal coordinates — if the
board layout or the 8 mm drop changes, recompute them from
`x = 30.52 − X_pcb`, `y = 114.91 − Y_pcb − 8`.

Exports must be written to a folder the MCP server allows (`/tmp/solidcraft-mcp-*`),
then copied into `mechanical/solidcraft/`. Without the MCP server (or when its session
no longer holds the design), the CLI is equivalent and does not need a sandbox:

```sh
solidcraft-cli run edit.json --in mechanical/solidcraft/thermostat_enclosure.sc \
    --save mechanical/solidcraft/thermostat_enclosure.sc
solidcraft-cli run export.json --in mechanical/solidcraft/thermostat_enclosure.sc
```

where `edit.json` is a list of `{"command": …, "params": …}` steps exactly as the MCP
`batch` takes them, and `export.json` holds the `file.export_stl` / `file.export_step`
steps. `solidcraft-cli eval design.sc` prints the per-body volumes and shell counts.

## 11. Assembly model

`mechanical/thermostat_assembly.step` is the whole device in the enclosure frame:
`FrontShell`, `BackPanel`, `CarrierPCB`, the 28 populated footprints,
`Display_PCB` + `Display_Lens`, and the SHT41 module in its chamber (`SensorBoard`,
`SensorJST_L`/`R`, `Sensor_SHT41`, `Sensor_SOIC`, `Sensor_SOT23`) — 39 named solids.
Open it in FreeCAD (or any STEP viewer) and toggle visibility to see the mounting.

```sh
# 1. footprint bodies from the routed board (needs python + pcbnew)
python3 mechanical/tools/pcb_parts.py hardware/kicad/carrier_pcb.kicad_pcb \
        mechanical/assembly_parts.json
# 2. enclosure STEP + boards + parts -> one assembly
freecadcmd mechanical/tools/build_assembly.py
# 3. keep it current when the case changes
#    (re-export thermostat_enclosure.step from SolidCraft first)
```

Component bodies are **envelopes**: plan outline from the footprint's `F.Fab` layer,
height from the datasheet/BOM (table in `pcb_parts.py`). They are meant for fit
verification and illustration, not for a photorealistic render. Install
`kicad-packages3d` and run `kicad-cli pcb export step --subst-models` for true vendor
models if exact part shapes are needed.
