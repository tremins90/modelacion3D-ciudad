# Prompts para traducir fotos a datos

Traducir una foto es pedirle a la IA que anote lo que ve de forma ordenada, para después construirlo en 3D.

**Cómo se usan**
1. Abre un chat de IA que acepte imágenes y adjunta una foto, o varias del mismo lugar.
2. Copia **primero las reglas comunes** y debajo el prompt que corresponda.
3. Cambia lo que está entre `[corchetes]`.
4. Compara la respuesta con la foto. Si algo está mal, dilo: *"El segundo piso tiene cinco ventanas, no cuatro"*.
5. Guarda la respuesta en `Fichas/` con el nombre de la foto: `23.md`.

| Foto de… | Prompt | Foto de… | Prompt |
|---|---|---|---|
| Un edificio | [1](#1-fachada) | Árboles y jardines | [9](#9-árboles-y-vegetación) |
| Una cuadra | [2](#2-cuadra-completa) | Letreros y murales | [10](#10-letreros-y-murales) |
| Una esquina | [3](#3-esquina) | Colores y texturas | [11](#11-colores-y-materiales) |
| Iglesia, torre o edificio especial | [4](#4-iglesia-torre-o-edificio-especial) | Cerros y escaleras | [12](#12-cerros-escaleras-y-ascensores) |
| Una plaza | [5](#5-plaza-o-parque) | Costanera o puerto | [13](#13-costanera-puerto-o-playa) |
| Estatua o pileta | [6](#6-estatua-pileta-o-monumento) | Autos y transporte | [14](#14-autos-y-transporte) |
| Calle y vereda | [7](#7-calle-y-vereda) | Luz y ambiente | [15](#15-luz-y-ambiente) |
| Bancos y faroles | [8](#8-mobiliario-urbano) | Foto real y modelo | [16](#16-comparar-la-foto-real-con-tu-modelo) |

## Reglas comunes

Pégalas siempre primero.

```text
Vas a traducir fotos a datos para construir el lugar en 3D en Unreal Engine. No sé programar: usa español simple.

Reglas:
- Describe solo lo que se ve. No inventes lo que tapa un árbol, un auto o el borde de la foto.
- Marca cada dato como VISTO, ESTIMADO o NO SE VE.
- Da las medidas en metros. Estímalas con objetos conocidos: puerta 2,1 m; persona 1,7 m; auto 1,5 m de alto; piso de comercio 3,5 a 4,5 m; piso de vivienda 2,6 a 3 m. Di qué objeto usaste.
- Corrige la perspectiva: lo que está más lejos se ve más chico.
- Izquierda y derecha son las de quien mira la foto.
- Da los colores con nombre y código aproximado (#RRGGBB), como se verían con luz normal, sin sombra.
- Ignora personas y patentes. No identifiques a nadie.
- Termina con dos listas: "Lo que no pude ver" y "Qué foto falta y desde dónde tomarla".
```

## 1. Fachada

```text
Traduce esta fachada. Lugar: [Edificio 23, calle Prat 740, Valparaíso].

Entrega:
1. Resumen en tres frases: estilo, época aproximada y qué la hace reconocible.
2. Medidas: ancho, alto total y alto de cada piso, de abajo hacia arriba.
3. Una tabla por piso, de izquierda a derecha: cada puerta, vitrina o ventana con ancho, alto, distancia al suelo del piso, forma (recta, arco, arco rebajado), marco, divisiones del vidrio, reja y balcón.
4. Muro: material, color, zócalo, pilares, franjas y desgaste.
5. Remate: cornisa, balaustrada, alero, techo de teja, frontón o torre.
6. Letreros: texto exacto, posición, tamaño y colores.
7. Los tres detalles que no pueden faltar para que alguien del barrio la reconozca.
8. Al final, un bloque JSON con esta forma, respetando los nombres de los campos y usando solo las opciones indicadas:

{
  "nom": "nombre del edificio",
  "dir": "calle y número",
  "fuente": "nombre del archivo de la foto",
  "pisos": [4.2, 3.1, 3.0],
  "muro": "MuroCrema",
  "marco": "MarcoBlanco",
  "base": "Piedra",
  "paso": 3.5,
  "bajo": "locales",
  "v": [
    {"w": 1.1, "h": 1.5, "z": 0.9, "arco": null, "bal": null, "cada": 1, "reja": false},
    {"w": 1.1, "h": 1.5, "z": 0.9, "arco": "rebajado", "bal": "reja", "cada": 2, "reja": false}
  ],
  "remate": "teja",
  "especial": "texto libre con lo que no cabe en los campos"
}

Significado:
- pisos: alto de cada piso en metros, desde el primero.
- paso: distancia entre los centros de dos ventanas seguidas.
- v: un elemento por cada piso sobre el primero, con el tipo de ventana: w ancho, h alto, z altura desde el suelo del piso, cada = 2 si solo una de cada dos lleva balcón.
- muro: MuroBlanco, MuroCrema, MuroAdobe, MuroOcre, MuroAmarillo, MuroTerracota, MuroRosado, MuroCeleste, MuroMenta o MuroGris.
- marco: MarcoBlanco, MarcoPiedra, Almagre (rojo colonial), MaderaBarniz o un color de muro.
- base: Piedra o null.
- bajo: locales, arcos, rejas, grandes, casona, villa, arcada o nada.
- arco: null, "punto" o "rebajado". bal (balcón): null, "reja" o "balaustre".
- remate: pretil, cornisa, alero, balaustrada, teja o madera.
- Si el remate es madera, agrega dos campos: "madera", con "Madera" (oscura) o "MaderaBarniz" (clara), y "techo", con "Zinc", "ZincOxido" o "ZincRojo".
Si nada calza, elige lo más cercano y explícalo en "especial".
```

## 2. Cuadra completa

```text
Traduce esta cuadra. Lugar: [calle Serrano entre Plaza Sotomayor y Clave, vereda norte, Valparaíso]. La foto mira hacia [el oeste].

Entrega una tabla con los edificios en orden, de izquierda a derecha: ancho aproximado, pisos, alto, color del muro y marcos, uso del primer piso, remate y letrero.
Luego: ancho de calzada y veredas, sitios vacíos o estacionamientos, árboles y postes con la distancia entre ellos, y cables aéreos.
Di qué edificios necesitan una foto propia porque son los más reconocibles.
```

## 3. Esquina

```text
Traduce esta esquina. Lugar: [Prat con Cochrane, Valparaíso]. A la izquierda se ve la calle [nombre] y a la derecha [nombre].

Entrega: forma de la esquina (recta, ochavada o curva) y ancho del chaflán; qué hay en la esquina misma, piso por piso (puerta, balcón, torreón, cúpula, reloj); qué elementos continúan igual por ambas calles y cuáles cambian; y cuántas ventanas se ven por cada lado.
```

## 4. Iglesia, torre o edificio especial

```text
Traduce este edificio especial a piezas simples que se puedan construir en 3D. Lugar: [nombre]. Altura conocida: [número o "no la sé"].

Entrega:
1. Su forma general en una frase.
2. Una lista de piezas, de abajo hacia arriba: caja, cilindro, prisma de N lados, cono, cúpula, techo a dos aguas o arco. Para cada una: ancho, fondo, alto, altura a la que empieza, distancia al centro de la fachada, color y material.
3. Proporciones: cuántas veces cabe el ancho en el alto y qué parte ocupa la torre.
4. Puertas, ventanas, columnas, relojes, cruces y campanas: cantidad, forma y posición.
5. Qué lados no se ven y habría que fotografiar.
```

## 5. Plaza o parque

```text
Traduce esta plaza. Lugar: [Plaza Sotomayor, Valparaíso]. Foto tomada desde [el sur] mirando al [norte].

Entrega: forma y medidas aproximadas; pavimentos con color, tamaño de baldosa y dibujo; prados y jardineras; senderos; elemento central; y una lista de bancos, faroles, basureros, bolardos, árboles y astas, con cantidad y separación.
Agrega un croquis con letras visto desde arriba, con el norte hacia arriba, y di qué edificios la rodean por cada lado.
Separa lo que está en la foto de lo que supones por simetría.
```

## 6. Estatua, pileta o monumento

```text
Traduce este monumento. Lugar: [nombre y plaza].

Entrega: pedestal por niveles (forma, ancho, fondo, alto, material); figura (postura, brazos, ropa, objetos, hacia dónde mira, altura); placas con su texto legible; agua, chorros y borde si es una pileta; rejas, cadenas o jardín alrededor; y pátina o desgaste.
Si hay varias figuras, describe cada una y su posición alrededor del centro, como en un reloj.
```

## 7. Calle y vereda

```text
Traduce el suelo de esta calle. Lugar: [nombre]. 

Entrega: ancho de calzada y de cada vereda; número de pistas y sentido del tránsito si se ve; pavimento (asfalto, adoquín, hormigón, baldosa) con color, tamaño y estado; solera, rebajes, líneas, pasos de cebra, tapas y rejillas; pendiente aproximada; bolardos, semáforos y señales con su posición; estacionamientos y rieles.
```

## 8. Mobiliario urbano

```text
Traduce cada objeto de esta foto para modelarlo una vez y repetirlo: bancos, faroles, basureros, bolardos, paraderos, quioscos, jardineras, semáforos o postes.

Por cada objeto distinto: nombre, alto, ancho y fondo; piezas simples que lo forman, de abajo hacia arriba; material y color; color de la luz si es un farol; cantidad visible, separación y orientación respecto de la calle.
```

## 9. Árboles y vegetación

```text
Traduce la vegetación. Lugar: [nombre], época del año: [mes].

Por cada tipo: especie probable y qué tan seguro estás; alto total, alto del tronco despejado y ancho de la copa; forma de la copa; densidad; colores de hojas, flores y tronco; cantidad y separación. Incluye enredaderas, setos, pasto (verde, seco o con tierra) y maceteros.
```

## 10. Letreros y murales

```text
Traduce los letreros y murales visibles.

Letreros: texto exacto, posición, ancho y alto, color de fondo y letras, tipo de letra (con o sin remates), iluminado o no. No adivines textos ilegibles.
Murales: tamaño, colores principales con su código, zonas de color y tema general. No lo copies en detalle: puede tener derechos de autor. Si se ve la firma, anótala.
```

## 11. Colores y materiales

```text
Haz la paleta de este lugar para crear materiales en Unreal.

Entrega una tabla con los 8 a 12 materiales principales: nombre, color base (#RRGGBB) corregido como si no hubiera sombra ni sol amarillo, rugosidad de 0 (espejo) a 1 (mate), si es metálico, tamaño del dibujo en metros, desgaste (manchas, grietas, óxido) y dónde se usa.
Para cada uno sugiere palabras en inglés para buscar una textura libre en polyhaven.com o ambientcg.com.
```

## 12. Cerros, escaleras y ascensores

Para ciudades con pendiente, como Valparaíso.

```text
Traduce este cerro. Lugar: [Cerro Alegre, Valparaíso, desde Plaza Aníbal Pinto]. La foto mira hacia [arriba / abajo].

Entrega: pendiente aproximada y cómo la calculaste; niveles o terrazas y qué hay en cada uno; muros de contención con alto y material; escaleras con número visible de peldaños, ancho, descansos, barandas y colores; casas apoyadas en la pendiente (pisos por delante y por detrás, pilotes, revestimiento como calamina, madera o estuco); y miradores.
Si hay un ascensor o funicular: estación inferior y superior, largo e inclinación de los rieles, cantidad de vías, y forma, tamaño y color de los carros.
```

## 13. Costanera, puerto o playa

```text
Traduce este borde costero. Lugar: [Muelle Prat, Valparaíso].

Entrega: tipo de borde (playa, roca, muro, muelle) y su altura sobre el agua; ancho del paseo, pavimento y barandas; arena o rocas con color y tamaño; color, oleaje y espuma del agua; grúas, contenedores, botes o barcos con tamaño, color y distancia; y qué se ve en el horizonte.
```

## 14. Autos y transporte

```text
Traduce los vehículos típicos de esta calle, sin marcas ni patentes: tipo (sedán, hatchback, SUV, camioneta, colectivo, micro, trolebús, moto), colores más repetidos, proporción aproximada de cada tipo, cómo están estacionados y separación. Para micros y trolebuses: largo, colores por franja, puertas y ventanas.
```

## 15. Luz y ambiente

```text
Traduce la luz de esta foto para copiarla en Unreal: hora probable, altura del sol y lado desde donde ilumina, dureza de las sombras, temperatura de color, tipo y cantidad de nubes, bruma o neblina y a qué distancia se nota, contraste y saturación. Propón valores iniciales para sol, cielo, niebla y exposición, y dime qué se ve distinto entre invierno y verano si puedes deducirlo del lugar.
```

## 16. Comparar la foto real con tu modelo

Adjunta dos imágenes tomadas desde el mismo punto: primero la foto real y después la captura de Unreal.

```text
La primera imagen es el lugar real y la segunda es mi modelo 3D.

Haz una lista de diferencias ordenada por cuánto afecta al parecido: primero forma y proporciones, después cantidad de pisos y ventanas, luego colores y al final detalles.
Para cada una di: qué se ve en la real, qué se ve en el modelo y qué cambiar, con medida o color.
No critiques lo que no se puede comparar por el ángulo. Termina con los tres cambios que más mejorarían el parecido.
```
