# Behringer Skies, Surges, Four LFO, Steps: mods, hidden controls, custom firmware

Research notes to go with the replacement panels in [`hardware/panels/`](../hardware/panels/README.md).
Each module has these sections:

1. **What's already in there:** features that are easy to miss.
2. **Firmware:** official updates and third-party firmware, with how sure we are.
3. **Hardware mods:** what can be added with a soldering iron.

Confidence tags:

- ✅ **Documented:** manufacturer, firmware author or source code.
- 🟡 **Community-reported:** forum posts; reasonable but unverified.
- ❔ **Unknown:** nobody has published it; treat as an experiment.

> Modding voids the warranty. Flashing third-party firmware can brick a module (Parasites' own docs
> mention a ~1 % bricking risk with some older builds). Before flashing anything, keep a copy of the
> stock firmware so you can roll back.

---

## Summary

| module | is a clone of | official update path | third-party firmware | hardware mods |
|---|---|---|---|---|
| **Steps** (0720-ADI) | Mutable Instruments Stages | audio WAV into CV 6 ✅ | **qiemem multi-mode Stages firmware works** 🟡 | none needed; Ouroboros VCO is built in ✅ |
| **Surges** (0720-ADH) | Mutable Ripples (2020) | none (analog) | n/a | **7 documented circuit mods** ✅ (12 HP panel provided) |
| **Skies** (0720-ADM) | Mutable Clouds | USB-C + SynthTribe app ✅ | none known ❔ | none published ❔ |
| **Four LFO** (0720-ACN) | Xaoc Batumi + Poti | micro-USB on PCB + SynthTribe ✅ | Batumi firmware is MIT; Four LFO port unknown ❔ | none published ❔ |

The best returns: put **qiemem on Steps** (no tools needed), and do the **Surges pole-output and VCA mods**.

---

## Steps

### Built in ✅

From Behringer's quick start guide:

- **Looping:** hold a MODE button for **2 s**. Holding two or more buttons loops the selected group.
- **Tunable VCO on any step:** hold its MODE button for **more than 3 s**.
  - The slider tunes it; mid-travel is C4, and the slider LED's flashing shows how close you are to the note.
  - SHAPE/TIME picks the waveform: triangle → saw → blended saw/square → variable-width pulse.
  - The output is bipolar, ±5 V.
- **Additive VCO ("Ouroboros"):** link the module to itself, from its own rear output header or TRS jack to its own input.
  - Step 1: the slider is coarse tune, SHAPE/TIME is fine tune, and the CV input tracks 1 V/oct.
  - Steps 2–6: sliders set each harmonic's amplitude; SHAPE/TIME sets its frequency ratio.
  - Output 1 is the mix; outputs 2–6 are the individual harmonics.
  - The MODE buttons cycle sine / triangle / square / saw / 25 % pulse / 10 % pulse. A GATE input "pings" its harmonic.
  - This is Stages' [Ouroboros easter egg](https://pichenettes.github.io/mutable-instruments-documentation/modules/stages/secrets/).
- **Chaining:** up to 6 modules over the rear 3-pin headers or **TRS** jacks. The left connector is the input, the right is the output. Link them left to right, with the power off.
- **Sequencer tricks:** the first step's type sets the sequencer's behaviour.
  - A ramp makes it a 0–1 V quantised sequencer.
  - A hold gives the full 0–8 V range, unquantised.

### Official firmware updates ✅

Behringer's update is an audio file (download it from the [product page](https://www.behringer.com/products/0720-ADI)):

1. Disconnect all patch cables.
2. Connect the audio player to the **CV input of step 6**.
3. Set **slider 6 to about 50 %**. It acts as the input gain.
4. **Hold step 6's MODE button while powering up.**
5. Play the file at about 75 % volume. The output LEDs act as a VU meter: 3–4 lit is ideal, all red means too quiet. The slider LEDs chase while it loads.

