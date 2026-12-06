# Board photo guide: Skies, Surges, Four LFO, Steps

When the modules arrive, these photos answer the open questions in [`firmware/README.md`](../firmware/README.md) and the hardware designs. Each section says which question a shot settles. Nothing here needs the module powered, except the two USB checks at the end.

## Safety first

- **Unplug the module from the case** before taking it out. Note which way the power ribbon's red stripe faces (−12 V) before you pull it.
- Most Behringer Eurorack modules are **two boards** joined by pin headers: a control board behind the panel and a main board behind that.
  - Remove the knobs (pull straight off) and the jack/pot nuts only if the boards won't separate otherwise.
  - Ease the boards apart evenly. Don't lever on components.
- Touch the case's metal before handling the boards, and put them on paper, not carpet or foam.

## How to shoot

1. **Both sides of every board**, square-on, filling the frame, in even light (daylight near a window, or two lamps at 45°). Shoot one overall photo, then halves or quarters close enough to read resistor markings.
2. **Chip markings under raking light.** Laser-etched part numbers vanish under direct light. Hold a torch almost flat to the board, from the side, and turn it until the text stands out. Take several angles. Include the logo, the full part number and the date/lot code line.
3. **Silkscreen designators** (R12, C3, U1, JP5 …) must be legible next to any part you photograph close up. They are how we name parts in the instructions.
4. **Something for scale** in the overall shots: a ruler, or a coin.
5. Keep the **file names** telling: `steps-main-front.jpg`, `skies-mcu-raking-2.jpg`.

## Every module: the checklist

| Shot | Why |
|---|---|
| Both sides of each board, overall | Layout, part count, which parts are on which board |
| Every IC, raking light | MCU, codec, op-amps, DAC/ADC identity |
| Any 2×5, 2×3, 1×4 or 1×5 header, or a row of bare pads near the MCU, with its silkscreen | SWD/JTAG or UART access for backup and flashing |
| Board-to-board headers | Which signals cross between boards |
| Power header, with the polarity marking | For the expander and companion power wiring |
| USB connector and the parts between it and the MCU | Whether USB goes straight to the MCU |
| Trimmers | What is factory-trimmed |
| Any unpopulated footprints | Cost-down leftovers are often useful mod points |

## Steps (Stages clone)

| Question | What to shoot |
|---|---|
| **Which STM32F373?** `RBT6` (128 KB) or `RCT6` (256 KB) | The MCU marking under raking light. `build.sh` assumes 128 KB and keeps the app under 96 KB. If it's an RC, there is more room for your own firmware. |
| **Is the SWD header fitted?** Stages has a 2×5 "mini JTAG" header (JP5). | The area around the MCU, with silkscreen. A header means a cheap ST-Link clone can back up the calibration page and flash in seconds. Bare pads mean soldering a header. |
| Same DAC and op-amps as Stages? | Every 8-pin and 14-pin chip. A different DAC would change the calibration and output code paths. |

## Four LFO (Batumi clone)

| Question | What to shoot |
|---|---|
| **The MCU** | Marking under raking light. An STM32F103x8/xB or a GD32F103 means the Batumi code is a candidate. Anything else means a port. |
| **SWD pads or header** (SWDIO, SWCLK, NRST, GND, 3V3) | Everything within ~2 cm of the MCU, with silkscreen. |
| **Read protection** | Not a photo: try the backup dump in [`firmware/README.md`](../firmware/README.md) §5 once SWD is found. If the read is refused, stop. |
| **Pin map** | Both sides of the board, sharp enough to follow traces from each pot, jack and LED to the MCU or its muxes (Batumi uses two 8:1 muxes and PWM outputs). |
| **USB path** | The micro-USB connector and the parts between it and the MCU. |

## Skies (Clouds clone)

| Question | What to shoot |
|---|---|
| **The MCU** | Marking under raking light. STM32F405RGT6 is Clouds' chip. Anything else is a port. |
| **The audio codec** | The small chip near the audio jacks. Clouds uses a WM8731; Behringer often substitutes. A different codec means writing a new driver. |
| **SWD pads or header** | Everything near the MCU, with silkscreen. |
| **USB-C wiring** | The connector and the path to the MCU (PA11/PA12 on an F4). This decides whether Behringer's USB updater can stay, or whether SWD becomes the only way in. |
| **External RAM or flash** | Any 8-pin SOIC or TSOP chip near the MCU. Clouds has none; an extra memory would hint at a different buffer design. |
| **Pin map** | Both sides, for the pots, jacks, buttons and LEDs. |

The [GRANULAR X companion](../hardware/skies-companion/) works without any of these answers. It only patches into the front-panel jacks.

## Surges (Ripples 2020 clone)

| Question | What to shoot |
|---|---|
| **The tap points** for [LIQUID X](../hardware/surges-expander/) | The four 220 pF capacitors around the 4-pole op-amp, the 33.2k resistors between the cells and the V2164 (or SSI2164). See [`hardware/surges-expander/README.md`](../hardware/surges-expander/README.md) §2. |
| **Designators vs. Ripples 2020** | Close-ups of the resistors around the op-amps that sum V/OCT (series 100k) and RESO CV (series 22k), with their designators. |
| **Room for the tap board** | The back of the board and the depth behind it (a side-on photo with a ruler). |
| **Op-amp part numbers** | OPA1679, TL074 or something else changes the expander's matching expectations. |

## Two USB checks (Skies and Four LFO, powered)

These need the module powered in a case and a Linux computer. They tell us what the USB bootloader presents, without changing anything on the module.

1. Plug the module's USB into the computer and run:

   ```
   lsusb
   lsusb -v -d <vendor>:<product> 2>/dev/null | head -80
   ```

   Use the vendor:product ID from the first command's line for the module.
2. Repeat while the module is in update mode, if SynthTribe puts it into one.
3. Save the output as text (`skies-lsusb.txt`, `fourlfo-lsusb.txt`).

An ST vendor ID of `0483` (product `df11`) with a DFU interface would mean the STM32's ROM DFU bootloader, the easiest case. A Behringer/Music Tribe ID means their own bootloader. The STM32F103's ROM bootloader has no USB at all, so on a Four LFO that turns out to be an F103, USB updates must go through Behringer's own bootloader.

## Sending them

Drop the photos and text files into the repo under `hardware/photos/<module>/`, or attach them to the conversation. Full-resolution originals are best. Don't crop the silkscreen.
