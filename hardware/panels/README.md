# Replacement Eurorack panels: Behringer Skies, Surges, Four LFO, Steps

Drop-in replacement front panels for four Behringer Eurorack modules, plus two modded variants.
Every hole sits where the stock hole is, so the panel bolts onto the unmodified PCB.

| layout | fits | HP | width | notes |
|---|---|---:|---:|---|
| `skies` | SKIES (0720-ADM), Clouds clone | 18 | 91.3 mm | front USB-C opening kept |
| `surges` | SURGES (0720-ADH), Ripples 2020 clone | 8 | 40.3 mm | stock: two screws, left side only |
| `surges-mod` | SURGES + 4 HP mod column | 12 | 60.6 mm | ★ parts for the mods in [`docs/behringer-mods.md`](../../docs/behringer-mods.md#surges) |
| `surges-expander` | new 10 HP expander for SURGES (not a stock panel) | 10 | 50.5 mm | circuit and simulation in [`hardware/surges-expander`](../surges-expander/) |
| `skies-companion` | new 12 HP patch-in companion for SKIES (not a stock panel) | 12 | 60.6 mm | circuit and simulation in [`hardware/skies-companion`](../skies-companion/) |
| `fourlfo` | FOUR LFO (0720-ACN), Batumi + Poti clone | 14 | 70.8 mm | firmware USB is on the PCB edge, not the panel |
| `steps` | STEPS (0720-ADI), Stages clone | 14 | 70.8 mm | |
| `steps-qiemem` | STEPS running qiemem's multi-mode firmware | 14 | 70.8 mm | same holes, legends for the six modes |

The legends are generic (GRANULAR, LIQUID, QUAD LFO, SEGMENTS). No Behringer or Mutable artwork
or trademarks are reproduced.

## Files

```
layouts/<id>.json        source of truth: hole positions (mm from the panel's top-left corner)
build.mjs                generator + design-rule checker (Node ≥ 18, no dependencies)
out/<id>.dxf             fabrication: R12 DXF, mm, layers OUTLINE + HOLES, origin bottom-left
out/<id>.fab.svg         fabrication: the same cuts as SVG (mm, 1:1, hairline strokes)
out/<id>.preview.svg     1:1 drill template + legend draft (print at 100 %, check the 50 mm bar)
out/index.html           gallery + check report
MEASURE.md               per-hole checklist for confirming the layout with calipers
```

```sh
node hardware/panels/build.mjs            # rebuild everything; exits 1 if any layout fails
node hardware/panels/build.mjs skies      # rebuild one layout (skips index.html / MEASURE.md)
```

## Panel standard

Doepfer A-100 values, from [doepfer.de/a100_man/a100m_e.htm](https://doepfer.de/a100_man/a100m_e.htm):

- Height 128.5 mm. 1 HP = 5.08 mm. Panel widths are slightly under N × 5.08 so neighbours don't bind: 8 HP = 40.3, 12 HP = 60.6, 14 HP = 70.8, 18 HP = 91.3 mm.
- Mounting holes are Ø3.2 mm (M3), 3.0 mm from the top and bottom edges. The first hole is 7.5 mm from the left edge; any others are on the 5.08 mm grid.

Hole sizes follow Mutable Instruments' [panel tech note](https://pichenettes.github.io/mutable-instruments-documentation/tech_notes/designing_pcb_panels/):
jacks Ø6.5, pots Ø7.5, LEDs Ø3.1.

## What the checker enforces

`build.mjs` refuses to write a layout that breaks a hard rule (**error**), and flags anything
that needs a look (**warning**):

- **Error:** the part count doesn't match the quick start guide (the `expect` block; mod parts excluded).
- **Error:** duplicate part ids.
- **Error:** a mounting hole is off the 5.08 mm grid.
- **Error:** less than 1.5 mm of material between a cut and the panel edge.
- **Error:** less than 1.2 mm of material between any two cuts, measured on the true outlines (slots and rounded rectangles included).
- **Warning:** a cut lies outside y 10–118.5 mm, where it may hit a rail or miss the PCB.
- **Warning:** a knob or nut footprint comes within 0.5 mm of a screw head.
- **Warning:** two knob/nut footprints touch.
- **Warning:** a printed legend touches a footprint, a screw head or another legend, or runs off the panel.

## How the positions were measured, and how accurate they are

Hole centres come from Behringer's orthographic front renders. The scale is calibrated from the
panel edges: 14.44 px/mm for Skies, Steps and Four LFO, 24.88 px/mm for Surges. Each centre was
then found with a circle Hough transform. Two cross-checks:

- The measured screw positions land on the Doepfer grid within about 0.1 mm.
- Overlaying every generated cut back onto the render puts each crosshair in a stock hole.

**Expect ±0.3 mm.** That is fine for jacks and pots (a 6.5 mm hole on a 6 mm bushing), but
**measure before ordering metal**, especially the parts marked ⚠ in `MEASURE.md` and the
preview (orange dashed outline):

- Slider and fader slots: a render shows the window, not the stem width or the travel.
- Slide-switch windows (Surges SLOPE, Four LFO MODE / ASSIGN).
- LED-button caps (Steps; Skies FREEZE, PARAMETER, SAVE).
- The Skies USB-C opening and the Surges V/OCT trimmer access hole.
- Skies jacks are reported to use plastic clips, not threaded bushings. Measure the jack body before trusting Ø6.5.
- Panel widths: Behringer lists Skies as 91.12 mm and Four LFO as 71.12 mm (N × 5.08). The renders match the Doepfer widths used here.

Quickest check: print the preview at 100 %, take off the knobs, and lay the print over the stock panel.

## Fabrication

- **Aluminium:** most panel services (Schaeffer, Front Panel Express, and PCB fabs that do aluminium panels) accept the DXF. Specify 2 mm 5052 or 6061 aluminium, anodised.
- **FR4 / aluminium-core PCB panel (cheapest):** in KiCad, File → Import → Graphics, import `out/<id>.dxf` onto **Edge.Cuts** at 1:1, mm. Draw the legends on the silkscreen and leave copper off near the holes. Order 1.6 mm board.
- **Hand-drilling:** print `out/<id>.preview.svg` at 100 %, glue it to the blank, centre-punch each crosshair, step-drill and deburr. Cut slots by chain-drilling and filing.

The DXF uses only LINE, CIRCLE and ARC entities. Every contour is closed, so CAM and laser
software import it without repairs. Verified with ezdxf: 0 audit errors, every circle matches
its layout, and each slot / rounded rectangle is a closed loop.

## Editing a layout

Parts are `{ "id", "type", "x", "y" }`, plus optional fields:

- `d` hole diameter, `foot` knob/nut footprint, `w` / `h` / `r` for slots and windows
- `label`, `lp` label position (`a` above, `b` below, `l` left, `r` right, `n` none), `fs` font size, `loff` label offset
- `measure: true` marks a part as ⚠ to measure; `mod: true` marks it as ★ a mod part (drawn gold, excluded from the part count)
- `note`

Part types: `jack pot led button toggle trim slider switch usbc`.

A layout can `extends` another layout. Its parts then merge by id, and `"remove": true` drops an inherited part. `surges-mod` and `steps-qiemem` are built this way.
