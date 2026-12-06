#!/usr/bin/env python3
"""Simulate skies_companion.cir with ngspice and check every function.

    python3 hardware/skies-companion/sim/verify.py     (needs ngspice, numpy)

Exit code 0 only if every check passes.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CIR = os.path.join(HERE, '..', 'skies_companion.cir')
fails = []


def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        fails.append(name)


def run(control, patch=None):
    deck = open(CIR).read()
    if patch:
        assert deck.count(patch[0]) == 1
        deck = deck.replace(*patch)
    deck = deck[:deck.rindex('.end')] + control + '\n.end\n'
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, 'deck.cir'), 'w').write(deck)
        r = subprocess.run(['ngspice', '-b', 'deck.cir'], cwd=d, capture_output=True, text=True)
        if r.returncode != 0 or 'rror' in r.stdout + r.stderr:
            sys.exit('ngspice failed:\n' + r.stdout[-3000:] + r.stderr[-3000:])
        return {f: open(os.path.join(d, f)).read() for f in os.listdir(d) if f.endswith('.txt')}


def op(params, nodes):
    """Operating point with the given .params; returns {node: volts}."""
    ctl = ['.control', 'set wr_singlescale', 'set wr_vecnames']
    ctl += [f'alterparam {k}={v}' for k, v in params.items()] + ['reset', 'op']
    ctl += [f"wrdata op.txt {' '.join(f'v({n})' for n in nodes)}", '.endc']
    rows = run('\n'.join(ctl))['op.txt'].splitlines()
    vals = [float(x) for x in rows[1].split()]
    vals = vals[-len(nodes):]
    return dict(zip(nodes, vals))


BASE = dict(ext_trig=0, ext_frz=0, btn=0, tog=0, foot=0, open1=1, vin1=0, p1=1)

# ---------------------------------------------------------------- gates
G = ['j_trig_out', 'j_frz_out', 'xt', 'xf']
lo, hi = 0.3, 4.0
cases = [
    ('idle: both gates low', {}, ('lo', 'lo')),
    ('TRIG button', {'btn': 1}, ('hi', 'lo')),
    ('TRIG IN 1.5 V (below threshold)', {'ext_trig': 1.5}, ('lo', 'lo')),
    ('TRIG IN 2.5 V', {'ext_trig': 2.5}, ('hi', 'lo')),
    ('TRIG IN +10 V', {'ext_trig': 10}, ('hi', 'lo')),
    ('TRIG IN -10 V', {'ext_trig': -10}, ('lo', 'lo')),
    ('FREEZE toggle', {'tog': 1}, ('lo', 'hi')),
    ('footswitch closed', {'foot': 1}, ('lo', 'hi')),
    ('FREEZE IN 5 V', {'ext_frz': 5}, ('lo', 'hi')),
    ('FREEZE IN 5 V + footswitch + toggle', {'ext_frz': 5, 'foot': 1, 'tog': 1}, ('lo', 'hi')),
]
for name, p, (t, f) in cases:
    v = op({**BASE, **p}, G)
    ok = all((v[n] < lo) if want == 'lo' else (v[n] > hi) for n, want in zip(G[:2], (t, f)))
    check(f'gate: {name}', ok, f"TRIG OUT {v['j_trig_out']:.2f} V, FREEZE OUT {v['j_frz_out']:.2f} V (into 50k)")
    if 'TRIG IN' in name:
        check(f'  comparator input in rails ({name})', -0.45 < v['xt'] < 5.45, f"{v['xt']:+.2f} V")

# threshold: DC sweep of the TRIG input
ctl = '\n'.join(['.control', 'set wr_singlescale', 'set wr_vecnames', 'dc VXT 0 5 0.005',
                 'wrdata sw.txt v(j_trig_out)', '.endc'])
rows = [l.split() for l in run(ctl)['sw.txt'].splitlines()[1:]]
a = np.array(rows, float)
thr = a[np.argmax(a[:, 1] > 2.0), 0]
check('TRIG/FREEZE IN threshold', 1.8 < thr < 2.2, f'{thr:.2f} V at the jack (Skies gates are 5 Vpp)')

# ---------------------------------------------------------------- attenuverter
A = ['j_cv1_out']
norm = {p: op({**BASE, 'p1': p}, A)['j_cv1_out'] for p in (1, 0.5, 0)}
check('attenuverter unpatched, full CW = +5 V offset', 4.8 < norm[1] < 5.0, f'{norm[1]:+.3f} V into 50k')
check('attenuverter unpatched, centre = 0', abs(norm[0.5]) < 0.01, f'{norm[0.5] * 1000:+.1f} mV')
check('attenuverter unpatched, full CCW = -5 V offset', -5.0 < norm[0] < -4.8, f'{norm[0]:+.3f} V')
pat = {p: op({**BASE, 'open1': 0, 'vin1': 4, 'p1': p}, A)['j_cv1_out'] for p in (1, 0.75, 0.5, 0)}
g = {p: pat[p] / 4 for p in pat}
check('attenuverter patched (4 V from a 1k source): gain at CW / 3/4 / centre / CCW',
      0.93 < g[1] < 1.0 and abs(g[0.5]) < 0.005 and -1.0 < g[0] < -0.93 and 0.4 < g[0.75] < 0.6,
      ', '.join(f'{g[p]:+.3f}' for p in (1, 0.75, 0.5, 0)))

# ---------------------------------------------------------------- +6 dB boost
ctl = '\n'.join(['.control', 'set wr_singlescale', 'set wr_vecnames', 'ac dec 50 0.5 100k',
                 'wrdata ac.txt j_out_l', '.endc'])
rows = [l.split() for l in run(ctl)['ac.txt'].splitlines()[1:]]
a = np.array(rows, float)
f, mag = a[:, 0], 20 * np.log10(np.hypot(a[:, 1], a[:, 2]))
g1k = np.interp(1000, f, mag)
band = (f >= 20) & (f <= 20e3)
check('boost gain at 1 kHz', abs(g1k - 20 * np.log10(2 * 100 / 101)) < 0.05, f'{g1k:.2f} dB (into a 100k input)')
check('boost flat 20 Hz-20 kHz', np.ptp(mag[band]) < 0.1, f'{np.ptp(mag[band]):.3f} dB')
f3 = f[np.argmax(mag > g1k - 3)]
check('boost low-frequency corner', f3 < 5, f'-3 dB at {f3:.1f} Hz')

# clipping: 1 kHz sine at 8 V peak, transient; where does the output stop being 2x?
ctl = '\n'.join(['.control', 'set wr_singlescale', 'set wr_vecnames', 'tran 2u 12m',
                 'wrdata cl.txt v(j_in_l) v(ol)', '.endc'])
rows = [l.split() for l in run(ctl, ('VAL J_IN_L 0 DC 0 AC 1', 'VAL J_IN_L 0 DC 0 AC 1 SIN(0 8 1k)'))['cl.txt'].splitlines()[1:]]
a = np.array(rows, float)
a = a[a[:, 0] > 8e-3]                      # skip the coupling-cap settling
vin, vout = a[:, 1], a[:, 2]
lin = np.abs(vout - 2 * vin) < 0.1
clip_in = np.max(np.abs(vin[lin]))
check('boost headroom', clip_in > 4.5, f'linear up to +-{clip_in:.2f} V in = +-{2 * clip_in:.1f} V out '
      f'(Eurorack audio is ~+-5 V; clips at the TL074 swing, +-10.5 V)')

print('ALL CHECKS PASSED' if not fails else f'FAILED: {fails}')
sys.exit(1 if fails else 0)
