# 8. Hacerlo gratis, sin pagar una IA

Se puede. Unreal, Python, los mapas y este proyecto ya son gratis; lo único de pago era la IA. Aquí hay tres caminos sin costo.

> **Revisado el 22-12-2026** en las páginas oficiales de cada herramienta. Los planes gratis cambian seguido: mira el enlace antes de instalar.
>
> **Qué está probado:** La Serena se hizo con Claude Code, de pago. Estas opciones se eligieron por su documentación; todavía no se ha construido una ciudad completa con ellas. Espera más errores, más límites y más paciencia.

## ¿Cuál elijo?

| Tu situación | Camino |
|---|---|
| Quiero que la IA construya en Unreal | **A.** OpenCode con modelos gratis |
| Prefiero otra aplicación, o se me acabó el cupo | **B.** Antigravity o Visual Studio Code |
| Solo quiero traducir fotos | **C.** Un chat gratis |
| No quiero que mis fotos salgan del computador | **D.** Una IA local con Ollama |

**Recomendado para empezar:** C para las fotos y A para construir. Así el cupo de la IA que construye no se gasta mirando imágenes.

No necesitas tarjeta de crédito para ninguno. Si una página te la pide, probablemente entraste a un plan de pago.

## A. OpenCode: la IA que construye

Programa gratuito y de código abierto. Trabaja con los archivos de tu carpeta, se conecta a Unreal y [ofrece modelos gratis por tiempo limitado](https://opencode.ai/docs/zen/#free-models).

1. Entra a [opencode.ai/docs](https://opencode.ai/docs/), busca **Desktop** y descarga la versión de tu sistema. En Windows normalmente es **x64**.
2. Instálala, ábrela y elige la carpeta principal del proyecto (`C:\Ciudad\modelacion3D-ciudad`).
3. Escribe `/models` y elige uno que diga **Free**. Si te pide una cuenta, créala, pero no cargues saldo.
4. Abre Unreal con el proyecto y activa su servidor como explica el [tutorial 4](4_Conectar_la_IA.md). La conexión de OpenCode ya viene en el archivo `opencode.jsonc`.
5. Prueba:

```text
Lee AGENTS.md. Luego comprueba si tienes acceso a Unreal y dime qué mapa está abierto. No cambies nada.
```

**Elige el modelo según lo que hagas:**

| Para | Busca |
|---|---|
| Programar y construir | Un modelo *Free* de texto. El 22-12-2026, *DeepSeek V4.1 Flash Free* y *Hy4 flash Free* figuraban sin usar tus datos para entrenar |
| Mirar fotos | Uno que acepte imágenes, a menudo con *VL* o *Vision* en el nombre |

La configuración incluida te **pregunta antes** de cambiar archivos, ejecutar órdenes o tocar Unreal. Déjala así: un modelo gratis se equivoca más.

## B. Otras aplicaciones gratis

| | [Google Antigravity](https://antigravity.google/pricing) | [Visual Studio Code con Copilot Free](https://docs.github.com/en/copilot/get-started/plans) |
|---|---|---|
| Costo | Plan individual de 0 dólares | Plan Free |
| Límite | Cupo que se renueva cada semana | Créditos mensuales; no publican cuántos |
| Construye y se conecta a Unreal | Sí | Sí, en modo *Agent* |
| Cuenta | Google | GitHub |
| Conexión ya incluida | `.agents/mcp_config.json` | `.vscode/mcp.json` |

1. Instala una, inicia sesión y abre la carpeta principal del proyecto.
2. Si pregunta si confías en la carpeta o en el servidor `unreal-mcp`, acepta solo si bajaste el proyecto del repositorio original.
3. En VS Code abre el chat y elige **Agent**.
4. Envía el mismo mensaje de prueba de arriba.

Si no aparece la conexión, en Unreal ve a **Editor Preferences → Agentic Workflows → Model Context Protocol**, elige tu programa en **Client Selection** si está en la lista y presiona **Generate Client Config**.

## C. Fotos con un chat gratis

Sirve cualquier chat que acepte imágenes en su plan gratis, como [Claude](https://claude.ai/), [ChatGPT](https://chatgpt.com/) o [Gemini](https://gemini.google.com/). Cada uno limita la cantidad de mensajes e imágenes.

1. Copia las reglas comunes y el prompt de [Traducir fotos](../prompts/Traducir_fotos.md).
2. Adjunta **una** foto por mensaje. Con varias, los modelos gratis mezclan datos.
3. Revisa pisos y ventanas contra la foto.
4. Guarda la respuesta en `Fichas/23.md`, con el número del edificio.
5. Después pide a la IA que construye: *"Construye el edificio 23 con Fichas/23.md"*.

Antes de subir una foto, tapa o recorta caras y patentes.

## D. Una IA dentro de tu computador

[Ollama](https://ollama.com/download) descarga modelos y los ejecuta sin internet. No tiene cupo y tus fotos no salen del equipo. A cambio usa tu tarjeta de video.

1. Instala Ollama.
2. **Cierra Unreal.** Los dos juntos no caben en una tarjeta de 8 GB.
3. En PowerShell, descarga y abre un [modelo que ve imágenes](https://ollama.com/library/qwen3-vl):

| Memoria de la tarjeta de video | Orden | Descarga |
|---|---|---|
| 4 GB | `ollama run qwen3-vl:2b` | 1,9 GB |
| 6 GB | `ollama run qwen3-vl:4b` | 3,3 GB |
| 8 GB o más | `ollama run qwen3-vl:8b` | 6,2 GB |

Las memorias de la primera columna son una estimación según el tamaño de la descarga. Si va muy lento, baja un escalón.

4. En la aplicación de Ollama elige el modelo, adjunta la foto y pega el prompt. En **Settings** sube **Context length** a unos 16.000: con el valor inicial, los prompts largos se cortan.

**¿Y para construir en Unreal?** No lo recomiendo con 8 GB. Ollama pide [64.000 de contexto o más](https://docs.ollama.com/context-length) para este trabajo, y Unreal ocupa la misma memoria.

## Cómo rendir con un modelo gratis

Los modelos gratis se confunden con pedidos grandes. La regla es **un edificio, un pedido**.

| En vez de | Pide |
|---|---|
| "Construye la calle Prat" | "Construye solo el edificio 23 con su ficha" |
| "Lee todo el proyecto" | "Lee AGENTS.md y solo la parte de `fachadas.py` que necesites" |
| "Arréglalo" | "La ventana del segundo piso quedó 1 metro muy alta. Corrige solo eso" |

- Empieza una conversación nueva con cada edificio.
- Termina siempre con: *"Anota en AVANCE.md qué hiciste, qué probaste y qué falta"*. Si se acaba el cupo, otra IA puede continuar desde ahí.
- Guarda una copia antes de cada cambio grande.
- Si falla dos veces igual, no insistas: divide el pedido o cambia de modelo.
- Cuando se acabe el cupo, espera o usa otra herramienta. No crees cuentas repetidas para saltarte el límite: suele ir contra las reglas del servicio.

### Prompts cortos

Reemplazan a los de [Construir la ciudad](../prompts/Construir_la_ciudad.md) cuando el modelo se pierde.

**Empezar o retomar**
```text
Lee AGENTS.md y Ciudades/[Valparaiso]/AVANCE.md si existe. No leas nada más. Dime en cinco líneas qué está hecho y cuál es el siguiente paso más pequeño. No cambies nada.
```

**Un edificio**
```text
Construye solo el edificio [23] usando Ciudades/[Valparaiso]/Fichas/[23].md. Antes de escribir, dime qué archivo vas a cambiar. No toques otros edificios ni nada de La Serena. Al terminar ejecuta el programa y muéstrame el resultado exacto, aunque sea un error.
```

**Revisar**
```text
No cambies nada. Compara la ficha [23] con lo que construiste: pisos, alturas, cantidad de ventanas, color y remate. Haz una tabla con "ficha", "construido" y "calza sí o no".
```

**Un error**
```text
Salió este error: [pegar]. Explícalo en una frase simple. Propón un solo arreglo pequeño y espera mi respuesta antes de hacerlo.
```

## Lo gratis también tiene un precio

- **Tus datos.** Algunos modelos gratis guardan lo que envías o lo usan para mejorar. OpenCode publica el [detalle por modelo](https://opencode.ai/docs/zen/#privacy), y en Copilot Free el uso de datos para mejorar el producto viene activado y [se puede apagar](https://code.visualstudio.com/docs/copilot/setup). No envíes claves, documentos ni fotos con personas.
- **Disponibilidad.** Un modelo gratis puede desaparecer de un día para otro.
- **Tiempo.** Vas a revisar y repetir más.
