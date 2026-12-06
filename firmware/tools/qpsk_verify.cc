// Offline check of an audio-bootloader .wav before you play it into a module.
//
// Runs Mutable Instruments' own QPSK demodulator + packet decoder
// (stm_audio_bootloader/qpsk, from a pichenettes/eurorack checkout) over the
// .wav exactly the way stages/bootloader/bootloader.cc drives it, collects the
// pages the bootloader would write to flash, and compares them byte for byte
// with the firmware .bin (padded with 0xFF to a whole page, as the encoder does).
//
// Build (from this directory; EURORACK = path of a pichenettes/eurorack checkout):
//   g++ -O2 -std=gnu++14 -I"$EURORACK" qpsk_verify.cc
//       "$EURORACK/stm_audio_bootloader/qpsk/demodulator.cc"
//       "$EURORACK/stm_audio_bootloader/qpsk/packet_decoder.cc" -o qpsk_verify
//   (one command line; firmware/build.sh does this for you)
//
// Usage: qpsk_verify firmware.wav firmware.bin [page_size=2048] [gain=1.0]
//   page_size: 2048 for STM32F3 (Stages / Steps), 1024 for STM32F1.
//   gain:      scales the audio before decoding, to test level margin.
// Exit code 0 = the bootloader would have written exactly firmware.bin.
//
//        qpsk_verify --decode firmware.wav out.bin [page_size=2048]
//   Writes what the bootloader would program (whole pages, so padded with
//   0xFF) to out.bin; e.g. to inspect or diff someone else's release .wav.

#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>

#include "stm_audio_bootloader/qpsk/demodulator.h"
#include "stm_audio_bootloader/qpsk/packet_decoder.h"

using namespace stm_audio_bootloader;

// Same constants as stages/bootloader/bootloader.cc.
static const double kSampleRate = 48000.0;
static const double kModulationRate = 6000.0;
static const double kBitRate = 12000.0;

static bool ReadWav(const char* path, std::vector<int16_t>* out, uint32_t* rate) {
  FILE* f = fopen(path, "rb");
  if (!f) return false;
  char id[4];
  uint32_t size;
  if (fread(id, 1, 4, f) != 4 || memcmp(id, "RIFF", 4)) return false;
  if (fread(&size, 4, 1, f) != 1 || fread(id, 1, 4, f) != 4 ||
      memcmp(id, "WAVE", 4)) return false;
  uint16_t channels = 0, bits = 0;
  while (fread(id, 1, 4, f) == 4 && fread(&size, 4, 1, f) == 1) {
    if (!memcmp(id, "fmt ", 4)) {
      uint16_t fmt;
      uint32_t byte_rate;
      uint16_t align;
      if (fread(&fmt, 2, 1, f) != 1 || fread(&channels, 2, 1, f) != 1 ||
          fread(rate, 4, 1, f) != 1 || fread(&byte_rate, 4, 1, f) != 1 ||
          fread(&align, 2, 1, f) != 1 || fread(&bits, 2, 1, f) != 1) return false;
      fseek(f, size - 16, SEEK_CUR);
    } else if (!memcmp(id, "data", 4)) {
      if (channels != 1 || bits != 16) return false;
      out->resize(size / 2);
      out->resize(fread(out->data(), 2, out->size(), f));
      fclose(f);
      return true;
    } else {
      fseek(f, size, SEEK_CUR);
    }
  }
  fclose(f);
  return false;
}

