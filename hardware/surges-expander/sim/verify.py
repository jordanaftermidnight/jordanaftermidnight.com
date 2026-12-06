#!/usr/bin/env python3
"""Simulate surges_expander.cir with ngspice and check it against the maths.

    python3 hardware/surges-expander/sim/verify.py      (needs ngspice, numpy)

1. AC sweep, 1 Hz..100 kHz, cutoff 1 kHz, zero resonance. Every jack output is
   compared with its ideal pole-mixing transfer function (see README).
2. DC checks of the FM2 attenuverter and RES CV2 attenuator scaling.
3. Monte Carlo of part tolerances for the two outputs that rely on an exact
   cancellation at DC (HP4, PHASER): leakage before and after the trim, and
   whether the 110k + 20k trimmer range is wide enough.
4. Writes ../response.svg (magnitude plot of all eight outputs, from the sim).

Exit code 0 only if every check passes.
"""
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CIR = os.path.join(HERE, '..', 'surges_expander.cir')
FC = 1000.0
GAIN = 1.5
LOAD = 100e3 / 101e3          # 1k output resistor into a 100k input
fails = []


def check(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {detail}")
    if not ok:
        fails.append(name)


def run_ngspice(control):
    deck = open(CIR).read()
    deck = deck[:deck.rindex('.end')] + control + '\n.end\n'
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, 'deck.cir')
        open(path, 'w').write(deck)
        r = subprocess.run(['ngspice', '-b', path], cwd=d, capture_output=True, text=True)
        if r.returncode != 0:
            sys.exit('ngspice failed:\n' + r.stdout[-2000:] + r.stderr[-2000:])
        outs = {f: open(os.path.join(d, f)).read() for f in os.listdir(d) if f.endswith('.txt')}
    return r.stdout, outs


# Ideal responses. Taps: LPn = (-1)^n * IN / (1+s)^n. A mixer with weights w
# (IN, LP1, ...) into an inverting summer of gain 1.5 gives -1.5 * sum(w_n LP_n).
def mix(w, s):
    return -GAIN * sum(wn * (-1) ** n / (1 + s) ** n for n, wn in enumerate(w))


EXPECT = {
    'j_lp1': lambda s: GAIN / (1 + s),
    'j_lp2': lambda s: GAIN / (1 + s) ** 2,
    'j_lp3': lambda s: GAIN / (1 + s) ** 3,
    'j_lp4': lambda s: GAIN / (1 + s) ** 4,
    'j_notch': lambda s: mix([1, 2, 2], s),
    'j_ap': lambda s: mix([1, 4, 4], s),
    'j_hp4': lambda s: mix([1, 4, 6, 4, 1], s),
    'j_phaser': lambda s: mix([1, 3, 6, 4], s),
}
# Closed forms claimed in the README, checked against the weight sums above.
CLOSED = {
    'j_notch': lambda s: -GAIN * (s ** 2 + 1) / (1 + s) ** 2,
    'j_ap': lambda s: -GAIN * (1 - s) ** 2 / (1 + s) ** 2,
    'j_hp4': lambda s: -GAIN * s ** 4 / (1 + s) ** 4,
    'j_phaser': lambda s: -GAIN * (s ** 3 + 3 * s) / (1 + s) ** 3,
}
LABEL = {'j_lp1': 'LP1 -6', 'j_lp2': 'LP2 -12', 'j_lp3': 'LP3 -18', 'j_lp4': 'LP4 -24',
         'j_notch': 'NOTCH', 'j_ap': 'ALLPASS', 'j_hp4': 'HP4', 'j_phaser': 'PHASER'}

# ---------------------------------------------------------------- 0. algebra
s_test = 1j * np.logspace(-2, 2, 400)
for k, f in CLOSED.items():
    err = np.max(np.abs(EXPECT[k](s_test) - f(s_test)))
    check(f'closed form {LABEL[k]}', err < 1e-9, f'max |weights - closed form| = {err:.1e}')

# ---------------------------------------------------------------- 1. AC sweep
vecs = list(EXPECT)


def ac_run(gbw):
    _, files = run_ngspice(
        f'.control\nset wr_singlescale\nset wr_vecnames\nalterparam gbw={gbw}\nreset\n'
        f"ac dec 100 1 100k\nwrdata ac.txt {' '.join(vecs)}\n.endc")
    rows = [l.split() for l in files['ac.txt'].splitlines()]
    head, data = [h.lower() for h in rows[0]], np.array(rows[1:], dtype=float)
    return data[:, 0], {v: data[:, head.index(v)] + 1j * data[:, head.index(v) + 1] for v in vecs}


