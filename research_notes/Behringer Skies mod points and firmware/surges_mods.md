# Behringer SURGES (0720-ADH) / Mutable Instruments Ripples 2020: circuit, mod points and mods beyond maffez.com

Research date: 2026-12-06. Method notes: the Ripples 2020 schematic (ripples_v90, dated 16/12/2019, cc-by-sa, Emilie Gillet) was read directly from the open-source files: the Eagle `.sch` and `.brd` files and the `Ripples.xlsx` BOM in the eurorack repo, plus the rendered PDF schematic in the Mutable documentation repo. Statements marked **[schematic]** were checked against those files. **[inference]** marks my own circuit analysis or math, not a published claim. **[community]** marks unverified user or forum reports. Several web hosts could not be reached from this session (DNS blocked or proxy 403): electricdruid.net, mutable-instruments.net, community.vcvrack.com, tindie.com, synthtopia.com, gearnews.com, manua.ls, pichenette.readthedocs.io, electori.co.jp, and the Behringer QSG PDF on cdn.mediavalet.com. Content from those hosts comes from search-result snippets only and is flagged as such.

Key source URLs used throughout:
- Schematic PDF (v90): https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf
- Eagle files (v40 original, v90 2020): https://github.com/pichenettes/eurorack/tree/master/ripples/hardware_design/pcb
- BOM for both versions: https://github.com/pichenettes/eurorack/blob/master/ripples/hardware_design/Ripples.xlsx
- Ripples 2020 manual: https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md
- Ripples original (v1) manual: https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_original/manual.md
- Gillet, "SSM2164 4-pole with pole-mixing" (Shruthi 4PM theory): https://pichenettes.github.io/mutable-instruments-diy-archive/static/documents/pole_mixing.pdf
- maffez mods page: https://maffez.com/?page_id=2235

## Q1. What is on the Ripples 2020 (v90) schematic?

### Takeaway
Ripples 2020 has no LM13700 filter core and no discrete expo converter. The four poles are a CoolAudio V2164 quad VCA, each cell wrapped in an OPA1679 transimpedance integrator (33.2k / 220p). The 2164's internal dB-linear (exponential) control law serves as the expo converter, and there is no temperature compensation. One LM13700 OTA closes the resonance loop, takes the input-compensation signal, and acts as a soft limiter. The second LM13700 OTA is the LP-output VCA. Two MMBT3906 PNPs are linear V-to-I converters that set the OTA bias currents. HP and BP are made by pole mixing with resistor networks, and the DPDT slide switch SW1 picks the BP and LP variants.

