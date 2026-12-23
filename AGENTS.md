# AGENTS.md — modelación 3D de ciudades

> Instrucciones para cualquier IA que trabaje en esta carpeta. `CLAUDE.md` solo contiene `@AGENTS.md`.

## Qué es
La Serena (Chile) recreada en Unreal Engine 5.9 y guía para que personas **sin experiencia en programación** recreen otra ciudad con ayuda de una IA. No es un generador universal: los scripts son de La Serena y se adaptan.

## Cómo tratar a la persona
- Español simple, sin jerga. Un paso a la vez, y di qué debe ver al terminar.
- Avisa antes de borrar, reemplazar, instalar, publicar o gastar dinero.
- Muestra capturas. "Hecho" significa probado: di qué probaste y qué no.
- Separa siempre lo real (mapa, foto, ficha) de lo supuesto.

## Si eres un modelo con poco contexto
- Haz un solo cambio por pedido: un edificio, un objeto o un error.
- No leas archivos completos. `plaza_armas.py`, `fachadas.py`, `aguirre_faro.py` y `ciudad.py` son largos y `ciudad.json` no cabe: busca la función y lee solo esa parte.
- Muestra la salida real de lo que ejecutes. Si no pudiste probar, dilo.
- Si fallas dos veces igual, detente y propón un paso más pequeño.
- Al terminar actualiza `AVANCE.md`: otra IA puede continuar.

## Si la persona quiere otra ciudad
- Trabaja en `Ciudades/<Nombre>/` y `/Game/<Nombre>/`. No modifiques `Migracion/`, `/Game/LaSerena` ni sus mapas: copia lo que necesites.
- Sigue `tutoriales/6_Crear_tu_ciudad.md` y `prompts/Construir_la_ciudad.md`. Lleva `Ciudades/<Nombre>/AVANCE.md`.
- Empieza con una plaza y unos 300 m.

### Qué se reutiliza (todo en `Migracion/`)
| Archivo | Uso en otra ciudad |
|---|---|
| `malla.py` | Casi directo: geometría y exportación GLB. Cambia el texto `La Serena` del exportador |
| `objetos.py`, `vehiculos.py`, `personajes.py`, `normales.py`, `sonidos.py`, `recursos_cc0.py` | Directo: faroles, bancos, árboles, autos, personas, texturas y sonidos |
| `fachadas.py` | Reutiliza `V`, `cara_de_calle` y los tipos de planta baja y remate. Reemplaza `CATALOGO`, `EXTRA`, `ACENTOS` y la elección de fachada principal en `todas()`, que nombra calles de La Serena |
| `ciudad.py` | Adaptar: edificios genéricos, frentes, árboles y letreros. Supone una avenida central y zonas fijas (`CRUCE`, `HISTORICO`) |
| `datos_reales.py` | Cambiar `LAT`, `LON`, `CAJA`, la grilla de `relieve()` y su aplanado hacia la playa (`k`, `24.0`) y en el cruce |
| `cuadras.py` | Cambiar `LAT`, `LON`, `ZONA` y la asignación de calles |
| `aguirre_faro.py`, `plaza_armas.py`, `faro.py`, `esculturas.py` | Ejemplos de lugares concretos. Mirar el método, no copiar las coordenadas |
| `ue_1` a `ue_6`, `aplicar_blueprints.py`, `juego/*.dsl` | Cambiar rutas `/Game/LaSerena` y nombres. Orden de uso en `Migracion/Aguirre_Faro.md` |

`crear_nivel.py`, `terraprinter.py`, `plazas.py`, `arbolado.py`, `cruce.py`, `empalme.py`, `remates.py` y `leer_escena.py` son de una versión anterior y dependen de archivos que no están aquí.

## Archivos pesados
`MyProject/Content` y `MyProject/SourceArt` no están en Git: vienen en los ZIP de GitHub Releases, que genera `herramientas/empaquetar.py`. Si faltan, pide a la persona que los descargue ([tutorial 3](tutoriales/3_Descargar_y_jugar.md)). No los agregues a Git ni uses Git LFS.

## Licencia
CC BY-NC 4.0 con autoría de tremins90. Los trabajos derivados deben conservar el crédito de `AUTORIA.md`.

## Datos técnicos
- Metros. Origen en un punto conocido. **X crece hacia el oeste, Y hacia el norte.** Unreal usa centímetros.
- Python sin dependencias (salvo `duckdb`, opcional, en `datos_reales.py`) y FFmpeg.
- Servidor MCP del editor en `http://127.0.0.1:8000/mcp`. No admite dos llamadas simultáneas. No ejecutes otro script mientras se importa.
- Importa solo las mallas que cambiaron (`FILTRO` en `ue_2_mallas.py`). `ue_1_materiales.py` completo exige el editor recién abierto.
- Después de cambiar Blueprints, recárgalos y busca `[Compiler]` en `MyProject/Saved/Logs/MyProject.log`: pueden parecer correctos y no compilar al reabrir.
- Con el editor en segundo plano Play baja a 3 fps; no midas así.

## Fuentes y privacidad
- Usa OpenStreetMap, Wikimedia Commons, Panoramax, Mapillary, fichas públicas y fotos propias. Anota enlace, autor y licencia. No uses Google Street View como fuente.
- `Fotos_calles/` no se versiona: puede mostrar personas y patentes.
- Claves solo en variables de entorno (`MAPILLARY_TOKEN`), nunca en chat, `.md` ni Git.
- No hagas commit ni push sin que la persona lo pida.