def mag_err(f, resp, v):
    """max |dB error| from 20 Hz to 20 kHz wherever the ideal is above -40 dB."""
    exp = EXPECT[v](1j * f / FC) * LOAD
    m = (f >= 20) & (f <= 20e3) & (np.abs(exp) > GAIN * LOAD * 0.01)
    return np.max(np.abs(20 * np.log10(np.abs(resp[v][m]) / np.abs(exp[m]))))


freq, sim = ac_run(16e6)          # OPA1679, the nominal part
s = 1j * freq / FC
band = (freq >= 20) & (freq <= 20e3)
for v in vecs[:4]:
    err = np.max(np.abs(sim[v][band] - EXPECT[v](s[band]) * LOAD)) / GAIN
    check(f'AC {LABEL[v]} (OPA1679)', err < 0.01, f'max complex error 20 Hz-20 kHz = {100 * err:.3f} % of passband')
for v in vecs[4:]:
    e = mag_err(freq, sim, v)
    check(f'AC {LABEL[v]} (OPA1679)', e < 0.5, f'max magnitude error {e:.2f} dB (20 Hz-20 kHz, where ideal > -40 dB)')
f_tl, sim_tl = ac_run(3e6)        # TL074, for comparison only
print('      TL074 instead (3 MHz): ' + ', '.join(f'{LABEL[v]} {mag_err(f_tl, sim_tl, v):.2f} dB' for v in vecs[4:]))


def at(v, f):
    return abs(np.interp(np.log(f), np.log(freq), np.abs(sim[v])))


def db(x):
    return 20 * np.log10(x)


dc_phase = {v: np.angle(sim[v][0], deg=True) for v in ['j_lp1', 'j_lp2', 'j_lp3', 'j_lp4']}
check('pole outputs in phase at DC', all(abs(p) < 1 for p in dc_phase.values()),
      ', '.join(f'{LABEL[v]} {p:+.2f} deg' for v, p in dc_phase.items()))
pb = GAIN * LOAD
check('pole outputs -3/-6/-9/-12 dB at cutoff',
      all(abs(db(at(v, FC) / pb) + 3.0103 * n) < 0.05 for n, v in enumerate(['j_lp1', 'j_lp2', 'j_lp3', 'j_lp4'], 1)),
      ', '.join(f'{db(at(v, FC) / pb):.2f}' for v in ['j_lp1', 'j_lp2', 'j_lp3', 'j_lp4']))
n_depth = db(at('j_notch', FC) / pb)
check('NOTCH depth at cutoff', n_depth < -40, f'{n_depth:.1f} dB')
ph_depth = db(at('j_phaser', FC * 3 ** 0.5) / pb)
check('PHASER notch at sqrt(3) x cutoff', ph_depth < -40, f'{ph_depth:.1f} dB')
ap = db(np.abs(sim['j_ap'][band]) / pb)
check('ALLPASS flat 20 Hz-20 kHz', np.ptp(ap) < 0.1, f'ripple {np.ptp(ap):.3f} dB')
slope = db(at('j_hp4', 100) / at('j_hp4', 50))
check('HP4 slope 50->100 Hz', abs(slope - 24) < 0.6, f'{slope:.2f} dB/oct (ideal 4-pole well below cutoff: 24)')
for v in ['j_notch', 'j_hp4', 'j_ap']:
    g = db(at(v, 20e3 if v != 'j_notch' else 20) / pb)
    check(f'{LABEL[v]} passband level', abs(g) < 0.5, f'{g:+.2f} dB re 1.5x tap level')

# ---------------------------------------------------------------- 2. DC scaling
ctl = ['.control', 'set wr_singlescale', 'set wr_vecnames']
for p in (0, 0.5, 1):
    ctl += [f'alterparam pfm={p}', f'alterparam pq={p}', 'reset',
            'alter VFM dc=1', 'alter VQ dc=1', 'op',
            f'wrdata dc{int(p * 10)}.txt v(fcv) v(qv)']
ctl += ['.endc']
stdout, files = run_ngspice('\n'.join(ctl))
dc = {}
for p in (0, 0.5, 1):
    r = files[f'dc{int(p * 10)}.txt'].splitlines()
    vals = [float(x) for x in r[1].split()]
    dc[p] = vals[-2:] if len(vals) > 2 else vals
