# Avenida Francisco de Aguirre hasta el Faro Monumental

Abre `MyProject/MyProject.uproject`, el mapa `/Game/LaSerena/Mapas/LS_Aguirre_Faro` y pulsa Play. El mapa es una copia ampliada de `LS_Balmaceda_Plazas`; los mapas anteriores no se modificaron y `LS_Centro` sigue siendo el predeterminado.

![De la Plaza de Armas al Faro](Recorrido_Plaza/00_Panorama.jpg)

Las 48 fotos actuales, en 1920×1080, están en [`Recorrido_Plaza/`](Recorrido_Plaza/): 01 a 22 son del casco histórico y 23 a 48 van de Balmaceda al Faro. [`Recorrido/`](Recorrido/) guarda las 26 fotos de la versión anterior, con otra luz.

[`Recorrido_Cuadras/`](Recorrido_Cuadras/) tiene 16 fotos de las cuadras de la plaza rehechas con sus fachadas reales; en esos puntos reemplazan a las de `Recorrido_Plaza/`.

![Mutual de la Armada, Balmaceda esquina Prat](Recorrido_Cuadras/05_Mutual_de_la_Armada.jpg)

![Moto frente a la Catedral](Recorrido_Plaza/21_Moto_en_la_Catedral.jpg)
![Modo zombis, versión anterior de la ciudad](Aguirre_Faro_zombis.jpg)

## Casco histórico: de la avenida a la Plaza de Armas
Desde el cruce se sube al norte por Balmaceda, Los Carrera o Matta. Las plantas y posiciones son las de OpenStreetMap; las fachadas se modelaron a mano en `plaza_armas.py` mirando [estas fotografías](Referencias_centro.md).

| Lugar | Qué se recreó |
|---|---|
| Catedral | Piedra sillar, pilastras, puerta en arco, frontón y torre central con reloj, campanario ochavado y cúpula |
| Plaza de Armas | Senderos y prados, pileta de las Cuatro Estaciones, odeón, faroles, escaños, bolardos y árboles en las posiciones de OSM |
| Corte de Apelaciones | Blanca, con portada, balcones cajón, balaustradas y pináculos en rojo almagre |
| Arzobispado | Remate mixtilíneo con cruz, portada, balcón y ventanas en arco |
| Municipalidad | Balcones y portada; hay pocas fotos libres de su fachada, es la menos fiel |
| Intendencia | Portal de arcos de piedra, tres pisos con teja y alas terracota con balaustrada |
| Casa González Videla (museo) | Neoclásica blanca de dos pisos, ventanas triples con balcones de fierro y muro de arcos |
| Teatro Centenario | Frontis terracota con remate curvo, seis arcos y marquesina |
| Santo Domingo, San Francisco y La Merced | Torre ochavada de columnas, torre de dos cuerpos con doble nave, y torre con aguja |
| Monumento a González Videla | Pedestal de granito con placas, figura de bronce con el brazo en alto, dos astas, galería de arcos al fondo y reja verde |
| Plaza San Francisco, Plazuela Santo Domingo, Plaza del Periodista y explanada de la Intendencia | Pavimento, verdes, fuente, galería de arcos con azulejos y buganvilias, y mobiliario |

### Fachadas por cuadra
`fachadas.py` es un catálogo de 39 edificios: pisos y alturas, color, planta baja, ventanas, balcones, remate y portada de cada uno. Veinte salen de las fichas municipales de conservación histórica, que traen dirección, altura, descripción y fotos; otros, de Wikimedia Commons. Los marcados `OSM` tienen planta real y aspecto supuesto. Para corregir uno basta cambiar sus datos y regenerar.

`python cuadras.py` numera las fachadas en `Cuadras_plaza.svg`, informa en `Cuadras_plaza.md` cuáles tienen referencia y cuáles no, y asigna las fotos que pongas en `Unreal/Fotos_calles/` por GPS y rumbo, o por el número con que empiece el nombre. No convierte fotos en modelos: dice qué foto corresponde a qué edificio para después cargar sus datos en el catálogo. Con `--buscar` consulta Wikimedia Commons y Panoramax, y también Mapillary si existe la variable de entorno `MAPILLARY_TOKEN`.

Cordovez y Prat al poniente de Los Carrera, y Balmaceda desde Cordovez hasta poco después de Prat, son paseos de baldosa roja sin autos, con peatones. Por Los Carrera, De la Barra y Matta circula tránsito en el sentido real de cada calle.

Si algo de la ciudad se mueve por accidente, ejecuta `ue_6_reparar.py` en el Python del editor: compara cada pieza con su posición original, devuelve a su sitio las desplazadas y dice cuáles eran. No toca lo demás ni guarda el mapa.

## Controles
| Acción | Teclado y ratón | Mando |
|---|---|---|
| Caminar y mirar | WASD y ratón | Sticks |
| Correr / saltar | Shift / Espacio | |
| **Subir o bajar de la moto** | **F** | Botón superior |
| Acelerar / frenar y retroceder | W / S | Gatillo derecho / izquierdo |
| Doblar | A / D | Stick izquierdo |
| **Activar o detener los zombis** | **Z** | Cruceta arriba |
| Disparar / apuntar | Clic izquierdo / derecho | Gatillo derecho / izquierdo |
| Recargar | R | |
| Sacar o guardar el rifle | H | |

