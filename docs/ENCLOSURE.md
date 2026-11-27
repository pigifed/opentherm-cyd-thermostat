# Enclosure — wall-mounted thermostat, two-part print

Parametric SolidCraft design: [`mechanical/solidcraft/thermostat_enclosure.sc`](../mechanical/solidcraft/thermostat_enclosure.sc).
Exports (gitignored, regenerate from the `.sc`): `front_shell.stl`, `back_panel.stl`,
`thermostat_enclosure.step`.

## 1. Overall

| Item | Value |
|---|---|
| Outer size | **78.0 mm (W) × 117.61 mm (H) × 45.7 mm (D)** |
| Parts | `FrontShell` (bezel + 4 walls + chamber baffle), `BackPanel` (wall plate + PCB standoffs) |
| Shell volume / mass | 47.4 cm³ / ≈ 61 g at 1.27 g/cm³ (PETG) |
| Panel volume / mass | 25.9 cm³ / ≈ 33 g |
| Part line | 0.2 mm gap between the shell rim (z = 43.0) and the panel face (z = 43.2) |
| Walls / front plate | 2.5 mm / 2.4 mm |
| Outer corners | R4 vertical, R1.2 on the front rim |
| Material | PETG or ASA (near the 230 V modules) |

**Coordinate convention** (used in the `.sc` and in this document): `x` = width (0 at
centre), `y` = height (**0 at the bottom edge, +y up**), `z` = depth (**0 at the outer
front face, +z toward the wall**). So the display is at small `z`, the back panel at
`z = 43.2…45.7`.

## 2. Front shell

| Feature | Geometry |
|---|---|
| Front plate | 2.4 mm thick, z 0…2.4 |
| Cavity | 73.0 × 112.61 mm, y 2.5…115.11, z 2.4…43.0 |
| Display window | 60.3 × 94.0 mm, R1 corners, centred at y = 58.805 (lens is 60.88 × 94.57 → a 0.29 mm bezel lip all round) |
| Display collars | 4 × Ø5.5 × 1.85 at (±26.52, 6.70) and (±26.52, 110.91); Ø2.5 × 3.6 blind self-tap pilot from z = 0.65 (4.25 mm of thread engagement, does not break through the front) |
| Chamber baffle | 1.5 mm wall at y 37.5…39.0, z 14.5…43.2, full width |
| Sensor cable notch | 4 mm wide (x −30…−26) through the baffle, z 13.5…19.0 |

The display module is pushed in from the back until the glass rests on the plate's rear
face; the 4 collars are behind the display PCB, so the screws go in from behind. The
lens thickness (1.35 + 0.5 mm tape) sets the PCB at z = 4.25…5.85.

## 3. Back panel

| Feature | Geometry |
|---|---|
| Plate | 2.5 mm thick, z 43.2…45.7 |
| Wall screws | 4 × Ø4.5 with an 8.5 mm 90° countersink at (±25, 22) and (±25, 96), from the wall side |
| Carrier standoffs | 3 × Ø6 from z 19.1 to 43.2 at (2.48, 110.91), (−26.52, 46.41), (−5.52, 43.41); Ø2.1 × 6 pilot |
| Case pads | 4 × 6 × 9 × 6.2 at x ±(30.3…36.3), y 44 / 94, z 37…43.2; Ø2.5 × 5 pilot along x |
| SHT40 bosses | 2 × Ø4.5 × 3 at (±10, 12), Ø1.6 × 4.8 pilot (20 mm hole spacing) |

## 4. Fit to the carrier PCB

Board (61.04 × 75.0) maps to **x −30.52…30.52, y 39.91…114.91**, front face at
z = 17.5, back face at z = 19.1. Component heights are datasheet values (the KiCad 3D
model library is not installed, so `carrier_pcb.step` contains the bare board only):

| Part | Height (mm) | Top z |
|---|---|---|
| `PS1` IRM-05-5 | 20.8 | 39.9 |
| `K1` G5LE-1 | 16.5 | 35.6 |
| `F1` TR5 holder | 13.5 | 32.6 |
| `C1` 100 µF | 11.0 | 30.1 |
| `J1`–`J3` TB007-508 | 10.2 | 29.3 |
| `RV1` 07D471K | 9.0 | 28.1 |
| `J4` header + plugged cable | 8.5 / ≈ 14 | 33 |
| `C2`, `Q1`/`Q2` | 5.0 | 24.1 |
| `U1`/`U2` DIP-4 | 4.5 | 23.6 |
| Axial diodes / resistors | 3.0–3.5 | 22.6 |

Checks run against the routed board: no component box intersects a standoff or a case
pad, tallest part clears the panel by **3.3 mm**, the component envelope is
x −29.64…29.95 (cavity ±36.5) and y 41.58…113.99 (cavity 2.5…115.11).