fm_cw, fm_mid, fm_ccw = dc[1][0], dc[0.5][0], dc[0][0]
vo = -20.1e3 / 100e3   # stock V/OCT input: 100k into the same summer
check('FM2 full CW = V/OCT scale', abs(fm_cw - vo) < 0.002,
      f'F_CV {fm_cw * 1000:+.1f} mV per volt (V/OCT input: {vo * 1000:+.1f} mV/V)')
check('FM2 centre = off', abs(fm_mid) < 0.002, f'{fm_mid * 1000:+.2f} mV/V')
check('FM2 full CCW = inverted', abs(fm_ccw + vo) < 0.002, f'{fm_ccw * 1000:+.1f} mV/V')
q_cw, q_off = dc[1][1], dc[0][1]
check('RES CV2 full CW = stock Q CV scale', abs(q_cw - (-51 / 22)) < 0.005,
      f'{q_cw:+.3f} V/V at the resonance driver (stock Q CV via 22k: {-51 / 22:+.3f})')
check('RES CV2 full CCW = off', abs(q_off) < 0.005, f'{q_off * 1000:+.2f} mV/V')

# ---------------------------------------------------------------- 3. tolerances
rng = np.random.default_rng(1)


def tap_dc(cell_err):
    """DC gain of each tap: product of -Rfb/Rin per cell."""
    g, out = 1.0, [1.0]
    for e in cell_err:
        g *= -e
        out.append(g)
    return np.array(out)


def leakage(weights, r_tol, trials=20000):
    """|DC output| / passband, untrimmed, plus the trim needed to null it."""
    w = np.array(weights, float)
    res_untrim, trim_needed = [], []
    for _ in range(trials):
        cells = (1 + rng.uniform(-0.01, 0.01, 4)) / (1 + rng.uniform(-0.01, 0.01, 4))
        taps = tap_dc(cells)[:len(w)]
        werr = w * (1 + rng.uniform(-r_tol, r_tol, len(w)))
        dc_out = np.sum(werr * taps)
        res_untrim.append(abs(dc_out))
        # weight of the IN branch that nulls DC; IN resistor = 120k / w0
        w0 = -np.sum(werr[1:] * taps[1:])
        trim_needed.append(120e3 / w0 - 105e3)
    return np.array(res_untrim), np.array(trim_needed)


for name, w in [('HP4', [1, 4, 6, 4, 1]), ('PHASER', [1, 3, 6, 4])]:
    for tol, tag in [(0.001, '0.1 %'), (0.01, '1 %')]:
        lk, tr = leakage(w, tol)
        p99 = np.percentile(lk, 99)
        print(f'      {name} DC leakage untrimmed, {tag} expander resistors + 1 % Surges cell resistors: '
              f'median {db(np.median(lk)):.0f} dB, 99th pct {db(p99):.0f} dB')
        if tol == 0.001:
            lo, hi = np.percentile(tr, [0.05, 99.95])
            check(f'{name} trim range covers 99.9 % of builds', lo > 0 and hi < 50e3,
                  f'needed trim {lo / 1e3:.1f}k..{hi / 1e3:.1f}k of 0..50k')



def taps_ac(f, G, fcs):
    out, t = [np.ones_like(f, complex)], np.ones_like(f, complex)
    for g, c in zip(G, fcs):
        t = t * (-g) / (1 + 1j * f / c)
        out.append(t)
    return out


fz = np.array([FC / 10, FC / 4, FC, FC * 3 ** 0.5])
res = {'HP4 at fc/10': [], 'HP4 at fc/4': [], 'NOTCH depth': [], 'PHASER 2nd notch': []}
for _ in range(5000):
    G = (1 + rng.uniform(-0.01, 0.01, 4)) / (1 + rng.uniform(-0.01, 0.01, 4))
    fcs = FC * (1 + rng.uniform(-0.05, 0.05, 4))   # cap + 2164 cell spread, +-5 %
    T = taps_ac(fz, G, fcs)
    T0 = taps_ac(np.array([1e-6]), G, fcs)
    for name, w in [('HP4', [1, 4, 6, 4, 1]), ('PHASER', [1, 3, 6, 4]), ('NOTCH', [1, 2, 2])]:
        werr = np.array(w, float) * (1 + rng.uniform(-0.001, 0.001, len(w)))
        if name != 'NOTCH':   # trim the IN weight for zero DC output
            werr[0] = -np.real(sum(werr[n] * T0[n][0] for n in range(1, len(w))))
        H = GAIN * sum(werr[n] * T[n] for n in range(len(w)))
        if name == 'HP4':
            res['HP4 at fc/10'].append(db(abs(H[0]) / abs(EXPECT['j_hp4'](1j * fz[0] / FC))))
            res['HP4 at fc/4'].append(db(abs(H[1]) / abs(EXPECT['j_hp4'](1j * fz[1] / FC))))
        elif name == 'NOTCH':
            res['NOTCH depth'].append(db(np.min(np.abs(GAIN * sum(werr[n] * t for n, t in enumerate(
                taps_ac(np.logspace(2.5, 3.5, 400), G, fcs)[:3])))) / GAIN))
        else:
            res['PHASER 2nd notch'].append(db(np.min(np.abs(GAIN * sum(werr[n] * t for n, t in enumerate(
                taps_ac(np.logspace(3, 3.6, 400), G, fcs)[:4])))) / GAIN))
