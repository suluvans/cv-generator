"""Bölüm 1 ses bandı: müzik + efektler + Oko'nun sesi + kahkaha. Tamamı sentez.
Kullanım: python3 audio_ep01.py cikti.wav"""
import sys
import numpy as np
from scipy.signal import lfilter, butter, sosfilt

SR = 44100
DUR = 21.5
N = int(SR * DUR)
rng = np.random.default_rng(7)
mix = np.zeros((N, 2))


def T(d):
    return np.arange(int(d * SR)) / SR


def place(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    if sig.ndim == 1:
        l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
        sig = np.stack([sig * l, sig * r], 1)
    j = min(N, i + len(sig))
    mix[i:j] += sig[: j - i] * gain


def env(n, a=0.005, d=None, sustain=1.0):
    e = np.ones(n)
    na = max(1, int(a * SR))
    e[:na] = np.linspace(0, 1, na)
    if d:
        e *= np.exp(-np.arange(n) / SR / d)
    return e


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)


def hp(x, f):
    return sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)


def lp(x, f):
    return sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)


def noise(d):
    return rng.standard_normal(int(d * SR))


def osc(freq, d, kind='sine'):
    f = np.broadcast_to(freq, (int(d * SR),)) if np.ndim(freq) else np.full(int(d * SR), freq)
    ph = 2 * np.pi * np.cumsum(f) / SR
    if kind == 'sine':
        return np.sin(ph)
    if kind == 'square':
        return np.sign(np.sin(ph))
    if kind == 'saw':
        return 2 * ((ph / (2 * np.pi)) % 1) - 1
    if kind == 'tri':
        return 2 / np.pi * np.arcsin(np.sin(ph))


def midi(n):
    return 440 * 2 ** ((n - 69) / 12)


# ---------------- enstrümanlar ----------------
def pluck(f, d=0.45, bright=0.5):
    """Karplus-Strong pizzicato"""
    n = int(d * SR)
    p = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p)
    buf = lp(buf, 1500 + 4000 * bright) if p > 20 else buf
    out = np.zeros(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.994
    return out * env(n, 0.001, d * 0.5)


PL = {}


def pl(n, d=0.4, b=0.5):
    k = (n, round(d, 2), b)
    if k not in PL:
        PL[k] = pluck(midi(n), d, b)
    return PL[k]


def brass(n, d):
    t = T(d)
    f = midi(n) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t))
    x = osc(f, d, 'saw') * 0.6 + osc(f * 2, d, 'saw') * 0.2
    x = lp(x, 2200)
    e = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.08)
    return x * e


def timp(f, d=0.6):
    t = T(d)
    return (osc(f * (1 + 0.3 * np.exp(-t * 20)), d) * np.exp(-t * 6) + lp(noise(d), 300) * np.exp(-t * 30) * 0.3)


# ---------------- müzik ----------------
BEAT = 60 / 132
SNEAK_BASS = [50, None, 45, None, 50, None, 45, 46]          # D, A, D, A, Bb
SNEAK_MEL = [62, 65, 69, None, 67, 65, 64, None, 62, None, 61, 62, 64, None, 57, None]