**Screw access order**: the carrier's 3 × M2.5 screws go through the PCB from the
**front** (display side). The head sits in the 3.65 mm gap between the display's rear
face and the carrier PCB — use button-head M2.5 × 8.

## 5. Cabling

| Route | Opening |
|---|---|
| `J1` 230 V, `J2` relay, `J3` OpenTherm | 3 × 9 × 7 mm slots in the **top wall**, z 20…27, at x = −24.08, 11.39, 24.39 (one above each terminal block; the TB007 wire entry faces the board's top edge) |
| Display USB-C (bottom short edge of the display) | 9.2 × 3.8 mm slot through the bottom wall, x ±4.6, z 5.5…9.3 |
| Display `P2`/`P3`/`P4` 1.25 mm sockets (left long edge) | 5.98 mm of free width between the display board and the left wall (plugs need ≈ 5 mm). `J4` on the carrier's left edge lines up 5.6 mm below the middle socket |
| SHT40 | short 4-wire lead from the display's left-edge socket, down through the notch in the chamber baffle, to the bosses on the panel |

The `J4` adapter cable is connected **before** the two halves are closed (both ends are
fixed, so the loop is closed inside the 45.7 mm cavity).

## 6. Ventilation

* **SHT40 chamber** (y 2.5…37.5, z 14.5…43.2): air in through 2 × 14 × 9 mm slots in the
  **bottom wall** (z 18…27), out through 3 slots per side (3.5 × 8 mm, y 33…36.5,
  z 16…42) — a chimney below the electronics, with the PCB end face and baffle above it.
* **Electronics**: 2 slots per side wall, 3.5 × 12 mm, at y 101…104.5 and 106…109.5,
  z 24…36, plus the cable slots in the top wall.
* No copper, no mains parts and no display backlight sit below y = 39.9 except the
  display's lower PCB margin.

## 7. Hardware

| Use | Screw | Qty |
|---|---|---|
| Display → front plate | M3 × 8–10 self-tapping, pan head | 4 |
| Carrier PCB → panel standoffs | M2.5 × 8 button head | 3 |
| Shell → back panel (through the side walls) | M3 × 8–10 countersunk (ISO 10642) | 4 |
| Back panel → wall | M4 countersunk | 4 |
| SHT40 breakout → panel | M2 × 6 self-tapping | 2 |

Tighten the display screws *gently* — they clamp the glass.

## 8. Printing

Both parts print **without support material**.

* `FrontShell`: export orientation is already the print orientation — front face on the
  bed, walls growing up. One caution: the chamber baffle starts at z = 14.5 in mid-air,
  so it prints as a **73 mm long, 1.5 mm wide bridge** anchored in both side walls. It
  carries only air, so a small sag is harmless; if your printer struggles, add supports
  under that strip.
* `BackPanel`: **rotate 180° about X** so the flat wall face is on the bed and the
  standoffs point up. The plate is 2.5 mm, so the M4 countersinks print as a 45°
  overhang in the first layers — fine, or use a 1.5 mm-deep flat counterbore instead.
* Suggested: 0.4 mm nozzle, 0.2 mm layers, 4 perimeters, 30 % infill, 4 top/bottom
  layers, and a brim — both parts have a large flat base (78 × 117.6 mm) and PETG/ASA
  warps. No smoothing needed.

## 9. Known limitations (rev A)

1. The chamber's front boundary is the **display's rear surface**, not a printed wall
   (a printed plate there would be an unprintable overhang). The chamber is therefore
   not hermetically sealed from the electronics cavity: air can pass over the baffle's
   front edge. The chimney flow (bottom in → side out) dominates, so the sensor is
   decoupled in practice, but do not expect laboratory isolation.
2. The SHT40 sits just below the display's lower edge, ~9 mm from the LCD, because the
   37 mm chamber is inside the display footprint (per `AGENTS.md`). If the reading
   tracks the backlight, either add a compensation in ESPHome or extend the case with a
   bottom chin in rev B (a fully printed, front-vented pocket).
3. Four mounting holes pierce the panel; the lower two (y = 22) open into the chamber.
   They add a small vent path to the wall cavity.
4. The sensor bosses are a generic **20 mm spacing** — adjust to the actual breakout.
5. Case screws sit near the back edge (z = 40), ~5.7 mm from the wall, so a stubby
   screwdriver is needed with the unit mounted.

## 10. Regenerating / editing

The `.sc` file is a parametric SolidCraft design (62 features). Edit the named parameters
(`W`, `H`, `WT`, `TF`, `D`, `DS`, `PZ`, `CW`, `CH`, `CY`, `OW`, `OH`, `CR`, `FCR`,
`PCBF`, `PCBR`) and rebuild; all features are driven from them. Exports must be written to
a folder the MCP server allows (`/tmp/solidcraft-mcp-*`), then copied into
`mechanical/solidcraft/`.