print('      After DC trim, 0.1 % expander resistors, Surges cells: 1 % resistors, +-5 % cutoff spread (5000 builds):')
for k, v in res.items():
    v = np.array(v)
    unit = 'dB vs ideal' if k.startswith('HP4') else 'dB re passband'
    print(f'        {k}: median {np.median(v):+.1f}, 1st-99th pct {np.percentile(v, 1):+.1f}..{np.percentile(v, 99):+.1f} {unit}')

# ---------------------------------------------------------------- 4. plot
W, H, ML, MR, MT, MB = 760, 420, 60, 120, 20, 40
fmin, fmax, dbmin, dbmax = 10, 100e3, -60, 10
x = lambda f: ML + (np.log10(f) - np.log10(fmin)) / (np.log10(fmax) - np.log10(fmin)) * (W - ML - MR)
y = lambda d: MT + (dbmax - np.clip(d, dbmin, dbmax)) / (dbmax - dbmin) * (H - MT - MB)
colors = ['#1b4f72', '#2874a6', '#5dade2', '#aed6f1', '#c0392b', '#7d3c98', '#d68910', '#229954']
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="sans-serif" font-size="11">',
       f'<rect width="{W}" height="{H}" fill="white"/>']
for d in range(dbmin, dbmax + 1, 10):
    svg.append(f'<line x1="{ML}" x2="{W - MR}" y1="{y(d):.1f}" y2="{y(d):.1f}" stroke="#ddd"/>'
               f'<text x="{ML - 6}" y="{y(d) + 4:.1f}" text-anchor="end">{d}</text>')
for f, t in [(10, '10'), (100, '100'), (1e3, '1k = cutoff'), (1e4, '10k'), (1e5, '100k')]:
    svg.append(f'<line x1="{x(f):.1f}" x2="{x(f):.1f}" y1="{MT}" y2="{H - MB}" stroke="#ddd"/>'
               f'<text x="{x(f):.1f}" y="{H - MB + 15}" text-anchor="middle">{t}</text>')
svg.append(f'<text x="{(ML + W - MR) / 2}" y="{H - 5}" text-anchor="middle">Hz (cutoff set to 1 kHz, resonance 0)</text>'
           f'<text x="14" y="{(MT + H - MB) / 2}" transform="rotate(-90 14 {(MT + H - MB) / 2})" '
           f'text-anchor="middle">dB re FILTER_IN</text>')
keep = (freq >= fmin) & (freq <= fmax)
for c, v in zip(colors, vecs):
    pts = ' '.join(f'{x(f):.1f},{y(d):.1f}' for f, d in zip(freq[keep], db(np.abs(sim[v][keep]) + 1e-12)))
    dash = '' if v.startswith('j_lp') else ' stroke-dasharray="none"'
    svg.append(f'<polyline fill="none" stroke="{c}" stroke-width="1.6"{dash} points="{pts}"/>')
for i, (c, v) in enumerate(zip(colors, vecs)):
    yy = MT + 14 + i * 18
    svg.append(f'<line x1="{W - MR + 10}" x2="{W - MR + 30}" y1="{yy}" y2="{yy}" stroke="{c}" stroke-width="2.5"/>'
               f'<text x="{W - MR + 36}" y="{yy + 4}">{LABEL[v]}</text>')
svg.append('</svg>')
open(os.path.join(HERE, '..', 'response.svg'), 'w').write('\n'.join(svg))
print('wrote response.svg')

print('ALL CHECKS PASSED' if not fails else f'FAILED: {fails}')
sys.exit(1 if fails else 0)
