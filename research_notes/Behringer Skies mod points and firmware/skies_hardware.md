# Behringer SKIES (0720-ADM) hardware internals vs Mutable Instruments Clouds: mod-point notes

Research date: 2026-12-06. Scope: hardware only (MCU, codec, PCB stack, debug headers, free pins, parts, IO levels).
Network note: synthtopia.com, synthanatomy.com, gearspace.com, perfectcircuit.com and equipboard.com could not be fetched from this session (host not allowed), and modwiggler.com returned HTTP 403. For those sites, only search-engine snippets were available, and the notes say so where they are used.
Clouds facts below come from MI's own open-source files (github.com/pichenettes/eurorack, `clouds/` at master). I fetched them directly and parsed the BOM spreadsheet. The Eagle `.sch` is in the old binary format, so I could not trace its nets; I only extracted part and library strings from it.

---

## 1. What MCU and audio codec does Skies use? Is there any teardown, PCB photo, FCC filing or gut shot?

### Takeaway
I found no public teardown, gut shot, PCB photo, service manual or FCC ID filing for Skies. Its MCU and codec part numbers are therefore **unknown/unverified**. Behringer's official renders show a two-PCB sandwich behind the panel but no readable components. The only "chip" information is a generic ModWiggler claim that Behringer's MI clones run on "a different chip" than the originals.

