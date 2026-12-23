#!/usr/bin/env python3
"""शुरुआती स्क्रीन की धुन बनाता है: अपनी रची धुन, असली वाद्यों के सैंपल (MuseScore General SoundFont, MIT) और यहीं बनाया तबला।
ज़रूरत: sudo apt install fluidsynth musescore-general-soundfont ffmpeg;  pip install mido numpy scipy
चलाएँ:  python3 tools/make_music.py   ->  music.js"""
import base64, os, subprocess, sys, tempfile
import mido, numpy as np
from scipy.signal import butter, sosfilt
SR, BPM, BARS = 44100, 100, 24
B = 60 / BPM; LEN = BARS * 4 * B
rng = np.random.default_rng(11)
SF = '/usr/share/sounds/sf3/MuseScore_General.sf3'
N = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def m(s): return N[s[:-1]] + 12 * (int(s[-1]) + 1)
# melody: every bar is a row of (note, beats); '-' is a rest
A = ['A4 .75 B4 .25 D5 1 B4 .5 A4 .5 F#4 .5 A4 .5', 'E4 .5 F#4 .5 A4 1.5 - .5 F#4 .5 A4 .5', 'B4 .75 D5 .25 E5 1 D5 .5 B4 .5 A4 .5 B4 .5', 'A4 2 - .5 D5 .5 E5 .5 D5 .5',
     'F#5 .75 E5 .25 D5 1 E5 .5 D5 .5 B4 .5 D5 .5', 'B4 .5 A4 .5 B4 1.5 - .5 A4 .5 B4 .5', 'E5 .75 D5 .25 B4 .5 A4 .5 F#4 .5 E4 .5 F#4 .5 A4 .5', 'D5 2.5 - 1.5']
S = ['D5 .5 B4 .5 D5 .5 E5 .5 D5 1 B4 1', 'A4 .5 F#4 .5 A4 .5 B4 .5 A4 2', 'E4 .5 G4 .5 B4 .5 D5 .5 B4 1 G4 1', 'F#4 .5 B4 .5 D5 .5 F#5 .5 E5 .5 D5 .5 B4 1',
     'B4 .5 D5 .5 E5 .5 G5 .5 F#5 1 E5 1', 'E5 .5 C#5 .5 E5 .5 F#5 .5 E5 2', 'F#5 .75 E5 .25 D5 1 A4 1 D5 1', 'E5 2.5 - 1.5']
CH = 'D D G D Bm G A D  G D Em Bm G A D A  D D G D Bm G A D'.split()
TRI = {'D': ('D', 'F#', 'A'), 'G': ('G', 'B', 'D'), 'A': ('A', 'C#', 'E'), 'Bm': ('B', 'D', 'F#'), 'Em': ('E', 'G', 'B')}
def row(s):
    t = 0; q = s.split(); o = []
    for n, d in zip(q[::2], q[1::2]):
        if n != '-': o.append((t, float(d), m(n)))
        t += float(d)
    assert abs(t - 4) < 1e-6, s
    return o
ev = []                                                  # (beat, order, message)
def note(ch, t, d, p, v, hum=.008):
    t = max(0, t + rng.normal(0, hum)); v = int(np.clip(v + rng.normal(0, 4), 1, 127))
    ev.append((t, 1, mido.Message('note_on', channel=ch, note=p, velocity=v))); ev.append((t + d, 0, mido.Message('note_off', channel=ch, note=p)))
def bend(ch, t, semi): ev.append((max(0, t), 0, mido.Message('pitchwheel', channel=ch, pitch=int(np.clip(semi / 2 * 8191, -8192, 8191)))))
def cc(ch, t, c, v): ev.append((max(0, t), 0, mido.Message('control_change', channel=ch, control=c, value=int(v))))
FL, SI, GT, ST, BA, SA, HM = range(7)
def flute(bar, notes, v=88, up=0):
    for i, (t, d, p) in enumerate(notes):
        T = bar * 4 + t
        if d >= .9:                                      # slide into the long notes, then let them sing
            for k in range(7): bend(FL, T - .02 + k * .022, -1.6 * (1 - k / 6))
            cc(FL, T, 1, 0); [cc(FL, T + .35 + k * .1, 1, 14 + k * 9) for k in range(5) if .35 + k * .1 < d]
        else: bend(FL, T - .02, 0); cc(FL, T, 1, 0)
        note(FL, T, d * .97, p + up, v + (6 if t == 0 else 0) - (5 if d < .3 else 0))
