# Behringer FOUR LFO (0720-ACN) and STEPS (0720-ADI): hardware internals, firmware and mod points

Research date: 2026-12-06. Method: read the open-source repos directly (cloned `pichenettes/eurorack` stages/, `poffy/batumi` = `mqtthiqs/batumi`, `ukyzky/batumi`, `qiemem/eurorack`, `joeSeggiola/eurorack`, `13i313/superstage`, `pKaritter/stages-midi-bank`), the Batumi manual PDF, and the Behringer/Xaoc product pages. Web search snippets were used for ModWiggler (403 to direct fetch). synthanatomy.com, gearnews.com, manuals.plus and notice-facile.com did not resolve in this sandbox, so they could not be fetched; claims from them come from search snippets only and are labeled.

Labels used: **[VERIFIED-SOURCE]** = read directly in source code, schematic, BOM or official page. **[FORUM]** = user report or third-party claim, not independently verified. **[INFERENCE]** = my reasoning from the cited facts.

---

## FOUR LFO: MCU, programming/debug access and firmware path

### Takeaway
No public teardown, gut shot or MCU marking for the Behringer FOUR LFO was found. The original Batumi it copies runs on an STM32F10x medium-density part at 72 MHz with an MIT-licensed firmware. It is flashed through the STM32's serial bootloader via an FTDI USB-UART on the Mini-USB, with an "Update" jumper. Behringer instead uses micro-USB with the SynthTribe app. Whether the Behringer MCU or bootloader is STM32F1 and accepts Batumi binaries is unconfirmed.

