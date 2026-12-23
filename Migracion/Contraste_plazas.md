# Balmaceda con Francisco de Aguirre

Abrir /Game/LaSerena/Mapas/LS_Balmaceda_Plazas en Unreal y pulsar Play. Usar WASD y el ratón. El inicio está sobre el bandejón, mirando al oriente. Para ver el jardín, girar hacia el sur y buscar el quiosco frente al cuartel. LS_Centro sigue como mapa original.

## Qué se usó

Se contrastaron las dos capturas de Street View de enero de 2025 compartidas en el chat con [el plano](../imagenes/gemini-svg.svg) y [el informe](../imagenes/informe_gemini.txt). Las diez fotos que cita el informe no llegaron como archivos individuales. El [inventario](../imagenes/inventario_gemini.json) y las [dimensiones](../imagenes/dimensiones_gemini.csv) son datos de referencia extraídos del texto, sin verificación topográfica. El generador [plazas.py](plazas.py) usa medidas adaptadas manualmente. Regenera los GLB en MyProject/SourceArt/Plazas. La importación, las cámaras, el follaje y los rótulos se guardaron por separado en Unreal.

## Comparación

| Vista en Unreal | Resultado y límites |
|---|---|
| [Planta](Comparativa/Planta.png) | Poniente arriba y norte a la derecha. Se ensancha el lado poniente hasta unos 30 m con isla de 15 m. El lado oriente conserva la isla estrecha y la curvatura previa. La vía unificada de 13 m del informe queda pendiente de confirmar. Balmaceda conserva dos pistas en una calzada de 7 m. |
| [Vista sur](Comparativa/Bomberos.png) | El cuartel queda a la izquierda y la casona se retranqueó a la derecha. Se conservaron el cuartel y el mural. Las alturas de los dos torreones siguen sin verificar. |
| [Jardín SO](Comparativa/Jardin.png) | JARD_01 ocupa unos 14 × 8 m. QUI_02 queda separado de la fachada. Se añadieron tierra expuesta, gabinete y farol curvo. La baranda cubre solo un costado. La silueta del árbol estrecho aproxima la conífera. |
| [Plazoleta NO](Comparativa/Plazoleta.png) | Galería de dos plantas con arcos, balcón y cumbrera a unos 11,6 m. El espacio libre cambia según la fachada. El quiosco, la señal, la posición de los árboles y la arquitectura de este lado proceden principalmente del informe. Requieren una vista real en sentido contrario. |
| [Bandejón](Comparativa/Bandejon.png) | Cabecera redondeada, bandas de baldosa, gabinete y postes. El desgaste y los materiales son aproximaciones visuales. No se calibró el color ni se reprodujeron todos los rótulos. |

## Pruebas

Se recargó la variante y se confirmaron ocho mallas de la carpeta Plazas. En Play se probó el paso entre el gabinete y el poste hasta bajar a la calzada y, en una segunda prueba, unos nueve metros desde la vereda hacia el [jardín](Comparativa/Peaton.png). En ambos casos el personaje terminó apoyado en el suelo. Las pruebas son locales y no cubren las demás cuadras.
