# Modelación 3D de una ciudad: La Serena, Chile

![Balmaceda esquina Prat, La Serena, en Unreal Engine](Migracion/Recorrido_Cuadras/05_Mutual_de_la_Armada.jpg)

Una ciudad real que se puede recorrer a pie o en moto en Unreal Engine 5.9. Se hizo con mapas abiertos, fotografías de referencia y herramientas de inteligencia artificial. Para hacer la tuya **no es obligatorio pagar**: hay un tutorial con opciones gratis.

Este repositorio trae dos cosas:

1. **La Serena completa**, para abrirla, recorrerla y mirar cómo está hecha.
2. **Los pasos y los prompts** para que recrees tu propia ciudad, aunque nunca hayas programado. El ejemplo de los tutoriales es Valparaíso.

> Un *prompt* es el mensaje que le escribes a la IA para pedirle algo. Aquí vienen listos para copiar y pegar.

## Descargar

**[⬇ Descargar la ciudad lista para abrir](https://github.com/tremins90/modelacion3D-ciudad/releases/latest)** (archivo `modelacion3D-ciudad_completo.zip`). Necesitas Unreal Engine 5.9; el [tutorial 3](tutoriales/3_Descargar_y_jugar.md) explica cómo abrirla.

El botón verde *Code* de GitHub baja solo los programas y las guías, sin la ciudad.

## Empieza aquí

| Quiero… | Lee |
|---|---|
| Saber si mi computador sirve | [1. Qué necesitas](tutoriales/1_Que_necesitas.md) |
| Instalar todo | [2. Instalar los programas y la IA](tutoriales/2_Instalar.md) |
| Recorrer La Serena | [3. Descargar y jugar](tutoriales/3_Descargar_y_jugar.md) |
| Que la IA trabaje dentro de Unreal | [4. Conectar la IA con Unreal](tutoriales/4_Conectar_la_IA.md) |
| Sacar y guardar las fotos | [5. Las fotos](tutoriales/5_Fotos.md) |
| **Crear mi ciudad** | [6. Crear tu ciudad paso a paso](tutoriales/6_Crear_tu_ciudad.md) |
| **Hacerlo sin pagar una IA** | [8. Hacerlo gratis](tutoriales/8_Hacerlo_gratis.md) |
| Arreglar algo que falla | [7. Problemas frecuentes](tutoriales/7_Problemas_frecuentes.md) |

Prompts para copiar:
- [Traducir fotos a datos de construcción](prompts/Traducir_fotos.md): fachadas, plazas, iglesias, estatuas, calles, árboles, cerros y más.
- [Construir la ciudad](prompts/Construir_la_ciudad.md): los pedidos a la IA, en orden.

## Cómo funciona

```
Mapa abierto  ──► calles, plantas de edificios y relieve ──┐
                                                           ├──► programas que ──► Unreal ──► recorrer
Tus fotos ──► prompt ──► ficha con pisos, colores, etc. ───┘    dibujan en 3D
```

Las fotos **no** se convierten solas en 3D. La IA las mira y anota lo que ve: tres pisos, muro crema, balcón rojo en la esquina. Con esa ficha escribe el programa que dibuja el edificio.

## Qué puedes esperar

- Los programas de este repositorio están hechos para La Serena. No hay un botón que genere otra ciudad: la IA los usa de modelo y los adapta contigo, por partes.
- Es un trabajo de varias sesiones. Conviene empezar con una plaza y sus cuadras.
- Lo que no tenga foto quedará inventado. Pide siempre a la IA que lo diga.

## Contenido

| Carpeta | Qué hay |
|---|---|
| `MyProject/` | Proyecto de Unreal. Sus mapas y modelos vienen en el ZIP de descarga, no aquí |
| `Migracion/` | Programas en Python que generan la ciudad, y su [documentación técnica](Migracion/Aguirre_Faro.md) |
| `Fotos_calles/` | Donde van tus fotos. Su contenido no se sube a internet |
| `tutoriales/` y `prompts/` | Guías y textos para copiar |
| `herramientas/` | Programa que prepara los ZIP sin rutas personales |
| `AGENTS.md` | Instrucciones que la IA lee sola al abrir la carpeta |

## Autoría y licencia

Creado por [tremins90](https://github.com/tremins90). Es un proyecto gratuito y sin fines de lucro.

Puedes usarlo, modificarlo y crear tu ciudad con él, siempre que **nombres al autor original y no lo uses con fines comerciales** ([CC BY-NC 4.0](LICENSE)). En [AUTORIA.md](AUTORIA.md) está el texto de crédito para copiar y el material que tiene otra licencia, como los datos de OpenStreetMap y el contenido de Epic Games.
