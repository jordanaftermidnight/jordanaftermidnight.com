# Clouds-family hardware mods and derivative designs, and how they transfer to Behringer SKIES (0720-ADM)

Research date: 2026-12-06. Note on access: grayscale.info, forum.mutable-instruments.net, synthtopia.com and manualmachine.com could not be reached from this research session because the network blocked them, and ModWiggler is behind Cloudflare. For those sites, the findings below rely on search-result snippets, which are marked "(snippet)". To make up for this, much of the detail comes straight from the open-source firmware repositories (Mutable `eurorack`, `superparasites`, `jakplugg/Monsoon`). Those were cloned and read directly.

## Q1. Stock Clouds BLEND behaviour and the I/O architecture that limits what a mod can do

### Takeaway
The manual and the firmware agree. One BLEND knob and one BLEND CV jack drive whichever of four parameters is selected with the button: dry/wet, stereo spread, feedback or reverb. In the firmware the CV is applied only to the selected parameter. When you switch to another parameter, the CV modulation on the old one slowly fades to zero, so you cannot have independent CV on each sub-parameter without changing the firmware. Clouds samples exactly 10 ADC channels. Position and Density sum the knob and the CV in analog onto one ADC channel each. Size, Texture, Blend and Pitch have a separate knob channel and CV channel, which the firmware sums.

