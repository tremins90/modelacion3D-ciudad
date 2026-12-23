"""Prepara los ZIP que se publican en GitHub Releases, sin rutas personales del computador.

  python herramientas/empaquetar.py [carpeta de salida]

- modelacion3D-ciudad_completo.zip: todo el repositorio más el proyecto de Unreal listo para abrir.
- modelacion3D-ciudad_fuentes.zip: SourceArt (GLB y texturas originales), solo para regenerar la ciudad.
Unreal guarda dentro de las texturas la ruta desde donde se importaron. Aquí se reemplaza en la copia por otra del mismo largo;
los archivos originales no se tocan. Si al final queda alguna ruta o el nombre del usuario, se detiene y no entrega los ZIP.
"""
import getpass
import re
import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else RAIZ.parent / 'ciudad_zip'
CASA = Path.home()
PROYECTO = RAIZ / 'MyProject'
FUERA = ('Developers', 'Collections')
YA_COMPRIMIDO = ('.jpg', '.png', '.jpeg')


def patrones():
    """Rutas a borrar, de la más larga a la más corta, en ASCII y UTF-16 y con ambas barras."""
    r = set()
    for base in (RAIZ, RAIZ.parent, CASA):
        r.add(base.as_posix())
        if base != CASA and CASA in base.parents:
            r.add(base.relative_to(CASA).as_posix())
    p = []
    for t in sorted(r, key=len, reverse=True):
        nuevo = ('C:/Ciudad/' + 'x' * len(t))[:len(t)] if ':' in t else ('Ciudad/' + 'x' * len(t))[:len(t)]
        for a, b in ((t, nuevo), (t.replace('/', '\\'), nuevo.replace('/', '\\')), (t.replace('/', '\\\\'), None)):
            b = b or (nuevo.replace('/', '_') + '_' * len(a))[:len(a)]
            for c in ('utf-8', 'utf-16-le'):
                p.append((re.compile(re.escape(a.encode(c)), re.I), b.encode(c)))
    return p


PAT = patrones()
MARCAS = [t.lower().encode(c) for t in (CASA.name, RAIZ.parent.name + '/' + RAIZ.name, RAIZ.relative_to(CASA).parts[0] + '/' + RAIZ.relative_to(CASA).parts[1]
                                         if CASA in RAIZ.parents and len(RAIZ.relative_to(CASA).parts) > 1 else CASA.name) for c in ('utf-8', 'utf-16-le')]
USUARIO = [getpass.getuser().lower().encode(c) for c in ('utf-8', 'utf-16-le')]


def limpio(b):
    n, minus = 0, b.lower()
    if not any(m in minus for m in MARCAS):
        return b, 0
    for p, nuevo in PAT:
        b, k = p.subn(lambda m: nuevo, b)
        n += k
    return b, n


def zipear(nombre, archivos):
    destino, malos, cambiados = SALIDA / nombre, [], 0
    with zipfile.ZipFile(destino, 'w', zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for f in archivos:
            rel = f.relative_to(RAIZ).as_posix()
            original = f.read_bytes()
            b, n = limpio(original)
            if len(b) != len(original):
                malos.append(rel + ' (cambió de tamaño)')
            cambiados += n > 0
            if any(u in b.lower() for u in USUARIO):
                malos.append(rel)
            z.writestr(zipfile.ZipInfo.from_file(f, 'modelacion3D-ciudad/' + rel), b,
                       zipfile.ZIP_STORED if f.suffix in YA_COMPRIMIDO else zipfile.ZIP_DEFLATED)
    if malos:
        destino.unlink()
        sys.exit('DETENIDO. Quedan datos personales en %d archivos: %s' % (len(malos), malos[:10]))
    print('%s: %d archivos, %d limpiados, %.0f MB' % (nombre, len(archivos), cambiados, destino.stat().st_size / 1e6))


if __name__ == '__main__':
    SALIDA.mkdir(parents=True, exist_ok=True)
    git = subprocess.run(['git', '-C', str(RAIZ), 'ls-files', '-z', '--cached'], capture_output=True, check=True)
    repo = [RAIZ / x for x in git.stdout.decode('utf8').split('\0') if x]
    repo = [f for f in repo if f.is_file() and not f.is_relative_to(PROYECTO / 'Content') and not f.is_relative_to(PROYECTO / 'SourceArt')]
    contenido = [f for f in sorted((PROYECTO / 'Content').rglob('*')) if f.is_file() and f.relative_to(PROYECTO / 'Content').parts[0] not in FUERA]
    if sys.argv[2:] != ['fuentes']:
        zipear('modelacion3D-ciudad_completo.zip', repo + contenido)
    if sys.argv[2:] != ['completo']:
        zipear('modelacion3D-ciudad_fuentes.zip', [f for f in sorted((PROYECTO / 'SourceArt').rglob('*')) if f.is_file()])
