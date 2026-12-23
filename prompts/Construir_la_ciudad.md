# Prompts para construir la ciudad

Son para una IA que trabaje con tus archivos, abierta en la carpeta principal del repositorio y con Unreal conectado ([tutorial 4](../tutoriales/4_Conectar_la_IA.md)). Se escribieron para **Claude Code**; con una [IA gratis](../tutoriales/8_Hacerlo_gratis.md) divide cada uno en pedidos más chicos o usa los [prompts cortos](../tutoriales/8_Hacerlo_gratis.md#prompts-cortos). Úsalos en orden, uno a la vez, y cambia lo que está entre `[corchetes]`.

Cada uno termina pidiendo una prueba. No sigas al siguiente hasta verla.

## 0. Presentación

Una vez, al comenzar.

```text
Quiero recrear [Valparaíso, Chile] en 3D en Unreal usando este repositorio como modelo. No sé programar: explícame en palabras simples y avísame antes de borrar o reemplazar algo.

Lee AGENTS.md y tutoriales/6_Crear_tu_ciudad.md. La Serena es solo el ejemplo: no la modifiques. Todo lo mío va en Ciudades/[Valparaiso]/ y, dentro de Unreal, en /Game/[Valparaiso]/.

Lleva un archivo Ciudades/[Valparaiso]/AVANCE.md con lo hecho, lo que falta y lo que es supuesto. Todavía no construyas nada: dime qué entendiste, qué se puede reutilizar y qué te falta saber.
```

## 1. Mapa real

```text
Descarga los datos abiertos de mi zona: calles, edificios, plazas, árboles, línea de costa y relieve. Centro: [-33.0387, -71.6291]. Radio: [300] metros.

Toma como modelo Migracion/datos_reales.py, pero cambia el centro y la caja y quita lo que es propio de La Serena, como la zona aplanada de la playa. Si el servidor de mapas está ocupado, espera y reintenta sin insistir.

[Mi ciudad tiene cerros: usa una malla de relieve más fina y no la suavices de más.]

Al terminar: dibuja un plano visto desde arriba, dime cuántos edificios hay, cuántos traen número de pisos, el punto más bajo y el más alto, y qué falta en el mapa.
```

## 2. Plano numerado

```text
Haz un plano de mi zona con un número por edificio, como Migracion/cuadras.py en La Serena. Los números no deben cambiar si vuelves a ejecutarlo.

Haz también una lista por calle: número, nombre o dirección si existe, y si ya hay foto en Fotos_calles. Marca los 15 edificios más reconocibles, para fotografiarlos primero. Dime cómo abrir el plano.
```

## 3. Fotos a fichas

```text
Lee prompts/Traducir_fotos.md. Mira cada foto de Fotos_calles, usa el prompt que corresponda junto con las reglas comunes y guarda una ficha por edificio o lugar en Ciudades/[Valparaiso]/Fichas/.

Si dos fotos son del mismo edificio, júntalas en una ficha. No completes con imaginación lo que no se ve. Al terminar muéstrame tres fichas de ejemplo, las fotos que no sirvieron y las que faltan.
```

Si no puedes ir al lugar:

```text
Busca referencias de [lista de edificios] en fuentes que permitan usarlas: Wikimedia Commons, Panoramax, fichas municipales o de Monumentos Nacionales. No uses Google Street View. Úsalas solo para mirar, no como textura. Guarda en Ciudades/[Valparaiso]/Referencias.md el enlace, autor y licencia de cada una.
```

## 4. Ciudad base

```text
Construye la base en un mapa nuevo de Unreal: terreno con su relieve, calles, veredas, agua y edificios simples con su planta y altura reales. Sin adornos todavía.

Reutiliza las herramientas de Migracion (malla.py, objetos.py y los ue_*.py) desde copias en mi carpeta. Que los edificios no floten, que las calles sigan la pendiente y que haya colisiones.

Prueba: camina con el personaje por tres calles y dime si se cae o se traba. Muéstrame una foto desde arriba y tres a la altura de una persona.
```

## 5. Fachadas por cuadra

Repítelo con cada cuadra.

```text
Construye las fachadas de [calle Prat entre Plaza Sotomayor y Urriola] con sus fichas. Toma como modelo Migracion/fachadas.py: un catálogo con los datos de cada edificio y piezas especiales para lo que lo hace único.

Los edificios sin ficha quedan sencillos y marcados como supuestos. Al terminar, saca una foto de cada fachada desde el mismo ángulo que la foto real, compáralas con el prompt 16 de Traducir_fotos.md y corrige las tres diferencias mayores antes de mostrármelas.
```

## 6. Plaza y monumentos

```text
Construye [Plaza Sotomayor y el Monumento a los Héroes de Iquique] con sus fichas: pavimento, jardines, monumento, astas, faroles y bancos en su lugar. Toma como modelo Migracion/plaza_armas.py y esculturas.py.

Muéstrame una foto desde cada lado de la plaza, junto a la real.
```

## 7. Calles, árboles y detalles

```text
Agrega lo que hace reconocible a mi ciudad: [faroles, cables, trolebuses, escaleras pintadas, ascensores, perros durmiendo]. Usa las fichas y repite los objetos con instancias para que no se ponga lento.

Nada debe tapar puertas ni cortar el paso. Prueba caminando y muéstrame cuatro fotos.
```

## 8. Personaje, moto y vida

```text
Agrega a mi mapa el personaje, la moto, los autos y los peatones que ya existen en La Serena, sin modificar los originales. Los autos deben ir por el lado y sentido correctos de cada calle.

[Quiero / No quiero] el modo zombis, y solo debe empezar al pulsar Z.

Prueba con Play: caminar, subir a la moto, recorrer [dos] cuadras y bajarse. Dime qué probaste de verdad y qué no.
```

## 9. Luz, realismo y velocidad

```text
Mejora la luz y los materiales para que se parezca a esta foto: [archivo]. Usa el prompt 15 de Traducir_fotos.md.

Después mide los cuadros por segundo en tres lugares, a pie y en moto. Si baja de [45], optimiza sin que se note y vuelve a medir. Muéstrame antes y después desde el mismo punto.
```

## 10. Guardar y compartir

```text
Prepara mi ciudad para guardarla en mi propio repositorio de GitHub, privado, con nombre [mi-ciudad-3d]. En el repositorio van los programas y las fichas. Lo pesado va en un ZIP en Releases, hecho con herramientas/empaquetar.py adaptado a mi ciudad.

Conserva el crédito al autor original que pide AUTORIA.md. Antes de subir, revisa que no haya contraseñas, rutas de mi computador, fotos con personas, patentes ni material que no se pueda publicar, y dime qué encontraste. Muéstrame la lista y espera mi confirmación.
```

## Prompts de rescate

| Situación | Escribe |
|---|---|
| Se rompió algo | *"Antes funcionaba [qué]. Encuentra qué cambió, explícamelo y repáralo sin tocar lo demás."* |
| No se parece | *"Compara esta foto con tu modelo usando el prompt 16 y corrige solo las tres diferencias mayores."* |
| Moví algo sin querer | *"Compara el mapa con los datos originales y devuelve a su lugar solo lo que se movió."* |
| No entiendo | *"Explícamelo como si nunca hubiera usado un computador para esto."* |
| Voy a parar | *"Guarda todo y actualiza AVANCE.md para poder seguir otro día."* |