def sneaky(t0, t1, gain=0.5, oct=0, speed=1.0):
    b = BEAT / speed
    step = b / 2
    i = 0
    t = t0
    while t < t1 - 0.05:
        bn = SNEAK_BASS[(i // 2) % 8] if i % 2 == 0 else None
        if bn:
            place(pl(bn - 12 + oct, 0.35, 0.3), t, gain * 0.9)
        mn = SNEAK_MEL[i % 16]
        if mn and (t > t0 + 0.2 or speed > 1):
            place(pl(mn + oct, 0.3, 0.7), t, gain * 0.55, 0.3)
        if i % 2 == 1:
            place(hp(noise(0.03), 6000) * env(int(0.03 * SR), 0.001, 0.01), t, gain * 0.08, -0.4)
        t += step
        i += 1


def tension(t0, t1, gain=0.5):
    step = BEAT / 4
    t, i = t0, 0
    while t < t1 - 0.02:
        n = 38 + int((t - t0) / (t1 - t0) * 10)
        place(pl(n, 0.2, 0.4), t, gain * 0.7, -0.2)
        place(pl(n + 12, 0.15, 0.8), t, gain * 0.35, 0.3)
        if i % 4 == 0:
            place(timp(midi(n - 12)), t, gain * 0.9)
        t += step
        i += 1


def fanfare(t0, gain=0.5):
    for k, (n, d) in enumerate([(60, 0.12), (64, 0.12), (67, 0.12), (72, 0.5)]):
        tt = t0 + [0, 0.12, 0.24, 0.36][k]
        place(brass(n, d) + brass(n - 12, d) * 0.5, tt, gain)


sneaky(0.0, 5.82, 0.65)
tension(7.85, 10.4, 0.55)
fanfare(13.05, 0.32)
sneaky(14.6, 18.32, 0.42, oct=12, speed=1.7)
sneaky(19.0, DUR, 0.65)


# ---------------- efektler ----------------
def pop(f=900):
    d = 0.09
    t = T(d)
    return osc(f * (1 + 2 * np.exp(-t * 60)), d) * np.exp(-t * 40)


def beep(f=1600, d=0.12):
    return osc(f, d, 'square') * 0.3 * env(int(d * SR), 0.002) * np.minimum(1, (d - T(d)) / 0.01)


def whoosh(d=0.45, up=True):
    t = T(d)
    x = noise(d)
    out = np.zeros_like(x)
    for k in range(6):
        seg = slice(int(k * len(x) / 6), int((k + 1) * len(x) / 6))
        fc = 400 + (k if up else 5 - k) * 500
        out[seg] = bp(x, fc, fc * 2.5)[seg]
    return out * np.sin(np.pi * t / d) ** 2


def slide(f0, f1, d=0.35):
    t = T(d)
    f = f0 * (f1 / f0) ** (t / d)
    return osc(f * (1 + 0.01 * np.sin(2 * np.pi * 6 * t)), d) * np.sin(np.pi * t / d) ** 0.5


def boing(d=0.4, f=220):
    t = T(d)
    fr = f + f * 1.2 * np.exp(-t * 7) + 40 * np.sin(2 * np.pi * 15 * t)
    return osc(fr, d) * np.exp(-t * 6)


def click():
    d = 0.04
    return hp(noise(d), 2000) * np.exp(-T(d) * 120) + osc(2400, d) * np.exp(-T(d) * 150) * 0.5


def grind(d):
    t = T(d)
    x = bp(noise(d), 200, 2500) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 32 * t)))
    rumble = osc(55 + 10 * np.sin(2 * np.pi * 3 * t), d, 'saw') * 0.4
    return (x + lp(rumble, 200)) * np.minimum(1, t / 0.1) * (0.6 + 0.4 * t / d)


def hiss(d=0.9):
    t = T(d)
    return hp(noise(d), 2500) * np.minimum(1, t / 0.01) * np.exp(-t * 2.5)


def thump(f=70, d=0.35):
    t = T(d)
    return osc(f * (1 + 1.5 * np.exp(-t * 30)), d) * np.exp(-t * 9) + lp(noise(d), 400) * np.exp(-t * 25) * 0.5


def boom(d=1.4):
    t = T(d)
    return thump(45, d) * 1.2 + lp(noise(d), 900) * np.exp(-t * 4) * 0.8


def crickets(d):
    t = T(d)
    x = osc(4300, d) * (np.sin(2 * np.pi * 30 * t) > 0.3) * (np.sin(2 * np.pi * 1.6 * t) > -0.2)
    return x * 0.25


def crackle(d):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 70)):
        i = rng.integers(0, len(x) - 900)
        L = rng.integers(100, 900)
        x[i:i + L] += hp(rng.standard_normal(L), 1500) * np.exp(-np.arange(L) / L * 4) * rng.uniform(.3, 1)
    buzz = osc(120, d, 'saw') * 0.15 * (rng.uniform(0, 1, int(d * SR)) > 0.4)
    return x + lp(buzz, 3000)


def powerup(d=0.5):
    t = T(d)
    return osc(200 * 8 ** (t / d), d, 'saw') * 0.3 * np.minimum(1, t / 0.02)


def bubbles(d=0.9, n=40):
    x = np.zeros(int(d * SR))
    for _ in range(n):
        i = rng.integers(0, len(x) - 4000)
        f = rng.uniform(300, 1200)
        s = pop(f) * rng.uniform(.3, 1)
        x[i:i + len(s)] += s
    return x


