"""Sintetiza los efectos de sonido (WAV mono 16 bit, 32 kHz). No usa grabaciones de terceros."""
import math
import random
import struct
import wave
from pathlib import Path

D = Path(__file__).resolve().parents[1] / 'MyProject/SourceArt/Sonidos'
D.mkdir(parents=True, exist_ok=True)
F = 32000
sin, pi, exp = math.sin, math.pi, math.exp


def res(x, f, bw):
    """Resonador de dos polos con frecuencia variable f(i)."""
    a = b = 0.
    r = exp(-pi * bw / F)
    o = []
    for i, v in enumerate(x):
        y = v * (1 - r) + 2 * r * math.cos(2 * pi * f(i) / F) * a - r * r * b
        a, b = y, a
        o.append(y)
    return o


def guardar(n, x, pico=.85):
    m = max(abs(k) for k in x) or 1
    with wave.open(str(D / (n + '.wav')), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(F)
        w.writeframes(struct.pack('<%dh' % len(x), *[int(k / m * pico * 32767) for k in x]))


def gemido(n, dur, f0, sem, form):
    r = random.Random(sem)
    N, fase, x = int(dur * F), 0., []
    jit = 0.
    for i in range(N):
        t = i / N
        jit += (r.uniform(-1, 1) - jit) * .004
        f = f0 * (1 + .25 * sin(pi * t) - .3 * t + 1.6 * jit) * (1 + .03 * sin(2 * pi * 5.3 * i / F))
        fase = (fase + f / F) % 1
        pulso = (1 - fase) ** 3 * (1 if int(i * f0 * .5 / F) % 2 else .72)
        env = min(1, t / .18) * min(1, (1 - t) / .35)
        x.append((pulso - .25 + r.uniform(-1, 1) * .22) * env)
    s = [0.] * N
    for (a, b), bw, g in zip(form, (90, 130, 260), (1., .7, .3)):
        for i, v in enumerate(res(x, lambda i: a + (b - a) * i / N, bw)):
            s[i] += v * g
    guardar(n, s)


gemido('S_LS_Zombi_1', 1.7, 82, 1, ((420, 620), (900, 1100), (2300, 2400)))
gemido('S_LS_Zombi_2', 1.3, 104, 2, ((560, 380), (1050, 800), (2500, 2300)))
gemido('S_LS_Zombi_3', 2.0, 68, 3, ((350, 520), (750, 1250), (2100, 2500)))
gemido('S_LS_Zombi_Muere', 1.0, 128, 4, ((700, 300), (1250, 700), (2600, 2000)))

r = random.Random(7)
x = [0.] * int(1.5 * F)
for t, f, d, g in ((.05, 1900, 60, .7), (.12, 700, 40, .8), (.78, 1300, 55, .9), (.84, 480, 30, 1), (1.18, 2300, 70, .8), (1.27, 900, 38, 1)):
    for i in range(int(.12 * F)):
        k = int(t * F) + i
        if k < len(x):
            x[k] += g * exp(-d * i / F) * (.6 * r.uniform(-1, 1) * exp(-120 * i / F) + .4 * sin(2 * pi * f * i / F) + .25 * sin(2 * pi * f * 2.76 * i / F))
guardar('S_LS_Recarga', x, .6)
guardar('S_LS_Golpe', [exp(-16 * i / F) * (sin(2 * pi * (70 + 90 * exp(-30 * i / F)) * i / F) + .5 * r.uniform(-1, 1) * exp(-40 * i / F)) for i in range(int(.3 * F))])
guardar('S_LS_Seco', [exp(-90 * i / F) * (r.uniform(-1, 1) * .5 + sin(2 * pi * 2100 * i / F)) for i in range(int(.07 * F))], .4)
# Sirena de alarma de tsunami, muy presente en la costa chilena
fase, x = 0., []
for i in range(int(6 * F)):
    t = i / F
    f = 230 + 330 * (.5 - .5 * math.cos(2 * pi * min(t, 6 - t) / 6)) ** .6
    fase += 2 * pi * f / F
    x.append(math.tanh(2.2 * sin(fase)) * min(1, t / .5) * min(1, (6 - t) / 1.6))
guardar('S_LS_Alarma', x, .5)
# Oleaje en bucle de 12 s
N = 12 * F
b, lp, lp2 = [r.uniform(-1, 1) for _ in range(N)], 0., 0.
x = []
for v in range(2 * N):
    i = v % N
    t = i / N
    o = max(0, sin(2 * pi * 2 * t)) ** 1.6 + .7 * max(0, sin(2 * pi * (3 * t + .3))) ** 2.2
    a = .02 + .09 * o
    lp += (b[i] - lp) * a
    lp2 += (lp - lp2) * .5
    if v >= N:
        x.append(lp2 * (.35 + o))
guardar('S_LS_Mar', x, .7)
# Motor monocilíndrico en bucle: 40 explosiones a 30 Hz con variación periódica, así el corte no se nota
n = int(F * 40 / 30)
x = [0.0] * n
for k in range(40):
    i0 = int(k * F / 30)
    g = r.uniform(.8, 1.1)
    for i in range(int(.05 * F)):
        t = i / F
        x[(i0 + i) % n] += g * (exp(-70 * t) * sin(2 * pi * 88 * t) + .55 * exp(-110 * t) * sin(2 * pi * 215 * t) + .3 * exp(-150 * t) * r.uniform(-1, 1))
guardar('S_LS_Motor', x, .6)
print([(p.name, p.stat().st_size) for p in sorted(D.glob('*.wav'))])