### Cited Findings
- The BLEND knob controls one of four parameters: dry/wet, stereo spread, feedback or reverb. Pressing the Blend parameter/Audio quality button cycles through them, and a green LED briefly shows the current one. The manual says the BLEND CV input "can control one of the following functions depending on the active blending parameter." — [Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- The BLEND knob uses catch-up behaviour. When the knob and the stored value differ, turning the knob moves the value in small steps until they match. Settings are saved and restored at power-up. — [Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- In firmware, `UpdateBlendParameters()` sets the CV target to `cv` only for the selected blend parameter and to `0` for the other three. The smoothing coefficient is 0.1 for the selected parameter and 0.002 for the others, so CV on a de-selected parameter decays slowly to zero. The CV is read as `-ADC_BLEND_CV * 2.0f` (inverted input stage). — [clouds/cv_scaler.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/cv_scaler.cc)
- The ADC channel list is POSITION_POTENTIOMETER_CV, DENSITY_POTENTIOMETER_CV, SIZE_POTENTIOMETER, SIZE_CV, PITCH_POTENTIOMETER, V_OCT_CV, BLEND_POTENTIOMETER, BLEND_CV, TEXTURE_POTENTIOMETER and TEXTURE_CV. That is 10 channels, and Position and Density each have only a combined pot+CV channel. — [clouds/drivers/adc.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/adc.h), [clouds/cv_scaler.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/cv_scaler.cc)
- Texture and Size are computed as knob minus CV (`texture -= TEXTURE_CV*2`, `size -= SIZE_CV`) and then clamped to 0..1. Pitch is the quantized knob value plus V/Oct × calibrated scale, clamped to ±48 semitones. — [clouds/cv_scaler.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/cv_scaler.cc)
- The FREEZE and TRIG gates are read as active-low GPIOs (PB7 = freeze, PB6 = trigger) through an inverting input stage. A rising edge on the freeze gate sets freeze and a falling edge clears it. The trigger is edge-detected and delayed to line up with ADC latency. — [clouds/drivers/gate_input.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/gate_input.cc), [clouds/cv_scaler.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/cv_scaler.cc)
- All CV inputs are calibrated for ±5 V. Voltages outside that range are tolerated but clamped. INPUT GAIN ranges from -18 dB to +6 dB. The four LEDs act as an input VU meter by default and as an output meter while freeze is on, and "Soft-clipping occurs when the last LED is on." — [Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- The hardware is an STM32F4 at 168 MHz (`FAMILY = f4xx`, `F_CPU = 168000000L`) with a WM8731 codec over I2C/I2S. — [clouds/makefile](https://github.com/pichenettes/eurorack/blob/master/clouds/makefile), [clouds/drivers/codec.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/codec.cc)
- The Clouds hardware design files (Eagle .sch/.brd v3.0, BOM xlsx, panel) are published under `clouds/hardware_design`. — [GitHub eurorack/clouds/hardware_design](https://github.com/pichenettes/eurorack/tree/master/clouds/hardware_design)
- Pichenettes, quoted in a ModWiggler search snippet, said that almost everybody asked for independent, simultaneous control of the blend parameters, and that the shared-knob design was one he is "not proud of". (snippet) — [ModWiggler "companions to the Mutable Instruments Clouds"](https://www.modwiggler.com/forum/viewtopic.php?t=167468)

### Inferences
- Any attenuator or attenuverter in front of a Clouds CV jack is purely external and analog, so it works with stock firmware. Because Position and Density are summed in analog before the ADC, an attenuverter could also be placed inside the module on those two nets. For Size, Texture, Blend and V/Oct the knob and CV are separate ADC readings, so only the jack signal itself can be conditioned.
- Giving each blend sub-parameter its own knob or CV needs both new ADC inputs and a firmware change. With stock firmware, the most you can do is put a fixed CV on the single BLEND jack, and it only acts on the currently selected parameter.
- The stock code shows how many ADC channels the stock firmware reads, not how many the MCU has free. The pin map (ADC1 channels 0–7, 10, 11) leaves other STM32F405 ADC pins potentially free. That is why Monsoon could add four blend channels with a firmware port (see Q3).

### Gaps
- The Clouds .sch is in Eagle's old binary format and could not be parsed here. Component-level details of the output stage (gain resistors, op-amp part numbers) were not confirmed from the schematic.
- The Clouds manual's quality-settings table is an image and was not extracted.

## Q2. Known Clouds DIY / hardware mods (output level, input gain, attenuverters, buttons, footswitch, LEDs, etc.)

### Takeaway
There is no well-documented, widely shared single-module mod for Clouds output level, attenuverters or per-blend CV. The community mostly met these needs with external modules (attenuators, VCAs, mixers) or by moving to expanded derivatives (Monsoon, Supercell, Microcell, Typhoon). The low output level is by design, to leave headroom for dense grains and feedback. The only component-level hint found for the output stage is a DIY troubleshooting reference to the feedback resistors of the output op-amps (R48/R49 in that builder's notes).

### Cited Findings
- **Low output level, by design.** On the Mutable forum, the reply to an owner's question was that the output is quieter than the input "to make room for very dense clusters of grains and/or feedback". (snippet) — [MI forum: Clouds output level](https://forum.mutable-instruments.net/t/clouds-output-level/8340); related thread [MI forum: Braids and clouds, low output levels?](https://forum.mutable-instruments.net/t/braids-and-clouds-low-output-levels/13111)
- **Output-stage resistors (DIY troubleshooting, not a published mod).** A DIY builder with a very quiet output was told to check the feedback resistor pairs on the output op-amps, which they identified as R48 and R49. The thread does not confirm that changing them was the fix. (snippet) — [ModWiggler "Mutable Clouds diy... files on the git repository" p.30](https://www.modwiggler.com/forum/viewtopic.php?t=133272&start=875)
- **Limiter / auto-gain.** Another thread found that the output limiter applies gain reduction when grain density is high, and that resetting auto gain helped. One user's "low output" turned out to be a stereo-cable cancellation problem. (snippet) — [ModWiggler mutable instruments clouds p.22](https://www.modwiggler.com/forum/viewtopic.php?t=127999&start=650)
- **Low output on clones too.** A Monsoon (Clouds clone) owner reported low output and asked whether that was normal. (snippet) — [ModWiggler: Clouds clone Monsoon with low level output](https://www.modwiggler.com/forum/viewtopic.php?t=223432)
- **Lack of attenuverters.** Users noted that external attenuation is "particularly important with Clouds which does not have attenuverters on its CV inputs". The usual answer is external attenuators or VCAs, and one user runs Frames outputs into the CV inputs. (snippet) — [ModWiggler "companions to the Mutable Instruments Clouds"](https://www.modwiggler.com/forum/viewtopic.php?t=167468)
- **Patch-level blend ideas.** Ideas from users include gating the dry/wet Blend for glitchy bursts, and an envelope follower through an attenuverter back into Blend to tame feedback. These are patches, not hardware mods. (snippet) — [ModWiggler "companions to the Mutable Instruments Clouds"](https://www.modwiggler.com/forum/viewtopic.php?t=167468)
- **Supercell output gain.** The Supercell design adds about +6 dB of output gain over Clouds, which confirms that the designers saw output level as a weak point worth fixing in hardware. (snippet) — [ModWiggler Supercell thread](https://www.modwiggler.com/forum/viewtopic.php?t=198179)
- **Behringer Skies attenuators.** Synth Anatomy's reviewer regretted that Behringer "didn't expand the module with attenuators or other options", so Skies keeps the stock Clouds front end. — [Synth Anatomy: Behringer Skies](https://synthanatomy.com/2025/06/behringer-skies-a-clone-of-the-mutable-instruments-clouds.html)

### Inferences
- A **manual TRIG button or a FREEZE footswitch jack** can be added purely in analog. Wire a momentary switch that puts a positive gate voltage (for example +5 V from a regulated rail, through a series resistor) on the tip of the TRIG or FREEZE jack, or add a second jack in parallel with the existing one. The firmware only sees the GPIO behind the inverting gate buffer, so it cannot tell the difference. For FREEZE, a latching footswitch held high gives freeze-while-high. This matches the jack behaviour described in the manual. This is inferred from the gate driver code, not from a published mod.
- **Output-level boost.** Raising the gain of the output op-amp stage (feedback/input resistor ratio) is analog-only. On Clouds it would mean changing the output-stage resistors, possibly R48/R49 per the DIY thread, but that is unverified. The same change could move soft-clipping and noise. A safer route that needs no internal changes is an external +6 dB stage or a mixer with gain.
- **Input gain** is already a front-panel analog control on Clouds (-18 to +6 dB per the manual). Making the gain range wider is again a resistor-ratio change in the input stage.
- I found **no published "Clouds feedback mod", "external clock mod", or "LED mod"** as hardware modifications. Parasites and Beat Repeat add clock-like behaviour in firmware, through the TRIG input.

### Gaps
- No Tindie kit or blog was found that sells a "Clouds attenuverter expander" or a "dedicated blend knob" retrofit for the original 18 HP Clouds. Search coverage of ModWiggler, Reddit and the MI forum was limited to snippets.
- The resistor values in the Clouds output and input stages, and any published "gain boost" values, could not be confirmed. The MI forum and the ModWiggler thread text could not be fetched.
- I found no maffez.com or similar blog with step-by-step Clouds hardware mods.

## Q3. Derivative hardware and what each added (analog front-end vs firmware)

### Takeaway
The derivatives split into two hardware families. The first is Clouds-compatible boards on an STM32F405-class MCU: uBurst, Monsoon and the many uClouds/Smog-style 8 HP clones. The second is Grayscale's Supercell-platform boards on an STM32F427: Supercell, Microcell/Storm/nanoCell and Typhoon. Any derivative that gives the blend parameters their own controls needs firmware changes. Monsoon uses modified Clouds/Parasites/Beat Repeat builds, and Supercell needs SuperParasites/Supercell Core. Size-only redesigns like uBurst run stock firmware.

### Cited Findings
- **uBurst (Jakplugg, 8 HP).** It "simply shrunk down the functionality of Clouds into 8HP. There were no other changes." It uses trimmer-style pots and runs Stock, Parasites or Beat Repeat firmware. — [After Later Audio: Understanding Clouds and Its Derivatives](https://afterlateraudio.com/blogs/news/understanding-clouds-and-its-derivatives)
- **8 HP variants: uBurst, uClouds SE, Smog.** Users describe all three as 8 HP versions of the original Clouds. (snippet) — [ModWiggler: Clouds clones are they all the same?](https://www.modwiggler.com/forum/viewtopic.php?t=271726)
- **Monsoon (Jakplugg, 12 HP).** It has separate controls (sliders) and CV inputs for the four blend functions. The slider LEDs show incoming CV only, driven in hardware by 4 LM321 op-amps. They are unipolar but can be swapped for bicolour LEDs to show bipolar CV. The old blend-select button now switches the 4 LEDs between input monitoring and blend amounts. The firmware is Stock, Parasites and Beat Repeat "modified for Monsoon by Tom Burns". — [jakplugg/Monsoon README](https://github.com/jakplugg/Monsoon); firmware: [boourns/eurorack monsoon_firmwares_v1](https://github.com/boourns/eurorack/releases/tag/monsoon_firmwares_v1)
- Monsoon "expanded upon the uBurst design with dedicated knobs and CV inputs for the four blend options" and needs its own special firmware builds. — [After Later Audio](https://afterlateraudio.com/blogs/news/understanding-clouds-and-its-derivatives)
- **Supercell (Grayscale, 34 HP).** It has dedicated knobs, CV inputs and attenuverters for Feedback, Panning (spread), Mix (dry/wet) and Space (reverb). It adds input and output VCAs with level indicators or VU meters, and mute switches. When a VCA CV is patched, the level knobs act as offsets. — [Perfect Circuit: Supercell](https://www.perfectcircuit.com/grayscale-supercell-aluminum.html); [Gearnews](https://www.gearnews.com/grayscales-supercell-eurorack-module-breathes-new-life-into-clouds) (snippet); [VCV Grayscale changelog](https://vcvrack.com/Grayscale-changelog): in VCV the VCA inputs were made "additive to IN/OUT level knobs instead of multiplicative, in order to match hardware" (snippet)
- After Later Audio says Supercell "uses a different microcontroller". The SuperParasites source confirms the MCU: `MCU = STM32F427_437xx`, with linker scripts `stm32f427x_flash*.ld`. — [After Later Audio](https://afterlateraudio.com/blogs/news/understanding-clouds-and-its-derivatives); [superparasites supercell/makefile](https://github.com/patrickdowling/superparasites/blob/master/supercell/makefile)
- **Microcell / Storm / nanoCell (14 HP).** These have "all of the functionality of Supercell (minus the attenuverters)" in 14 HP and run SuperParasites or Supercell Core. SuperParasites builds a `MICROCELL` variant from the same code, because of "a small hardware difference (inverted pots)". — [After Later Audio](https://afterlateraudio.com/blogs/news/understanding-clouds-and-its-derivatives); [superparasites README](https://github.com/patrickdowling/superparasites)
- **Typhoon (Jakplugg / After Later Audio, 16 HP).** It "merges together all of the features from Microcell with the friendly layout of Monsoon". It runs SuperParasites or Supercell Core and adds stereo VCAs and input/output mutes. — [After Later Audio blog](https://afterlateraudio.com/blogs/news/understanding-clouds-and-its-derivatives); [After Later Audio Typhoon product page](https://afterlateraudio.com/products/typhoon) (snippet)
- SuperParasites "is **not** compatible with other hardware versions of Clouds". It "has platform-specific drivers and a custom linker script", and it merges Parasites with the Beat Repeat modes for 8 modes in total. — [superparasites README](https://github.com/patrickdowling/superparasites)
- Perfect Circuit's retrospective says Monsoon "expanded the layout of the uBurst while adding clutch sliders". (snippet) — [Perfect Circuit: Mutable Instruments Clouds Retrospective](https://www.perfectcircuit.com/signal/mutable-clouds-retrospective)
- **Behringer Skies.** It is an 18 HP clone of Clouds with "freeze, buffer memory, three alternative modes and CV inputs". Its only confirmed hardware addition is a front-panel USB-C port for firmware updates. Behringer has released firmware V1.0.5, dated 29 Sept 2025. — [Behringer 0720-ADM](https://www.behringer.com/products/0720-ADM); [Synth Anatomy](https://synthanatomy.com/2025/06/behringer-skies-a-clone-of-the-mutable-instruments-clouds.html); [Release notes V1.0.5](https://cdn.mediavalet.com/aunsw/musictribe/CT1cQwR3Z0SQxHlIiqJJuQ/-PahRsiRCE6zopaMZR0EDw/Original/Release-Notes_0720-ADM_SKIES_V1.0.5_2025-09-18_Rev-1.pdf)

Summary table (analog vs firmware, built from the findings above):

| Design | HP | Additions | Analog-only parts | Needs firmware |
|---|---|---|---|---|
| uBurst / uClouds / Smog | 8 | Size reduction, trimmer pots | Everything (same circuit) | No (stock / Parasites / Beat Repeat) |
| Monsoon | 12 | 4 blend sliders + 4 blend CV jacks; CV-indicator LEDs | CV-indicator LEDs (LM321 drivers) | Yes: extra ADC channels for blend (Monsoon builds by Tom Burns) |
| Supercell | 34 | 4 blend knobs + CV + attenuverters; in/out VCAs; mutes; meters; V/Oct and separate pitch CV; random CV; +6 dB out | VCAs, mutes, attenuverters, gain stages | Yes: STM32F427 platform, separate blend ADC channels, meters, random DAC, linear pitch input |
| Microcell / Storm / nanoCell | 14 | Supercell features minus attenuverters | VCAs, mutes | Yes (SuperParasites MICROCELL variant) |
| Typhoon | 16 | Microcell features in Monsoon-style layout, stereo VCAs, mutes | VCAs, mutes | Yes (SuperParasites / Supercell Core) |
| Behringer Skies | 18 | USB-C firmware update | n/a | Closed firmware (Behringer V1.0.x) |

### Inferences
- uBurst shows that Clouds' analog front end can be rebuilt freely as long as the MCU pin and ADC mapping stays the same. Monsoon shows that adding ADC inputs, even on the same MCU family, breaks firmware compatibility.
- Because Skies firmware is closed and only Behringer updates it, any Monsoon- or Supercell-style per-blend control on Skies would need either Behringer support or custom firmware. Custom firmware would only be possible if Skies' MCU, pinout and bootloader turn out to be Clouds-compatible, and that has not been verified.

### Gaps
- I could not reach grayscale.info, so official Supercell and Microcell spec pages (jack list, output level, current draw) were not read directly.
- "Kammerl Clouds" is a firmware (Beat Repeat), not hardware. I found no separate hardware design by that name.
- I found no source describing AliExpress Clouds clones beyond the generic uClouds/Smog mentions. I found no evidence of an Arturia Clouds-derived hardware product.

## Q4. Which Supercell features need firmware and which are analog-only

### Takeaway
The SuperParasites source shows that the per-blend knobs and CVs, the separate linear Pitch CV, the in/out VU meters and the random CV source are all firmware features on new hardware: an STM32F427, two ADCs, and a DAC driven as a noise source. The input/output VCAs, mutes, attenuverters and extra output gain are analog. The firmware only reads the output-VCA level so it can scale the meter.

### Cited Findings
- The Supercell CV ADC (ADC1) channels are POSITION_CV, DENSITY_CV, GRAIN_POTENTIOMETER, GRAIN_CV, PITCH_CV, SPREAD_CV, FEEDBACK_CV, REVERB_CV, BALANCE_CV, TEXTURE_CV, VOCT_CV and VCA_OUT_LEVEL. — [superparasites supercell/drivers/adc.h](https://github.com/patrickdowling/superparasites/blob/master/supercell/drivers/adc.h)
- A second ADC (ADC2, "used for scanning pots") reads 8 pots: POSITION, PITCH, DENSITY, TEXTURE, BALANCE (dry/wet), SPREAD, FEEDBACK and REVERB. — [superparasites supercell/drivers/pots_adc.h](https://github.com/patrickdowling/superparasites/blob/master/supercell/drivers/pots_adc.h)
- In firmware, each blend parameter is computed independently as pot + CV×2, clamped (for example `dry_wet = BALANCE_POT + BALANCE_CV*2`). Pitch = quantized pot + VOCT×calibrated scale + PITCH_CV×24 semitones. — [superparasites supercell/cv_scaler.cc](https://github.com/patrickdowling/superparasites/blob/master/supercell/cv_scaler.cc)
- `ADC_VCA_OUT_LEVEL` is commented "Added for VU Meter control Rev2+ only". The code expects "a 2.5V -> 0V swing" and stores `output_level_ = 1 - level`, which the UI's VU-meter mode uses to scale the output-meter bar. — [superparasites supercell/cv_scaler.cc](https://github.com/patrickdowling/superparasites/blob/master/supercell/cv_scaler.cc); [supercell/ui.cc](https://github.com/patrickdowling/superparasites/blob/master/supercell/ui.cc)
- The random CV is generated in firmware. `ui.cc` calls `dac_.SetNoiseFreq()`, `dac_.StartNoise()` and `dac_.StopNoise()` through a DAC driver (`supercell/drivers/dac.h`), and saves `random_state` in settings. — [superparasites supercell/ui.cc](https://github.com/patrickdowling/superparasites/blob/master/supercell/ui.cc)
- The gate inputs moved to PE13 (freeze) and PE14 ("capture"), and the switches to PE7–PE12, so the pin map differs from Clouds (PB6/PB7). — [superparasites supercell/drivers/gate_input.cc](https://github.com/patrickdowling/superparasites/blob/master/supercell/drivers/gate_input.cc)
- SuperParasites has "platform-specific drivers and a custom linker script", and the Supercell and Microcell builds differ in pot polarity. — [superparasites README](https://github.com/patrickdowling/superparasites)
- On hardware, the VCA CV inputs add to the IN/OUT level knobs. — [VCV Grayscale changelog](https://vcvrack.com/Grayscale-changelog) (snippet)

### Inferences
- **Analog-only, so they could be done outside any Clouds clone:** the input VCA before the audio input, the output VCA and gain after the output, mute switches, the attenuverters on each CV, and the extra output gain (+6 dB). Except for the meter-scaling ADC tap, the firmware does not touch the VCAs. They are ordinary analog VCAs around the codec.
- **Firmware-dependent, so they cannot be done on stock Clouds or Skies firmware:** separate blend knobs and CVs, the linear Pitch CV input as a second pitch channel, VU meters for input and output, the random/noise CV output, and the capture gate.
- The attenuverter on each CV sits in front of the CV ADC channel, so the same analog circuit could be placed in front of any Clouds or Skies CV jack. This is inferred from the separate POT and CV ADC channels, and the schematic was not inspected.

### Gaps
- The Supercell schematic was not reviewed because grayscale.info was unreachable. The VCA chip and the attenuverter topology were not confirmed at component level.

## Q5. Mods that work with stock firmware on any Clouds clone (likely candidates for Skies), and transferability

### Takeaway
Mods that need no firmware change are the ones that live outside the MCU's view or before a jack. Examples are attenuverters before CV jacks, input or output gain and level trims, an external input/output VCA or mixer, a manual TRIG button and FREEZE footswitch in parallel with the jacks, normalisation switches, and a "dry" thru output taken from the input buffer. Any of these that need an internal PCB tap point are unproven on Skies, because Behringer has not published its circuit and no teardown was found. Panel-side or expander-side versions that only touch the jacks will transfer.

### Cited Findings
- Clouds CV inputs accept ±5 V and clamp outside that range. — [Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- The BLEND CV applies only to the selected sub-parameter, and modulation on de-selected parameters fades out. — [clouds/cv_scaler.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/cv_scaler.cc)
- Freeze and trigger are plain digital gates read through an inverting buffer, with the freeze gate edge-detected. — [clouds/drivers/gate_input.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/gate_input.cc)
- Skies is marketed as matching Clouds' functionality and sound architecture apart from cosmetics, and it adds USB-C firmware update. — [Synth Anatomy](https://synthanatomy.com/2025/06/behringer-skies-a-clone-of-the-mutable-instruments-clouds.html); [Behringer 0720-ADM](https://www.behringer.com/products/0720-ADM)
- No teardown of the Skies PCB, MCU or codec was found. A German review mentions resolution options from 8-bit/16 kHz to 16-bit/32 kHz, which matches the Clouds quality settings. — [delamar.de: Behringer SKIES](https://www.delamar.de/synthesizer/behringer-skies-80239/) (snippet)

Mod catalogue for Skies (transferability rated as: **High** = only touches jacks or panel, independent of the unpublished circuit; **Medium** = needs an internal tap point that must be found by tracing; **Low** = needs firmware or an unknown MCU pin map):

| Mod | What it adds | Wiring (net level) | Firmware? | Skies transferability |
|---|---|---|---|---|
| Attenuverters on CV jacks (Position, Density, Size, Texture, Blend, V/Oct) | Depth and polarity control | External: CV → inverting/non-inverting mixer (for example a TL07x attenuverter) → jack tip. Internal for Position/Density: in series before the existing pot+CV summing node | No | High (external expander); Medium (internal) |
| Output level boost | Fix the quiet output (Supercell adds about +6 dB) | Raise the gain resistor ratio of the output op-amp stages (Clouds DIY thread points to R48/R49), or add an external +6 dB buffer | No | High (external); Medium (internal, Skies part numbers unknown) |
| Input gain range or trim | Hotter or quieter input | Change the input-stage gain resistors, or use the existing IN GAIN knob | No | Medium |
| Input/output VCAs (Supercell/Typhoon-style) | CV level control and mutes | Analog VCA before the IN jacks and after the OUT jacks; mute = switch to ground or open | No (Supercell reads the level only for its meter) | High as an external expander |
| Manual TRIG button | Fires grains by hand | Momentary SPST from +5 V (via about 1k–10k) to the TRIG jack tip net | No | High at the jack; Medium if mounted internally |
| FREEZE footswitch jack | Hands-free freeze | Additional 3.5 or 6.35 mm jack in parallel with the FREEZE jack tip; latching footswitch to +5 V | No | High |
| Dry/thru output | Unprocessed copy for parallel processing | Buffered tap of the input signal before the codec, or just a passive mult before the input | No | High (external mult); Medium (internal tap) |
| Normalisation switches (for example L→R input, or a CV normalled to an internal voltage) | Patch convenience | Switching-jack normals and toggles | No | Medium (Skies jack types and normals unknown) |
| CV-indicator LEDs (Monsoon-style) | Visual CV level | LM321-type op-amp LED driver on each CV net | No | Medium |
| Separate blend knobs or CVs | Independent dry/wet, spread, feedback and reverb | Extra ADC inputs | **Yes** (Monsoon or Supercell firmware) | Low (Skies firmware closed, MCU pinout unknown) |
| VU meters, random CV out, linear pitch CV, capture gate | Supercell extras | MCU ADC, DAC and GPIO | **Yes** | Low |

### Inferences
- For a Skies owner, the lowest-risk route is an **external expander panel** with attenuverters, a +6 dB output stage, input/output VCAs, a TRIG button and a FREEZE footswitch jack, patched to Skies' existing jacks. This gives most of Supercell's analog value without opening the module.
- Internal mods to Skies (gain resistors, Position/Density summing nodes) will need tracing on a real unit. Because the Behringer circuit is unpublished, nothing in the Clouds schematic can be assumed to carry over part-for-part, even though the behaviour is identical.
- CV on BLEND will always follow the selected sub-parameter on Skies, unless Behringer's firmware differs from Clouds in a way that has not been documented.

### Gaps
- Skies' MCU, codec, op-amp stages, jack normals and spare GPIO/ADC pins are undocumented, and no teardown photos were found.
- It is not known whether Skies' USB-C update path or bootloader would accept non-Behringer firmware such as Clouds, Parasites or a Monsoon-style build.
- None of the stock-firmware mods above has a published Skies-specific write-up. They are inferred from the shared Clouds architecture.
