"""Designed sound effects, layered (transient + body + tail) with a shared room.
Scratch layer: synthesised from noise and oscillators because no licensed SFX library is reachable from this workspace.
Usage: python3 sfx.py OUTDIR"""
import sys, os, wave, numpy as np
SR = 48000
rng = np.random.default_rng(11)
def t(d): return np.arange(int(d * SR)) / SR
def env(n, a, d):  # attack/decay seconds
    x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x / d)
def lp(x, a):  # one-pole low-pass, a in (0,1)
    y = np.zeros_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
def hp(x, a): return x - lp(x, a)
def room(x, wet=.18):  # small plate: multitap feedback delays
    y = x.copy()
    for d, g in ((0.023, .5), (0.037, .42), (0.051, .35), (0.071, .28), (0.097, .2)):
        k = int(d * SR); z = np.zeros_like(x); z[k:] = x[:-k] * g; y += z * wet * 3
    return y
def pad(x, d): return np.concatenate([x, np.zeros(int(d * SR))])
def save(name, x, out):
    x = room(pad(x, .4)); x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    s = np.stack([x, np.roll(x, 37)], 1)  # tiny stereo offset
    with wave.open(os.path.join(out, name + '.wav'), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype(np.int16).tobytes())

def slam(pitch=1.0):  # the gate/latch landing: click transient + metal body + sub thump
    n = int(.9 * SR); x = np.zeros(n); tt = np.arange(n) / SR
    click = hp(rng.standard_normal(n), .35) * env(n, .0005, .006)
    body = sum(np.sin(2 * np.pi * f * pitch * tt + rng.uniform(0, 6)) * g for f, g in ((410, .5), (1130, .3), (2270, .18))) * env(n, .001, .09)
    sub = np.sin(2 * np.pi * 52 * pitch * tt * (1 + .4 * np.exp(-tt / .03))) * env(n, .002, .16) * 1.2
    return click * .9 + body * .6 + sub
def whoosh(d=.55, up=True):
    n = int(d * SR); nz = rng.standard_normal(n); tt = np.arange(n) / SR
    shape = np.sin(np.pi * tt / d) ** 2
    a = np.linspace(.02, .35, n) if up else np.linspace(.35, .02, n)
    y = np.zeros(n); acc = 0
    for i in range(n): acc += a[i] * (nz[i] - acc); y[i] = acc
    return y * shape * 2.2
def tick(f=2600):
    n = int(.08 * SR); tt = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * tt) * env(n, .0003, .012) + hp(rng.standard_normal(n), .5) * env(n, .0002, .003) * .5)
def coin():
    n = int(.7 * SR); tt = np.arange(n) / SR
    return sum(np.sin(2 * np.pi * f * tt) * g * env(n, .001, dcy) for f, g, dcy in ((2093, .5, .25), (2637, .35, .18), (4186, .2, .1))) + np.pad(tick(5000), (0, n - int(.08 * SR))) * .4
def stamp():  # rubber stamp: thud + paper slap
    n = int(.8 * SR); tt = np.arange(n) / SR
    thud = np.sin(2 * np.pi * 70 * tt * (1 + .8 * np.exp(-tt / .02))) * env(n, .001, .12)
    slap = lp(rng.standard_normal(n), .25) * env(n, .0005, .03)
    return thud * 1.1 + slap * 1.4
def printer(d=3.2):  # receipt printer: stepping motor bursts
    n = int(d * SR); y = np.zeros(n); tt = np.arange(n) / SR
    for k0 in np.arange(0, d - .05, .045):
        i = int(k0 * SR); m = int(.03 * SR)
        if i + m < n: y[i:i + m] += hp(rng.standard_normal(m), .4) * env(m, .0005, .006) * rng.uniform(.6, 1)
    y += np.sin(2 * np.pi * 180 * tt) * .05 * (np.sin(2 * np.pi * 22 * tt) > 0)
    return y
def pop():
    n = int(.25 * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (300 + 900 * np.exp(-tt / .02)) * tt) * env(n, .001, .05)
def riser(d=1.2):
    n = int(d * SR); tt = np.arange(n) / SR
    return (lp(rng.standard_normal(n), .1) * (tt / d) ** 2 + np.sin(2 * np.pi * (200 + 600 * (tt / d) ** 2) * tt) * .2 * (tt / d)) * 1.5

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for i, p in enumerate((1.0, .94, 1.06)): save(f'slam{i}', slam(p), out)
    save('whoosh_in', whoosh(.5, True), out); save('whoosh_out', whoosh(.45, False), out); save('whoosh_long', whoosh(.9, True), out)
    for i, f in enumerate((2400, 2700, 3000)): save(f'tick{i}', tick(f), out)
    save('coin', coin(), out); save('stamp', stamp(), out); save('printer', printer(), out); save('pop', pop(), out); save('riser', riser(), out)
    print('ok', sorted(os.listdir(out)))
