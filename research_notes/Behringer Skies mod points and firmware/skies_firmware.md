# Custom / alternative firmware feasibility for Behringer SKIES (0720-ADM)

Research date: 6 Dec 2026. Method: web search, Behringer product page and PDFs fetched directly, Mutable/Parasites/Superparasites source read from raw.githubusercontent.com, and a GitHub code search. Some sites could not be fetched in this session (gearnews.com, synthtopia.com and synthanatomy.com did not resolve; ModWiggler returned 403; an attempt on Gearspace was blocked). For those sites the notes rely on search-engine snippets, and each such claim says so. Reddit was not reachable either. I found no Reddit thread on Skies alt firmware, but I could not check Reddit directly.

## 1. How SynthTribe updates Behringer Eurorack modules (Skies, Four LFO, Brains), and whether the protocol or image format has been reverse engineered

### Takeaway
Skies is updated only over its front-panel USB-C port with Behringer's SynthTribe desktop app. Skies enumerates as a USB-MIDI device under Behringer's USB vendor ID and speaks Music Tribe SysEx, and its firmware images come from a Music Tribe cloud endpoint. There is no Mutable-style audio (WAV/QPSK) bootloader in any Behringer document. I found no public description of the SynthTribe flashing protocol itself. Nothing public says whether images are encrypted or cryptographically signed, and I found no community tool that flashes Skies.

