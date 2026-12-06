# GRANULAR X: a 12 HP patch-in companion for Behringer SKIES

GRANULAR X adds the controls Skies doesn't have, and it needs **no access inside Skies**. Every function reaches Skies through ordinary patch cables into its front-panel jacks, so it works whatever MCU, codec or firmware Behringer used. It is the safe first build while the Skies internals are still unknown (see [`docs/board-photo-guide.md`](../../docs/board-photo-guide.md)).

| Function | Patch it into | What it gives you |
|---|---|---|
| **TRIG** button, plus a **TRIG in** that squares up any gate | Skies TRIG | Manual grain trigger (the Supercell-style button) |
| **FREEZE** latching toggle, **FOOT SW** jack and **FREEZE in** | Skies FREEZE | Hands-free freeze with a sustain-style footswitch |
| **4 attenuverters**, each +5 V when nothing is patched | Any Skies CV input | Depth/polarity for every CV, or 4 manual offsets |
| **+6 dB stereo output** (IN R normalled to IN L) | Skies OUT L/R in, then onward | Brings Skies' output up to the level of other modules |

> **Status: designed and simulated, not yet built.**
> - [`skies_companion.cir`](skies_companion.cir) is the source of truth. [`sim/verify.py`](sim/verify.py) checks every function in ngspice.
> - Panel: [`hardware/panels/layouts/skies-companion.json`](../panels/layouts/skies-companion.json), 12 HP, 17 jacks, 4 pots, 1 button, 1 toggle.
> - Hole positions are a free design. Lay out the PCB to match them, or move them in the JSON first and rebuild.

## 1. Circuit

Skies' published input specs set the targets: CV inputs ±8 V, gate inputs 5 Vpp, all 50 kΩ; audio outputs AC-coupled, 1 kΩ.

**Rails.** ±12 V from the bus. +5 V from a 78L05 for the logic side (U4). A 5.000 V reference from an LM4040-5.0 (fed by 10k from +12 V) is the attenuverter normal.

| IC | Use |
|---|---|
| U1, U2: TL074 | Attenuverters 1–2 and 3–4: an inverter and a wiper buffer for each |
| U3: TL074 | A: buffers the 5 V normal. B, C: the left and right +6 dB stages. D: spare |
| U4: MCP6004 (5 V, rail-to-rail) | A: TRIG in comparator. B: FREEZE in comparator. C: footswitch comparator. D: spare |

Tie the spare op-amps off: + to GND, − to the output.

### Gates (5 V side)

- **External TRIG/FREEZE inputs:**
  - A 100k/33k divider scales the jack down by 4.03×.
  - The comparator threshold is 0.495 V (9.1k/1k from +5 V), so a jack voltage of **2.0 V** switches it.
  - Two BAT54 Schottkys clamp the divided node to the 0–5 V rails, so ±12 V at the jack is safe.
- **TRIG button:** momentary, from +5 V.
- **Footswitch:**
  - The jack tip is pulled up to +5 V by 10k, with 100 nF of debounce.
  - A closed (normally-open, momentary) footswitch shorts tip to sleeve. U4C's output then goes high (it compares the tip against 2.5 V from 10k/10k).
  - A latching footswitch also works.
- **FREEZE toggle:** latching, from +5 V.
- **Outputs:**
  - Each output is a Schottky diode-OR of its sources into a 100k pull-down, then 1k to the jack.
  - So any source can hold the gate high, and none can fight another.

There is no hysteresis. A slowly ramping signal at TRIG in can chatter near 2 V. If it does, add a 1M from U4A's output back to its + input (the XT node).

### Attenuverters (×4)

Each jack's switch lug is normalled to the buffered 5 V reference. With nothing patched, each channel is a manual ±5 V offset.

The jack tip drives pot end A (CW) directly. A unity inverter (100k/100k) drives end B (CCW). A follower buffers the wiper, and the output goes through 1k.

- **Gain:** +1 at full CW, 0 at the centre, −1 at full CCW, linear in between.
- **Input impedance:** a constant **33 kΩ**, whatever the pot position: 100k for the inverter in parallel with the pot's 100k (which sits across +V and −V).

### +6 dB stereo output (×2)

Each channel:

- 1 µF film coupling capacitor and a 100k bias resistor: the corner is 1.6 Hz.
- Non-inverting stage at ×2 (10k/10k).
- 1k out.

IN R's switch lug is normalled to IN L's tip, so a mono patch feeds both sides.

## 2. Patching it to Skies