### Cited Findings
**Active parts and BOM (v9.0)**
- v9.0 BOM [schematic/BOM] — [BOM](https://github.com/pichenettes/eurorack/blob/master/ripples/hardware_design/Ripples.xlsx):
  - IC1: V2164 quad VCA (CoolAudio V2164M, SOIC16).
  - IC2, IC7, IC8: OPA1679 quad op-amp (TSSOP14).
  - IC3, IC4: LM4040 10 V shunt references, C grade (0.5%, 100 ppm).
  - IC5: LM13700 dual OTA (TI LM13700M/NOPB).
  - IC6: TL074 quad op-amp.
  - Q1, Q2: MMBT3906 PNP.
  - D5, D6: BZT585B3V3T zeners.
  - D3, D4, D7, D8: 1N4148WT.
  - D9–D14: TDK "Ceradiode" B72500D160H60 jack protection.
  - L1, L2: EMI ferrite beads. P1: resettable fuse. D1, D2: 1N5819HW.
  - Passives: 33.2k, 16.2k and 1.50k resistors are 0.1% thin-film (Panasonic ERA-2AEB). C8, C9, C13 and C14 are 220p C0G at ≤2%.
  - Board: 4-layer PCB, 39.4 x 106.7 mm.
- Pots and trimmer [BOM] — [BOM](https://github.com/pichenettes/eurorack/blob/master/ripples/hardware_design/Ripples.xlsx):
  - R16 and R29 are 10k linear Alpha 9 mm pots with 15 mm shafts. The schematic labels them 10kB.
  - R51 and R52 are 10k linear "TT" pots with 25 mm shafts and markers.
  - R41 is a 5k, 25-turn, horizontal-adjust Murata PV36X502C01B00 trimmer.
  - SW1 is a DPDT slide switch.
  - LED1 is a 3 mm "baby pink" LED and LED2 a 3 mm "mint green" LED, both in Bivar LED holders.
- v4.0 (original Ripples) BOM for comparison [BOM] — [BOM sheet "Ripples v4.0"](https://github.com/pichenettes/eurorack/blob/master/ripples/hardware_design/Ripples.xlsx):
  - ICs: TL072 x2, TL074 x2, V2164 (IC2), LM13700 (IC4), LM4040 5.0 V reference, MMBT3906 x2.
  - Three 10k pots (R7, R18, R33), a 5k trimmer (R100), no switch, no LEDs.
  - 1% thick-film resistors on a 2-layer PCB.
  - So the 2020 revision kept the V2164 + LM13700 architecture. It moved to OPA1679 op-amps, 0.1% thin-film parts, 10 V references, ESD protection, the IN1 drive stage, LEDs and the slope switch.

**Filter cells (V2164)**
- Each pole [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - An input resistor (R20, R1, R5, R13 = 33.2k) feeds a V2164 cell input (IC1A, IC1D, IC1C, IC1B).
  - The cell's output current goes into an OPA1679 integrator (IC2B, IC2C, IC2D, IC2A) with a 220p feedback cap (C14, C13, C8, C9).
  - A 33.2k resistor (R7, R2, R8, R15) feeds each pole's output back to its own cell input.
  - Each cell input also has a series 510 Ω + 560p network to ground (R6/C1, R3/C3, R4/C4, R11/C5).
  - The pole outputs are net-labelled LP1, LP2, LP3, LP4.
- Gillet's theory for this cell type — [pole_mixing.pdf](https://pichenettes.github.io/mutable-instruments-diy-archive/static/documents/pole_mixing.pdf):
  - The 2164 obeys iout = iin·10^(−3/2·vc), and its input pin sits at ground potential.
  - The cell is "an inverting 1-pole low-pass filter".
  - "With R = 33kΩ … and C = 220pF, a frequency range of 22Hz to 22kHz can be obtained with vc varying from 2.0V to 0.0V."
- Manual quotes — [Ripples 2020 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md):
  - "The filtering is achieved by a high-quality quad VCA. An OTA in the filter feedback path brings the resonance under voltage control, and also serves as a soft-limiter to ensure a clean self oscillation."
  - Cutoff range "From 20Hz to 20kHz".

**Cutoff CV, expo conversion, V/OCT trimmer**
- CV summer IC6B (TL074) [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf). It sums three inputs:
  - V/OCT jack J5 through R40 100k.
  - The FREQ pot R16 (10kB, wired between GND and REF_−10) through R36 100k.
  - FM from J2: R59 100k feeds the R52 10kB attenuverter, which works with the IC6C inverter (R37 100k). The result enters the summer through R39 100k.
- Summer feedback and output [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - Feedback is R38 16.2k in series with trimmer R41 5k (wired as a rheostat), with C25 560p across it.
  - The output leaves through diode D4 (1N4148) as net F_CV, which goes straight to the four V2164 control pins.
  - D3 (1N4148) clamps the op-amp output to the summing node.
  - There are no expo transistors, no tempco resistor and no heater.
- Calibration and tracking — [Ripples 2020 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md):
  - Procedure: FREQ at 10 o'clock, RES at maximum, nothing patched to the inputs. Patch a calibrated keyboard CV into V/OCT, listen to the LP output, and adjust "the trimmer resistor on the side of the circuit board" until octaves are correct.
  - "The filter is designed to track well over 4 octaves, but is not temperature-stabilized."
- [inference] The 2164 control law (10^(−1.5·vc) ≈ 30 dB/V) works out to about 0.2 V per octave at the control pin. The summer's gain is −(16.2k + 0…5k)/100k, i.e. −0.162 to −0.212. A 1 V/oct input therefore needs about 20.1k of feedback, which sits inside the trimmer range. That is why only scale can be trimmed and there is no separate offset trim.
- [inference] The FREQ pot spans 0 to −10 V into R36, giving 0 to +2 V at F_CV. That matches the 2.0 V → 0 V span Gillet gives for 22 Hz to 22 kHz.
- [inference] D4 only lets the op-amp drive F_CV positive. So the cells can never go above 0 dB gain, which caps the cutoff near 1/(2π·33.2k·220p) ≈ 21.8 kHz.
- [inference] The 2164's control constant drifts with temperature, as for any bipolar log/antilog core, and nothing in v90 compensates for it. That is consistent with the manual's "not temperature-stabilized".

**Resonance (LM13700 OTA1)**
- OTA1 inputs and output [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - Inverting input: LP4 through R26 33.2k, with R27 1.50k to GND.
  - Non-inverting input: FILTER_IN through C16 4.7µ and R25 33.2k, with R22 1.50k to GND. This is the passband/loudness-compensation path.
  - The output current goes to the first cell's input node.
  - The bias current I_RESO comes from Q1 (MMBT3906), driven by IC6A (TL074), a linear V-to-I stage.
  - Into IC6A: Q_CV jack J3 through R31 22k, and the RES pot R29 (10kB from REF_+10) through R33 51k. Feedback is R32 51k with C21 560p.
  - The linearising diodes and the Darlington buffers of the LM13700 (IC5BUF1/2) are not used.
- Resonance behaviour — [Ripples 2020 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md):
  - "Self-oscillation occurs at about 75% of the course of this potentiometer."
  - The original v1 manual says about 80%, and that Q CV above +5 V is compressed — [v1 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_original/manual.md).
- The 2020 blurb: "Unlike many classic 4-pole designs, this filter does not suffer from 'loudness drop' when resonance is increased" — [Ripples 2020 blurb](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/original_blurb.md).
- [inference] The OTA amplifies the difference (FILTER_IN − LP4) and injects it at the filter input. Adding input in proportion to resonance is what removes the passband drop. The OTA's ±tens-of-mV linear input range, set by the 33.2k/1.5k ÷23 dividers, is the soft limiter.
- [inference] This analysis supports two maffez mods:
  - Switching C16/R25 turns compensation off.
  - A 6.8–8.2k resistor from the R26/R27 junction to ground puts about 1.23–1.27k in parallel with R27's 1.5k. That cuts LP4 feedback by roughly 16–18%.

**Input stage (IN1 drive, IN2 clean, LEDs)**
- IN1 path [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - J1 → R58 100k → node with R61 1.50k to GND → top of the LEVEL pot R51 (10kB). The bottom of R51 goes to GND via R55 (0 Ω).
  - R51's wiper drives the inverting input of IC8D (OPA1679).
  - IC8D feedback is R54 100k + R68 51k in series, shunted by back-to-back BZT585B3V3T 3.3 V zeners D5/D6. This is the soft clipper.
  - IC8D output → R48 30k → IC7B unity inverter (R50 30k) → R56 30k into the summer.
- IN2 path [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf): J4 → R64 68k → node → R57 30k into the summer.
- Summer [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf): IC8C with R60 30k ∥ C31 22p. Its output is net FILTER_IN, which feeds R20 into the first cell, plus the resonance-compensation and HP mixers.
- LEDs [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - LED1 (pink) is driven by IC8A from IC8D's output through R69 22k, with R70 10M to VCC and R53 6.8k. It indicates IN1 level after the drive stage.
  - LED2 (mint green) is driven by IC8B from the IN2 node after R64, with R62 6.8k. It indicates IN2 level.
  - Both drivers use a 1N4148 (D7/D8) in an anti-parallel feedback path.
- Manual on the inputs — [Ripples 2020 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md):
  - IN1 level: "The gain ranges between 0 and 5. With a high gain, a modular-level signal will soft-clip".
  - "input 2 is always clean and matches the tonal character of Ripples mkI".
- [inference] The absolute IN1 maximum gain is about 151k/100k ≈ 1.5×. IN2's gain is 30k/(68k+30k) ≈ 0.31×. The manual's "0 to 5" is therefore IN1 relative to the clean mkI-level IN2 (1.51/0.306 ≈ 4.9).
- [inference] This explains why maffez's "lower R58" mod raises drive: input current scales with 1/R58. Zener clipping sets in around ±4 V at IC8D's output.

**Outputs and pole mixing in the stock circuit**
- All three output stages use OPA1679 inverting summers, each with a 1.0k output resistor (R65, R66, R67) [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf).
- HP2_OUT (J7), stage IC7D:
  - Inputs: FILTER_IN through R46 33.2k, LP2 through R45 33.2k, and LP1 through R44 ∥ R42 (2 × 33.2k, i.e. weight 2).
  - Feedback: R43 51k ∥ C26 22p.
  - The HP is always 2-pole. Weights are 1, 2, 1 on input, LP1, LP2.
- BP_OUT (J8), stage IC7C, selected by SW1A:
  - Position A1 (BP2): LP2 through R17 33.2k plus LP1 through R18 33.2k.
  - Position A3 (BP4): LP4 through R14 16.2k, LP3 through R9 ∥ R10 (16.2k × 2), and LP2 through R12 16.2k. Weights are 1, 2, 1 on LP2, LP3, LP4.
  - Feedback: R49 100k ∥ C30 22p.
- LP path: SW1B selects LP2 (B1) or LP4 (B3) → C17 4.7µ → R24 100k → OTA2 (IC5 OTA2) non-inverting input, with R23 1.50k to GND (R28 1.50k grounds the inverting input). There is no un-VCA'd LP output.
- LP_VCA_OUT (J9): the OTA2 output current goes into transimpedance stage IC7A (R47 68k ∥ C27 22p).
- VCA CV [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - J6 → R34 39k → IC6D, with a R35 10M offset from REF_−10 and R30 39k feedback. Q2 (MMBT3906) produces I_VCA.
  - J6's normal lug is fed from REF_+10 through R63 16.2k.
- Manual on the outputs — [Ripples 2020 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md):
  - "0V silences the signal; 5V applies a unitary gain… A 7V signal is applied to this input if no patch cable is inserted."
  - "The slope of the HP output varies with resonance, while the slope of the BP and LP output is adjusted with the [B] switch."
- [inference] The VCA normal is 10 V × 39k/(16.2k+39k) ≈ 7.07 V, which matches the manual's 7 V.
- [inference] The HP mixer uses FILTER_IN, the signal before resonance is summed in, rather than the actual cell-1 input. The pole-mixing math is therefore only exact at zero resonance, which explains why the HP slope "varies with resonance".

**Normalisation and power**
- Jack normals [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - IN1 (J1), IN2 (J4), FM (J2), V/OCT (J5) and Q CV (J3) all have their switch lug (P2) tied to ground. They are effectively un-normalled.
  - Only the VCA CV (J6) is normalled, to about 7 V via R63.
- [inference] There is no normalisation from IN1 to IN2, and the LEVEL CV is the VCA CV jack J6. maffez's feedback mod works by lifting J1's grounded normal lug.
- Power and references [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - Supply: ferrite beads L1/L2 (Würth 742792664), PTC P1, and 1N5819HW Schottkys D1/D2 for reverse protection. Bulk caps are C6/C10 22µ.
  - REF_+10 and REF_−10 come from LM4040 10 V shunts IC4/IC3 with 820 Ω (R21/R19) and 100n decoupling.
- Draw is 35 mA on each rail — [manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md).

**Original Ripples (v1, v4.0 PCB) differences**
- Outputs were BP2, LP2, LP4 and LP4>VCA, with no HP. Controls were RES, cutoff and FM attenuverter only, there was one DC-coupled input, and the VCA stage was AC-coupled — [v1 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_original/manual.md).
- The 2020 version added the IN1 drive input and the HP output, made the BP/LP slope switchable, and kept a clean IN2 — [2020 blurb](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/original_blurb.md).

### Inferences
- **Mod-relevant net labels on v90:**
  - FILTER_IN (summer output).
  - LP1–LP4 (OPA1679 integrator outputs, all low impedance).
  - F_CV (shared control bus for all four 2164 cells).
  - I_RESO and I_VCA (OTA bias currents).
  - REF_+10 and REF_−10.
- **Easy, low-risk tap points:**
  - LP1–LP4 and FILTER_IN are op-amp outputs.
  - F_CV is a single node that sets cutoff for all cells, so external CV could be injected at the IC6B summing node through an extra 100k resistor.
- **Cell signs:** every cell inverts, so LP1 and LP3 are polarity-inverted relative to LP2, LP4 and the input. Any pole tap used as a standalone output will have alternating polarity. That matters if you sum the taps passively.
- **What "2/4 pole" means:** the slope switch changes only the BP mixer (SW1A) and the VCA source (SW1B). The filter core always runs all four poles.

### Gaps
- The binary Eagle 5 format could not be machine-netlisted here, so connectivity was read visually from the PDF render. Exact OTA pin-level hookups (pins 1/16 bias, the diode pins) were not double-checked against the `.brd`.
- No V2164 datasheet was fetched, so its exact tempco and the 2164 control-pin input impedance are not quoted.

## Q2. Behringer SURGES specifics: does it match Ripples 2020? Teardowns, parts, issues, calibration

### Takeaway
Behringer markets SURGES as "Based on Mutable Instruments Ripples". Its feature set (IN1 level/overdrive, two mixed inputs, HP/BP/LP, a 2/4-pole switch on BP and LP, VCA on LP, 35 mA/35 mA, "2164 and 13700") matches Ripples 2020, not v1. I found no published teardown, gut shots, reference-designator list or Behringer schematic. Behringer designators should be assumed to differ from Mutable's until a board is inspected. Behringer quotes 18 Hz–18 kHz, against Mutable's 20 Hz–20 kHz.

### Cited Findings
- Behringer product page claims — [Behringer 0720-ADH](https://www.behringer.com/products/0720-ADH):
  - "Based on Mutable Instruments Ripples".
  - "Purely analog… based on classic 2164 and 13700 semiconductors".
  - Frequency range "18 Hz to 18 kHz".
  - "level knob on input 1 overdrives the signal when pushed".
  - "Inputs 1 and 2 mix together".
  - HP/BP/LP outputs with "slope of the band-pass and low-pass output… switchable (2-pole or 4-pole)" and voltage-controlled gain on LP.
  - Loudness compensation with resonance.
  - 35 mA on +12 V and 35 mA on −12 V.
  - The page does not mention LEDs, the trimmer or normalisation.
- Retailer spec listings give each output as "3.5 mm TS jack, impedance 1 kohm" (search snippet) — [Musician's Friend](https://www.musiciansfriend.com/keyboards-midi/behringer-surges-multi-mode-filter-for-eurorack/m17625000000000). [inference] 1 kΩ is the same output impedance as Mutable's R65/R66/R67.
- ModularGrid lists 8 HP, 41 mm deep, 35 mA/35 mA (search snippet) — [ModularGrid](https://modulargrid.net/e/behringer-surges).
- Calibration (search snippets; the PDF itself could not be downloaded here):
  - The official QSG V1.0 has a "V/OCT CALIBRATION" section saying the cover must be removed and a screwdriver used on the trimmer underneath — [Behringer QSG PDF](https://cdn.mediavalet.com/aunsw/musictribe/1VpXdW2OPEGtK9Rj_mTB5Q/iLEPXuGhK0yMEKtokbRTOg/Original/QSG_BE_0720-ADH_SURGES_WW.pdf).
  - A manual mirror adds that only competent personnel should do it — [manua.ls](https://www.manua.ls/behringer/surges/manual).
  - [inference] The trimmer is therefore not panel-accessible on SURGES, as on Ripples 2020, where it is "on the side of the circuit board" — [Ripples 2020 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md).
- Press coverage (search snippets):
  - Synthtopia: "a straight clone of the Ripples, with a few compromises in build quality (smaller knobs, no panel washers)". Shipping news dated 2024-10-24 — [Synthtopia](https://www.synthtopia.com/content/2024/10/24/behringer-surges-eurorack-module-a-clone-of-the-mutable-instruments-ripples-now-shipping/).
  - A Synthtopia commenter notes Mutable's cc-by-sa-3.0 licence allows commercial reuse.
  - Synth Anatomy: an 8 HP clone of "Ripples v2" at a $49 street price, compared with other Ripples clones at "109€ (Tunefish Modular…) to 199€ (After Later Audio)" — [Synth Anatomy](https://synthanatomy.com/2024/12/behringer-surges-49-mutable-instruments-ripples-analog-multimode-filter-clone.html).
  - SURGES was first announced in April 2023 alongside the Marbles clone "Chaos" — [Synth Anatomy 2023](https://synthanatomy.com/2023/04/behringer-chaos-and-surges-new-mutable-instruments-marbles-and-ripples-clones.html).
- [community] A user review reports that jacks and knobs wobble a little, the panel can flex when a cable is pulled, and the sound is good for the price (search snippet) — [Trustpilot/Gear4music](https://www.trustpilot.com/review/www.gear4music.com/product/behringer-surges-multi-mode-filter-for-eurorack-67a339b73938a66f814a5822).
- [community] Some reviewers criticise the panel graphics; one called it "the worst-looking module" (search snippet) — [gearnews](https://www.gearnews.com/behringer-surges/).
- Searches for SURGES-specific tracking, resonance or noise complaints, trimmer issues or mods returned only retail listings. No forum thread was found (searches via the WebSearch tool, Dec 2026).

### Inferences
- **Which part to buy for repairs:** "2164 and 13700" plus the identical feature set strongly suggest SURGES uses the same core topology as ripples_v90. CoolAudio (V2164, V13700) is a Music Tribe sister company, and Mutable's own BOM already specifies CoolAudio V2164M — [BOM](https://github.com/pichenettes/eurorack/blob/master/ripples/hardware_design/Ripples.xlsx). That SURGES uses V2164 and V13700 is plausible but **unverified**.
- **Mapping maffez's mods to SURGES:** maffez's v90 designators (R58, C16/R25, R26/R27, C17, R24, J1, J9) cannot be assumed on a SURGES board. Identify nodes by function instead:
  - R58 = the series resistor from the IN1 jack tip into the level pot.
  - R26/R27 = the 33.2k/1.5k divider from LP4 into the OTA inverting input.
  - C16/R25 = the 4.7µ cap + 33.2k from the input summer to the OTA non-inverting input.
  - C17/R24 = the 4.7µ + 100k from the slope switch into the second OTA.
  - Verify each by tracing to the LM13700/V13700 pins.
- **Panel LEDs:** Ripples 2020 has two panel LEDs (pink LED1 = IN1 level, green LED2 = IN2 level) per BOM and schematic. Whether SURGES keeps both is unverified here because no SURGES panel photo or manual text was read.
- **Frequency spec:** Behringer's 18 Hz–18 kHz may reflect different trim or measurement conventions rather than a circuit change. Unverified.

### Gaps
- No SURGES teardown, gut shot, PCB photo, Behringer schematic or service manual was found. SMD vs through-hole construction, op-amp choice (OPA1679 vs cheaper parts) and reference-designator mapping are all unknown.
- The QSG PDF and the Japanese QSG (https://www.electori.co.jp/behringer/assets/manuals/SURGES_クイックスタートガイド.pdf) could not be downloaded (proxy 403 / DNS). Exact calibration steps, trimmer location and the LED descriptions in Behringer's own manual remain unconfirmed.
- No reports were found of SURGES tracking range, temperature drift, noise or failure modes.

## Q3. Other Ripples/SURGES mods beyond maffez (filter modes, HP slope, FM, resonance CV, tracking)

### Takeaway
Outside maffez, I found almost no documented hardware mods for Ripples 2020 or SURGES. The main published derivative is Soft Synthetics' "Raspberry Ripples" remix, which exposes per-pole outputs plus the input+resonance signal, with a pole-mixing expander called Flake. Every other mod below is derived from the v90 schematic and Gillet's pole-mixing theory and is marked [inference]. None are community-tested.

### Cited Findings
- Raspberry Ripples VCFA (search snippets; tindie could not be fetched) — [Tindie: Raspberry Ripples](https://www.tindie.com/products/soft_synthetics/raspberry-ripples-experimental-vcf-for-eurorack/); [ModularGrid](https://modulargrid.net/e/other-unknown-raspberry-ripples):
  - "a remix of Mutable Instruments Ripples".
  - It "provides outputs for each pole of the low pass filter core (6, 12, 18, 24 dB/octave slopes), plus an output for the unfiltered signal mixed with resonance".
- Flake (search snippets) — [Tindie: Flake](https://www.tindie.com/products/soft_synthetics/flake-pole-mixing-expander-for-raspberry-ripples/); [ModularGrid: Flake](https://modulargrid.net/e/soft-synthetics-flake):
  - A 3 HP pole-mixing expander on a 2x5 IDC header, which carries power and all the inputs.
  - Modes: "2- and 4-pole high pass, band pass, notch, all-pass, and a 2-stage phaser", and "9 additional filter responses including a double notch".
  - DIY build needs 9 PJ302 jacks.
- A VCV Rack thread, "Pole Mixing and Mutable Instruments Ripples (2020) clone", discusses adding pole mixing to a software Ripples 2020 clone (search snippets) — [VCV Community](https://community.vcvrack.com/t/pole-mixing-and-mutable-instruments-ripples-2020-clone/24398):
  - The original poster wants HP2 and pole options.
  - A reply suggests outputting individual poles or adding a mix input.
  - Gillet's pole-mixing paper is cited.
- A ModWiggler thread, "MI Ripples, how do you like it?", exists but returned no mod content in the snippets — [ModWiggler](https://www.modwiggler.com/forum/viewtopic.php?t=137803&start=75).
- From the schematic: the HP output is hard-wired 2-pole (R42–R46 into IC7D), and SW1 is DPDT with both poles already used (BP mixer and VCA source) [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf).

### Inferences (untested mod ideas derived from the v90 schematic; adapt designators for SURGES)
- **HP 2/4-pole switch:**
  - HP4 needs input + LP1..LP4 with weights 1, 4, 6, 4, 1 into an inverting summer.
  - Add LP3 (weight 4) and LP4 (weight 1) branches, and change LP1 to 4 and LP2 to 6.
  - This needs a 3PDT or 4PDT replacement for SW1, or a separate toggle that switches resistor sets into IC7D's summing node.
  - Example set with R0 = 100k: in 100k, LP1 25k, LP2 16.7k, LP3 25k, LP4 100k. Scale IC7D's feedback to restore level.
  - The 0.1% thin-film 33.2k resistors and 2% C0G caps in v90 help pole matching, which HP4 is sensitive to.
- **Notch / allpass / phaser outputs:** add an extra OPA1679/TL07x inverting summer fed from FILTER_IN and LP1–LP4. Weight sets are in Q4. This is the same "individual pole outputs" tap maffez uses, plus a mixer.
- **Notch via the stock BP:** classic notch = input − BP. Because the BP out (J8) is an inverting mix, external summing of IN plus BP_OUT at the right gain (BP2 peak gain ≈ 100k/33.2k × ½ ≈ 1.5) gives an approximate notch. This can be done patch-only with a mixer.
- **Exponential vs linear FM switch:**
  - There is no separate expo converter, since F_CV feeds the 2164 control law directly. So "linear FM" would need a VCA-style multiplier on the control signal or a linear control path, which is not trivial.
  - The feasible mod is extra FM inputs: another 100k resistor into the IC6B summing node, which is the inverting input. That gives an additional fixed-scale CV input. Add an attenuator or attenuverter as for R52/IC6C.
- **Resonance CV attenuator:**
  - Q_CV enters IC6A through R31 22k. Insert a 100k pot as a voltage divider before R31 (jack tip → pot → wiper → R31), or put a pot in series with R31.
  - Current scale is +4 V at the jack bringing self-oscillation (v1 manual) — [v1 manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_original/manual.md).
- **Resonance limiting and character:** maffez's R27-parallel mod is the main lever. Increasing R26 has the same effect. Changing the R22/R27 1.5k dividers changes the OTA's linear range, and so the soft-limiting point and self-oscillation amplitude.
- **Self-oscillation tracking:**
  - There is no tempco, so warm-up drift is inherent.
  - Trimming R41 at the operating temperature helps.
  - A thermal fix would need a tempco resistor in the R38 feedback leg (+3300 ppm/°C type) thermally coupled to the V2164. That is untested and unsourced for Ripples.
  - The manual claims good tracking over 4 octaves — [manual](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/manual.md).
- **Clean LP output (no VCA):** tap SW1B's common (B2) through about 1k to a new jack. This is simpler than maffez's VCA-insert mod when only a direct LP2/LP4 out is wanted.
- **IN1 feedback alternative:** maffez wires J1's normal to J9 via 33k. An alternative is HP_OUT or BP_OUT into J1's normal, for "Sallen-Key-ish" colour, with the level pot as the amount. Untested.

### Gaps
- No ModWiggler, Reddit, Lookmumnocomputer or Mutable-forum thread documenting Ripples 2020 or SURGES hardware mods (other than maffez) surfaced in searches. Those forums could not be fetched directly (VCV community DNS-blocked; ModWiggler content not in snippets).
- Raspberry Ripples' exact schematic changes (resonance, drive, which Ripples version it is based on) could not be read (tindie blocked).

## Q4. Pole-mixing recipes (LP1–LP4 + input → HP, BP, notch, allpass)

### Takeaway
Gillet's own 4PM document gives the exact weights for an inverting 2164 four-pole core like Ripples. Because each cell inverts, all weights are positive resistor conductances into one inverting summer, and no extra inverters are needed. In Ripples terms the taps are [IN = FILTER_IN, LP1, LP2, LP3, LP4]. Ripples' stock outputs already match Gillet's HP2, BP2 and BP4 rows, which validates the mapping.

### Cited Findings
- Gillet's derivation — [pole_mixing.pdf](https://pichenettes.github.io/mutable-instruments-diy-archive/static/documents/pole_mixing.pdf):
  - The mixed response for weights a, b, c, d into an inverting summer is H = a/(1+s) − b/(1+s)² + c/(1+s)³ − d/(1+s)⁴.
  - "Notice the alternating signs. This is because our SSM2164 based 1-pole cell is inverting… the only thing to add for the mixing are resistors feeding into the virtual ground of a summing op-amp".
  - Any numerator xs³+ys²+zs+t over (1+s)⁴ is realised by solving a = x, 3a−b = y, 3a−2b+c = z, a−b+c−d = t.
  - Bypassing the first stage gives the (1+s)³ family.
- Gillet's mode table — [pole_mixing.pdf](https://pichenettes.github.io/mutable-instruments-diy-archive/static/documents/pole_mixing.pdf). Weights are a, b, c, d; "first LP disabled" means the first tap is effectively the input.

  | Mode | a b c d | First LP stage |
  |---|---|---|
  | LP1 | 0 1 0 0 | disabled |
  | LP2 | 0 1 0 0 | enabled |
  | LP3 | 0 0 0 1 | disabled |
  | LP4 | 0 0 0 1 | enabled |
  | HP1 | 1 1 0 0 | disabled |
  | HP2 | 1 2 1 0 | disabled |
  | HP3 | 1 3 3 1 | disabled |
  | BP2 | 1 1 0 0 | enabled |
  | BP4 | 0 1 2 1 | enabled |
  | Notch | 1 2 2 0 | disabled |
  | Phaser = 1 − (1−s)³/(1+s)³ | 1 3 6 4 | disabled |

  "Leftover" modes are the same weights with the first LP enabled: HP2+LP1, HP3+LP1, Notch+LP1, Phaser+LP1.
- Electric Druid's Xpander-derived coefficients (search snippet; page DNS-blocked) — [Electric Druid](https://electricdruid.net/multimode-filters-part-2-pole-mixing-filters/):
  - Example sets, attributed to the Xpander service manual: 18 dB allpass {1,3,6,4,0}, 12 dB notch {1,2,2,0,0}, 18 dB highpass {1,3,3,1,0}.
  - The Xpander/Matrix-12 had eight basic responses, varied by disconnecting the first stage.
  - A notch can be made by mixing an allpass response with the input.
  - Note: Electric Druid's "allpass {1,3,6,4}" is the same set Gillet calls "Phaser" (input + allpass → notches). Its transfer function is not flat-magnitude.
- [community] On synth-diy, David Moylan describes the Xpander "All Pass / 1P LP or 'Phaser'" mode as having weights 1 3 6 4 with an off-centre notch, and reports that 1 3 4 2 centres the notch — [SDIY 2017](https://synth-diy.org/pipermail/synth-diy/2017-November/158203.html).
- A KVR thread asks for Xpander variant coefficients and cites service-manual pp. 26–27 — [KVR](https://www.kvraudio.com/forum/viewtopic.php?p=8194372).
- Ripples' stock mixers match Gillet's rows [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf):
  - HP2 = IN, LP1, LP2 at 1, 2, 1.
  - BP2 = LP1, LP2 at 1, 1.
  - BP4 = LP2, LP3, LP4 at 1, 2, 1.

### Inferences (my math; all weights are conductance ratios into an inverting summer; resistor = R0/weight)
- **Ripples tap convention:** IN, LP1, LP2, LP3, LP4, where LPn = (−1)ⁿ·IN/(1+s)ⁿ. A weight vector w gives H = −Σ wₙ·LPₙ/IN (overall sign is irrelevant).
- **Recipes using Ripples taps (IN, LP1, LP2, LP3, LP4):**

  | Response | Weights (IN, LP1, LP2, LP3, LP4) | Transfer function |
  |---|---|---|
  | LPn | that tap only | 1/(1+s)ⁿ |
  | HP1 | 1, 1, 0, 0, 0 | s/(1+s) |
  | HP2 (stock) | 1, 2, 1, 0, 0 | s²/(1+s)² |
  | HP3 | 1, 3, 3, 1, 0 | s³/(1+s)³ |
  | HP4 | 1, 4, 6, 4, 1 | s⁴/(1+s)⁴; binomial, needs the IN tap, which Ripples has and 4PM lacked |
  | BP2 (stock) | 0, 1, 1, 0, 0 | s/(1+s)² |
  | BP4 (stock) | 0, 0, 1, 2, 1 | s²/(1+s)⁴ |
  | HP2·LP1 (asymmetric BP) | 0, 1, 2, 1, 0 | s²/(1+s)³; same as Gillet's "HP2+LP1" row |
  | Notch | 1, 2, 2, 0, 0 | (s²+1)/(1+s)²; zero exactly at cutoff s = j |
  | Notch + LP1 | 0, 1, 2, 2, 0 | (s²+1)/(1+s)³ |
  | Allpass 1 | 1, 2 | (s−1)/(1+s) |
  | Allpass 2 | 1, 4, 4 | (1−s)²/(1+s)² |
  | Allpass 3 | 1, 6, 12, 8 | −(1−s)³/(1+s)³ |
  | Allpass 4 | 1, 8, 24, 32, 16 | general pattern: weights C(n,k)·2ᵏ |
  | Phaser / notches | 1, 3, 6, 4, 0 | ∝ (s³+3s)/(1+s)³ = IN + allpass3 → notch at s = j√3 |

- **Practical caveats:**
  - Allpass and HP4 sets have large weight ratios (up to 32:1), so they are sensitive to resistor and pole mismatch.
  - With resonance > 0, the IN tap is not the actual cell-1 drive signal, because the OTA current is summed at the cell input and not into FILTER_IN. Responses that use IN (HP, notch, allpass) deform with resonance, as the manual notes for HP.
  - For resonance-exact mixing, a tap of the cell-1 input current would be needed. That node is a virtual ground, so it is not directly tappable as a voltage.

### Gaps
- The Oberheim Xpander service-manual coefficient table and the full Electric Druid / Shruthi 4PM web pages could not be fetched (DNS-blocked). Their tables are cited from snippets and from Gillet's PDF only.
- No measured frequency responses of these recipes on Ripples or SURGES hardware were found.

## Q5. Expanders or companion modules for Ripples/SURGES

### Takeaway
Neither Mutable Ripples (either version) nor Behringer SURGES has an expander header or official expander. The JP1 2x5 header on v90 is power only. The only pole-mixing expander found (Flake) is for the third-party Raspberry Ripples remix, not stock Ripples or SURGES.

### Cited Findings
- v90 has a single 2x5 boxed header, JP1 (M05X2SHD), wired to VCC/VEE/GND through the beads, PTC and diodes. There is no other connector [schematic] — [v90 PDF](https://github.com/pichenettes/mutable-instruments-documentation/blob/main/docs/modules/ripples_2020/downloads/ripples_v90.pdf); [BOM](https://github.com/pichenettes/eurorack/blob/master/ripples/hardware_design/Ripples.xlsx).
- Flake connects to Raspberry Ripples "via the 2x5 IDC connector on the back… which provides power and all the inputs" (search snippet) — [Tindie: Flake](https://www.tindie.com/products/soft_synthetics/flake-pole-mixing-expander-for-raspberry-ripples/).
- Behringer's page mentions no expander — [Behringer 0720-ADH](https://www.behringer.com/products/0720-ADH).
- Other Ripples clones exist (Tunefish Modular; After Later Audio), priced 109–199 € per Synth Anatomy (search snippet) — [Synth Anatomy](https://synthanatomy.com/2024/12/behringer-surges-49-mutable-instruments-ripples-analog-multimode-filter-clone.html).

### Inferences
- **DIY expander:** a "Flake-style" expander for SURGES or stock Ripples would need a new header carrying FILTER_IN, LP1–LP4 and ±12 V. That is the maffez pole-output mod wired to an IDC header instead of jacks, with mixing done on the expander. Q4's weight table applies directly.

### Gaps
- No commercial or DIY expander specifically for Mutable Ripples 2020 or Behringer SURGES was found.