This is Mutable's Stages audio bootloader. The same button, slider and CV-in combination is in
`stages/bootloader/bootloader.cc` of [pichenettes/eurorack](https://github.com/pichenettes/eurorack),
which is why Stages firmware loads on Steps.

### qiemem multi-mode firmware 🟡 (works on Steps per several reports)

[qiemem/eurorack](https://github.com/qiemem/eurorack) is a Stages firmware built on joeSeggiola's multi-mode fork.
Get the [latest WAV](https://github.com/qiemem/eurorack/releases/latest); the
[README with the full control tables](https://github.com/qiemem/eurorack/blob/bipolar/stages/README.md)
links Philip Belesky's cheatsheet.

ModWiggler users report it running on Behringer Steps, including six chained units with no issues
([Steps thread](https://www.modwiggler.com/forum/viewtopic.php?t=290565),
[Stages alt-firmware thread](https://www.modwiggler.com/forum/viewtopic.php?t=235787)).
One user saw a very dim red mode LED after flashing; flashing again fixed it.

**Six modes.** Hold a button for **5 s** to switch; the choice survives power-off.

1. **Segment generator.** Stock Stages with v1.2 and the extended sequencer, plus:
   - **Bipolar** LFOs, steps and holds: hold the button and wiggle the pot.
   - **LFO range:** hold the button and move the slider.
     - Bottom: 2 min–2 Hz.
     - Middle: 0.125–32.7 Hz (stock).
     - Upper: 8 Hz–2 kHz.
     - Very top: band-limited audio-rate oscillator.
   - **Envelope range:** hold the button and move the slider. Fast is 1 ms–2.2 s; slow is 16 s–13 min.
   - **Re-trigger off** for ramps: Maths/Serge-style function generator, clock divider, subharmonics.
   - **Quantised** step/hold segments: chromatic, major or pentatonic. The slider transposes in key, which also selects the mode.
   - **Resettable LFOs:** hold the button while you patch the gate.
2. **Advanced segment generator.** Adds a 4th segment type, *random*:
   - double-scroll chaotic attractor
   - Turing-Machine-style shift register
   - random LFO, from stepped through smooth to random walk, up to audio-rate noise
   - clocked random LFO

   Also: independent rise/fall slew (doubles as an envelope follower), and attenuverter segments.
3. **Six independent DAHDSR envelopes.**
4. **Six identical DAHDSR envelopes,** all set from one set of controls.
5. **Harmonic oscillator** (Ouroboros) with frequency-range control. It can also run as 6 harmonically related LFOs.
6. **Harmonic oscillator, alternate controls.**

Caveats:

- Looping toggles after a **1 s** hold with qiemem, versus 2 s in Behringer's firmware. All button timings follow qiemem's tables, not the Behringer quick start guide.
- Flashing clears the module's settings. Right after flashing it may cycle green/orange/red until you power-cycle it.
- **Chaining:** modules chain only when they run compatible firmware and are both in mode 1, or both in mode 2. Modes 3–6 split a chain. Modules on stock firmware are ignored.
- A "flipped" build exists for mounting Stages upside-down. Use the normal build on Steps.
- **Roll back** by playing Behringer's own update WAV.

**Panel:** `steps-qiemem` has the same holes as `steps`, with the six mode names printed under the buttons.

### Panels

🟡 Forum reports say Mutable Stages panels and Stages DIY panels **don't fit Steps**: the button and LED arrangement
differs. Use `hardware/panels/layouts/steps.json`.

---

## Surges

Surges is analog, a clone of Mutable Ripples (2020). Behringer's page lists "2164 and 13700".
In Ripples 2020 ([schematic and BOM](https://github.com/pichenettes/eurorack/tree/master/ripples)):

- **Filter poles:** four cells of a V2164 VCA chip, each feeding an OPA1679 integrator. This is not an OTA ladder.
- **LM13700:** one half runs the resonance loop and passband compensation; the other is the output VCA.
- **SW1:** selects LP2 or LP4 into that VCA (and BP2/BP4 for the BP output).

It has no firmware. Every mod below is a circuit change.

### Hardware mods ✅ (maffez)

Source: [maffez synth mods, *Mutable Instruments Ripples Modifications*](https://maffez.com/?page_id=2235).
It is written against Mutable's **Ripples 2020 schematic (ripples_V90)**, and the author asks that it be used for
non-commercial purposes only. The part numbers below are Mutable's. **Behringer's designators and
values will differ: trace each node on your Surges board before soldering.**

| mod | what you do (Ripples 2020 designators) | panel part (`surges-mod`) |
|---|---|---|
| **More IN 1 drive** | Lower R58 (100 k): wire 47 k–100 k across the IN 1 jack tip lug and the IN 1 pot wiper. | none |
| **Filter feedback** | Lift J1's (IN 1) normal lug from ground and wire it through **33 k** to the VCA OUT tip (J9). With nothing plugged into IN 1, IN 1 GAIN becomes the feedback amount. maffez demonstrates a −6 dB response with it. | none (IN 1 GAIN pot) |
| **Reso-compensation on/off** | SPST switch between C16 (4.7 µF) and R25 (33.2 k). Off = the bass thins out as resonance rises, like a classic ladder filter. | `COMP` toggle |
| **Limit resonance** | 6.8 k–8.2 k from the R26/R27 junction to ground, optionally through an SPST switch. | `LIMIT` toggle |
| **Individual pole outputs** | Tap the LP1, LP2, LP3 cap/amp junctions. Quick version: 4.7 µF + 1 k to a jack. Buffered version: quad op-amp, pole → 47 k → + input, 100 k (optionally ‖ 22 pF) feedback, 1 k series output. LP4 is the stock LP output. | `-6 dB` `-12 dB` `-18 dB` jacks |
| **Pole mixing** | Mix pole outputs externally (or with an internal mixer) to make notch, band-pass and other responses. | (uses the pole jacks) |
| **VCA insert** | Lift C17 (4.7 µF) from its SW1B pad. Wire the pad to a switched jack's **normal** lug and C17 to its **tip**. Unpatched, it works as stock; patched, the LEVEL VCA processes any signal. | `VCA IN` jack |
| **VCA drive** | Replace R24 (100 k) with a wire. Put **10 k + a 100 k pot** (the author was trying 200 k) in series between SW1 and C17. Turn it up for a gritty, acid-style VCA overdrive. | `DRIVE` pot |

**Panel:** `surges-mod` is 12 HP. It keeps the stock 8 HP layout and adds a 4 HP column for the
mod parts: two toggles, a pot and four jacks, wired to the PCB with flying leads. maffez sketched
a similar 4 HP extension.

### Expander: LIQUID X 🧪 (designed and simulated, not yet built)

[`hardware/surges-expander/`](../hardware/surges-expander/) is a 10 HP companion module. It connects over a 10-pin ribbon to a small tap board inside the Surges and adds:

- **Buffered pole outputs:** −6, −12, −18 and −24 dB/oct, polarity-corrected, with LP4 skipping the VCA.
- **Pole-mix outputs:** NOTCH, PHASER, HP4 and ALLPASS.
- **FM 2** (attenuverter) and **RES 2** (attenuator) CV inputs, injected at the Surges' own summing nodes.

The circuit is a SPICE netlist checked by `sim/verify.py` against the pole-mixing maths, the CV scaling and a tolerance Monte Carlo. The panel is `hardware/panels/layouts/surges-expander.json`.

It replaces the jack half of the `surges-mod` column (the `-6/-12/-18 dB` jacks). The toggles, DRIVE and VCA IN mods still need that column, or a stock-width panel plus the expander.

---

## Skies

### Built in ✅

From Behringer's quick start guide and Mutable's [Clouds secrets](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/secrets/):

- **Four processing modes:** hold **PARAMETER for 5 s**. One of the four LEDs lights red; press PARAMETER to cycle.
  1. granular (default)
  2. pitch-shift / time-stretch
  3. looping delay
  4. spectral processor

  Clouds has the same 4 modes behind the same long press. The knobs take on different jobs in modes 2–4.
- **Buffer save/load** with SAVE/LOAD (choose a memory slot with PARAMETER), and **audio-quality selection** under PARAMETER.
- **Calibration (V/OCT):**
  1. Unpatch everything except V/OCT, and connect a well-calibrated keyboard.
  2. Hold **SAVE/LOAD** and press **PARAMETER**. The first two LEDs flash orange.
  3. Play **C2** (1 V) and press SAVE/LOAD. All four LEDs flash orange.
  4. Play **C4** (3 V) and press SAVE/LOAD. Calibration is done.
- **Firmware:** the front-panel **USB-C** port plus Behringer's **SynthTribe** app. The current version is **v1.0.5** (29 Sept 2025), which fixed mode 2 (pitch-shifter/time-stretcher).

### Third-party firmware ❔ (none known)

The Clouds alternative firmwares are Clouds-specific:

- [Parasites](https://mqtthiqs.github.io/parasites/clouds.html) adds Oliverb and Resonestor.
- Kammerl's Beat Repeat.
- [Superparasites](https://github.com/patrickdowling/superparasites) has all 8 modes, but only for Grayscale's Supercell/Microcell. Its README says it is *not compatible with other Clouds hardware*.

None has been reported on Skies. Clouds firmware loads through an audio bootloader; Skies updates
over USB with SynthTribe, and the Skies MCU, pin mapping and whether the bootloader accepts
unsigned images are unpublished. Running Parasites on Skies would mean porting the drivers and
flashing over SWD. That is a real project, not a download.

### Hardware ideas ❔

There are no published Skies circuit mods. The Clouds-derivative path is Grayscale's
[Supercell](https://grayscale.info/supercell/), a 34 HP redesign with:

- dedicated blend knobs with CV
- input/output VCAs
- separate V/Oct and linear pitch
- a manual TRIG button
- a random CV source

These are new hardware *and* firmware, not mods.

**Panel caveat:** Skies jacks are reported to use plastic retention clips, not threaded
bushings. Measure the jack body before cutting, and keep the FREEZE ring/LED and the USB-C
opening (both are in `skies.json`).

### Companion: GRANULAR X 🧪 (designed and simulated, not yet built)

[`hardware/skies-companion/`](../hardware/skies-companion/) is a 12 HP module that needs no access inside Skies: it patches into the front-panel jacks. It adds:

- a **TRIG** button, and a **TRIG in** that squares up any gate above 2 V
- a latching **FREEZE** toggle, a **footswitch** jack and a **FREEZE in**
- **four attenuverters**, each a ±5 V manual offset when nothing is patched
- a **+6 dB stereo output** stage (IN R normalled to IN L)

The circuit is a SPICE netlist checked by `sim/verify.py`. The panel is `hardware/panels/layouts/skies-companion.json`.

Internal mods and custom firmware wait on board photos: see the [board photo guide](board-photo-guide.md).

---

## Four LFO

### Built in ✅

From Behringer's quick start guide; the [Batumi](https://xaocdevices.com/main/batumi/) UI is the same:

- **Modes** via the MODE button: FREE → QUAD (90/180/270°) → PHASE → DIVIDE. The three F·P·D inputs take ±5 V CV in every mode.
- **Precision ("zoom") mode:** **hold MODE**. The mode LED flashes and the faders make fine adjustments around their centre point. When you exit, the LED keeps flashing until the faders catch up.
- **RESET/SYNC jacks**, with the MODE switch on RESET:
  - In FREE mode each jack resets its own LFO.
  - In QUAD, PHASE or DIVIDE:
    - **RST 1** resets all four LFOs.
    - **RST 2** pauses all four.
    - **RST 3** reverses all four.
    - **RST 4** steps the ASSIGN waveform for all four, overriding the ASSIGN switch until the mode changes.
  - In SYNC, each jack syncs its LFO to an external clock.
- **ASSIGN switch:** one waveform for all four ASSIGN outputs (ramp, saw, triangle or trapezoid; these are Batumi's choices). The SINE and SQUARE outputs are fixed.
- **Firmware:** a **micro-USB socket on the PCB edge** next to the MODE switch, plus the SynthTribe app. It isn't reachable from the front, so the panel needs no opening.

### Third-party firmware ❔

The original Batumi firmware is open source under **MIT**
([github.com/poffy/batumi](https://github.com/poffy/batumi), by Matthias Puech). The VCV Rack port
[Kobuleti](https://github.com/betobala/Kobuleti) runs it unmodified and documents the UI above.

Whether Batumi firmware, or a modified build of it, runs on the Four LFO is **unknown**. Behringer
merged the Batumi and the Poti expander into one 14 HP module, and the MCU, pinout and DAC wiring are unpublished. The
[ModularGrid thread](https://modulargrid.net/e/forum/posts/index/12259) asks exactly this, with no answer.

**Before trying:** dump the stock image first, if the MCU's read protection allows it.

Context, stated neutrally: Behringer's use of the Batumi design is disputed. The firmware's MIT
licence permits reuse; critics point out that the hardware, UX and panel layout were copied
without Xaoc's blessing (see the ModularGrid thread and
[Synth Anatomy](https://synthanatomy.com/2023/04/behringer-four-lfo-a-ripoff-of-the-xaoc-devices-batumi-quad-lfo.html)).

---

## Sources

- **Behringer product pages and quick start guides:**
  - [SKIES 0720-ADM](https://www.behringer.com/products/0720-ADM)
  - [SURGES 0720-ADH](https://www.behringer.com/products/0720-ADH)
  - [FOUR LFO 0720-ACN](https://www.behringer.com/products/0720-ACN)
  - [STEPS 0720-ADI](https://www.behringer.com/products/0720-ADI)
  - Skies firmware release notes v1.0.5 (on the Skies product page)
- **Mutable Instruments documentation:**
  - [Clouds secrets](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/secrets/)
  - [Stages secrets](https://pichenettes.github.io/mutable-instruments-documentation/modules/stages/secrets/)
  - [Stages firmware](https://pichenettes.github.io/mutable-instruments-documentation/modules/stages/firmware/)
  - [Designing PCB panels](https://pichenettes.github.io/mutable-instruments-documentation/tech_notes/designing_pcb_panels/)
  - source code: [pichenettes/eurorack](https://github.com/pichenettes/eurorack)
- **Third-party firmware:**
  - qiemem: [repo](https://github.com/qiemem/eurorack), [releases](https://github.com/qiemem/eurorack/releases/latest)
  - [joeSeggiola releases](https://github.com/joeSeggiola/eurorack/releases)
  - [Parasites](https://mqtthiqs.github.io/parasites/clouds.html)
  - [Superparasites](https://github.com/patrickdowling/superparasites)
  - [Batumi firmware](https://github.com/poffy/batumi)
  - [Kobuleti](https://github.com/betobala/Kobuleti)
- **Mods:**
  - [maffez: Ripples modifications](https://maffez.com/?page_id=2235)
  - [Grayscale Supercell](https://grayscale.info/supercell/)
- **Forums** (ModWiggler is behind Cloudflare; these were read through search results):
  - [Behringer Steps thread](https://www.modwiggler.com/forum/viewtopic.php?t=290565)
  - [Alternative firmwares for Stages](https://www.modwiggler.com/forum/viewtopic.php?t=235787)
  - [ModularGrid: Behringer Four LFO](https://modulargrid.net/e/forum/posts/index/12259)
- **Eurorack panel standard:** [Doepfer A-100 mechanical details](https://doepfer.de/a100_man/a100m_e.htm)