def splat():
    d = 0.4
    t = T(d)
    return thump(90, d) + bp(noise(d), 300, 1500) * np.exp(-t * 12) * 0.8


def squeak(d=0.55):
    t = T(d)
    f = 1800 + 400 * np.sin(2 * np.pi * 9 * t)
    return osc(f, d, 'saw') * 0.12 * (np.sin(2 * np.pi * 18 * t) > -0.3) * np.sin(np.pi * t / d)


def slurp(d=0.5):
    t = T(d)
    x = noise(d)
    out = np.zeros_like(x)
    for k in range(10):
        seg = slice(int(k * len(x) / 10), int((k + 1) * len(x) / 10))
        fc = 500 + 150 * k
        out[seg] = bp(x, fc, fc * 1.6)[seg]
    return out * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * np.sin(np.pi * t / d)


def sad_trombone(t0, g):
    for k, n in enumerate([55, 54, 53]):
        place(brass(n, 0.4) * 0.8, t0 + k * 0.38, g)
    d = 0.9
    t = T(d)
    f = midi(52) * (1 + 0.025 * np.sin(2 * np.pi * 6 * t))
    x = lp(osc(f, d, 'saw') * 0.6, 1800) * np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.2)
    place(x, t0 + 3 * 0.38, g)


def twinkle():
    out = np.concatenate([osc(midi(n), 0.07) * np.exp(-T(0.07) * 25) for n in [84, 88, 91, 96]])
    return out * 0.4


# ---------------- Oko'nun sesi (anlamsız uzaylı mırıltısı) ----------------
VOW = {'i': (500, 2700, 3600), 'e': (650, 2300, 3300), 'a': (950, 1600, 3200), 'o': (620, 1100, 3000), 'u': (450, 1000, 2900)}


def syl(f0a, f0b, d, v, breath=0.08):
    t = T(d)
    f0 = f0a * (f0b / f0a) ** (t / d) * (1 + 0.03 * np.sin(2 * np.pi * 7 * t))
    src = osc(f0, d, 'saw') + breath * noise(d)
    y = np.zeros_like(src)
    for k, fc in enumerate(VOW[v]):
        fc *= 1.35  # minik yaratık: formantlar yukarı
        y += bp(src, fc * 0.85, fc * 1.15) * [1, .6, .25][k]
    e = np.minimum(1, t / 0.015) * np.minimum(1, (d - t) / 0.03)
    return y * e


def say(parts, gap=0.02):
    segs = []
    for p in parts:
        segs.append(syl(*p))
        segs.append(np.zeros(int(gap * SR)))
    x = np.concatenate(segs)
    return x / (np.abs(x).max() + 1e-9)


def giggle():
    return say([(700, 900, .07, 'i'), (720, 880, .07, 'i'), (690, 860, .08, 'i'), (680, 820, .1, 'i')], 0.04)


# ---------------- kahkaha ----------------
def laugh(d=1.6, people=22, intensity=1.0):
    out = np.zeros(int((d + 0.6) * SR))
    for _ in range(people):
        f0 = rng.uniform(110, 300)
        v = rng.choice(['a', 'a', 'e', 'o'])
        rate = rng.uniform(4.5, 7)
        t = rng.uniform(0, 0.35)
        end = d * rng.uniform(.6, 1.0)
        amp = rng.uniform(.4, 1)
        while t < end:
            sd = 1 / rate * rng.uniform(.45, .6)
            n = int(sd * SR)
            tt = np.arange(n) / SR
            f = f0 * (1 - .25 * (t / d)) * (1 + 0.08 * np.exp(-tt * 20))
            src = osc(f, sd, 'saw') * 0.6 + noise(sd) * 0.5
            y = np.zeros(n)
            for k, fc in enumerate(VOW[v]):
                y += bp(src, fc * 0.8, fc * 1.2) * [1, .5, .2][k]
            e = np.sin(np.pi * tt / sd) ** 1.5
            i = int(t * SR)
            out[i:i + n] += y * e * amp * (1 - 0.5 * t / d)
            t += 1 / rate * rng.uniform(.85, 1.15)
    ir = noise(0.5) * np.exp(-T(0.5) * 9) * 0.04
    out = out + np.convolve(out, ir)[: len(out)] * 0.6
    out += lp(noise(len(out) / SR), 2000) * 0.03 * np.exp(-np.arange(len(out)) / SR / d * 2)
    out *= intensity
    return out / (np.abs(out).max() + 1e-9)