| Companion jack | Skies jack |
|---|---|
| TRIG out | TRIG |
| FRZ out | FREEZE |
| CV out 1–4 | Any CV inputs (POSITION, SIZE, PITCH, DENSITY, TEXTURE, BLEND …) |
| in L / in R (take the boosted signal from the companion's OUT L / OUT R) | OUT L / OUT R |

- **FREEZE:** while FRZ out is high, it holds Skies' FREEZE gate.
  - On Clouds, freeze is active for as long as the gate is high. Check that Skies behaves the same when you first patch it.
  - Skies' own FREEZE button still works alongside.
- **TRIG:** in Clouds' triggered modes, TRIG fires a grain on the rising edge.
- **CV offsets:** an unpatched attenuverter into a Skies CV input is a second knob for that parameter. Use it to set a range, then sweep the Skies knob.
- **Output boost:** stop before the output clips. Below ±5.3 V in, the output is a clean ×2. Above that, the TL074 clips at about ±10.5 V.

## 3. What to expect (from `verify.py`)

| Check | Simulated |
|---|---|
| Gate high, into Skies' 50 kΩ | **4.73 V** (from any source, or all at once: 4.76 V) |
| Gate low | 0.00 V |
| TRIG in / FREEZE in threshold | **2.00 V** at the jack. 1.5 V: no trigger. 2.5 V and +10 V: trigger. −10 V: no trigger |
| Comparator input at ±10 V in | −0.16 V … +2.48 V: inside the MCP6004's rails |
| Attenuverter unpatched, CW / centre / CCW | **+4.902 V / 0.0 mV / −4.902 V** into 50 kΩ |
| Attenuverter patched (4 V from a 1 kΩ source), CW / ¾ / centre / CCW | **+0.952, +0.476, 0.000, −0.952** |
| +6 dB gain at 1 kHz into a 100 kΩ input | **5.93 dB** (2 × 100/101) |
| Flatness, 20 Hz – 20 kHz | 0.025 dB |
| Low-frequency −3 dB | 1.7 Hz (at the sweep's 50-points/decade resolution; 1.59 Hz in theory) |
| Clean headroom | ±5.30 V in = ±10.6 V out |

Where the attenuverter's 0.952 comes from:

- 4 V from a 1k source into the 33 kΩ input gives 3.88 V.
- The 1k output into Skies' 50k multiplies that by 50/51.
- From a 0 Ω source, the gain would be 0.980.

## 4. BOM

The counts below are tallied from `skies_companion.cir`, with channel 1 ×4 and the left boost channel ×2. Sim-only sources, switches and load resistors are excluded.

| Qty | Part | Where |
|---|---|---|
| 14 | 100k 1% | divider tops ×2, gate pull-downs ×2, inverters ×8, audio bias ×2 |
| 7 | 10k 1% | footswitch pull-up, 2.5 V divider ×2, gain-setting ×4 |
| 9 | 1k 1% | threshold divider bottom, output resistors ×8 (2 gate, 4 CV, 2 audio) |
| 2 | 33k 1% | divider bottoms |
| 1 | 9.1k 1% | threshold divider top |
| 2 | 1 µF film (non-polar) | audio coupling |
| 1 | 100 nF | footswitch debounce |
| 9 | BAT54 (or BAT85 through-hole) | clamps ×4, diode-ORs ×5 |
| 3 | TL074 | U1–U3 |
| 1 | MCP6004 | U4 |
| 4 | 100k linear pot, Alpha 9 mm | attenuverters |
| 17 | Thonkiconn PJ301M-12 | panel |
| 1 | momentary push button (7 mm) | TRIG |
| 1 | sub-mini toggle, ON-OFF or ON-ON (6 mm bushing) | FREEZE |

Support parts, not in the netlist:

- 1 × 78L05, with 330 nF in and 100 nF out
- 1 × LM4040-5.0 (TO-92), and its 10k feed resistor from +12 V
- 7 × 100 nF decoupling: two per TL074, one for the MCP6004
- 2 × 10 Ω and 2 × 10 µF rail filters
- 2 × 1N5819 reverse-protection diodes
- 1 × 2×5 shrouded power header

**Current draw** (TL074 1.4 mA per amplifier, typical), with negligible load current:

| Rail | Draw |
|---|---|
| +12 V | about 25 mA: the 78L05, the LM4040 and the op-amps |
| −12 V | about 20 mA |

## 5. Re-running the checks

```
sudo apt-get install ngspice
python3 hardware/skies-companion/sim/verify.py
```

It exits 0 only if every check passes. To try a change, edit `skies_companion.cir` and rerun it. Keep the node names `j_*`, `xt`, `xf` and `ol`, which the script reads.
