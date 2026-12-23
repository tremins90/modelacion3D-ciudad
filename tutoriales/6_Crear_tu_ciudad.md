# 6. Crear tu ciudad paso a paso

El ejemplo es **Valparaíso**. Cambia el nombre y los lugares por los tuyos.

Antes de empezar: tutoriales [2](2_Instalar.md), [3](3_Descargar_y_jugar.md) y [4](4_Conectar_la_IA.md) terminados, y La Serena abierta en Unreal.

> **Estado de esta guía:** el método es el que se usó en La Serena. Aún no se ha completado otra ciudad con él, así que espera ajustes. Si algo no calza, cuéntaselo a la IA con tus palabras.

> **¿Usas una IA gratis?** El camino es el mismo, en pasos más chicos: un edificio por pedido y los [prompts cortos](8_Hacerlo_gratis.md#prompts-cortos).

## Reglas que ahorran problemas

1. **Empieza chico:** una plaza y sus cuadras, unos 300 metros. Después creces.
2. **Un pedido a la vez.** Revisa el resultado antes de seguir.
3. **Pide fotos, no explicaciones:** *"Saca una foto a la altura de una persona y muéstramela"*.
4. **Guarda copias** cuando algo quede bien (paso 9).
5. **Pregunta qué es inventado.** La IA debe separar lo real de lo supuesto.

## Paso 1. Elige el lugar

Busca tu plaza o esquina en [OpenStreetMap](https://www.openstreetmap.org/). Haz clic derecho sobre el centro, elige **Mostrar dirección** y copia los dos números: son la latitud y la longitud. Mira también si aparecen dibujados los edificios; si hay pocos, dilo en el prompt.

Para Valparaíso, Plaza Sotomayor: `-33.0387, -71.6291`.

## Paso 2. Baja el mapa real

Desde aquí, cada paso tiene su prompt en [Construir la ciudad](../prompts/Construir_la_ciudad.md). Copia el **prompt 1**, cambia lo que está entre corchetes y envíalo.

**Debes ver:** un plano de tu zona, con calles y edificios en su lugar. Compáralo con el mapa.

## Paso 3. Numera los edificios

**Prompt 2.** La IA hace un plano con un número por edificio y una lista de los que faltan por fotografiar.

**Debes ver:** un plano que se abre en el navegador, con números legibles.

## Paso 4. Saca las fotos

Lleva el plano y sigue el tutorial de [fotos](5_Fotos.md). Nombra cada archivo con el número del edificio.

## Paso 5. Traduce las fotos

**Prompt 3**, o a mano con [Traducir fotos](../prompts/Traducir_fotos.md).

**Debes ver:** una ficha por edificio en `Fichas/`. Abre tres y compáralas con la foto. Los errores se corrigen aquí, antes de construir: es mucho más rápido.

## Paso 6. Construye la base

**Prompt 4:** terreno, calles, veredas y edificios simples, sin adornos.

**Debes ver:** tu ciudad en Unreal, en un mapa nuevo. Camina con Play. Las calles deben calzar y no debes caerte ni flotar.

En ciudades con cerros revisa con cuidado las pendientes, las escaleras y el pie de cada edificio.

## Paso 7. Ponle su cara

**Prompt 5**, una cuadra por vez. Luego los **prompts 6 y 7** para la plaza, los monumentos, los árboles y el mobiliario.

**Debes ver:** cada edificio reconocible al lado de su foto. Si no se parece, usa el prompt de [comparar](../prompts/Traducir_fotos.md#16-comparar-la-foto-real-con-tu-modelo).

## Paso 8. Dale vida

**Prompts 8 y 9:** personaje, moto, autos, peatones, luz y rendimiento. El personaje, la moto y los zombis de La Serena se pueden reutilizar.

## Paso 9. Guarda tu avance

1. En Unreal: **File → Save All**.
2. Crea tu propio repositorio, para no mezclar tu ciudad con La Serena. Pídelo con el **prompt 10**.

Si tu ciudad será pública, revisa antes las licencias: [qué se puede publicar](7_Problemas_frecuentes.md#publicar-tu-ciudad).

## Si te pierdes

```text
No sé programar y me perdí. Revisa el proyecto y dime en palabras simples: qué está terminado, qué falta y cuál es el siguiente paso más pequeño. No cambies nada todavía.
```
