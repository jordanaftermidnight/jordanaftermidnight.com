#!/usr/bin/env python3
#
# Python 3 port of Mutable Instruments' stm_audio_bootloader QPSK encoder
# (stm_audio_bootloader/qpsk/encoder.py + audio_stream_writer.py).
#
# Original: Copyright 2013 Emilie Gillet. MIT licence:
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#
# Port changes, behaviour-preserving: integer division where Python 2 divided
# ints, bytes instead of str, open() instead of file(), range() instead of
# xrange(). The signal maths, packet layout, scrambler and WAV header are
# unchanged. Verify any output with qpsk_verify (decodes it with Mutable's own
# bootloader decoder and compares against the .bin).
#
# Steps / Stages (STM32F373):
#   python3 qpsk_encoder.py -t stm32f3 -k -s 48000 -b 12000 -c 6000 -p 256 stages.bin
# These are the arguments of the "wav" target in eurorack/stages/makefile.

import argparse
import logging
import struct
import sys
import zlib

import numpy


class Scrambler:
    def __init__(self, seed=0):
        self._state = seed

    def scramble(self, data):
        out = bytearray(data)
        for index in range(len(out)):
            out[index] ^= self._state >> 24
            self._state = (self._state * 1664525 + 1013904223) & 0xFFFFFFFF
        return bytes(out)


