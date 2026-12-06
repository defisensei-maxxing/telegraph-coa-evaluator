"""Mix VO + music bed + SFX cues to a stereo 48k WAV, with music ducking under VO and hero hits.
python3 mix.py cues.json out.wav   (cues.json: {"dur":s,"vo":path|null,"vo_at":s,"music":path|null,"cues":[[t,name,gain_db],...]})"""
import sys, json, wave, numpy as np, subprocess, os
SR = 48000
def load(p):
    if not p.endswith('.wav') or True:
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 's16le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.int16).reshape(-1, 2).astype(np.float32) / 32768
def place(bus, x, t, g=1.0):
    i = int(t * SR); j = min(len(bus), i + len(x))
    if i < len(bus) and j > i: bus[i:j] += x[:j - i] * g
cfg = json.load(open(sys.argv[1])); out = sys.argv[2]; SFX = os.environ.get('SFX_DIR', os.path.join(os.path.dirname(__file__), '..', 'audio', 'sfx_el'))
n = int(cfg['dur'] * SR); vo = np.zeros((n, 2), np.float32); fx = np.zeros((n, 2), np.float32); mu = np.zeros((n, 2), np.float32)
if cfg.get('vo'): place(vo, load(cfg['vo']), cfg.get('vo_at', 0.3))
if cfg.get('music'):
    place(mu, load(cfg['music']), 0)
    tt = np.arange(n) / SR; mu *= (np.minimum(1, tt / 1.0) * np.clip((cfg['dur'] - tt) / 2.5, 0, 1))[:, None]
use = {}
for t, name, db in cfg['cues']:
    use[name] = use.get(name, 0) + 1
    place(fx, load(os.path.join(SFX, name + '.wav')), t, 10 ** (db / 20))
# duck music under VO (sidechain-ish envelope) and around fx hits
def envl(x, win=0.08):
    a = np.abs(x).max(1); k = int(win * SR); c = np.convolve(a, np.ones(k) / k, 'same'); return c
duck = 1 - 0.55 * np.clip(envl(vo) * 6, 0, 1) - 0.25 * np.clip(envl(fx) * 3, 0, 1)
mix = vo * 1.0 + fx * cfg.get('fx_gain', 0.5) + mu * cfg.get('music_gain', 0.26) * duck[:, None]
with wave.open(out + '.raw.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', out + '.raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), out], check=True)
os.remove(out + '.raw.wav'); print('mixed', out, use)