def sitar(bar, notes, v=84, up=0):
    for t, d, p in notes:
        T = bar * 4 + t
        if d >= .9: note(SI, T - .06, .07, p + up - 2, v - 26, 0)
        note(SI, T, max(d, .6), p + up, v)
RUN = [('A4', 0), ('B4', .25), ('D5', .5), ('E5', .75), ('F#5', 1), ('E5', 1.25)]
def verse(b0, both):
    for i, r in enumerate(A):
        flute(b0 + i, row(r), 92 if both else 86, 0)
        if both and i % 2 == 0: sitar(b0 + i, [(t, d, p - 12) for t, d, p in row(r)], 66)
    for n, t in RUN: note(SI, (b0 + 7) * 4 + 2.5 + t, .3, m(n), 78)
verse(0, False)
for i, r in enumerate(S):
    sitar(8 + i, row(r), 92)
    if i >= 4: flute(8 + i, [(t, d, p) for t, d, p in row(r) if d >= .5], 70)
for n, t in RUN: note(SA, 15 * 4 + 2.5 + t, .5, m(n) + 12, 70)
verse(16, True)
for b, c in enumerate(CH):
    R, T3, F5 = TRI[c]; r = N[R]; root = r + 36 if r + 36 >= 40 else r + 48; sec = b // 8
    tones = sorted({n for o in (4, 5) for q in TRI[c] for n in [m(q + str(o))] if 55 <= n <= 76}); lo = root + 12
    for k, (t, v) in enumerate(((0, 66), (.5, 44), (1, 54), (1.5, 48), (2, 60), (2.5, 44), (3, 54), (3.5, 48))):   # guitar picking
        p = lo if k in (0, 4) else tones[[0, 1, 2, 3, 1, 2, 3, 2][k] % len(tones)]
        note(GT, b * 4 + t, .9, p, v)
        if sec == 2 and k in (2, 6): [note(GT, b * 4 + t + j * .015, .4, q, 50, .003) for j, q in enumerate(tones[:4])]
    for q in (tones[0], tones[1], tones[2]): note(ST, b * 4, 3.96, q + (12 if sec == 2 else 0), 44 if sec == 0 else 54, 0)
    for t, d, p, v in ((0, 1.3, root, 88), (1.5, .45, root + 7 if root < 45 else root - 5, 68), (2, .9, root, 82), (3, .45, root + 12, 62), (3.5, .45, root + 7 if root < 45 else root - 5, 66)): note(BA, b * 4 + t, d, p, v)
    if sec != 1 or b % 2: [note(SA, b * 4 + t, .8, q + 12, 52 - k * 3) for k, (t, q) in enumerate(((0, tones[2]), (.25, tones[1]), (.5, tones[-1]), (2.75, tones[1]), (3.25, tones[2])))]   # santoor sparkle
