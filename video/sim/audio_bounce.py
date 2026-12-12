"""Bounce-song müziği: her çarpışmada sıradaki nota (marimba/çelesta karışımı) + hafif tık, finalde akor ve parıltı.
Kullanım: python3 audio_bounce.py sim_data.js out.wav"""
import json, sys, wave
import numpy as np

SR = 44100
src = open(sys.argv[1]).read()
S = json.loads(src[src.index('=') + 1:].rstrip().rstrip(';'))
EV, END = S['events'], S['end']
DUR = len(S['frames']) / S['fps']
out = np.zeros(int(SR * (DUR + .5)))
rng = np.random.default_rng(3)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(sig, t, gain=1.0):
    i = int(t * SR)
    j = min(len(out), i + len(sig))
    if j > i:
        out[i:j] += sig[:j - i] * gain


def mallet(m, dur=1.4, bright=1.0):
    n = int(SR * dur); t = np.arange(n) / SR; f = hz(m)
    # marimba benzeri kısmi sesler: 1, 4, 10 (hızla sönen üst kısmiler)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2)
         + .45 * bright * np.sin(2 * np.pi * f * 4.0 * t) * np.exp(-t * 14)
         + .18 * bright * np.sin(2 * np.pi * f * 9.8 * t) * np.exp(-t * 30)
         + .35 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6))     # çelesta parıltısı
    att = np.minimum(1, t / .003)
    return s * att


def click():
    n = int(SR * .03); t = np.arange(n) / SR
    return rng.standard_normal(n) * np.exp(-t * 260) * .5


for k, e in enumerate(EV):
    prog = e['i'] / len(EV)
    add(mallet(e['note'], bright=.8 + .6 * prog), e['t'], .42)
    add(mallet(e['note'] - 12, dur=.9, bright=.3), e['t'], .16)      # oktav altı gövde
    add(click(), e['t'], .25)

# alttan nabız gibi atan bas (B tonik), ilerledikçe hafifçe güçlenir
t = np.arange(int(SR * END)) / SR
pad = (np.sin(2 * np.pi * hz(35) * t) + .5 * np.sin(2 * np.pi * hz(47) * t) + .25 * np.sin(2 * np.pi * hz(54) * t))
pad *= (.05 + .07 * t / END) * (.75 + .25 * np.sin(2 * np.pi * 1.0 * t)) * np.minimum(1, t / 1.5)
out[:len(pad)] += pad

# final: patlama + Si minör akor + parıltılar
n = int(SR * 1.2); tt = np.arange(n) / SR
boom = (rng.standard_normal(n) * np.exp(-tt * 9) * .5 + np.sin(2 * np.pi * (90 * np.exp(-tt * 4)) * tt) * np.exp(-tt * 4)) * .9
add(boom, END)
for m in (47, 59, 62, 66, 71, 74, 78, 83):
    add(mallet(m, dur=3.2, bright=1.2), END + .02, .22)
for k in range(26):
    add(mallet(84 + int(rng.integers(0, 12)), dur=.6, bright=1.5), END + .1 + k * .085 + rng.random() * .04, .12)

out /= max(1e-9, np.abs(out).max()) / .89
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print(f'ok {len(out)/SR:.2f}s, {len(EV)} nota')