# ---------------- zaman çizelgesi ----------------
for tc in [0.0, 1.5, 2.35, 4.2, 6.55, 7.85, 11.6, 13.0, 14.6, 16.0, 19.0]:
    place(pop(700), tc, 0.25)
place(slide(300, 900, 0.25), 0.0, 0.12)
place(beep(1500), 0.9, 0.35); place(beep(1500), 1.25, 0.35)
place(say([(800, 1300, .16, 'i')]), 0.95, 0.5, -0.3)                      # EEP!
place(slide(500, 1100, 0.3), 0.97, 0.15)
place(whoosh(0.5), 0.95, 0.4)
place(say([(520, 700, .12, 'u'), (680, 560, .12, 'e'), (600, 820, .18, 'i')]), 2.38, 0.45, -0.3)   # bwee-doo?
for k, n in enumerate([76, 79, 84]):
    place(beep(midi(n), 0.1), 3.3 + k * 0.1, 0.3, 0.3)
place(boing(0.3, 300), 3.42, 0.3); place(boing(0.3, 330), 3.82, 0.3)
place(giggle(), 3.5, 0.35, -0.3)
for k in range(6):
    place(slide(900, 1300, 0.06), 4.22 + k * 0.1, 0.12)
place(click(), 4.85, 0.6)
place(grind(0.85), 5.0, 0.35)
place(hiss(1.0), 5.82, 0.3); place(thump(60), 5.82, 0.5)
place(say([(900, 600, .2, 'a')]), 5.86, 0.35, -0.3)
place(slide(200, 700, 0.35) * 0.6 + bp(noise(0.35), 300, 1200) * 0.2, 6.1, 0.35)  # poof
place(crickets(0.75), 6.6, 0.5, 0.4)
place(laugh(1.3, 18), 7.2, 0.35)
t = T(0.6); place(bp(noise(0.6), 200, 1500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 38 * t))), 7.6, 0.25)   # silkinme brrr
place(powerup(0.5), 8.35, 0.4)
place(crackle(1.65), 8.7, 0.3, 0.2)
for k in range(10):
    place(beep(rng.uniform(900, 2400), 0.06), 8.8 + k * 0.15, 0.15, 0.4)
place(say([(700, 720, .15, 'u'), (560, 430, .25, 'o')], 0.05), 9.98, 0.5, -0.3)    # uh-oh
place(boom(1.5), 10.4, 0.85)
place(bubbles(0.9, 45), 10.45, 0.35)
place(laugh(1.6, 26), 10.8, 0.45)
sad_trombone(11.65, 0.28)
place(twinkle(), 12.45, 0.4)
place(pop(500) * 1.5, 13.0, 0.5); place(slide(400, 1400, 0.2), 13.0, 0.2)
place(say([(700, 1100, .14, 'a'), (900, 1200, .22, 'i')]), 13.08, 0.45, -0.3)     # ta-daa
place(slurp(0.55), 13.85, 0.35)
place(boing(0.35, 500), 14.35, 0.35)
place(powerup(0.45), 14.55, 0.35)
place(say([(900, 1500, .1, 'i'), (1000, 1600, .1, 'i'), (1100, 1700, .14, 'i')], 0.02), 14.75, 0.45, -0.3)
for tw in [15.75, 16.0, 16.45, 16.9, 17.35]:
    place(whoosh(0.35, True), tw, 0.45, rng.uniform(-.6, .6))
place(whoosh(0.35, True), 17.98, 0.5)
place(splat(), 18.32, 0.8)
place(squeak(0.55), 18.45, 0.4)
place(laugh(1.8, 30), 18.5, 0.5)
for k in range(5):
    place(click() * 0.4, 19.3 + k * 0.58, 0.25)

# ---------------- miks ----------------
for ch in range(2):
    mix[:, ch] = hp(mix[:, ch], 30)
mix = np.tanh(mix * 1.6) / np.tanh(1.6)
mix /= np.abs(mix).max() / 0.95
from scipy.io import wavfile
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else 'ep01.wav', SR, (mix * 32767).astype(np.int16))
print('ok')