### Cited Findings
- **Behringer product page (fetched 6 Dec 2026):**
  - "Update the firmware over USB C with the SynthTribe app."
  - It lists "USB interface on front panel to upgrade your module easily".
  - Downloads are the Firmware release notes v1.0.5 and the Synthtribe App v3.2.4 (Windows/macOS). No firmware file is offered for direct download; only the release-notes PDF is.
  - Source: [Behringer SKIES product page](https://www.behringer.com/en/products/0720-ADM)
- **Skies v1.0.5 release notes (29 Sept 2025, document dated 2025-09-18 Rev-1):**
  - Content: "Mode 2 (Pitch shifter/time-stretcher) functionality issue resolved."
  - How to update: "Download the latest Synthtribe app to perform the upgrade."
  - Source: [Release notes PDF (empowertribe CDN)](https://cdn-media.empowertribe.com/84b3a11a4fc54eb1ad3779fee4251063/Release-Notes_0720-ADM_SKIES_V1.0.5_2025-09-18_Rev-1.pdf); also mirrored at [mediavalet](https://cdn.mediavalet.com/aunsw/musictribe/CT1cQwR3Z0SQxHlIiqJJuQ/-PahRsiRCE6zopaMZR0EDw/Original/Release-Notes_0720-ADM_SKIES_V1.0.5_2025-09-18_Rev-1.pdf)
- **Quick Start Guide (Rev.1, 2025-01-23):** item "5. USB – use this USB C socket to update the SKIES firmware using the SynthTribe app." The cover reads "Authentic Reproduction of the MI Clouds, Granular Audio Processor". The QSG says nothing about an audio or WAV update path. Source: [QSG PDF](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- **Third-party tracker:** FW//RADAR lists Skies v1.0.5, released 29 Sep 2025. Source: [fwradar.com/brand/behringer](https://fwradar.com/brand/behringer), via search snippet.
- **SynthHUB device data.** SynthHUB (utajum/SynthHUB, MIT, last updated 3 Dec 2026) is a third-party, open-source WebUSB/WebMIDI alternative to SynthTribe. Its device data for SKIES contains:
  - USB product IDs `0x12c1` and `0x12c2`, under Behringer vendor ID `0x1397`
  - Music Tribe SysEx manufacturer ID `00 20 32` and model ID `00 01 5E`
  - SynthTribe "functions" `General` and `Update`
  - "protocol 3"
  - Sources: [SynthHUB README](https://github.com/utajum/SynthHUB), [skies.json](https://github.com/utajum/SynthHUB/blob/master/app/src/data/devices/skies.json), [skies/index.ts](https://github.com/utajum/SynthHUB/blob/master/app/src/devices/skies/index.ts)
- **SynthHUB firmware handling:**
  - SynthHUB reads the device firmware version with SysEx command `0x08`.
  - Its server route queries the Music Tribe cloud at `/firmware/behringer/{family}/{model}`. The family/model value for Skies is `skies`/`skies`.
  - The cloud response holds a version list with `s3Url`/`binary`, `checksum`, `bytes` and `notes`. The code comment describes the download as "a fresh pre-signed .syx URL".
  - "Pre-signed" here means a time-limited S3 download link. It is not a cryptographic signature on the firmware.
  - The README states: "Firmware update is out of scope of this app," and the code says "info only - never flashes".
  - Sources: [firmware.ts](https://github.com/utajum/SynthHUB/blob/master/app/src/lib/firmware.ts), [api/firmware.ts](https://github.com/utajum/SynthHUB/blob/master/app/src/pages/api/firmware.ts)
- **Other Behringer Eurorack modules with USB IDs in SynthHUB:** `four-lfo` (0x129d/0x129e), `brains` (0x123c), `brains-rld` (0x12b3), `halos` (0x12d6/0x12d7). These modules use the same USB/SynthTribe channel. Source: [SynthHUB pid-map.json](https://github.com/utajum/SynthHUB/blob/master/app/src/data/pid-map.json)
- **Four LFO:** it has "a micro USB socket for updating the firmware using the SynthTribe application", and Bonedo reports that it runs on Xaoc Batumi's open-source firmware. Sources: [manualslib Four LFO QSG](https://manualslib.mx/manual/918357/Behringer-Four-Lfo.html?page=7) and [Bonedo](https://www.bonedo.de/artikel/behringer-four-lfo-vierfacher-lfo-fuer-eurorack), both via search snippets.
- **Search for SynthTribe reverse engineering:** a search for reverse-engineered SynthTribe update protocols found nothing specific to SynthTribe. Two GitHub repos (james-see/synthtribe2midi, echolevel/Acid-Injector) handle SynthTribe *sequence/pattern* formats, not firmware. Sources: GitHub repository search of 6 Dec 2026 ([synthtribe2midi](https://github.com/james-see/synthtribe2midi), [Acid-Injector](https://github.com/echolevel/Acid-Injector))

### Inferences
- **What the protocol probably is:** Skies firmware probably arrives as a `.syx`-style blob that SynthTribe sends over USB-MIDI SysEx. That reading rests on the "Update" function, the SysEx device identity and SynthHUB's ".syx" comment. It is an inference from a third-party code comment. It has not been confirmed by Behringer, and nobody has publicly confirmed it by capturing the transfer.
- **Second USB product ID:** Most Behringer devices in the SynthHUB map have a pair of USB PIDs, including Skies (0x12c1/0x12c2). One is very likely an application mode and the other an update/bootloader mode. This is unverified.
- **Encryption and signing:** whether the image is encrypted, checksummed only, or cryptographically signed is unknown publicly. The cloud metadata includes a `checksum` field, but that says nothing about signing.
- **What this means for a hobbyist:** the SynthTribe path cannot load arbitrary code unless someone documents the image format and the bootloader accepts unsigned images. Neither has been shown publicly.

### Gaps
- No public capture or write-up of the SynthTribe-to-Skies update transfer, the image format, or the encryption/signing status was found (searched 6 Dec 2026).
- No Behringer documentation on a manual bootloader or DFU entry procedure for Skies was found. The QSG and release notes mention only SynthTribe.
- Whether STM32 ROM DFU (BOOT0) is reachable on the Skies PCB is unknown. No teardown or PCB photos were found.

## 2. Behringer precedent: Brains (Plaits clone), the "leaked firmware" and "unlock code" story, and Behringer's 2026 openness

### Takeaway
The "Brains firmware on Plaits" story from July 2021 was a claim that gearnews itself debunked. I found no case in which anyone loaded non-Behringer firmware onto a Behringer Mutable clone. Behringer's stance on openness changed in Oct–Nov 2026 with the IGNITE sequencer and the AQ64L pad controller, both explicitly open to custom firmware. Nothing extends that to Skies, but at least one reader has publicly asked for "Parasites firmware for Skies".

### Cited Findings
- **The July 2021 gearnews story:**
  - Gearnews reported a claim that "a leaked Behringer BRAINS firmware can be run on the Mutable Instruments Plaits giving access to the display software".
  - The source was an Instagram post by Vladimir Pantelic, who had wired an OLED display onto a Plaits.
  - Gearnews said the display "has absolutely nothing to do with the Brains firmware which has not, to my knowledge, been leaked."
  - Source: [gearnews, "Leaked firmware claims to turn PLAITS into BRAINS"](https://www.gearnews.com/leaked-firmware-claims-to-turn-plaits-into-brains/), via search snippets (site not fetchable).
- **The "unlock code" detail:** one search summary of the same gearnews article quoted it as saying the new Brains modes are inaccessible "because of a security feature that requires a special unlock code in the bootloader". A second search summary of the same article found no mention of an unlock code. **This detail is unconfirmed.** It should be checked against the article before it is used.
- **Brains Reloaded (March 2023):**
  - A free update adding five engines, among them FM, a TD-3 bassline and an audio scope.
  - Installed over USB with SynthTribe.
  - Behringer did not copy Mutable's late-2022 Plaits update, because "the new MI Plaits algorithms are not open-source".
  - Sources: [Synth Anatomy, Mar 2023](https://synthanatomy.com/2023/03/behringer-brains-reloaded-new-update-adds-5-engines-fm-synth-td-3.html), [Synthtopia, 2 Mar 2023](https://www.synthtopia.com/content/2023/03/02/behringer-brains-reloaded-adds-5-new-modes/), via search snippets.
- **Plaits Palette:** the browser-based custom Plaits firmware builder "does not work with Behringer Brains, as that module uses a different internal architecture and firmware flashing system". Source: [gearnews, Plaits Palette](https://www.gearnews.com/plaits-palette-synth-journal/), via search snippet.
- **KVR forum comments:** commenters noted that Mutable's code is MIT-licensed rather than GPL, so Behringer "aren't obliged to release their modified code". They also noted that the originals use an audio bootloader "with no need for a USB connection". Source: [KVR Behringer Brains thread](https://www.kvraudio.com/forum/viewtopic.php?t=566552&start=15), via search snippet.
- **ModWiggler, "Behringer Mutable Instrument clones" (2025), per search-engine summary:**
  - Behringer's clones run on "the specific hardware chip Behringer uses" and "use completely different firmware loading processes".
  - Alt firmware is impossible "unless Behringer integrates them at some point" or "someone hacks them in the future".
  - Source: [ModWiggler t=289385, page 2](https://www.modwiggler.com/forum/viewtopic.php?t=289385&start=50). The site returned 403, so this is a snippet only, with no poster name or date.
- **Behringer IGNITE sequencer (Oct 2026):** shipped with open firmware and an open-source project on GitHub. Synthtopia says the repo supports community experimentation but "is not yet a ready-to-install custom-firmware package". Sources: [Synthtopia, 31 Oct 2026](https://www.synthtopia.com/content/2026/10/31/behringer-ignite-sequencer-open-source-project-details-midi-cv-gate-internal-sound-engine/), [Synth Anatomy, Oct 2026](https://synthanatomy.com/2026/10/behringer-ignite-64-channel-multi-track-sequencer-with-open-firmware.html), via search snippets.
- **Behringer AQ64L (mid-Nov 2026):** positioned as an open hardware platform, with a developer kit, example firmware, hardware documentation and tools for building and installing custom firmware, all on GitHub. Sources: [Synthtopia, 13 Nov 2026](https://www.synthtopia.com/content/2026/11/13/behringer-opens-new-aq64l-64-pad-midi-controller-to-custom-firmware/), [gearnews](https://www.gearnews.com/?p=264950), via search snippets.
- **Reader comment on the AQ64L article:** one reader asked for "parasites firmware for skies". It is a request, not a release. Source: [Synthtopia AQ64L article comments](https://www.synthtopia.com/content/2026/11/13/behringer-opens-new-aq64l-64-pad-midi-controller-to-custom-firmware/), via search snippet.
- **Older Behringer firmware hacking (non-Eurorack):** documented for the DEQ2496 ([behringerctl docs](https://github.com/Malvineous/behringerctl/blob/master/doc/behringer-deq2496.md)) and the BCD2000 ([BCD2000HIDplus](https://github.com/xd2/BCD2000HIDplus)). I found no write-up of custom firmware loaded onto a Crave, Neutron, Model D or any Behringer Eurorack module.

### Inferences
- The Brains precedent points one way: Behringer's Mutable clones get Behringer-authored firmware through SynthTribe, with no community firmware path. Five years after launch, I found no public route to run Plaits or other firmware on Brains. Skies should be expected to follow the same pattern.
- The IGNITE/AQ64L openness of late 2026 gives a lobbying hook. Asking Behringer through community.musictribe.com for an official "alt firmware" or Parasites-mode update is the most realistic, legitimate route. Neither opened product is a Eurorack DSP module, though, and I found no statement extending openness to the clones.

### Gaps
- The original text of the gearnews "unlock code" claim could not be fetched to check it.
- No primary account was found of anyone dumping Brains firmware or attaching SWD to it.

## 3. Reports (2025–2026) of Parasites or other Clouds firmware on Skies, Skies firmware dumps, or SWD access

### Takeaway
I found none. As of 6 Dec 2026, there is no public report, repo or video of Parasites, Beat Repeat, Superparasites or stock Mutable Clouds firmware running on a Behringer Skies. There is also no Skies firmware dump, SWD/JTAG session, MCU identification or PCB teardown.

### Cited Findings
- Searches for Skies plus Parasites, Oliverb, Beat Repeat or alt firmware returned no Skies-specific result. The Parasites/Superparasites pages that did come up concern Mutable Clouds and Grayscale hardware only. Sources: [Superparasites](https://github.com/patrickdowling/superparasites), [Parasites releases](https://github.com/mqtthiqs/parasites/releases?page=3)
- The only Skies-plus-Parasites hit is the reader request on Synthtopia's AQ64L article (Nov 2026). Source: [Synthtopia](https://www.synthtopia.com/content/2026/11/13/behringer-opens-new-aq64l-64-pad-midi-controller-to-custom-firmware/), via snippet.
- A YouTube video titled "Mutable Instruments CLOUDS clone (Parasite firmware) & Behringer System 55" exists. From its title it shows a Clouds clone (not identified as Skies) running Parasites, alongside a Behringer System 55. I did not verify its contents. Source: [YouTube](https://www.youtube.com/watch?v=Ep5wsrG9sbI)
- The curated list awesome-music-gear-firmware lists Parasites for Clouds, Tides, Warps and Elements, with no Behringer clone listed. Source: [Lapin/awesome-music-gear-firmware](https://github.com/Lapin/awesome-music-gear-firmware), via search snippet.
- A GitHub repository search (6 Dec 2026) for "behringer skies" and "skies clouds firmware" returned no repositories. The only Skies references found in GitHub code are SynthHUB's device-control files. Source: GitHub search, e.g. [SynthHUB skies.json](https://github.com/utajum/SynthHUB/blob/master/app/src/data/devices/skies.json)
- No teardown, PCB photo or MCU marking for Skies was found. A Synthtopia launch-article commenter speculated that Skies uses "different parts", but that is not a teardown. Source: [Synthtopia, 5 Jun 2025](https://www.synthtopia.com/content/2025/06/05/behringer-skies-offers-a-budget-clone-of-the-mutable-instruments-clouds/), via snippet.
- **General background on STM32 read-out protection:** with RDP Level 1 set, flash cannot be read over SWD, which is the usual blocker for dumping commercial firmware. Source: [Zek Topic, Apr 2025](https://zektopic.blogspot.com/2025/04/dumping-firmware-and-resetting-fuses-of.html), via snippet. Whether Skies uses an STM32, or sets RDP, is unknown.

### Inferences
- A hobbyist would be first to attempt this. Before anything else, they would need to identify the MCU, find SWD pads, and establish whether the part is an STM32F4 like the original or something else.

### Gaps
- Reddit r/modular, ModWiggler (403) and the Mutable forum could not be checked directly. Results for those sites rest on search-engine coverage only.
- No FCC internal photos or service manual for Skies were found.

## 4. Porting effort: what Clouds-family firmware depends on, and licensing

### Takeaway
Clouds firmware is tightly bound to an STM32F4 at 168 MHz, a WM8731 codec on I2S2/I2C2, 10 ADC channels, internal RAM plus CCM buffers (no external SRAM), and a QPSK audio bootloader. If Skies used the same MCU, pin map and codec, the stock Clouds or Parasites binaries might run after a flash over SWD. That is speculative. If the hardware differs, the precedent is Superparasites' port to Grayscale Supercell, which needed its own drivers, linker script and bootloader. The MIT code licence permits all of this but puts no obligation on Behringer to publish its Skies source.

### Cited Findings
- **Clouds application makefile:**
  - `F_CPU = 168000000L`, `FAMILY = f4xx`, `APPLICATION_LARGE = TRUE`, `BOOTLOADER = clouds_bootloader`.
  - Upload is `upload_combo_jtag_erase_first`, i.e. JTAG/SWD for the factory flash.
  - The `wav` target encodes the binary with `stm_audio_bootloader/qpsk/encoder.py -t stm32f4 -s 48000 -b 12000 -c 6000 -p 256`. This is the end-user update path.
  - Source: [clouds/makefile](https://github.com/pichenettes/eurorack/blob/master/clouds/makefile)
- **Clouds bootloader:** built from `clouds/bootloader` plus `stm_audio_bootloader/qpsk`, so updates are audio-in. Source: [clouds/bootloader/makefile](https://github.com/pichenettes/eurorack/blob/master/clouds/bootloader/makefile)
- **Codec:** the header comment reads "WM8371 Codec support" (sic; the part is the WM8731). Control is on I2C2 (PB10/PB11) and audio on SPI2/I2S2 with I2S2ext full-duplex, using 32-sample blocks. Sources: [clouds/drivers/codec.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/codec.h), [codec.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/codec.cc)
- **ADC:** 10 channels: position, density, size pot, size CV, pitch pot, V/OCT, blend pot, blend CV, texture pot, texture CV. Position and density pot+CV share one channel each. Source: [clouds/drivers/adc.h](https://github.com/pichenettes/eurorack/blob/master/clouds/drivers/adc.h)
- **Memory:**
  - `uint8_t block_mem[118784]` in main SRAM.
  - `block_ccm[65536 - 128]` in CCM, the STM32F4 core-coupled RAM.
  - "Pre-allocate big blocks in main memory and CCM. No malloc here."
  - There is no external SRAM. This is why buffers are about 1 s at 32 kHz/16-bit stereo.
  - Source: [clouds/clouds.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/clouds.cc)
- **Skies buffer qualities match Clouds exactly:** 32 kHz 16-bit stereo for 1 s, 32 kHz 16-bit mono for 2 s, 16 kHz 8-bit stereo companded for 4 s, and 16 kHz 8-bit mono companded for 8 s. Source: [Skies QSG](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- **Parasites:** adds `PLAYBACK_MODE_OLIVERB` and `PLAYBACK_MODE_RESONESTOR` to the four stock modes in the same Clouds code base (`clouds/dsp/granular_processor.h`), so it targets the same hardware. Source: [mqtthiqs/parasites granular_processor.h](https://github.com/mqtthiqs/parasites/blob/master/clouds/dsp/granular_processor.h)
- **Superparasites:** "Port of Clouds/Parasites/Beat Repeat to Grayscale Supercell and Microcell". It has eight modes: Granular, Pitch shifter/time stretch, Looping delay, Spectral madness, Oliverb, Resonestor, Beat Repeat, Spectral clouds. The README warns that it "has platform-specific drivers and a custom linker script and is not compatible with other hardware versions of Clouds" and that "the bootloader is the least tested part". The Supercell makefile targets `MCU = STM32F427_437xx` at 168 MHz with a custom linker script and a `supercell_bootloader`. Sources: [Superparasites README](https://github.com/patrickdowling/superparasites), [supercell/makefile](https://github.com/patrickdowling/superparasites/blob/master/supercell/makefile)
- **Licensing:** Mutable's repo states "Code (STM32F projects): MIT license. Hardware: cc-by-sa-3.0." It adds: "Mutable Instruments is a registered trademark… should not be used on any of the derivative works." Parasites and Superparasites keep the MIT licence. Sources: [pichenettes/eurorack README](https://github.com/pichenettes/eurorack), [Superparasites README](https://github.com/patrickdowling/superparasites)
- **Whether Behringer must publish source:** the MIT licence means Behringer is not required to release modified source. Source: [KVR thread](https://www.kvraudio.com/forum/viewtopic.php?t=566552&start=15), via snippet.

### Inferences
- **Scenario A: Skies is a near-1:1 Clouds circuit** (STM32F405 or a pin-compatible clone, WM8731-class codec, same pin map). Stock Clouds or Parasites could in principle be flashed over SWD. You would lose the ability to return to Behringer firmware unless it had first been backed up, and a backup is impossible if RDP is set. The QSG's "Authentic Reproduction" wording and the identical buffer and mode specs hint at a close port, but they prove nothing about the silicon.
- **Scenario B: different MCU or codec** (for example a GD32F4, a larger STM32, or a different codec or pin map). A port would need new `drivers/` (codec, ADC mapping, LEDs, switches, gate inputs), a linker script, and possibly a new bootloader. Superparasites shows this is feasible for a capable embedded developer: days to weeks of work, not months. It still needs a schematic, which Skies does not have publicly, or reverse-engineered pin mappings.
- **USB-C does not mean open DFU.** The USB-C port runs Behringer's own protocol (section 1). Using it for custom firmware would require the bootloader to accept foreign images. SWD, if the pads exist and are not locked, is the realistic hobbyist path. It can brick the module and almost certainly voids the warranty.
- **Legal position:** flashing MIT-licensed Clouds code onto hardware you own raises no licence problem with the Mutable code. Copying, redistributing or circumventing protections on Behringer's own firmware is a separate matter and out of scope here.

### Gaps
- Skies' MCU, codec, memory, SWD access and RDP state are all unknown. No teardown was found.
- Whether Skies' SynthTribe bootloader verifies signatures is unknown.

## 5. Does Skies ship the hidden Clouds modes or Parasites-style modes, and what is on Behringer's roadmap?

### Takeaway
Skies ships exactly the four stock Clouds playback modes (Granular, Pitch shift/Time stretch, Looping delay, Spectral), reached by holding PARAMETER for about 5 s. That mirrors stock Clouds, where a 4-second hold on the mode button opens playback-mode selection. There are no Parasites modes (Oliverb, Resonestor) and no Beat Repeat. Behringer's only roadmap statement is the generic "More updates and features are in development!" in the v1.0.5 release notes.

### Cited Findings
- **Skies QSG ("ALTERNATIVE MODES"):** "accessed by pressing and holding the PARAMETER button (3) for five seconds. One of the four LEDs (2) will light up in red… 1. Granular Synthesis/Processing (default) 2. Pitch Shifting and Time Stretching 3. Looping Delay 4. Spectral Processing". Source: [Skies QSG](https://cdn-media.empowertribe.com/793227fb395f4263a10080bc4c5cfec4/QSG_BE_0720-ADM_SKIES_67x125mm_WW_2025-01-23_Rev.1.pdf)
- **Product page:** "Hold PARAMETER for five seconds to reach three alternative modes." Source: [Behringer SKIES](https://www.behringer.com/en/products/0720-ADM)
- **Stock Clouds code:**
  - `kVeryLongPressDuration = 4000`. Releasing `SWITCH_MODE` after ≥4000 ms enters `UI_MODE_PLAYBACK_MODE`, and further presses cycle `(playback_mode + 1) & 3`.
  - The enum is `PLAYBACK_MODE_GRANULAR, _STRETCH, _LOOPING_DELAY, _SPECTRAL`.
  - Sources: [clouds/ui.cc](https://github.com/pichenettes/eurorack/blob/master/clouds/ui.cc), [clouds/dsp/granular_processor.h](https://github.com/pichenettes/eurorack/blob/master/clouds/dsp/granular_processor.h)
- **Behringer roadmap statement:** the v1.0.5 notes say "Thanks to our users for your feedback—this update includes fixes and improvements raised by the community. More updates and features are in development!" Source: [Skies v1.0.5 release notes](https://cdn-media.empowertribe.com/84b3a11a4fc54eb1ad3779fee4251063/Release-Notes_0720-ADM_SKIES_V1.0.5_2025-09-18_Rev-1.pdf)
- **Latest firmware:** v1.0.5 is still the newest Skies firmware listed on the product page as of 6 Dec 2026, with SynthTribe at v3.2.4. Source: [Behringer SKIES](https://www.behringer.com/en/products/0720-ADM)

### Inferences
- **Parity with stock Clouds:** Skies' feature set matches stock Clouds firmware v1.x: four modes, four quality settings, four save slots, blend-parameter cycling. Nothing suggests Behringer has added Parasites modes.
- **Brains precedent:** Brains Reloaded added Behringer's own engines about 18 months after launch. A similar Skies update is plausible, possibly drawing on the MIT-licensed Parasites code (Oliverb/Resonestor), but there is no evidence of one. This is speculation.

### Gaps
- No firmware versions or changelogs before v1.0.5 were found. Whether 1.0.x changed anything beyond bug fixes is unknown.

## 6. How Behringer's other Mutable clones handle firmware, and why Skies differs

### Takeaway
Behringer uses two update paths. Some clones keep a Mutable-style audio bootloader: Steps (Stages clone) and Chaos (Marbles clone) take 48 kHz WAV files played into a CV input. Others use USB plus SynthTribe: Brains (Plaits), Skies (Clouds), and Four LFO (Batumi). Surges (Ripples) is analog and needs no firmware. I found no confirmation that Steps accepts community Stages WAVs such as qiemem. Skies sits on the closed USB/SynthTribe path.

### Cited Findings
- **Behringer Steps:** updated by playing a firmware audio file from behringer.com into the CV input of the last step while powering up with that step's button held. The LEDs act as a level meter. Source: [manualslib Behringer Steps manual](https://www.manualslib.de/manual/1542548/Behringer-Steps.html?page=10), via snippet.
- **Behringer CHAOS:** its release notes reference a 48 kHz WAV firmware file. Source: [Chaos v1.4.0 release notes](https://cdn.mediavalet.com/aunsw/musictribe/YDVob_wCCkKWDunPwT46IA/SGcriPcF8U2XxAX-xqT78Q/Original/Release-Notes_BE_0720-ACM_CHAOS_v1-4-0.pdf), via snippet. A direct fetch returned HTTP 500.
- **qiemem:** the Stages alternative firmware by qiemem exists for Mutable Stages. Source: [Synth Anatomy, Dec 2020](https://synthanatomy.com/2020/12/mi-stages-qiemem-update-new-firmware-opens-the-door-to-more-complex-modulations.html). The search found no source confirming that a qiemem build is compatible with Behringer Steps. The brief's premise that "Steps accepts Stages WAV files incl. qiemem" is unverified by this research.
- **Behringer Surges and Chaos:** introduced in 2023 as clones of Ripples (analog filter) and Marbles respectively. Source: [MATRIXSYNTH, Apr 2023](https://www.matrixsynth.com/2023/04/behringer-introduces-four-lfo-chaos.html), via snippet.
- **USB/SynthTribe modules:** Brains, Four LFO, Skies and Halos all have USB product IDs in SynthHUB's map. Brains Reloaded is installed via SynthTribe over USB. Sources: [SynthHUB pid-map.json](https://github.com/utajum/SynthHUB/blob/master/app/src/data/pid-map.json); [Synth Anatomy](https://synthanatomy.com/2023/03/behringer-brains-reloaded-new-update-adds-5-engines-fm-synth-td-3.html), via snippet.
- **Plaits Palette:** does not support Brains because of a "different internal architecture and firmware flashing system". Source: [gearnews](https://www.gearnews.com/plaits-palette-synth-journal/), via snippet.

### Inferences
- **Why Skies differs from Steps and Chaos** (speculative):
  - Modules with a USB port get SynthTribe integration: version reporting over SysEx and cloud-delivered images. That replaces the open QPSK/FSK audio bootloader, whose WAV encoder is MIT-published.
  - On audio-bootloader clones, an encoder-compatible WAV can in principle be built from community source if the hardware matches. A USB/SynthTribe module has no such public path.
  - The USB route also lets Behringer control the image format and any verification.
- **What a Skies owner can do today:**
  - Use the four stock modes.
  - Lobby Behringer, citing IGNITE/AQ64L openness and the MIT licence of Parasites.
  - Or open the module and investigate SWD. That carries a high risk of bricking or voiding the warranty, and the hardware is undocumented.

### Gaps
- No primary confirmation of the Chaos or Steps bootloader being Mutable's stm_audio_bootloader (QPSK vs FSK, encoder parameters) was found.
- Nothing was found on whether Behringer Steps rejects or accepts non-Behringer Stages WAVs.
- No information on a Behringer Rings, Tides or Elements clone was found in this session.
