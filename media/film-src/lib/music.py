#!/usr/bin/env python3
"""Synthesise an original ambient music bed (no samples). Usage: music.py <seconds> <out.wav>"""
import sys, wave, numpy as np
SR = 44100
dur = float(sys.argv[1]); out = sys.argv[2]
n = int(dur * SR); t = np.arange(n) / SR
def note(m): return 440.0 * 2 ** ((m - 69) / 12)
# Am - F - C - G, 4 bars of 2.4 s each, looped
prog = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]
bar = 4.8
L = np.zeros(n); R = np.zeros(n)
rng = np.random.default_rng(7)
for b in range(int(dur / bar) + 2):
    ch = prog[b % 4]; s0 = b * bar
    i0 = int(s0 * SR); i1 = min(n, int((s0 + bar + 1.6) * SR))
    if i0 >= n: break
    tt = t[i0:i1] - s0
    env = np.minimum(1, tt / 1.2) * np.exp(-np.maximum(0, tt - bar) / 0.8)
    for k, m in enumerate(ch):
        f = note(m)
        for det, pan in [(-0.12, 0.3), (0.12, 0.7)]:
            ph = rng.uniform(0, 6.28)
            wv = np.sin(2 * np.pi * f * (1 + det / 100) * tt + ph) + 0.25 * np.sin(2 * np.pi * 2 * f * tt + ph)
            L[i0:i1] += wv * env * (1 - pan) * 0.08
            R[i0:i1] += wv * env * pan * 0.08
    # sub bass root
    sub = np.sin(2 * np.pi * note(ch[0] - 12) * tt) * env * 0.12
    L[i0:i1] += sub; R[i0:i1] += sub
# soft pulse: filtered noise ticks on 8ths at 100 bpm
step = 60 / 100 / 2
for j in range(int(dur / step)):
    i0 = int(j * step * SR); ln = int(0.05 * SR)
    if i0 + ln >= n: break
    nz = rng.standard_normal(ln) * np.exp(-np.arange(ln) / (0.008 * SR)) * (0.025 if j % 2 else 0.04)
    nz = np.diff(np.concatenate([[0], nz]))  # high-pass-ish
    L[i0:i0 + ln] += nz; R[i0:i0 + ln] += nz
# slow tremolo + fades
lfo = 0.85 + 0.15 * np.sin(2 * np.pi * 0.07 * t)
fade = np.minimum(1, t / 2.0) * np.minimum(1, (dur - t) / 3.0)
L *= lfo * fade; R *= lfo * fade
st = np.stack([L, R], 1); st /= np.max(np.abs(st)) * 1.12
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print('music', dur, out)
