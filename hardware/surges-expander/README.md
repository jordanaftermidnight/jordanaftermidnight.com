# LIQUID X: a 10 HP expander for Behringer SURGES

The Surges filter core already makes four low-pass poles, and the stock panel exposes only a few mixes of them.
This expander taps the poles and adds three things:

- **Four clean pole outputs:** −6, −12, −18 and −24 dB/oct. They are polarity-corrected, so all four are in phase with the input, and LP4 skips the VCA.
- **Four new pole-mix responses:** NOTCH, PHASER, HP4 and ALLPASS.
- **Two extra CV inputs on the Surges:** FM 2 with an attenuverter, and RES 2 with an attenuator.

| File | What it is |
|---|---|
| [`surges_expander.cir`](surges_expander.cir) | The circuit: a SPICE netlist and the source of truth. Part 1 models the Surges core. Part 2 is what you build. |
| [`sim/verify.py`](sim/verify.py) | Runs ngspice and checks every output against the pole-mixing maths, the CV scaling and a tolerance Monte Carlo |
| [`response.svg`](response.svg) | Simulated response of all eight outputs, written by `verify.py` |
| [`../panels/layouts/surges-expander.json`](../panels/layouts/surges-expander.json) | The 10 HP panel. Fabrication files are in `../panels/out/surges-expander.*` |

![simulated response](response.svg)

> **Status: designed and simulated, not built.**
> - Everything about the Surges itself comes from the open Mutable Ripples 2020 schematic (v90). Behringer's designators and values may differ, so identify each tap by function (section 2) before soldering.
> - Your board photos will let us pin the tap points down.

---

## 1. Circuit

`FILTER_IN`, `LP1`…`LP4` are the Ripples 2020 net names: the input-summer output and the four integrator outputs.

```
SURGES (inside)                       ribbon (JST-PH 10)       EXPANDER
FILTER_IN ─1k─┐                                                 ┌─ U1A follower ─┐
LP1 ──────1k─┤                                                 ├─ U1B follower ─┼─ inverting ×1.5 ─1k─ −6
LP2 ──────1k─┼──────────── T0..T4 ─────────────────────────────┼─ U1C follower ─┼─ non-inv ×1.5 ──1k─ −12
LP3 ──────1k─┤                                                 ├─ U1D follower ─┼─ inverting ×1.5 ─1k─ −18
LP4 ──────1k─┘                                                 └─ U2A follower ─┼─ non-inv ×1.5 ──1k─ −24
                                                                                └─ 4 summers ─1k─ NOTCH / PHASER / HP4 / ALLPASS
cutoff summing node ─100k─────────── FM2_W ─────── wiper buffer ← attenuverter ← FM 2 jack
resonance summing node ─22k─────────── Q2_W ─────── wiper buffer ← attenuator ← RES 2 jack
```

**Why a tap board.** The 1k resistors and the two injection resistors sit inside the Surges, right at the solder points:

- The 1k parts keep the ribbon's capacitance off the filter-core op-amps.
- Injecting CV as a voltage through a resistor soldered at the summing node means the long wire never touches a virtual ground. A wire there would pick up hum.

**Pole outputs.** In the core, LP1 and LP3 come out inverted. Their output stages invert again (20k/30k), and LP2 and LP4 use non-inverting ×1.5 stages (10k/20k). All four are in phase with the input at DC (simulated: within 0.25°).

**Mixers.** Each mixer is an inverting summer. Each tap's resistor is R0/weight and the feedback is 1.5·R0.

| Output | Taps (IN, LP1, LP2, LP3, LP4) | Weights | Resistors | Response |
|---|---|---|---|---|
| NOTCH | IN, 1, 2 | 1, 2, 2 | 200k, 100k, 100k; Rf 300k | (s²+1)/(1+s)²: null exactly at cutoff |
| ALLPASS | IN, 1, 2 | 1, 4, 4 | 120k, 30k, 30k; Rf 180k | (1−s)²/(1+s)²: flat level, phase turns 360° through cutoff |
| HP4 | IN, 1, 2, 3, 4 | 1, 4, 6, 4, 1 | **105k + 50k trim**, 30k, 20k, 30k, 120k; Rf 180k | s⁴/(1+s)⁴: 24 dB/oct high-pass |
| PHASER | IN, 1, 2, 3 | 1, 3, 6, 4 | **105k + 50k trim**, 20k+20k, 20k, 30k; Rf 180k | (s³+3s)/(1+s)³: notches at DC and at √3 × cutoff |