class QpskEncoder:
    def __init__(self, sample_rate=48000, carrier_frequency=2000, bit_rate=8000,
                 packet_size=256, scramble=False):
        period = sample_rate // carrier_frequency
        symbol_time = sample_rate // (bit_rate // 2)
        assert (symbol_time % period == 0) or (period % symbol_time == 0)
        assert (sample_rate % carrier_frequency) == 0
        assert (sample_rate % bit_rate) == 0
        self._sr = sample_rate
        self._br = bit_rate
        self._carrier_frequency = carrier_frequency
        self._sample_index = 0
        self._packet_size = packet_size
        self._scrambler = Scrambler(0) if scramble else None

    @staticmethod
    def _upsample(x, factor):
        return numpy.tile(x.reshape(len(x), 1), (1, factor)).ravel()

    def _encode_qpsk(self, symbol_stream):
        ratio = self._sr // self._br * 2
        symbol_stream = numpy.array(symbol_stream)
        bitstream_even = 2 * self._upsample(symbol_stream % 2, ratio) - 1
        bitstream_odd = 2 * self._upsample(symbol_stream // 2, ratio) - 1
        return bitstream_even / numpy.sqrt(2.0), bitstream_odd / numpy.sqrt(2.0)

    def _modulate(self, q_mod, i_mod):
        num_samples = len(q_mod)
        t = (numpy.arange(0.0, num_samples) + self._sample_index) / self._sr
        self._sample_index += num_samples
        phase = 2 * numpy.pi * self._carrier_frequency * t
        return q_mod * numpy.sin(phase) + i_mod * numpy.cos(phase)

    def _encode(self, symbol_stream):
        return self._modulate(*self._encode_qpsk(symbol_stream))

    def _code_blank(self, duration):
        num_zeros = int(duration * self._br / 8) * 4
        symbol_stream = numpy.zeros((num_zeros, 1)).ravel().astype(int)
        return self._encode(symbol_stream)

    def _code_packet(self, data):
        assert len(data) <= self._packet_size
        if len(data) != self._packet_size:
            data = data + b'\xff' * (self._packet_size - len(data))
        if self._scrambler:
            data = self._scrambler.scramble(data)
        crc = zlib.crc32(data) & 0xFFFFFFFF
        # 16x 0 for the PLL ; 8x 21 for the edge detector ; 8x 3030 for syncing
        preamble = [0] * 8 + [0x99] * 4 + [0xCC] * 4
        crc_bytes = [crc >> 24, (crc >> 16) & 0xFF, (crc >> 8) & 0xFF, crc & 0xFF]
        symbol_stream = []
        for byte in preamble + list(data) + crc_bytes:
            symbol_stream.append((byte >> 6) & 0x3)
            symbol_stream.append((byte >> 4) & 0x3)
            symbol_stream.append((byte >> 2) & 0x3)
            symbol_stream.append((byte >> 0) & 0x3)
        return self._encode(symbol_stream)

    def code_intro(self):
        yield numpy.zeros((1 * self._sr, 1)).ravel()
        yield self._code_blank(1.0)

    def code_outro(self, duration=1.0):
        yield self._code_blank(duration)

    def code(self, data, page_size=1024, blank_duration=0.06):
        if len(data) % page_size != 0:
            data += b'\xff' * (page_size - (len(data) % page_size))
        offset = 0
        remaining_bytes = len(data)
        num_packets_written = 0
        while remaining_bytes:
            size = min(remaining_bytes, self._packet_size)
            yield self._code_packet(data[offset:offset + size])
            num_packets_written += 1
            if num_packets_written == page_size // self._packet_size:
                yield self._code_blank(blank_duration)
                num_packets_written = 0
            remaining_bytes -= size
            offset += size


class AudioStreamWriter:
    """Streaming mono/multichannel PCM .wav writer (same header as the original)."""

    def __init__(self, file_name, sample_rate, bitdepth=16, num_channels=1):
        self._sample_rate = sample_rate
        self._bitdepth = bitdepth
        self._num_channels = num_channels
        self._f = open(file_name, 'wb')
        self._num_bytes = 0
        self._write_header(False)

    @staticmethod
    def quantize(signal, bitdepth):
        scaled = numpy.array(signal, dtype=float)
        if numpy.abs(scaled).max() > 1.0:
            logging.warning('Some samples will be clipped.')
            scaled[scaled < -1] = -1
            scaled[scaled > 1] = 1
        if bitdepth == 8:
            return numpy.array((scaled + 1.0) * 127.0, dtype=numpy.uint8)
        scale = (1 << (bitdepth - 1)) - 1
        # numpy.array(float, dtype=int) truncates toward zero, as in the original.
        return numpy.array(scaled * scale, dtype='<i%d' % (bitdepth // 8))

    def _write_header(self, restore_position):
        f = self._f
        total_size = 4 + 8 + 16 + 8 + self._num_bytes
        current_position = f.tell()
        f.seek(0)
        f.write(b'RIFF')
        f.write(struct.pack('<L', total_size))
        f.write(b'WAVEfmt ')
        byte_rate = self._sample_rate * self._num_channels * (self._bitdepth // 8)
        block_align = self._num_channels * (self._bitdepth // 8)
        f.write(struct.pack('<LHHLLHH', 16, 1, self._num_channels, self._sample_rate,
                            byte_rate, block_align, self._bitdepth))
        f.write(b'data')
        f.write(struct.pack('<L', self._num_bytes))
        if restore_position:
            f.seek(current_position)

    def append(self, signal):
        scaled = self.quantize(signal, self._bitdepth)
        scaled.tofile(self._f)
        self._num_bytes += scaled.nbytes
        self._write_header(True)

    def close(self):
        self._f.close()


STM32F4_SECTOR_BASE_ADDRESS = [0x08000000, 0x08004000, 0x08008000, 0x0800C000, 0x08010000,
                               0x08020000, 0x08040000, 0x08060000, 0x08080000, 0x080A0000,
                               0x080C0000, 0x080E0000]
STM32H7_SECTOR_BASE_ADDRESS = [0x08000000 + 0x20000 * i for i in range(16)]
PAGE_SIZE = {'stm32f1': 1024, 'stm32f3': 2048}
PAUSE = {'stm32f1': 0.06, 'stm32f3': 0.15}
STM32F4_BLOCK_SIZE = 16384
STM32F4_APPLICATION_START = 0x08008000
STM32H7_BLOCK_SIZE = 0x10000
STM32H7_APPLICATION_START = 0x08020000


def main(argv=None):
    p = argparse.ArgumentParser(description='Encode a firmware .bin as a QPSK audio .wav '
                                            "for Mutable Instruments' audio bootloader.")
    p.add_argument('bin')
    p.add_argument('-k', '--scramble', action='store_true', help='Randomize data stream')
    p.add_argument('-s', '--sample_rate', type=int, default=48000)
    p.add_argument('-c', '--carrier_frequency', type=int, default=6000)
    p.add_argument('-b', '--baud_rate', type=int, default=12000)
    p.add_argument('-p', '--packet_size', type=int, default=256)
    p.add_argument('-o', '--output_file', default=None)
    p.add_argument('-t', '--target', default='stm32f1',
                   choices=['stm32f1', 'stm32f3', 'stm32f4', 'stm32h7'])
    a = p.parse_args(argv)

    with open(a.bin, 'rb') as f:
        data = f.read()
    output_file = a.output_file or (a.bin.replace('.bin', '.wav') if '.bin' in a.bin
                                    else a.bin + '.wav')
    encoder = QpskEncoder(a.sample_rate, a.carrier_frequency, a.baud_rate, a.packet_size,
                          a.scramble)
    writer = AudioStreamWriter(output_file, a.sample_rate, 16, 1)
    for block in encoder.code_intro():
        writer.append(block)
    blank_duration = 1.0
    if a.target in PAGE_SIZE:
        for block in encoder.code(data, PAGE_SIZE[a.target], PAUSE[a.target]):
            if len(block):
                writer.append(block)
    else:
        if a.target == 'stm32f4':
            block_size, start, sectors, erase_pause = (STM32F4_BLOCK_SIZE, STM32F4_APPLICATION_START,
                                                       STM32F4_SECTOR_BASE_ADDRESS, 3.5)
        else:
            block_size, start, sectors, erase_pause = (STM32H7_BLOCK_SIZE, STM32H7_APPLICATION_START,
                                                       STM32H7_SECTOR_BASE_ADDRESS, 3.0)
        for x in range(0, len(data), block_size):
            pause = erase_pause if (start + x) in sectors else 0.2
            for block in encoder.code(data[x:x + block_size], block_size, pause):
                if len(block):
                    writer.append(block)
        blank_duration = 5.0
    for block in encoder.code_outro(blank_duration):
        writer.append(block)
    writer.close()
    print(output_file)
    return 0


if __name__ == '__main__':
    sys.exit(main())