### Cited Findings
- [VERIFIED-SOURCE] Batumi firmware Makefile: `F_CPU = 72000000L`, `FAMILY = f10x`, `DENSITY = md`, 8 MHz crystal, `SAMPLE_RATE = 16384`, upload via `upload_combo_jtag` (OpenOCD) or `stm32loader.py` over serial. — [poffy/batumi Makefile](https://github.com/poffy/batumi/blob/master/Makefile)
- [VERIFIED-SOURCE] `poffy/batumi` and `mqtthiqs/batumi` hold the same code. Header: "Copyright 2015 Matthias Puech", MIT license text. The last master commit is 2016-01-26 ("Flasher: deleted -> new repo"). The README title is "XAOC Devices Batumi firmware". — [github.com/poffy/batumi](https://github.com/poffy/batumi), [github.com/mqtthiqs/batumi](https://github.com/mqtthiqs/batumi)
- [VERIFIED-SOURCE] The Batumi bootloader is a "dummy bootloader" that only jumps to the application at `0x08004000`. Real flashing uses the STM32 ROM serial bootloader. — [bootloader/bootloader.cc](https://github.com/poffy/batumi/blob/master/bootloader/bootloader.cc)
- [VERIFIED-SOURCE] Original Batumi update procedure:
  - Detach the back PCB and put the "Update" jumper in the "Update" position. A jumper from the waveform-select cluster can be borrowed.
  - Connect Mini-USB. The update tool uses FTDI drivers.
  - Warning: "overheating has been observed when USB is plugged into Batumi... keep one finger on the left of the Eurorack power connector (that's where the MCU is)".
  - Source: [ukyzky/batumi README.txt (copy of XAOC updater README)](https://github.com/ukyzky/batumi)
- [VERIFIED-SOURCE] The Batumi manual says the Mini-USB port (10) allows updates, "Mind the position of the update jumper (11)". It lists an "Alternate firmware option" and "Expandable via Poti module". The module is 10 HP. — [Xaoc Batumi manual PDF](https://xaocdevices.com/manuals/xaoc_batumi_manual.pdf)
- [VERIFIED-SOURCE] Behringer product page: "USB connector for firmware updates", with SynthTribe App v3.2.4 listed as the download. It says "based on the open-source Xaoc Batumi". The spec list says 12 HP while the overview says 14 HP (the page is inconsistent). Power draw is 95 mA +12 V / 69 mA −12 V. — [behringer.com/products/0720-ACN](https://www.behringer.com/products/0720-ACN)
- [FORUM/manual snippet] The QSG says "on the edge of the circuit board next to the mode switch (6) there is a micro USB socket for updating the ... firmware" with SynthTribe. — [manuals.plus Four LFO guide (search snippet)](https://manuals.plus/behringer/four-lfo-eurorack-module-manual.pdf); [device.report manual](https://device.report/manual/14107897)
- [FORUM] ModularGrid users:
  - ku14 (2023-05-19): the Four LFO merges Batumi + Poti, goes from 13 HP to 14 HP, and is 33 mm deep (vs 45 mm).
  - mbartkow (2023-05-17): the original Batumi draws about 45 mA/15 mA, and the Four LFO "takes more than twice of that".
  - girlJD (2024-04-25) asked if alt Batumi firmware runs. There was no reply.
  - Source: [ModularGrid thread 12259](https://modulargrid.net/e/forum/posts/index/12259)
- [FORUM] ModWiggler "Behringer FourLFO / Batumi expert firmware?" thread (t=285909). The snippet says it is doubtful that the Batumi firmware variants (factory, expert, individual wavebank) "will run 1:1 on the Behringer hardware". The poster calls upgrading Behringer firmware "extremely problematic". — [ModWiggler t=285909 (search snippet; direct fetch 403)](https://www.modwiggler.com/forum/viewtopic.php?t=285909)
- No teardown, PCB photo, MCU part number or SWD header report for the FOUR LFO was found in searches (synthtopia, synthanatomy, bonedo, ModularGrid, ModWiggler snippets). — searched: [Synthtopia launch article](https://www.synthtopia.com/content/2023/04/06/behringer-intros-four-lfo-eurorack-module-a-knockoff-of-the-xaoc-batumi/), [Synthanatomy](https://synthanatomy.com/2023/04/behringer-four-lfo-a-ripoff-of-the-xaoc-devices-batumi-quad-lfo.html)

### Inferences
- [INFERENCE] Behringer's switch from FTDI+jumper to "micro-USB + SynthTribe" suggests a redesigned digital section. It is likely either an MCU with native USB DFU (a newer STM32 or a GigaDevice/other part, as in other Behringer clones) or a USB bridge driven by Behringer's own updater. Do not assume a Batumi `.bin` will flash or run. Read the chip marking first.
- [INFERENCE] If the Behringer MCU is an STM32, SWD pads (SWDIO/SWCLK/NRST/GND/3V3) are likely present as test points or a header on the digital PCB. That is normal for factory programming, but nothing confirms it. Read out and back up flash over SWD (if not read-protected) before any experiment.

### Gaps
- MCU part number, flash size, read-protection status, and SWD pad location on the FOUR LFO: no source found.
- Whether SynthTribe accepts third-party binaries: no source found.
- No reports of anyone running Batumi expert/alternate firmware on a FOUR LFO were found. The only discussion is skeptical.

---

## FOUR LFO: what the Batumi source reveals about pins, ADC and "DAC" (what modders should expect)

### Takeaway
The original Batumi has no external DAC: there is no MCP4822 and no true 12-bit DAC chip. It outputs eight 12-bit PWM channels (TIM3 + TIM4), one sine and one "assign" wave per LFO. These are filtered and scaled to ±5 V in analog. The square outputs are not driven by the MCU in this firmware, so they are presumably analog-derived. All CV, reset and pot inputs are read through two 8:1 analog muxes into ADC1/ADC2, and 3 of the 16 mux slots are unused. Three jumpers on GPIOs select sync and waveform. Those same jumper lines are what Poti breaks out.

### Cited Findings
- [VERIFIED-SOURCE] `drivers/dac.cc` is commented as a 'Driver for "fake" DAC (PWM)'. It uses PB0, PB1, PB6, PB7, PB8, PB9 and PA6, PA7 as AF push-pull outputs on TIM3 CH1–4 and TIM4 CH1–4. In `dac.h`, `kNumDacChannels = 8` and `kPwmResolution = 12` bits. `set_sine(i)` writes channels 0–3 and `set_asgn(i)` writes channels 4–7. — [drivers/dac.cc](https://github.com/poffy/batumi/blob/master/drivers/dac.cc), [drivers/dac.h](https://github.com/poffy/batumi/blob/master/drivers/dac.h)
- [VERIFIED-SOURCE] `processor.cc` writes only `set_sine` and `set_asgn` per LFO. No square output is driven from the MCU. — [processor.cc](https://github.com/poffy/batumi/blob/master/processor.cc)
- [VERIFIED-SOURCE] ADC (`drivers/adc.cc` / `adc.h`):
  - ADC1 reads PA1 and ADC2 reads PA0, each fed from an analog mux addressed by PA3/PA4/PA5 (8 addresses).
  - `kNumAdcChannels = 8` per ADC, so 16 slots in total.
  - The enum uses 13 slots: CV1–4, RESET1–4, POT1–4, TACT_SWITCH. Slots 13–15 (mux 2, addresses 5–7) are unassigned.
  - Resets are read as analog values with thresholds (`kResetThresholdHigh`), not as digital interrupts.
  - Sources: [drivers/adc.cc](https://github.com/poffy/batumi/blob/master/drivers/adc.cc), [drivers/adc.h](https://github.com/poffy/batumi/blob/master/drivers/adc.h), [processor.cc](https://github.com/poffy/batumi/blob/master/processor.cc)
- [VERIFIED-SOURCE] Switches/jumpers (`drivers/switches.h/.cc`): `SWITCH_SYNC` = PB4, `SWITCH_WAV1` = PB5, `SWITCH_WAV2` = PA8, all inputs with pull-up. The front `SWITCH_SELECT` button is read through the ADC mux (`ADC_TACT_SWITCH`). The code comment says "internal switches (or jumpers)". — [drivers/switches.cc](https://github.com/poffy/batumi/blob/master/drivers/switches.cc), [ui.cc](https://github.com/poffy/batumi/blob/master/ui.cc)
- [VERIFIED-SOURCE] LEDs: PC13, PC14, PC15 and PA2 are plain GPIO on/off. — [drivers/leds.cc](https://github.com/poffy/batumi/blob/master/drivers/leds.cc)
- [VERIFIED-SOURCE] Batumi manual:
  - Sine, saw/asgn and square outputs are each −5 V to +5 V.
  - The frq/ph/div CV input expects −5 V to +5 V (1 V/oct), which extends the range from 500 Hz down to 53 min.
  - "Above 100 Hz, the waveforms tend to lose some precision and amplitude".
  - Jumper 8 selects reset vs sync, and jumper cluster 9 selects the assign waveform (ramp/saw/triangle/trapezoid).
  - Source: [Xaoc Batumi manual PDF](https://xaocdevices.com/manuals/xaoc_batumi_manual.pdf)
- [VERIFIED-SOURCE] Behringer FOUR LFO adds panel switches for what Batumi did with jumpers/Poti. These are a TOGGLE/mode button, a global ASSIGN switch (saw/ramp/triangle/trapezoid) and a reset/sync selection. Outputs per LFO are sine, square and assign. The range is 500 Hz to 28 h. — [behringer.com/products/0720-ACN](https://www.behringer.com/products/0720-ACN); [Synthtopia](https://www.synthtopia.com/content/2023/04/06/behringer-intros-four-lfo-eurorack-module-a-knockoff-of-the-xaoc-batumi/)

### Inferences
- [INFERENCE] The square output on Batumi is very likely an analog comparator on the sine (or on the PWM sine before filtering). The alt-firmware README says that in new Quad mode "Square outputs a 1-bit version of the Sine output", which fits a comparator on the sine output. Modders can tap the filtered sine to add extra comparator or square outputs, or a unipolar version, without firmware.
- [INFERENCE] 12-bit PWM at 72 MHz / prescaler 2 gives about 8.8 kHz PWM. The analog reconstruction filters are why amplitude drops above about 100 Hz. Adding outputs at audio rate is not useful without changing those filters.
- [INFERENCE] If the FOUR LFO keeps Batumi's architecture, the three spare mux slots are the natural place for extra CV inputs, such as per-channel CV-to-shape or a global attenuation CV. They would need firmware support (MIT code, so possible on STM32F1-based hardware). Unverified for Behringer hardware.

### Gaps
- No Batumi schematic is public (only firmware), so op-amp scaling, PWM filter topology and the square comparator are unconfirmed.
- Whether the FOUR LFO uses PWM outputs or a real DAC: no source found.

---

## FOUR LFO: Poti expander, Batumi II changes, and alternative Batumi firmwares

### Takeaway
The original Poti is not an attenuator. It is a passive switch breakout for Batumi's three jumpers (sync/reset mode and the 2-bit assign-waveform select). The FOUR LFO already integrates these as panel switches. Batumi II (Nov 2023, 10 HP) is a ground-up redesign:
- range up to audio rate with 1 V/oct
- new "mult" mode
- 12 simultaneous waveforms, including 2 random types
- USB updates
- a new Poti II expander that adds real output attenuation and CV waveshaping (fold/PWM)

Batumi alt firmwares exist on GitHub. "batumi-alt by mqtthiqs" is not a separate repo. It is the `alternate` branch of `mqtthiqs/batumi`, plus ukyzky's `alternate_individual_wavebank` / `alternate_iw_expanded` branches.

### Cited Findings
- [VERIFIED-SOURCE] Xaoc: "Poti is a simple breakout module providing an immediate panel access to the Batumi functions originally selected by jumpers". — [Batumi manual](https://xaocdevices.com/manuals/xaoc_batumi_manual.pdf); [xaocdevices.com/main/batumi](https://xaocdevices.com/main/batumi/)
- [VERIFIED-SOURCE] Batumi II (Xaoc page):
  - 10 HP, 45 mm deep, +90 mA / −50 mA.
  - Modes: free, phase, divide and the new mult.
  - "Twelve waveforms available simultaneously", including two random types.
  - Extended range up to audio rate with V/oct tracking, plus anti-aliasing and adaptive analog smoothing filters.
  - Former Poti functions are built into the module, and USB firmware updates are supported (factory firmware 1-0-4 downloadable).
  - Poti II attenuates, selects the assign waveform per channel, and modulates waveform shapes with CV.
  - No open-source statement.
  - Source: [xaocdevices.com/main/batumi2](https://xaocdevices.com/main/batumi2/)
- [FORUM/press snippet] Further Batumi II and Poti II details:
  - Poti II provides frequency-input attenuation and sine and assign output attenuation, per channel or global, plus CV waveshape including wavefolding and PWM.
  - Poti II is not compatible with the original Poti (Perfect Circuit).
  - Prices: about €330 for Batumi II and €90 for Poti II.
  - Sources: [Synthanatomy Nov 2023 (snippet)](https://synthanatomy.com/2023/11/xaoc-devices-batumi-ii-quad-lfo-gets-a-v2-with-more-features-and-originality-than-ever.html), [Gearnews (snippet)](https://www.gearnews.com/xaoc-devices-batumi-ii-updated-quad-lfo-powerhouse/), [Perfect Circuit (snippet)](https://www.perfectcircuit.com/xaoc-batumi-ii.html)
- [VERIFIED-SOURCE] `git ls-remote` shows these branches:
  - `mqtthiqs/batumi`: `master`, `alternate`.
  - `ukyzky/batumi`: `master`, `alternate`, `alternate_individual_wavebank`, `alternate_iw_expanded`. The last commit is 2019-09-12, "[Add] classic waveform in individual wavebank mode".
  - No repo named `batumi-alt` exists under mqtthiqs, and `xaocdevices/batumi` does not exist (clone failed).
  - Sources: [github.com/mqtthiqs/batumi](https://github.com/mqtthiqs/batumi), [github.com/ukyzky/batumi](https://github.com/ukyzky/batumi)
- [VERIFIED-SOURCE] The ukyzky README (which bundles the XAOC docs) describes three firmwares.
  - **batumi-v0.45** main firmware:
    - In Quad mode, sliders 2–4 set amplitude.
    - Reset 2 holds, reset 3 reverses and reset 4 selects the next waveform in synced modes.
    - Fine divide ±0–3, and phase aligns to the external clock.
  - **batumi-alt-v0.30** "alternate"/"expert" firmware:
    - In sync, CV sets ×/÷ 1–8.
    - Random wave bank with uniform random or logistic-map chaos, selected by the lower jumper, and interpolation on/off by the upper jumper.
    - A new Quad mode in which outputs are cumulative sums of channels at /2,/3,/4.
    - Advanced Zoom: slider 2 sets the sine/saw **output level**, slider 3 sets **CV attenuation** and slider 4 sets phase. This is a firmware output-attenuator that would cover part of the mod list.
  - **batumi-aiw-ukyzky-v010**: individual wavebank, plus a divide-mode slider that does both divide and multiply.
  - Source: [ukyzky/batumi README.txt](https://github.com/ukyzky/batumi)
- [FORUM] Xaoc stopped hosting the expert firmware. A user said Xaoc did not want support load for firmware it did not write. v1.1 of the alternate firmware was later posted to GitHub, and a third-party "Individual Wavebank" build exists. — [ModWiggler "Batumi expert firmware no longer available?" (snippet)](https://modwiggler.com/forum/viewtopic.php?t=219297); [Scribd alt-firmware manual](https://www.scribd.com/document/511006311/xaoc-alt-firmware-manual)

### Inferences
- [INFERENCE] The most valuable FOUR LFO "mod" would be running the alt firmware. Its Advanced Zoom gives per-channel output level and CV attenuation in software. That is only possible if the Behringer MCU is code-compatible (STM32F103-class with the same pin map), which is unconfirmed.

### Gaps
- No official Xaoc page describing the expert firmware was found. Descriptions come from the README bundled in ukyzky's repo and forum posts.
- Batumi II's 12 waveform names were not retrieved: the press pages were unreachable in this sandbox.

---

## FOUR LFO: practical mod ideas reported or derivable

### Takeaway
Very few FOUR-LFO-specific mod reports exist. The established Batumi mod culture is DIY Poti-style switch panels (not needed on the FOUR LFO, which has the switches), external offsets for unipolar output, and alt firmware. Hardware attenuators and per-fader CV are plausible but undocumented.

### Cited Findings
- [FORUM] DIY Poti builds:
  - A 1U "µPOTI" wired to the Batumi jumper pins with two SPDT toggles and jumper wires.
  - The ProtoTypo PT1: three toggles on a 3 HP panel to a 6-pin cable, with a heat-shrink recommendation because the flat cable breaks at the joints.
  - A Dusty Clouds 1U POTI DIY kit with rotary and toggle switches.
  - Sources: [ModWiggler t=236189 (snippet)](https://www.modwiggler.com/forum/viewtopic.php?t=236189), [ProtoTypo PT1](https://amazingdiy.wordpress.com/2016/12/29/prototypo-pt1-woti/), [Dusty Clouds POTI 1U](https://dusty-clouds.com/poti-1u/)
- [FORUM] Unipolar output: "mix the LFO with a positive offset... +5 V offset is ideal", and "you still need to offset externally, this is not supported on any alternative firmware". — [ModWiggler t=265380 / t=180011 (snippets)](https://www.modwiggler.com/forum/viewtopic.php?t=265380)
- [VERIFIED-SOURCE] Only the first channel's FREQ CV is called out on Behringer's page ("FREQ CV input for LFO 1, ranging from -5 V to +5 V"). The Batumi manual describes a frq/ph/div CV input per channel, and the Batumi firmware reads CV1–4. — [behringer.com 0720-ACN](https://www.behringer.com/products/0720-ACN); [Batumi adc.h](https://github.com/poffy/batumi/blob/master/drivers/adc.h)
- No FOUR-LFO-specific mod reports (extra jacks, attenuators, range switches, trimmer access) were found.

### Inferences
- [INFERENCE] Hardware-only mods that need no firmware:
  - Passive or active attenuator pots between each output buffer and jack.
  - A unipolar switch: an op-amp stage adding +5 V and ×0.5, or a toggle that adds offset.
  - Extra square/gate outputs via comparators on the sine lines.
  - A buffered mult of the sine.
- [INFERENCE] Mods that need firmware:
  - CV for phase/divide on individual channels is already there if per-channel CV jacks exist.
  - New CV inputs would use the three spare ADC mux slots, if Behringer kept the Batumi design.
- Measure the actual PCB before planning; nothing about Behringer's layout is documented.

### Gaps
- Trimmer locations and calibration procedure for the FOUR LFO: not found.
- Whether the FOUR LFO has per-channel CV jacks for all four channels was not clarified. The Behringer page text was ambiguous.

---

## STEPS: Mutable Stages reference hardware (MCU, ADC, DAC, chaining UART, SWD)

### Takeaway
The open hardware (Stages v7.0 BOM and Eagle files in the repo) is fully specified:
- **MCU:** STM32F373RBT6 (Cortex-M4F, 72 MHz, 128 KB flash, LQFP64).
- **CV inputs:** the six time/level CV inputs go to the F373's three 16-bit sigma-delta ADCs (SDADC1–3, external VREF).
- **Pots and sliders:** read via two CD4051 muxes into the 12-bit ADC.
- **DAC:** a TI DAC8168 14-bit octal DAC driven over I2S/SPI3.
- **LEDs:** button LEDs from a TLC59281 16-channel LED driver; slider LEDs (green only) direct from GPIO.
- **Chaining:** two UARTs (USART3 left, USART1 right) at 921,600 baud with DMA, on two 1×3 male headers on the PCB bottom.
- **Programming:** a 2×5 2.54 mm "mini JTAG"/SWD header (JP5).

### Cited Findings
- [VERIFIED-SOURCE] Stages v7.0 BOM (`stages/hardware_design/Stages.xlsx`):
  - IC5 STM32F373RBT6 "Cortex M4 128k flash" LQFP64
  - IC4 DAC8168 "octal DAC 14-bit" (TSSOP14)
  - IC1 TLC59281DBQ "16ch LED driver"
  - IC3/IC6 CD4051 8:1 mux
  - IC8–10 MCP6002 rail-to-rail op-amps; IC12–14 TL074
  - IC11 LM4040 2.5 V shunt reference
  - IC2 ROF-78E3.3 3.3 V DC/DC; IC7 LD2981 3.3 V LDO
  - Q1 8 MHz crystal
  - JP5 "2x5 Header, 2.54 pitch" (SMT, hand-soldered); JP3, JP4 "1x3 male header, 2.54mm pitch" (PTH, bottom side)
  - 18 Thonkiconn jacks
  - LED1–6 red/green 2-terminal (in 10 mm holders); LED7–12 3 mm red/green common anode
  - Sliders: Bourns PTL20-15G1-203B2, 20k with a **green** LED
  - Source: [pichenettes/eurorack stages/hardware_design](https://github.com/pichenettes/eurorack/tree/master/stages/hardware_design)
- [VERIFIED-SOURCE] Schematic `stages_v70.sch` strings include `STM32F373RBT6`, `DAC8168`, `DAC_SS/DAC_SCK/DAC_MOSI`, `RIGHT_TX/RIGHT_RX`, `SWDIO`, "mini JTAG", `AREF_-2.5`, `VREFSD+`, `4051PW`, `TL074PW` and `MCP6002`. — [stages/hardware_design/pcb](https://github.com/pichenettes/eurorack/tree/master/stages/hardware_design/pcb)
- [VERIFIED-SOURCE] makefile: `F_CPU 72 MHz`, `FAMILY = f37x`, `APPLICATION_LARGE = TRUE`, `BOOTLOADER = stages_bootloader`, `UPLOAD_COMMAND = upload_combo_jtag_erase_first`. — [stages/makefile](https://github.com/pichenettes/eurorack/blob/master/stages/makefile)
- [VERIFIED-SOURCE] CV ADC (`drivers/cv_adc.cc`, "Drivers for the 16-bit SDADC reading the CVs"):
  - SDADC1 ch5/ch6 on PB1/PB0, SDADC2 ch7/ch8 on PE9/PE8, SDADC3 ch7/ch8 on PB15/PB14.
  - Configured as `SDADC_VREF_Ext`, gain 1, single-ended zero-reference mode, DMA2 ch3–5.
  - Source: [drivers/cv_adc.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/cv_adc.cc)
- [VERIFIED-SOURCE] Pots/sliders (`drivers/pots_adc.cc`): mux outputs go to PA6/PA7 (ADC1 ch6/ch7), and the mux address is PA3/PA4/PA5. With 8 addresses × 2 muxes for 12 controls (6 pots + 6 sliders), four mux inputs remain. — [drivers/pots_adc.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/pots_adc.cc)
- [VERIFIED-SOURCE] DAC (`drivers/dac.cc`): SPI3 in I2S master-TX mode (Philips, 32-bit frames) on PA15 (WS/NSS), PC10 (CK) and PC12 (SD), AF6, DMA-fed, with a per-channel command table `0x0300 | (ch << 4)`. — [drivers/dac.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/dac.cc)
- [VERIFIED-SOURCE] Gate inputs (`drivers/gate_inputs.cc`):
  - Inputs on PA11, PA10, PA9, PA8, PC8, PC7 (pull-up).
  - PC9 is a "normalization probe" output used to detect whether jacks are patched.
  - Source: [drivers/gate_inputs.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/gate_inputs.cc)
- [VERIFIED-SOURCE] Switches: PC0, PC1, PC2, PC3, PA0, PA1. Slider LEDs: PA12, PC13, PC14, PC15, PA2, PB2 (direct GPIO). LED driver shift lines use pins 5/6/7 (data/clk/enable). — [drivers/switches.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/switches.cc), [drivers/leds.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/leds.cc)
- [VERIFIED-SOURCE] Serial chaining (`drivers/serial_link.cc`, "UART driver for agreeable conversations with the neighbors"):
  - LEFT = USART3 on PB8/PB9 (AF7) and RIGHT = USART1 on PC4/PC5 (AF7).
  - 8N1, no flow control, DMA1.
  - `chain_state.cc` inits both at `115200 * 8` = 921,600 baud.
  - `kMaxChainSize = 6`, so 36 channels.
  - Sources: [drivers/serial_link.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/serial_link.cc), [chain_state.cc](https://github.com/pichenettes/eurorack/blob/master/stages/chain_state.cc), [chain_state.h](https://github.com/pichenettes/eurorack/blob/master/stages/chain_state.h)
- [VERIFIED-SOURCE] Audio bootloader:
  - `kSampleRate = 48000`.
  - Application at `kStartAddress = 0x08008000`; settings/calibration in `ChunkStorage` at `0x08004000`–`0x08008000`, which the audio update does not overwrite.
  - Sources: [stages/bootloader/bootloader.cc](https://github.com/pichenettes/eurorack/blob/master/stages/bootloader/bootloader.cc), [settings.h](https://github.com/pichenettes/eurorack/blob/master/stages/settings.h)
- [VERIFIED-SOURCE] Licensing: STM32 code is MIT, AVR code GPL-3.0, hardware CC-BY-SA-3.0. — [qiemem/eurorack (same license split as upstream)](https://github.com/qiemem/eurorack)
- Conflict: [13i313/superstage FLASHING.md](https://github.com/13i313/superstage/blob/main/firmware/FLASHING.md) says Stages uses an "STM32F373CCT6" with 256 KB flash. The official BOM and schematic say **STM32F373RBT6 (128 KB, LQFP64)**. The F373C is a 48-pin package that would not expose the PC0–PC15 and PE8/PE9 pins the drivers use, so the superstage note appears wrong. Its own text admits "Nothing here has been flashed or tested on hardware".

### Inferences
- [INFERENCE] Each chain header is 3 pins = TX, RX, GND. Each direction uses both TX and RX of its USART, and no power pin appears in the driver. A claim of "+3.3 V on pin 3" (see the STEPS section) conflicts with this and should be checked with a meter.
- [INFERENCE] Free MCU resources on Stages include:
  - 4 spare CD4051 inputs: 16 mux slots minus 12 used.
  - Unused SDADC channels on the F373 (3 SDADCs × up to 9 channels; only 6 used).
  - The DAC8168 has 8 channels: 6 drive outputs, and 2 may be spare or used for offsets. The table lists 6 entries; check the schematic.
  - Free USART2 (PA2/PA3 are taken by LEDs/mux, so it would need remapping).
  - The F373's own 12-bit DACs on PA4/PA5/PA6 are mostly occupied by mux address and ADC lines.
  - Confirm free pins against `stages_v70.sch` before planning.

### Gaps
- No machine-readable netlist was parsed (Eagle binary). DAC8168 spare-channel use and op-amp scaling were not verified.

---

## STEPS: Behringer hardware vs Stages, chaining, SWD, firmware forks, dim-LED issue

### Takeaway
No public teardown or MCU marking for the Behringer STEPS was found. Behavior strongly implies the same STM32F373 platform: it accepts the Mutable audio bootloader WAVs, and several third-party Stages firmwares (qiemem v1.3.0, Superstage, stages-midi-bank) are reported to run on it. The STEPS rear PCB carries both two 3-pin headers and two 3.5 mm TRS sockets for chaining. A Mutable Stages and a STEPS can chain, but the ground pin is on the opposite side, so the lead must be rotated. Users report a dim-red mode-button LED after flashing that went away the next day.

### Cited Findings
- [VERIFIED-SOURCE] Behringer page:
  - 14 HP, 70.8 × 128.5 × 47.2 mm, 100 mA +12 V / 30 mA −12 V.
  - Up to 6 modules link for 36 steps.
  - Firmware updates via audio; "no USB port".
  - The page does not name the link connector type.
  - Source: [behringer.com/products/0720-ADI](https://www.behringer.com/products/0720-ADI)
- [FORUM/manual snippet] Steps manual (Notice-Facile copy): "two three-pin headers and two 3.5 mm TRS jack sockets on the rear of their PCBs". — [notice-facile Steps manual (search snippet; host unreachable here)](https://www.notice-facile.com/en/manual/1461342/behringer+steps); manual also at [manualslib](https://www.manualslib.com/manual/3656243/Behringer-Steps.html)
- [FORUM/manual snippet] The update procedure plays the file from an audio player at about 75 % output level, and the slider LEDs flash in succession. — [manualslib.de Steps manual p.10 (snippet)](https://www.manualslib.de/manual/1542548/Behringer-Steps.html?page=10)
- [FORUM] Chaining STEPS with Stages works if you rotate the jumper lead: "on Stages the top pin on the connector is the ground while on the Steps the bottom pin is the ground". This gives 12 stages; check ground with a meter first. — [ModWiggler "Chaining Steps and Stages" p=4454565 (snippet)](https://www.modwiggler.com/forum/viewtopic.php?p=4454565)
- [FORUM] qiemem firmware on STEPS:
  - Six STEPS chained ran qiemem without problems.
  - Another user installed qiemem 1.3.0 and it worked.
  - One user saw "the mode button glowed very dimly red after installing the MI or Qiemem firmware", which returned to normal the next day.
  - Sources: [ModWiggler Stages alt firmware thread p.16–17 (snippets)](https://www.modwiggler.com/forum/viewtopic.php?p=4473001); [ModWiggler Steps thread t=290565 p.2 (snippet)](https://modwiggler.com/forum/viewtopic.php?t=290565&start=50)
- [VERIFIED-SOURCE] qiemem "multi-mode" firmware:
  - Based on joeSeggiola's fork and includes official v1.2 plus the official "extended sequencer" firmware.
  - Six modes are chosen by holding a button for 5 s: segment gen, advanced segment gen, 6× independent DAHDSR, 6× identical DAHDSR, harmonic oscillator, and alt harmonic oscillator.
  - Segment-generator additions: bipolar segments, LFO ranges, re-trigger control, quantizer, random segments (double-scroll, Turing-machine shift register, random LFO) and attenuverter segments.
  - Chains when adjacent modules are both in mode 1 or both in mode 2. "Modules with the original Stages firmware are ignored."
  - Warning: after install the LEDs may cycle green/orange/red until a power-cycle, because the settings block grew.
  - A "flipped" build exists for upside-down mounting.
  - Latest tag in the repo is `v1.3.0`; the last commit is 2026-05-30 ("Add GH workflow for building combo firmware").
  - Source: [qiemem/eurorack stages README](https://github.com/qiemem/eurorack/tree/bipolar/stages)
- [VERIFIED-SOURCE] qiemem issue #41 says the factory slider LEDs "are monochromatic and attempting to set them to other colors in the code does nothing", and the brightness gradients are GPIO PWM. A bipolar LED (BIVAR R3BC) swap "would require modifications to the PCB". — [qiemem/eurorack issue #41](https://github.com/qiemem/eurorack/issues/41)
- [VERIFIED-SOURCE] joeSeggiola/eurorack (original multi-mode fork; last commit 2021-07-16) adds the DAHDSR modes and the runtime Ouroboros/harmonic-oscillator mode. — [joeSeggiola/eurorack](https://github.com/joeSeggiola/eurorack)
- [VERIFIED-SOURCE] Superstage (13i313, commits through 2026-12-01):
  - JP-8000-style supersaw voice alt-firmware for "Mutable Stages / Behringer Steps"; README says it "has been run on a Behringer Steps".
  - Audio update: hold button 6 at power-on, then audio into CV input 6.
  - Calibration is kept.
  - FLASHING.md says Stages has an SWD header "on the back of the PCB" and warns that a full-chip SWD erase destroys per-module calibration at `0x08004000`.
  - Source: [github.com/13i313/superstage](https://github.com/13i313/superstage)
- [FORUM/third-party repo] stages-midi-bank (pKaritter, commits Nov 2026) turns a STEPS into a MIDI CC controller via the rear 3.5 mm TRS "Link IN/Link OUT" jacks. It claims Link IN outputs TRS MIDI Type B (Tip +3.3 V, Ring TX, Sleeve GND), and that the original Stages 3-pin header maps Pin 1 GND, Pin 2 USART TX, Pin 3 +3.3 V. — [github.com/pKaritter/stages-midi-bank](https://github.com/pKaritter/stages-midi-bank). Caution: this contradicts upstream code, where each link uses TX+RX of one USART and no 3.3 V pin is evident. The "+3.3 V" may be a pull-up or firmware-defined output in this fork. Verify with a meter.
- No STEPS teardown, gut shot, MCU marking or confirmed SWD flashing report was found.
- Behringer STEPS was announced January 2025. — [Synthtopia](https://www.synthtopia.com/content/2025/01/14/behringer-intros-steps-eurorack-module-their-latest-mutable-instruments-clone/)

### Inferences
- [INFERENCE] Upstream Stages WAVs and qiemem WAVs decode and run on STEPS, and calibration survives. That makes it very likely STEPS keeps the STM32F373 platform, the Mutable audio bootloader at 0x08000000, the settings sector at 0x08004000, and an identical pin map. SWD on the PA13/PA14 pins should therefore work if a header or pads exist. Before any SWD write, dump the full flash, especially 0x08004000–0x08008000 (calibration). Never mass-erase.
- [INFERENCE] The TRS rear sockets on STEPS probably parallel the 3-pin headers: TRS tip/ring = TX/RX, sleeve = GND. A Stages-to-STEPS chain then needs either a rotated 3-pin lead or a TRS-to-3-pin adapter with GND matched.
- [INFERENCE] The dim-red mode LED after flashing plausibly reflects the qiemem/upstream LED-state or settings-migration behavior (factory-test/LED cycling until power-cycle). It does not look like a hardware fault; one report says it cleared on its own.

### Gaps
- STEPS MCU part (RBT6 vs another F373 or a substitute), flash size, readout-protection state, and the physical SWD header: no source.
- Exact STEPS rear TRS pinout: no official source. The only claim (stages-midi-bank) conflicts with upstream code.
- Whether official Stages 1.2 firmware or the "extended sequencer" build runs on STEPS: implied by the qiemem reports (qiemem includes both) but not separately reported.

---

## STEPS: practical mod ideas (sync/reset, attenuators, mult, chaining, LEDs)

### Takeaway
No STEPS-specific hardware mod write-ups were found. Feasible ideas follow from the open schematic and firmware. Sync and reset are best done in firmware (qiemem already provides "resettable LFOs" and per-gate behaviors). Output attenuation can be done in firmware with qiemem attenuverter segments or in hardware between the TL074 output buffers and the jacks. Chaining with a Mutable Stages is a cable-orientation issue. LED color mods require PCB changes.

### Cited Findings
- [VERIFIED-SOURCE] qiemem provides firmware equivalents of several hardware mods:
  - "Resettable LFOs: hold the segment's button while you patch the gate input to make the LFO reset on triggers instead of clocking".
  - Attenuverter segments in advanced mode.
  - Bipolar ±5 V LFOs and ±8 V steps.
  - LFO ranges from 2 min to about 7 kHz.
  - Quantized steps.
  - Source: [qiemem stages README](https://github.com/qiemem/eurorack/tree/bipolar/stages)
- [VERIFIED-SOURCE] Each gate jack is sensed for patch state via the normalization probe (PC9). Gate inputs are read as digital GPIO with pull-ups. — [gate_inputs.cc](https://github.com/pichenettes/eurorack/blob/master/stages/drivers/gate_inputs.cc)
- [VERIFIED-SOURCE] The slider LEDs are green-only parts (PTL20-15G1), so color changes need a different slider or LED. — [Stages BOM](https://github.com/pichenettes/eurorack/tree/master/stages/hardware_design); [qiemem issue #41](https://github.com/qiemem/eurorack/issues/41)
- [FORUM] Chaining STEPS and Stages: rotate the lead (ground pin flipped). — [ModWiggler p=4454565 (snippet)](https://www.modwiggler.com/forum/viewtopic.php?p=4454565)
- [FORUM] Running a non-chaining mode (qiemem modes 3–6) splits the chain. Modules on original firmware are ignored by qiemem chains, so all chained units should run the same firmware family. — [qiemem stages README](https://github.com/qiemem/eurorack/tree/bipolar/stages)

### Inferences
- [INFERENCE] **Global sync/reset input:** the cheapest hardware route is a passive mult or diode-OR of one jack into several gate inputs. A true dedicated reset jack needs a free GPIO plus firmware. Candidates are a spare mux slot or an unused F373 pin; confirm on the schematic.
- [INFERENCE] **Per-segment output attenuators:** insert a 10k–100k pot as a divider after each output's series resistor (BOM R34–R39 are 1.0k, ≥200 mW, probably the output resistors). Or add a separate attenuator panel. The firmware attenuverter segments are a no-solder alternative.
- [INFERENCE] **Buffered mult:** one TL074 per 4 outputs, powered from ±12 V, tapped from a chosen output jack. The DAC8168 has 8 channels while 6 drive outputs, so two extra DAC outputs might be added if the remaining channels are free. That needs firmware changes and a schematic check.
- [INFERENCE] **Extra CV inputs:** the four free CD4051 slots, or unused SDADC channels, could take additional CV with firmware changes (MIT code).
- [INFERENCE] **Chaining Stages and STEPS:** electrically compatible at the UART level (921.6 kbaud 8N1). Both must run compatible firmware versions, because the chain packet format must match. Mixing qiemem on one and stock on the other means "ignored", per the qiemem README.

### Gaps
- No STEPS-specific photos to locate output resistors, jacks or SWD pads.
- No reports found of anyone adding a sync/reset jack, attenuators or mults to STEPS or Stages hardware.
