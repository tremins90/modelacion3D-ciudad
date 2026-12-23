"""Mapas de normales a partir de las texturas del proyecto y ondas para el mar. Requiere ffmpeg."""
import math
import struct
import subprocess
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
ORI, SAL = RAIZ / 'LaSerena/Texturas', RAIZ / 'Unreal/MyProject/SourceArt/Faro/Texturas'
SAL.mkdir(parents=True, exist_ok=True)
M = 512


def png(ruta, b):
    filas = b''.join(b'\0' + b[i * M * 3:(i + 1) * M * 3] for i in range(M))

    def trozo(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    ruta.write_bytes(b'\x89PNG\r\n\x1a\n' + trozo(b'IHDR', struct.pack('>IIBBBBB', M, M, 8, 2, 0, 0, 0))
                     + trozo(b'IDAT', zlib.compress(filas, 6)) + trozo(b'IEND', b''))


def normal(h, fuerza):
    out = bytearray()
    for y in range(M):
        a, b, c = h[(y - 1) % M], h[y], h[(y + 1) % M]
        for x in range(M):
            dx = (b[x - 1] - b[(x + 1) % M]) * fuerza
            dy = (a[x] - c[x]) * fuerza
            m = 127.5 / math.sqrt(dx * dx + dy * dy + 1)
            out += bytes((int(127.5 + dx * m), int(127.5 + dy * m), int(127.5 + m)))
    return bytes(out)


for nombre, f in dict(Asphalt=.05, Sidewalk=.035, Grass=.03, GroundBase=.06, RoofTile=.03, WallWhite=.05, Stone=.05,
                      TreeTrunk=.04).items():
    g = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(ORI / (nombre + '.png')), '-vf', f'scale={M}:{M},gblur=.7',
                        '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
    png(SAL / f'T_AF_{nombre}_N.png', normal([g[i * M:(i + 1) * M] for i in range(M)], f))
import random
r = random.Random(3)
ondas = [(r.randint(-9, 9), r.randint(1, 11), r.uniform(0, 6.28)) for _ in range(22)]
t = 2 * math.pi / M
h = []
for y in range(M):
    h.append([sum(math.sin(t * (i * x + j * y) + p) / (abs(i) + j) for i, j, p in ondas) for x in range(M)])
png(SAL / 'T_AF_Olas_N.png', normal(h, 5.5))
print('normales listas')
