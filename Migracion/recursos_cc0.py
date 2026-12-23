"""Descarga de Poly Haven (licencia CC0) las texturas y modelos usados. Destino: SourceArt/PolyHaven."""
import concurrent.futures as cf
import json
import subprocess
import urllib.request
from pathlib import Path

D = Path(__file__).resolve().parents[1] / 'MyProject/SourceArt/PolyHaven'
H = {'User-Agent': 'asset-client/1.0'}
TEX = {'asphalt_04': '2k', 'rectangular_paving': '2k', 'leafy_grass': '2k', 'aerial_beach_01': '2k', 'coast_sand_01': '2k',
       'white_stucco': '1k', 'painted_plaster_wall': '1k', 'clay_roof_tiles_02': '2k', 'palm_tree_bark': '1k', 'bark_brown_02': '1k',
       'brushed_concrete': '1k', 'concrete_wall_006': '1k', 'park_dirt': '2k', 'marble_01': '1k',
       'asphalt_02': '2k', 'corrugated_iron_02': '1k', 'worn_corrugated_iron': '1k', 'dirty_concrete': '1k', 'dirt_aerial_03': '2k',
       'aerial_grass_rock': '2k', 'farm_furrows': '1k', 'grey_plaster_02': '1k',
       'sandstone_blocks_08': '2k', 'white_sandstone_blocks_02': '2k', 'square_tiles_03': '2k', 'oak_wood_planks': '1k'}
MOD = ('grass_bermuda_01', 'shrub_02', 'shrub_04', 'flower_gazania', 'marble_bust_01', 'covered_car')


def abrir(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()


def bajar(x):
    u, f = x
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(abrir(u))
    return f.stat().st_size


def lista(a):
    d = json.loads(abrir('https://api.polyhaven.com/files/' + a))
    if a in TEX:
        return [(d[k][TEX[a]]['jpg']['url'], D / 'Texturas' / ('T_PH_%s_%s.jpg' % (a, n)))
                for k, n in (('Diffuse', 'D'), ('nor_dx', 'N'), ('Rough', 'R'))]
    g = d['gltf']['1k']['gltf']
    return [(g['url'], D / a / (a + '.gltf'))] + [(v['url'], D / a / k) for k, v in g['include'].items()]


def media(f):
    """Color medio en espacio lineal. ue_1_materiales.py lo usa para llevar cada textura al color de destino."""
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-vf', 'scale=64:64:flags=area', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True, check=True).stdout
    lin = [v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4 for v in range(256)]
    es_color = f.stem.endswith('_D')
    return [round(sum(lin[v] if es_color else v / 255 for v in b[c::3]) / (len(b) // 3), 4) for c in range(3)]


if __name__ == '__main__':
    with cf.ThreadPoolExecutor(6) as p:
        L = [x for r in p.map(lista, [*TEX, *MOD]) for x in r]
        t = sum(p.map(bajar, L))
    print(len(L), 'archivos', round(t / 1e6, 1), 'MB')
    T = [f for f in sorted((D / 'Texturas').glob('*.jpg')) if f.stem[-2:] in ('_D', '_R')]
    (D / 'medias.json').write_text(json.dumps({f.stem[5:]: media(f) for f in T}, indent=0))