### Cited Findings
- Behringer's product page lists 18 HP, POSITION/SIZE/PITCH/DENSITY/TEXTURE controls, FREEZE, PARAMETER (hold 5 s for alternative modes), SAVE/LOAD, and a front-panel USB for firmware updates via the SynthTribe app. It names no MCU or codec. Current firmware is v1.0.5 (release notes dated 2025-09-18) — [Behringer 0720-ADM product page](https://www.behringer.com/products/0720-ADM)
- The Quick Start Guide (Rev. 1, 2025-01-23) has a spec table but names no MCU or codec. Its FCC section is a Part 15 Supplier's Declaration of Conformity (responsible party: Music Tribe Commercial NV Inc.). That is self-declaration and creates no FCC ID with internal photos — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- Firmware v1.0.5 release note: "Mode 2 (Pitch shifter/time-stretcher) functionality issue resolved", updated via the SynthTribe app. The note's body is dated 29 Sept 2025 and its filename 2025-09-18 — [Skies v1.0.5 release notes PDF](https://cdn-media.empowertribe.com/84b3a11a4fc54eb1ad3779fee4251063/Release-Notes_0720-ADM_SKIES_V1.0.5_2025-09-18_Rev-1.pdf)
- Behringer's own 3D product renders (Left/Right "XL" images) show two green PCBs stacked parallel behind the panel, joined by board-to-board pin headers, plus a translucent grey rear plate or cover. These are CAD renders, not photographs, and show no component markings. Images were viewed only and not saved to the repo — [Skies Left render](https://cdn-media.empowertribe.com/76f1722549b3460bbd3ffda222750a2d/Image_BE_0720-ADM_SKIES_Left_XL.png), [Skies Right render](https://cdn-media.empowertribe.com/f3b491e9374d429da617c1918aae74ca/Image_BE_0720-ADM_SKIES_Right_XL.png)
- **Forum claim (unverified, not Skies-specific):** a ModWiggler thread on Behringer MI clones says the clones "have been modified to run on the specific hardware chip Behringer uses, and they use completely different firmware loading processes". It was posted about the Behringer Waves/Tides clone. A separate ModWiggler comment says a Behringer Plaits clone "uses a different chip inside" and can't take the last Plaits update. Both are search-snippet paraphrases; the page itself returned 403 — [ModWiggler "Behringer Mutable Instrument clones" p.2](https://www.modwiggler.com/forum/viewtopic.php?t=289385&start=50), [ModWiggler Plaits clone thread](https://www.modwiggler.com/forum/viewtopic.php?t=270429)
- Searches for "Behringer Skies teardown", "gut shot", "inside" and "PCB" turned up only teardowns of other Behringer products (B208D, XR18, FCA1616), nothing for Skies — [search result example: epanorama B208D teardown](https://www.epanorama.net/blog/2018/08/27/behringer-b208d-teardown/)
- Background only: another Behringer instrument, the RD-8 drum machine, was reported to use an STM32F405. That shows Behringer has used the same MCU family as Clouds elsewhere, but says nothing about Skies — [MIDIbox forum: Behringer RD-8 is STM32F4 based](https://forum.midibox.org/t/behringer-rd-8-is-stm32f4-based/20611)

### Inferences
- USB-C firmware updates through SynthTribe, rather than MI's audio (QPSK) bootloader, mean the Skies MCU has a USB device path. That could be the MCU's own USB OTG peripheral or a bridge chip; nothing published distinguishes the two.
- Skies' four quality modes, buffer lengths (1/2/4/8 s) and alternative modes match Clouds exactly. So Skies runs a port of Clouds' DSP code and needs at least Clouds' ~180 KB of buffer RAM (see section 2). An STM32F4-class or larger MCU is likely, but that is an inference, not a fact.
- The two-board renders suggest a "controls/jack board + main/DSP board" split, typical of Behringer's 2024–25 Eurorack clones. Clouds is a single 2-layer PCB, so the board layout is not a copy of MI's.

### Gaps
- MCU part number, codec part number, external RAM (if any), crystal frequencies: not found. Someone needs to open a unit and photograph the board.
- No FCC ID found. The QSG shows SDoC wording, so there are likely no FCC internal photos at all.
- No YouTube teardown found in search results. YouTube itself was not searched directly.

---

## 2. Clouds reference hardware: exact MCU pin and ADC map, and which STM32F405 ADC pins are free

### Takeaway
Clouds v3.0 uses an STM32F405RGT6 (TQFP64), a WM8731 codec on I2C2 plus I2S2 full-duplex, a 74HC595 driving 4 bicolor LEDs, and 10 ADC1 channels on PA0–PA7 and PC0–PC1. **It has no external SRAM**: the grain buffer lives in internal SRAM (118,784 B) plus CCM (65,408 B). Firmware leaves ADC-capable pins **PB0 (IN8), PB1 (IN9), PC2 (IN12) and PC3 (IN13)** unused, along with USB pins PA11/PA12. The task brief mentioned "SRAM" as a Clouds part; that is not correct for Clouds v3.0.

### Cited Findings
**BOM (Clouds v3.0)** — [Clouds.xlsx BOM](https://github.com/pichenettes/eurorack/blob/master/clouds/hardware_design/Clouds.xlsx)
- IC5 STM32F405RGT6 (TQFP64); IC8 WM8731SEDS (SSOP28); IC1 74HC595 SIPO shift register; IC2/IC7 LM1117-3.3 LDOs (TO252 + SOT223); IC6 LM4040 10 V shunt reference; IC3 MCP6002 and IC4 MCP6004 rail-to-rail op-amps (CV conditioning); IC9/IC10 TL072 (audio IO); Q1/Q2 MMBT3904 (gate inputs); Q3 8 MHz crystal (MCU); Q4 12.288 MHz crystal (codec); D1/D2 1N5819HW (reverse-polarity protection).
- Panel parts: J1–J12 PJ-301M-12 vertical jacks (Thonkiconn type, 12 jacks); R18–R20, R43–R45 six 10k linear 9 mm Alpha pots ("15mm shaft", Thonk Alpha 9 mm link); R42 50k audio dual-gang Bourns PTV112-4420A-A503 (stereo input gain); LED1–4 Kingbright WP59EGW 5 mm red/green bicolor, common cathode; SW1 E-Switch LP4OA1PBCTG illuminated on-momentary switch with green LED (FREEZE); SW2/SW3 E-Switch TL1105SPF250Q 6 mm tact switches with 1RBLK caps (MODE, WRITE); SW4/SW5 Panasonic EVQ-Q2 SMT 6 mm switches.
- Rear headers (bottom side): **JP1 "FTDI Dongle" 1×6 2.54 mm; JP2 "JTAG" 2×5** (the BOM says 2.54 mm; the schematic library string is `M05X2MINIJTAG`, which suggests a 1.27 mm Cortex-debug footprint, so the BOM pitch columns for JP2/JP3 may be swapped); JP3 power 2×5 "red stripe".
- PCB: 2 layers, 106.1 × 88.9 mm; mostly SMT (0603 passives) with through-hole jacks, pots, LEDs and switches.

**Firmware pin map** (master branch; driver files linked)
| Function | MCU pin | Source |
|---|---|---|
| ADC1 rank 1: POSITION pot+CV (summed) | PA2 / ADC_IN2 | [adc.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/adc.cc), [adc.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/adc.h) |
| rank 2: DENSITY pot+CV (summed) | PA3 / IN3 | same |
| rank 3: SIZE pot | PC0 / IN10 | same |
| rank 4: SIZE CV | PA1 / IN1 | same |
| rank 5: PITCH pot | PC1 / IN11 | same |
| rank 6: V/OCT CV | PA4 / IN4 | same |
| rank 7: BLEND pot | PA7 / IN7 | same |
| rank 8: BLEND CV | PA5 / IN5 | same |
| rank 9: TEXTURE pot | PA6 / IN6 | same |
| rank 10: TEXTURE CV | PA0 / IN0 | same |
| ADC config | ADC1, 480-cycle sample time, DMA2 Stream0 Ch0 circular | same |
| Switches MODE / WRITE / FREEZE | PC11 / PC10 / PB8 (pull-ups, active low) | [switches.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/switches.h), [switches.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/switches.cc), [ui.h](https://github.com/pichenettes/eurorack/blob/master/clouds/ui.h) |
| Gate inputs TRIG / FREEZE | PB6 / PB7 (pull-ups, inverted via transistor) | [gate_input.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/gate_input.cc) |
| 4 bicolor LEDs via 74HC595 | DATA PB5, CLK PC5, LATCH/EN PC4 (8 bits = 4 LEDs × R/G) | [leds.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/leds.cc) |
| FREEZE switch LED | PB9 | same |
| WM8731 control | I2C2: SCL PB10, SDA PB11, 100 kHz, addr 0x1A/0x1B | [codec.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/codec.cc) |
| WM8731 audio | I2S2 + I2S2ext: WS PB12, SCK PB13, SD-in PB14, SD-out PB15, MCK PC6; DMA1 Stream4/Stream3 | same |
| Debug UART (FTDI header) | USART1 TX PA9, RX PA10, 9600 baud | [debug_port.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/debug_port.cc) |
| Debug scope pin (alternative use of PA9) | PA9 GPIO | [debug_pin.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/debug_pin.h) |
| Clocks / memory map | 8 MHz HSE → 168 MHz; app vector table at 0x08008000 (bootloader in first 32 KB) | [makefile](https://github.com/pichenettes/eurorack/blob/master/clouds/makefile), [system.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/system.cc) |
| Audio | codec.Init(master, 32000), so 32 kHz; buffers `block_mem[118784]` + `block_ccm[65536-128]` in CCM | [clouds.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/clouds.cc) |
| Firmware update | audio QPSK bootloader (`stm_audio_bootloader/qpsk`, 48 kHz); `upload_combo_jtag_erase_first` via JTAG/SWD | [makefile](https://github.com/pichenettes/eurorack/blob/master/clouds/makefile) |

- The schematic's MCU symbol strings confirm the alternate-function and ADC mapping used above: "PB0/ADC8", "PB1/ADC9", "PC2/SPI2_MISO/ADC12", "PC3/SPI2_MOSI/I2S2_SD/ADC13", "PC4/ADC14", "PC5/ADC15", "PA11/…/USBDM", "PA12/…/USBDP", "PA13/JTMS-SWDAT", "PA14/JTCK-SWCLK" — [clouds_v30.sch](https://github.com/pichenettes/eurorack/blob/master/clouds/hardware_design/pcb/clouds_v30.sch)
- The original MI manual lists a 4-LED VU meter (input level normally, output level when frozen), red for quality, green for BLEND-parameter selection, and green/yellow/red for parameter values — [MI Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)

### Inferences
- **STM32F405 ADC pins free on Clouds (per firmware):** PB0 (ADC12_IN8), PB1 (ADC12_IN9), PC2 (ADC123_IN12), PC3 (ADC123_IN13). PC4 (IN14) and PC5 (IN15) are taken by the LED shift register. All 16 ADC-capable pins are therefore: 10 used for CV/pots, 2 used as GPIO (LEDs), and 4 free.
- **Other GPIO not touched by firmware:** PA8 (MCO/TIM1_CH1), PA11/PA12 (USB OTG FS D−/D+), PC7, PC8, PC9, PC12, PC13, PC14/PC15 (32 kHz oscillator pins), PD2. PA13/PA14/PA15/PB3/PB4 go to the JTAG header; PB2 is BOOT1.
- "Unused in firmware" does not prove a pin is unconnected on the PCB. The binary Eagle schematic was not net-traced, so confirm with a continuity check or by opening the .sch/.brd in Eagle before relying on these as mod points.
- A Skies board would only share this pin map if Behringer kept an STM32F405 and copied the routing, which is unconfirmed (section 1).

### Gaps
- Exact Clouds net routing (for example whether PB0/PB1 go to test pads) was not verified because the .sch is binary Eagle and no Eagle tool was available.
- Exact JTAG header pitch (2.54 vs 1.27 mm) is ambiguous between BOM text and footprint name.

---

## 3. Does Skies have SWD/debug headers, test points, or a USB-C port wired to the MCU USB OTG (PA11/PA12) or a USB-serial bridge?

### Takeaway
Skies has a **front-panel USB Type-C socket** used only for firmware updates via SynthTribe. Nothing published shows whether it connects to the MCU's native USB or a bridge chip. I found **no information on an SWD header, test points or other internal headers**. Clouds, by contrast, has documented rear JTAG (2×5) and FTDI-UART (1×6) headers.

### Cited Findings
- Spec table: "USB: Type C Socket"; controls text: "USB – use this USB C socket to update the SKIES firmware using the SynthTribe app" — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- Product page: "USB interface on the front panel for firmware updates via the SynthTribe app" — [Behringer 0720-ADM](https://www.behringer.com/products/0720-ADM)
- Retail/news coverage (search snippets) notes that the USB-C port is the main functional addition over the original Clouds, which has no USB — [Synthtopia news](https://www.synthtopia.com/content/2025/06/05/behringer-skies-offers-a-budget-clone-of-the-mutable-instruments-clouds/), [gearnews](https://www.gearnews.com/behringer-skies-synth/)
- MI originals update by audio bootloader with no USB. A community tool targets the MI bootloader (Rings/Marbles/Clouds/Braids) and is not documented for Behringer hardware — [jkocontreras/Mutable-instruments-firmware](https://github.com/jkocontreras/Mutable-instruments-firmware)
- Clouds: JP1 "FTDI Dongle" 1×6 (USART1 PA9/PA10) and JP2 "JTAG" 2×5 on the PCB bottom side — [Clouds.xlsx BOM](https://github.com/pichenettes/eurorack/blob/master/clouds/hardware_design/Clouds.xlsx), [debug_port.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/debug_port.cc)

### Inferences
- If the Skies MCU is an STM32F4 with USB on PA11/PA12, SynthTribe may use a USB DFU or vendor-HID bootloader. That is speculation. Running `lsusb -v` with Skies connected (VID/PID, DFU class descriptor) is a safe, non-invasive first step to tell native USB from a bridge.
- Behringer production boards usually expose programming pads (tag-connect style or bare pads) rather than populated headers. This is a general pattern and has not been verified for Skies.

### Gaps
- No USB VID/PID, descriptor dump or DFU report for Skies was found.
- Existence and location of SWD pads or test points: not found.

---

## 4. Physical parts: pots, jacks, buttons, LEDs, depth, power, board count, SMD vs through-hole

### Takeaway
Officially: 7 knobs, 3 buttons (illuminated FREEZE, PARAMETER, SAVE/LOAD), 4 "multi-function" LEDs, 12 TS jacks, USB-C, 120 mA +12 V / 10 mA −12 V, 187 g, overall 128.5 × 91.12 × 55.7 mm (including knobs). Behringer renders show a two-PCB stack. Part types (pot model and shaft, jack model, plastic jack clips) are **not documented anywhere I could access**. One reader comment says the pots and jacks are "not as good" as MI's.

### Cited Findings
- Specs (QSG): buttons Freeze / Parameter / Save-Load; "LEDs 4 x multi function"; power "120 mA (+12 V) / 10 mA (−12 V)"; operating temperature 5–45 °C; dimensions "128.5 x 91.12 x 55.7 mm (5.06 x 3.59 x 2.19")"; 18 hp; weight 187 g (6.6 oz). Controls: Position, Size, Pitch, Input Gain, Density, Texture, "Frequency" (apparent typo, as there is no such knob on the panel), Blend — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- FREEZE: "The surrounding LED will be lit when the buffer is frozen" (a ring-lit button). The renders show a green ring around the FREEZE cap — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf), [Skies Right render](https://cdn-media.empowertribe.com/f3b491e9374d429da617c1918aae74ca/Image_BE_0720-ADM_SKIES_Right_XL.png)
- LED colours from the QSG: the 4 LEDs light green (mode or BLEND function), red (quality, save slot), "green and yellow then red" (BLEND value) and "orange" (calibration). This implies red/green bicolor LEDs, like Clouds — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- ModularGrid lists 18 HP, **25 mm depth**, 120 mA +12 V, 10 mA −12 V, 0 mA 5 V, $129 — [ModularGrid: Behringer Skies](https://modulargrid.net/e/behringer-skies). The 25 mm figure is user-entered and does not contradict the QSG's 55.7 mm, which is an overall height including knobs. Behringer publishes no behind-panel depth.
- The power figures (120/10 mA) are **identical** to MI's published Clouds figures ("10 mA from −12V and 120 mA from +12V") — [MI Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- Renders show two green PCBs plus a rear plate, black knurled knobs, and black plastic-collared jack bushings (not MI-style Thonkiconn hex nuts). These are renders only — [Skies Left render](https://cdn-media.empowertribe.com/76f1722549b3460bbd3ffda222750a2d/Image_BE_0720-ADM_SKIES_Left_XL.png)
- **Opinion (search snippet of a reader comment):** "Behringer is using different parts, which might cost less in some cases, and might cut corners in other cases … the pots and jacks are not as good" — [Synthtopia comments](https://www.synthtopia.com/content/2025/06/05/behringer-skies-offers-a-budget-clone-of-the-mutable-instruments-clouds/) (page not directly fetchable; snippet only)
- A German Thomann reviewer praised the build quality (snippet only, no board-level detail) — [Thomann: Behringer Skies](https://www.thomann.co.uk/behringer_skies.htm)
- Muziker's listing gives "CV Jack 3,5 mm (8 x), Jack 3,5 mm (2 x)", which is incomplete or inconsistent with the 12 jacks on the panel — [Muziker UK](https://www.muziker.co.uk/behringer-skies)

### Inferences
- Board count: **two PCBs**, based on Behringer renders (likely a front control/jack board and a rear MCU/power board). This needs a photo to confirm.
- SMD vs through-hole: not documented. Behringer's other clones typically use SMD for everything except panel parts, but that is not verified for Skies.
- The 9 mm Alpha D-shaft vs Behringer's own pot type, and the "plastic retention clip" jacks, could not be checked. Equipboard was unreachable and no other source mentioned clips.

### Gaps
- Pot manufacturer and shaft type, jack model, button part numbers, LED part numbers: not found.
- Behind-panel depth from Behringer: not published (ModularGrid's 25 mm is user-entered).
- Measured current draw: none found. The official figures look copied from Clouds.

---

## 5. Front-panel controls: Skies vs Clouds

### Takeaway
The front panels are functionally **almost identical**. Skies' "SAVE/LOAD" and "audio quality selection" are not additions, because Clouds (firmware 1.x) already has a "Blend parameter/Audio quality" button and a "Load/Save" button with 4 memory slots. Skies' only clear hardware addition is the **USB-C port**. Jack count (12), knob count (7, including stereo INPUT GAIN), button count (3) and LED count (4 + FREEZE ring) all match.

### Cited Findings
- Clouds buttons: FREEZE (latching); "Blend parameter/Audio quality" (hold 1 s for quality); "Load/Save" (4 slots, saving audio data, quality and processing mode). INPUT GAIN −18 dB to +6 dB; IN R normalled to IN L — [MI Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- Skies: PARAMETER button selects BLEND function (Wet/Dry, Stereo spread, Feedback, Reverb) and quality (32 kHz/16-bit stereo 1 s; 32k/16-bit mono 2 s; 16k/8-bit stereo companded 4 s; 16k/8-bit mono companded 8 s). SAVE/LOAD holds memory slots. Hold PARAMETER 5 s for modes: Granular, Pitch-shift/Time-stretch, Looping delay, Spectral. Calibration: hold SAVE/LOAD + press PARAMETER, play C2 (1 V), then C4 (3 V). INPUT GAIN −18 dB to +6 dB. Jacks: FREEZE, TRIG, POSITION, SIZE, V/OCT, BLEND, DENSITY, TEXTURE, IN L/R, OUT L/R — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- Clouds firmware has 3 switches named SWITCH_MODE, SWITCH_WRITE and SWITCH_FREEZE (the panel's Blend-param/quality, Load/Save and Freeze), and the 10 ADC channels listed in section 2 (7 pots, with POSITION and DENSITY pot+CV summed in analog) — [ui.h](https://github.com/pichenettes/eurorack/blob/master/clouds/ui.h), [adc.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/adc.h)
- Clouds has 4 quality settings with up to 8 s at the lowest-quality µ-law setting (per MI manual). Skies' QSG gives the same four settings and 1/2/4/8 s buffer lengths; Clouds' alternative modes (pitch-shift/time-stretch, looping delay, spectral) are well known but were not re-verified against the MI manual text in this session — [MI Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/), [Skies QSG](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- Retailers describe the module as corresponding exactly to the original apart from the colour scheme and knobs (snippet) — [keymodsynth](https://www.keymodsynth.com/product/behringer-skies/)

### Inferences
- Since the CV set matches Clouds exactly, a Skies board likely needs the same ≥10 analog inputs, including whether POSITION and DENSITY are summed in analog. An extra CV input mod on Skies would need a spare ADC pin on whatever MCU Behringer used.
- Skies' 5-second hold for alternative modes differs from Clouds' button combination, so the UI firmware was rewritten or adapted rather than copied byte-for-byte.

### Gaps
- Whether Skies' save slots are 4 (like Clouds) is implied by the 4-LED slot indication but not stated numerically in the QSG.

---

## 6. Stereo IO levels and output-level complaints

### Takeaway
Skies publishes IO specs (AC-coupled audio inputs at 22 kΩ, AC-coupled outputs at 1 kΩ, CV ±8 V at 50 kΩ, V/Oct 0–8 V, gates 5 Vpp at 50 kΩ) but **no audio level in Vpp**. Input gain matches Clouds (−18/+6 dB). I found **no Skies-specific output-level complaints or reports of analog IO changes**.

### Cited Findings
- Skies IO: "Audio Inputs left & right: 2 x 3.5 mm TS jack, AC coupled, impedance 22 kΩ"; "Audio Outputs left & right: 2 x 3.5 mm TS jack, AC coupled, impedance 1 kΩ"; Position/Size/Blend/Density/Texture CV "−8 V to +8 V range, impedance 50 kΩ"; V/Oct "0 V to +8 V, 50 kΩ"; Freeze and Trigger "5 V peak to peak, impedance 50 kΩ" — [Skies QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- Skies INPUT GAIN: "from −18 dB fully CCW to +6 dB fully CW … If the last LED is lit then soft clipping will occur" — same source. The Clouds manual gives the identical −18/+6 dB range — [MI Clouds manual](https://pichenettes.github.io/mutable-instruments-documentation/modules/clouds/manual/)
- Clouds analog path per BOM: WM8731 codec with TL072 ×2 for audio IO, 50k dual-gang audio-taper pot for stereo input gain, and an LM4040 10 V reference for CV offset — [Clouds.xlsx BOM](https://github.com/pichenettes/eurorack/blob/master/clouds/hardware_design/Clouds.xlsx)
- MI forum thread "Braids and clouds, low output levels?": the poster's low level into a Behringer mixer was traced to a TRS cable with a floating ring partly cancelling in a balanced input, not to Clouds hardware — [MI forum](https://forum.mutable-instruments.net/t/braids-and-clouds-low-output-levels/13111)
- Searches for Skies output level or volume complaints found none — [B&H listing (no level spec)](https://www.bhphotovideo.com/c/product/1920759-REG/behringer_skies_granular_processor_for_eurorack_skies_granular_processor_for.html)

### Inferences
- Identical gain range, input-gain-pot topology (stereo gain knob), and copied power figures point to Skies keeping Clouds' analog IO architecture (codec + op-amp IO). That is inference only.
- The 1 kΩ output impedance is a conventional series-protection value for Eurorack outputs. Output-level mods would follow the Clouds approach: change the output op-amp gain resistors. On Skies you would have to find the equivalent resistors on the PCB yourself.

### Gaps
- Measured Skies output level (Vpp) and input clipping level: not published, no measurements found.
- I could not confirm the specific Clouds "low output level" folklore from a primary MI source; the only forum thread found attributes it to cabling.
- Whether Skies changed analog IO components: unknown without a teardown.