for t in range(0, BARS * 4, 8): note(HM, t, 7.9, m('D3'), 40, 0); note(HM, t, 7.9, m('A3'), 36, 0)
PROG = {FL: (73, 104, 58, 60), SI: (104, 92, 76, 45), GT: (25, 84, 42, 35), ST: (48, 72, 64, 70), BA: (33, 96, 64, 10), SA: (15, 76, 92, 70), HM: (20, 48, 64, 40)}
def render(chs, wav):
    mid = mido.MidiFile(ticks_per_beat=960); tr = mido.MidiTrack(); mid.tracks.append(tr); tr.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
    for c in chs:
        p, v, pan, rv = PROG[c]; tr.append(mido.Message('program_change', channel=c, program=p))
        for k, x in ((7, v), (10, pan), (91, rv)): tr.append(mido.Message('control_change', channel=c, control=k, value=x))
    al = []                                              # twice round: the second time holds the ringing of the first
    for lap in (0, 1): al += [(t + lap * BARS * 4, o, x) for t, o, x in ev if x.channel in chs]
    last = 0
    for t, o, x in sorted(al, key=lambda e: (e[0], e[1])): k = round(t * 960); tr.append(x.copy(time=k - last)); last = k
    f = wav + '.mid'; mid.save(f); subprocess.run(['fluidsynth', '-ni', '-q', '-g', '.6', '-r', str(SR), '-F', wav, '-T', 'wav', '-O', 'float', SF, f], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True).stdout
    d = np.frombuffer(raw, np.float32).reshape(-1, 2); n = round(LEN * SR); d = np.pad(d, ((0, max(0, 2 * n - len(d))), (0, 0))).astype(float); o = d[n:2 * n].copy(); X = 1300; q = np.linspace(0, 1, X)[:, None]; o[-X:] = o[-X:] * (1 - q) + d[n - X:n] * q; return o   # the end glides into the beginning
# tabla: the small drum rings in tune (its overtones are whole multiples), the big one swoops
def tone(fs, amps, dec, dur, click=0, glide=None):
    t = np.arange(int(dur * SR)) / SR; y = np.zeros_like(t)
    for f, a, d in zip(fs, amps, dec):
        ph = 2 * np.pi * np.cumsum(f * (glide(t) if glide else np.ones_like(t))) / SR; y += a * np.sin(ph) * np.exp(-t / d)
    if click: y += click * sosfilt(butter(2, [900, 5200], 'band', fs=SR, output='sos'), rng.normal(0, 1, len(t))) * np.exp(-t / .006)
    y[:44] *= np.linspace(0, 1, 44); return y * np.minimum(1, (dur - t) / .03)
f0 = 293.66
def strokes(kind):
    w = rng.normal(1, .003)
    na = lambda: tone([f0 * k * w for k in (1, 2, 3, 4, 5)], (.18, .6, .5, .22, .1), (.1, .2, .16, .09, .05), .5, .55)
    tin = lambda: tone([f0 * k * w for k in (1, 2, 3)], (.8, .35, .1), (.38, .2, .1), .8, .22)
    ge = lambda: tone([82, 165, 246], (1.25, .3, .08), (.3, .12, .06), .7, .16, lambda t: 1 + .32 * (1 - np.exp(-t / .09)) - .1 * np.exp(-t / .012))
    ke = lambda: tone([190, 340], (.3, .15), (.03, .02), .12, .7)
    def mix(a, b): n = max(len(a), len(b)); return np.pad(a, (0, n - len(a))) + np.pad(b, (0, n - len(b)))
    return {'na': na, 'tin': tin, 'ge': ge, 'ke': ke, 'dha': lambda: mix(na(), ge()), 'dhin': lambda: mix(tin(), ge())}[kind]()
n = round(LEN * SR); tab = np.zeros((n, 2)); hand = np.zeros((n, 2))
def put(buf, t, y, g, pan):
    i = int(round((t * B + rng.normal(0, .003)) * SR)) % n; idx = (i + np.arange(len(y))) % n; buf[idx, 0] += y * g * np.cos(pan * np.pi / 2); buf[idx, 1] += y * g * np.sin(pan * np.pi / 2)