NOTCH and PHASER are rows of Gillet's pole-mixing table for an inverting 2164 core. HP4 and ALLPASS follow from the same algebra (both derived in [`research_notes/…/surges_mods.md`](../../research_notes/Behringer%20Skies%20mod%20points%20and%20firmware/surges_mods.md), Q4).
`verify.py` checks every closed form against its weight sum.

Notes on the outputs:

- All mix outputs are inverted relative to the input, just like the stock HP and BP outputs.
- Every output has 1.5× tap gain, the same passband gain as the stock HP output (51k/33.2k), so levels match the Surges' own outputs.
- An ALLPASS output mixed at equal level with an *inverted* copy of the dry signal notches at the cutoff frequency.

**CV inputs.**

- **FM 2:** a buffered jack (100k to ground when unpatched) feeds a 100k linear attenuverter, built from the buffer and a unity inverter. The wiper buffer then drives 100k into the cutoff summer.
  - At full CW this is exactly the V/OCT input's scale (simulated: −201 mV/V at F_CV, the same as the V/OCT input).
  - Centre is off; full CCW inverts.
- **RES 2:** a 100k attenuator drives a buffer, then 22k into the resonance driver's summing node. Full CW matches the stock RESO CV input exactly (−2.318 V/V).

**Op-amps.** Use five quads with the standard pinout:

| Chip | Sections |
|---|---|
| U1 | four tap followers |
| U2 | follower for LP4, then the −6, −12 and −18 stages |
| U3 | −24 stage, NOTCH, ALLPASS, HP4 |
| U4 | PHASER, then the three FM 2 sections |
| U5 | RES 2 buffer; the other three sections are spare (tie + to GND, − to the output) |

**OPA1679** (16 MHz, the op-amp Ripples 2020 itself uses) is the nominal choice. OPA4172 is fine.

A TL074 works, but HP4 and PHASER cancel large weights against each other, so their summers run at a noise gain of about 25. With a 3 MHz op-amp they drift by up to 0.13 dB at the top of the audio band, against 0.01 dB for the OPA1679 (both simulated).

**Power.** The expander takes its own ±12 V from the bus through a 2×5 header:

- 1N5819 (or BAT54) reverse protection
- 10 Ω + 10 µF filtering on each rail
- 100 nF at each chip

Current draw is about 20 × the op-amp's per-channel quiescent current from its datasheet, plus load current. That is roughly 30–40 mA per rail for TL074/OPA1679-class parts, so check your case's power budget.

## 2. Finding the tap points on your Surges

Do this with the module powered off and unplugged, using a meter in resistance mode. Values are from Ripples 2020. Use the photos to confirm each one.

| Signal | How to find it | Ripples 2020 part |
|---|---|---|
| LP1…LP4 | Find the four small 220 pF caps, each between an op-amp's inverting input and output. The output end is the tap. They are in order: LP*n*'s output reaches the next cell through a 33.2k resistor. LP4 also goes, through 33.2k, to the LM13700/V13700 OTA's inverting input. | C14, C13, C8, C9 on IC2 (OPA1679) |
| FILTER_IN | Output of the input summer: the op-amp whose output feeds the first cell's 33.2k input resistor | IC8C output |
| Cutoff summing node | In continuity mode, follow the V/OCT jack tip to its series **100k** resistor, then follow that resistor's other end to an op-amp inverting input. That pin is the node. Don't trust an ohm reading taken across it in-circuit: parallel paths and the jack's grounded switch lug skew it. | IC6B inverting input (R40) |
| Resonance summing node | The same method from the RESO CV jack tip through its series **22k** resistor | IC6A inverting input (R31) |

With power on, a 100 Hz sine into IN 2 and FREQ turned low, a scope confirms the order. The level drops one step per pole, and the polarity alternates.

**Tap board.** Mount it on a scrap of perfboard taped to the back of the Surges PCB. Keep the leads to the tap pads under about 5 cm. It carries:

- 5 × 1k
- 100k (FM 2)
- 22k (RES 2)
- the JST-PH 10 socket

**Ribbon pinout** (JST-PH 2.0 mm, 10 pins). It deliberately can't mate with a Eurorack power cable.

| Pins | Signal |
|---|---|
| 1, 4, 7 | GND |
| 2 | FILTER_IN |
| 3 | LP1 |
| 5 | LP2 |
| 6 | LP3 |
| 8 | LP4 |
| 9 | FM2_W |
| 10 | Q2_W |

Keep the cable under 20 cm.

## 3. Calibration (two trimmers)

HP4 and PHASER rely on their weights cancelling exactly at DC. Resistor tolerance inside the Surges spoils that cancellation, so each has a 50k 25-turn trimmer in series with 105k on its IN branch.

