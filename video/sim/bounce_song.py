"""'Every bounce plays the next note' simülasyonu.
Çember içinde enerji korunumlu zıplayan top; her duvar çarpışmasında melodinin sıradaki notası çalar ve top büyür.
Çıktı: sim.json (kare kare durum + olaylar). Kullanım: python3 bounce_song.py out.json"""
import json, math, sys

FPS = 60
W, H = 1080, 1920
CX, CY, R = 540, 980, 420           # kap çemberi
G = 1700.0                           # yerçekimi (px/s²)

# Grieg — Dağ Kralının Salonunda (kamu malı). MIDI numaraları, Si minör.
B3, Cs4, D4, E4, Fs4, F4, G4, A4, B4, C4 = 59, 61, 62, 64, 66, 65, 67, 69, 71, 60
A = [B3, Cs4, D4, E4, Fs4, D4, Fs4, F4, Cs4, F4, E4, C4, E4,
     B3, Cs4, D4, E4, Fs4, D4, Fs4, B4, A4, Fs4, D4, Fs4, A4]
MELODY = A + [n + 7 for n in A] + A + [B3 + 12, Fs4, D4, B3]   # 82 nota
N = len(MELODY)

R0 = 26.0
R_END = R - 80.0
DR = (R_END - R0) / N


def simulate():
    x, y = CX + 60.0, CY - 250.0
    vx, vy = 420.0, 0.0
    r = R0
    E = 0.5 * (vx * vx + vy * vy) - G * (y - CY)  # enerji (y aşağı pozitif)
    last_hit = -1.0
    dt = 1 / (FPS * 40)
    t = 0.0
    frames, events = [], []
    hit_i = 0
    next_frame = 0.0
    end_t = None
    while True:
        # yarı-örtük Euler
        vy += G * dt
        x += vx * dt; y += vy * dt
        dx, dy = x - CX, y - CY
        d = math.hypot(dx, dy)
        if d > R - r and end_t is None:
            nx, ny = dx / d, dy / d
            vn = vx * nx + vy * ny
            if vn > 0 and t - last_hit > 0.03:
                last_hit = t
                vx -= 2 * vn * nx; vy -= 2 * vn * ny
                # enerjiyi koru (sabit zıplama yüksekliği)
                speed2 = max(1.0, 2 * (E + G * (y - CY)))
                s = math.sqrt(speed2) / max(1e-6, math.hypot(vx, vy))
                vx *= s; vy *= s
                events.append({'t': t, 'note': MELODY[hit_i], 'i': hit_i, 'x': CX + nx * R, 'y': CY + ny * R, 'ang': math.atan2(ny, nx)})
                hit_i += 1
                r += DR
                if hit_i >= N:
                    end_t = t
            # kısıt
            d = math.hypot(x - CX, y - CY)
            if d > R - r:
                k = (R - r) / d; x = CX + (x - CX) * k; y = CY + (y - CY) * k
        if t >= next_frame:
            frames.append([round(x, 2), round(y, 2), round(r, 2), hit_i])
            next_frame += 1 / FPS
        t += dt
        if end_t is not None and t > end_t + 3.0:
            break
        if t > 120:
            break
    return frames, events, end_t


if __name__ == '__main__':
    frames, events, end_t = simulate()
    gaps = [b['t'] - a['t'] for a, b in zip(events, events[1:])]
    print(f'notes={len(events)}/{N} end={end_t:.2f}s frames={len(frames)}')
    for q in (0, 10, 26, 40, 52, 65, 75, 81):
        if q < len(gaps): print(f'  gap after note {q}: {gaps[q]*1000:.0f} ms (t={events[q]["t"]:.2f})')
    json.dump({'fps': FPS, 'W': W, 'H': H, 'cx': CX, 'cy': CY, 'R': R, 'N': N, 'end': end_t, 'frames': frames, 'events': events},
              open(sys.argv[1] if len(sys.argv) > 1 else 'sim.json', 'w'))