La moto parte estacionada junto al inicio. Si quedó lejos, F la trae hasta el jugador. Llega a unos 94 km/h, no se dispara mientras se conduce y sirve para atropellar zombis. Para bajarse hay que ir a menos de 18 km/h.

Sin pulsar Z no aparece ningún zombi. Al detener el modo, los que quedan caen y el recorrido sigue. Tres impactos en el cuerpo o uno en la cabeza derriban a un zombi. Al quedar sin vida, el personaje revive en modo paseo.

## Qué es real y qué es interpretación
- **De OpenStreetMap:** calles, línea férrea, plantas y pisos de los edificios dibujados, parques, canchas, estacionamientos, línea de costa, explanada del Faro, posiciones de esculturas y nombres de locales en los letreros.
- **De Google Open Buildings:** planta, posición y orientación de los edificios que OSM no dibuja. Son detecciones por satélite y pueden traer errores.
- **De Terrain Tiles:** relieve suavizado. La avenida baja unos 24 m entre Balmaceda y el Faro. El cruce de Balmaceda se conserva plano, tal como estaba.
- **A partir de fotografías:** forma y colores del Faro, y aspecto general de la avenida.
- **Interpretativo:** alturas sin dato, colores, ventanas, techos, rejas y muros de cada casa, qué fachada lleva cada letrero, las cinco esculturas, la especie de los árboles de la plaza, mobiliario y terrazas del centro, alturas de las iglesias (estimadas por proporción en las fotos), proporciones y número exacto de ventanas de las fachadas del catálogo, postes, autos, peatones, y especie y posición de casi toda la vegetación.

## Regenerar
Requiere Python 3 y ffmpeg. Los `ue_*.py` se ejecutan en el Python del editor, y `aplicar_blueprints.py` fuera de él, con el editor y su servidor MCP abiertos.

0. Opcional: `datos_reales.py <carpeta>` vuelve a descargar los datos y rehace `ciudad.json`.
1. `aguirre_faro.py` (usa `ciudad.py`, `fachadas.py`, `plaza_armas.py`, `vehiculos.py`, `faro.py`, `objetos.py` y `malla.py`), `esculturas.py`, `normales.py`, `recursos_cc0.py`, `personajes.py`, `sonidos.py`: crean los archivos en `MyProject/SourceArt`.
2. `ue_1_materiales.py`, `ue_2_mallas.py`, `ue_2b_polyhaven.py`, `ue_4_personajes.py`, `ue_4b_sonidos.py`.
3. `ue_5_juego.py`, `ue_4c_pose_moto.py` (postura de conducción) y después `aplicar_blueprints.py` (escribe `juego/*.dsl` y compila, pero no guarda: usa Guardar todo en el editor).
4. `ue_3_nivel.py`: arma el mapa. Rehace la carpeta `LaSerena/Faro` del Outliner, el follaje, los límites y las cámaras; los cambios manuales en esos actores se pierden.

`FILTRO` en `ue_2_mallas.py` y `ue_4_personajes.py` limita la importación a algunos nombres. `ue_1_materiales.py` se ejecuta entero: crea muchos recursos y conviene hacerlo con el editor recién abierto, porque tras varias horas de sesión llegó a cerrarlo (límite de descriptores de D3D12). La secuencia completa no se ha probado desde cero en otra copia. `personajes.py` parte de los maniquíes de Epic exportados a `SourceArt/Personajes`.

## Rendimiento
`BP_LS_Modo` baja resolución interna, Lumen, reflejos y sombras durante Play y los restaura al salir. Medido el 22-12-2026 en Play dentro del editor, con una RTX 4060 portátil: 59 fps a pie en la avenida, 53 en moto por la avenida, 58 junto al Faro, entre 51 y 59 en la Plaza de Armas y entre 55 y 59 con tres zombis. Con las fachadas nuevas: 52 a pie en Balmaceda y 47 de mediana en moto de la avenida a la plaza. Usa cerca de 7 GB de memoria de video. Con el editor en segundo plano Unreal limita a 3 fps.

## Publicación
El repositorio lleva los programas y las guías. `MyProject/Content` y `SourceArt` van en dos ZIP en GitHub Releases, creados con `python herramientas/empaquetar.py`, que además borra de la copia las rutas del computador.

## Créditos
- Datos del mapa © [colaboradores de OpenStreetMap](https://www.openstreetmap.org/copyright) (ODbL).
- Plantas de edificios: [Google Open Buildings](https://sites.research.google/gr/open-buildings/) (CC BY 4.0), obtenidas de [Overture Maps](https://overturemaps.org/).
- Relieve: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/), de Mapzen y sus fuentes.
- Texturas y busto de [Poly Haven](https://polyhaven.com/license) (CC0).
- Maniquíes, animaciones, rifle y sonido de disparo: plantillas de Epic Games, sujetas a la licencia de Unreal Engine.
- Fotografías de Wikimedia Commons (autores del centro en [Referencias_centro.md](Referencias_centro.md)) y capturas de Street View: solo referencia visual, no se incluyen.
- Los demás sonidos se sintetizan en `sonidos.py`.
