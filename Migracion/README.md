# La Serena · Unreal 5.9
Abre MyProject/MyProject.uproject y el mapa /Game/LaSerena/Mapas/LS_Centro. Pulsa Play en el punto de inicio predeterminado y haz clic en la vista. Usa WASD, ratón y espacio para desplazarte, girar y saltar. Esc sale de Play. El GameMode del nivel usa el personaje de tercera persona de Unreal 5.9.

## Avenida Francisco de Aguirre hasta el Faro

Mapa /Game/LaSerena/Mapas/LS_Aguirre_Faro: paseo a pie hasta el Faro Monumental, con modo zombis opcional (tecla Z). [Controles, regeneración, fuentes y límites](Aguirre_Faro.md).

## Cruce de Balmaceda

[Fotografías de referencia y capturas en Play](Referencias_Balmaceda.md). Busca LaSerena/Balmaceda en el Outliner. La escena y los recursos están guardados en Content. El nivel ya incluye las esquinas, el personaje y las colisiones. Los scripts de la base no recrean por sí solos el cruce ni el personaje.

![Balmaceda jugable](Balmaceda.png)

En la raíz del proyecto original, los scripts de Unreal/Migracion/empalme.py, cruce.py y remates.py generan las piezas del cruce en SourceArt/Balmaceda. Requieren Detalle.obj, la escena de Unity guardada en YAML y las texturas originales. Para una instalación nueva se necesitan también las carpetas Characters, Input y ThirdPerson/Blueprints de la plantilla de Epic. Los GLB son fuentes de edición. Regenerarlos no actualiza automáticamente los actores del nivel.

![Vista del bandejón](LS_Aguirre.png)
![Centro](LS_Panoramica.png)

## Base
El origen está junto a Balmaceda y Francisco de Aguirre. X positivo al oeste, Y al norte y Z arriba, en centímetros. Las cotas del terreno son planas. Se usó Detalle.obj de Assets/LaSerena/Referencias, derivado de la maqueta del usuario. Se conserva el archivo Hedges_Trees como referencia en Capas. En el nivel lo sustituyen tres grupos de instancias para troncos y dos tonos de hojas. Se omiten los setos originales. El bandejón se aproxima a partir de cortes de Roads. Fachadas y alturas aún son las del modelo base.

## Reproducción en otra copia vacía
1. Desde la raíz de LaSerena ejecuta python Unreal/Migracion/terraprinter.py y después python Unreal/Migracion/arbolado.py con Python 3. Estos comandos regeneran los GLB y arbolado.json en MyProject/SourceArt/TerraPrinter.
2. En una copia vacía con Python de Unreal activo, mantén SourceArt y ejecuta crear_nivel.py desde el editor. El ensamblador se niega a reemplazar LS_Centro. Es una consolidación de las operaciones MCP y no se ha ejecutado completo en una segunda copia.
3. Para editar el nivel existente trabaja directamente con las capas de Content/LaSerena y conserva los .uasset y el .umap juntos. No hace falta ejecutar los scripts para abrirlo.

Made with [TerraPrinter](https://terraprinter.com/license/). Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL). Elevación de Copernicus DEM GLO-30 (© DLR e.V. & Airbus) y Mapzen Terrain Tiles.