1. Set RESO fully down and FREQ to about 2 kHz.
2. Feed a 20–30 Hz sine into IN 2.
3. Watch HP4 on a scope, or listen. Adjust **its** trimmer for minimum output.
4. Repeat for PHASER with its trimmer.

That is all. Without a scope, trimming for the quietest low end by ear is close enough.

## 4. What to expect (from `verify.py`)

| | Ideal parts | Realistic build: Surges at 1 % resistors, ±5 % pole spread; expander at 0.1 %; trimmed |
|---|---|---|
| Pole outputs | −3.0/−6.0/−9.0/−12.0 dB at cutoff | same, plus the Surges' own pole spread |
| NOTCH depth at cutoff | < −100 dB | median −36 dB (1st–99th pct −60 … −26 dB) |
| PHASER second notch | < −40 dB (limited by the sweep's frequency steps) | median −29 dB (−57 … −19 dB) |
| HP4 rejection at cutoff/2 | −28 dB | about −24…−28 dB (stock HP2: −14 dB) |
| HP4 rejection at cutoff/4 | −49 dB | about −32…−37 dB (stock HP2: −25 dB) |
| HP4 at cutoff/10 | −80 dB | about −40…−44 dB, the same floor as the stock HP2 |
| Untrimmed HP4 / PHASER DC leakage | 0 | median −32 dB, so the trimmers are worth it |
| Trimmer range needed (99.9 % of builds) | 15k | 3.3k … 29.9k of 0 … 50k: covered |

The honest summary of HP4:

- It gives a clearly steeper corner than the stock HP2, with 8–14 dB more rejection in the octave or two below cutoff.
- It is not a 24 dB/oct slope all the way down. Far below cutoff, pole mismatch inside the Surges sets a floor around −40 dB.
- That limit belongs to pole mixing itself (the Surges' stock HP2 hits the same floor), not to this circuit.

Two more things to know:

- **Resonance.** The IN tap is FILTER_IN, taken before the resonance signal is added. So with resonance up, the outputs that use IN (NOTCH, ALLPASS, HP4, PHASER) bend away from these curves, exactly as the manual says of the stock HP output. The pole outputs simply show the resonant peak.
- **Levels.** A tap carries about 0.3× the IN 2 jack voltage. With 10 Vpp into IN 2, the expander outputs are about 4.6 Vpp.

## 5. BOM (expander board)

Use 0.1 % thin-film for every 10k–300k resistor (Panasonic ERA-xAEB or similar). The mixers need it; the rest just stay level-matched.

| Qty | Part | Where |
|---|---|---|
| 8 | 20k 0.1 % | LP1/LP2/LP3/LP4 stages, HP4, PHASER (×3) |
| 7 | 30k 0.1 % | LP1/LP3 stages, ALLPASS (×2), HP4 (×2), PHASER |
| 2 | 10k 0.1 % | LP2/LP4 stages |
| 5 | 100k 0.1 % | NOTCH (×2), FM 2 pulldown and inverter (×3) |
| 2 | 105k 0.1 % | HP4, PHASER IN branch |
| 2 | 120k 0.1 % | ALLPASS IN, HP4 LP4 |
| 3 | 180k 0.1 % | ALLPASS, HP4, PHASER feedback |
| 1 | 200k 0.1 % | NOTCH IN |
| 1 | 300k 0.1 % | NOTCH feedback |
| 8 | 1k 1 % | output resistors |
| 5 | 1M 1 % | tap-buffer bias |
| 2 | 50k 25-turn trimmer | HP4, PHASER |
| 2 | 100k linear 9 mm pot | FM 2 ±, RES 2 |
| 10 | PJ301M-12 jack | |
| 5 | OPA1679 (or OPA4172 / TL074) | U1–U5 |
| 1 | 2×5 shrouded header, 2 × 1N5819, 2 × 10 Ω, 2 × 10 µF, 10 × 100 nF | power |
| 2 | JST-PH 10-pin socket + cable | ribbon |
| *tap board* | 5 × 1k, 1 × 100k 0.1 %, 1 × 22k 1 %, perfboard | inside the Surges |

These counts are generated from the netlist (44 expander resistors, 7 on the tap board, 17 op-amp sections).

## 6. Re-running the checks

```sh
sudo apt install ngspice python3-numpy
python3 hardware/surges-expander/sim/verify.py     # exits 1 if anything fails
node hardware/panels/build.mjs surges-expander     # panel DRC + DXF/SVG
```

Change a value in `surges_expander.cir`, re-run, and the checks tell you whether the responses still hold.