KEH = (('dha', 0, 1), ('ge', .5, .55), ('na', 1, .8), ('tin', 1.5, .7), ('na', 2, .8), ('ke', 2.5, .6), ('dhin', 3, .95), ('na', 3.5, .7))
FILL = (('dha', 0, 1), ('na', .5, .7), ('dha', 1, .8), ('ke', 1.25, .5), ('na', 1.5, .7), ('dha', 2, .9), ('na', 2.25, .6), ('na', 2.5, .7), ('dha', 2.75, .8), ('na', 3, .6), ('na', 3.25, .7), ('dhin', 3.5, 1))
for b in range(BARS):
    for k, t, g in (FILL if b % 8 == 7 else KEH):
        put(tab, b * 4 + t + (.04 if t % 1 == .5 else 0), strokes(k), g * rng.normal(1, .06), .44 if k in ('na', 'tin', 'ke') else .55)
        if k == 'na' and b % 8 != 7 and b >= 8 and rng.random() < .45: put(tab, b * 4 + t + .29, strokes('na'), .3, .44)
    for t in np.arange(0, 4, .5):                        # manjira and shaker
        if t % 1 == 0 and (b >= 8 or t % 2 == 0): put(hand, b * 4 + t, tone([3120, 5210, 7480], (.5, .35, .2), (.22, .16, .1) if t % 2 == 0 else (.05, .04, .03), .5, .1), .1, .68)
        put(hand, b * 4 + t, sosfilt(butter(2, 5200, 'high', fs=SR, output='sos'), rng.normal(0, 1, 2600)) * np.exp(-np.arange(2600) / SR / .018), .05 if t % 1 else .075, .3)
    if b >= 16:
        for t in (1, 3):
            for k in range(4): put(hand, b * 4 + t + rng.normal(0, .012), sosfilt(butter(2, [900, 2600], 'band', fs=SR, output='sos'), rng.normal(0, 1, 3500)) * np.exp(-np.arange(3500) / SR / .014), .11, .3 + .13 * k)
def room(x, wet, dur=1.5):
    k = int(dur * SR); ir = rng.normal(0, 1, (k, 2)) * np.exp(-np.arange(k) / SR / (dur / 5))[:, None]; ir = sosfilt(butter(2, [250, 5000], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    return x + wet * np.fft.irfft(np.fft.rfft(x, axis=0) * np.fft.rfft(np.pad(ir, ((0, len(x) - k), (0, 0))), axis=0), len(x), axis=0)   # round the loop
rms = lambda x: np.sqrt((x ** 2).mean())
LEVEL = {'flute': .062, 'sitar': .04, 'guitar': .036, 'strings': .024, 'bass': .05, 'santoor': .016, 'harmonium': .012, 'tabla': .058, 'hands': .013}
with tempfile.TemporaryDirectory() as T: stems = {k: render([c], f'{T}/{k}.wav') for k, c in zip(LEVEL, range(7))}
stems['tabla'] = room(tab, .16); stems['hands'] = room(hand, .2)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), np.vstack([x, x]), axis=0)[len(x):]
mix = np.zeros((n, 2))
for k, x in stems.items():
    x = hp(x, 45 if k in ('bass', 'tabla') else 150); act = np.abs(x).max(1) > 1e-3; g = LEVEL[k] / rms(x[act]); print(f'{k:10s} gain {g:6.2f}  plays {act.mean() * 100:3.0f}%  peak {np.abs(x * g).max():.2f}'); mix += x * g
mix += .45 * hp(mix, 2600); mix = room(mix, .06, 1.1); mix *= .115 / rms(mix); mix = np.tanh(mix * 1.25) / 1.25; print('peak %.2f rms %.3f  %.1f s' % (np.abs(mix).max(), rms(mix), LEN))
pad = int(.4 * SR); out = np.vstack([mix[-pad:], mix, mix[:pad]]).astype(np.float32)
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
mp3 = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '88k', '-f', 'mp3', '-'], input=out.tobytes(), capture_output=True).stdout
open(os.path.join(here, 'music.js'), 'w').write('window.MUSIC={s:.4,n:%.5f,d:"%s"};' % (LEN, base64.b64encode(mp3).decode())); print('mp3', len(mp3))
if len(sys.argv) > 1: np.save(sys.argv[1], np.stack([stems[k] for k in LEVEL] + [mix]))