int main(int argc, char** argv) {
  const bool decode_only = argc > 1 && !strcmp(argv[1], "--decode");
  if (decode_only) { ++argv; --argc; }
  if (argc < 3) {
    fprintf(stderr, "usage: %s firmware.wav firmware.bin [page_size] [gain]\n"
                    "       %s --decode firmware.wav out.bin [page_size]\n", argv[0], argv[0]);
    return 2;
  }
  const size_t page_size = argc > 3 ? atoi(argv[3]) : 2048;
  const double gain = argc > 4 ? atof(argv[4]) : 1.0;
  if (page_size == 0 || page_size % kPacketSize) {
    fprintf(stderr, "page_size must be a multiple of %d\n", (int)kPacketSize);
    return 2;
  }
  const size_t packets_per_page = page_size / kPacketSize;

  std::vector<int16_t> wav;
  uint32_t rate = 0;
  if (!ReadWav(argv[1], &wav, &rate) || rate != 48000) {
    fprintf(stderr, "need a 48 kHz mono 16-bit wav\n");
    return 2;
  }
  std::vector<uint8_t> expected;
  if (!decode_only) {
    FILE* fb = fopen(argv[2], "rb");
    if (!fb) { perror(argv[2]); return 2; }
    int c;
    while ((c = fgetc(fb)) != EOF) expected.push_back(c);
    fclose(fb);
    while (expected.size() % page_size) expected.push_back(0xff);
  }

  static PacketDecoder decoder;
  static Demodulator demodulator;
  // InitializeReception() in bootloader.cc
  decoder.Init(1000, true);  // scrambled stream, as encoded with -k
  demodulator.Init(
      kModulationRate / kSampleRate * 4294967296.0,
      kSampleRate / kModulationRate,
      2.0 * kSampleRate / kBitRate);
  demodulator.SyncCarrier(true);
  decoder.Reset();

  std::vector<uint8_t> flash;
  std::vector<uint8_t> rx(page_size);
  size_t packet_index = 0;
  bool done = false;
  size_t errors = 0;

  for (size_t n = 0; n < wav.size() && !done; ++n) {
    // NextSample(): the bootloader hands the demodulator a 12-bit sample
    // centred on 2048 (16-bit sample >> 6 after its input gain stage).
    int32_t s = static_cast<int32_t>(lrint(wav[n] * gain));
    if (s > 32767) s = 32767;
    if (s < -32768) s = -32768;
    demodulator.PushSample(static_cast<int16_t>(2048 + (s >> 6)));

    // main() loop body, run every 32 samples like the firmware's ISR cadence.
    if ((n & 31) != 31) continue;
    if (demodulator.state() == DEMODULATOR_STATE_OVERFLOW) {
      fprintf(stderr, "demodulator overflow at sample %zu\n", n);
      return 1;
    }
    demodulator.ProcessAtLeast(32);
    while (demodulator.available() && !done) {
      PacketDecoderState state = decoder.ProcessSymbol(demodulator.NextSymbol());
      switch (state) {
        case PACKET_DECODER_STATE_OK:
          memcpy(&rx[(packet_index % packets_per_page) * kPacketSize],
                 decoder.packet_data(), kPacketSize);
          ++packet_index;
          if ((packet_index % packets_per_page) == 0) {
            flash.insert(flash.end(), rx.begin(), rx.end());  // ProgramPage()
            decoder.Reset();
            demodulator.SyncCarrier(false);
          } else {
            decoder.Reset();
            demodulator.SyncDecision();
          }
          break;
        case PACKET_DECODER_STATE_ERROR_CRC:
        case PACKET_DECODER_STATE_ERROR_SYNC:
          fprintf(stderr, "%s error after %zu packets (sample %zu)\n",
                  state == PACKET_DECODER_STATE_ERROR_CRC ? "CRC" : "sync",
                  packet_index, n);
          ++errors;
          return 1;
        case PACKET_DECODER_STATE_END_OF_TRANSMISSION:
          done = true;
          break;
        default:
          break;
      }
    }
  }

  printf("decoded %zu packets, %zu pages (%zu bytes); expected %zu bytes; end-of-transmission: %s\n",
         packet_index, flash.size() / page_size, flash.size(), expected.size(),
         done ? "yes" : "no");
  if (decode_only) {
    if (!done) { fprintf(stderr, "no end-of-transmission marker: incomplete .wav\n"); return 1; }
    FILE* fo = fopen(argv[2], "wb");
    if (!fo || fwrite(flash.data(), 1, flash.size(), fo) != flash.size()) { perror(argv[2]); return 2; }
    fclose(fo);
    printf("wrote %s\n", argv[2]);
    return 0;
  }
  if (flash != expected) {
    size_t i = 0;
    while (i < flash.size() && i < expected.size() && flash[i] == expected[i]) ++i;
    printf("MISMATCH at byte %zu\n", i);
    return 1;
  }
  printf("OK: the bootloader would write exactly %s\n", argv[2]);
  return 0;
}
