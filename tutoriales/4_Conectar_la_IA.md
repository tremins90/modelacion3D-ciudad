# 4. Conectar la IA con Unreal

Unreal 5.9 trae un complemento oficial, **Unreal MCP**, que deja a la IA trabajar dentro del editor: importar edificios, armar el mapa, sacar fotos. Es experimental, según el propio complemento. [Documentación de Epic](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor).

## En Unreal (una sola vez)

1. Con el proyecto abierto, ve a **Edit → Plugins**. Busca **Unreal MCP** y **All Toolsets**, y comprueba que ambos estén marcados. Si marcas alguno, reinicia el editor.
2. Ve a **Edit → Editor Preferences → Agentic Workflows → Model Context Protocol**.
3. Activa **Auto Start Server**.

Con eso basta. El archivo que le dice a la IA cómo conectarse ya viene en la carpeta principal:

| IA | Archivo |
|---|---|
| Claude Code | `.mcp.json` |
| OpenCode (gratis) | `opencode.jsonc` |
| Antigravity (plan gratis) | `.agents/mcp_config.json` |
| VS Code con Copilot (plan gratis) | `.vscode/mcp.json` |

Si falta el de Claude o el de VS Code, el botón **Generate Client Config** de esa misma pantalla lo crea de nuevo.

## Cada vez que trabajes

Estos pasos son para Claude. Con una IA gratis, sigue los de [8. Hacerlo gratis](8_Hacerlo_gratis.md).

1. Abre primero Unreal y espera a que cargue el mapa.
2. Abre Claude en **Code**. Bajo el cuadro de texto elige **Local** y luego **Open folder…**, y selecciona la carpeta principal del repositorio (`C:\Ciudad\modelacion3D-ciudad`, no `MyProject`). En la terminal: `cd C:\Ciudad\modelacion3D-ciudad` y luego `claude`.
3. Acepta el uso del servidor `unreal-mcp` si lo pregunta.
4. Prueba la conexión con este mensaje:

```text
Comprueba si tienes acceso a Unreal. Dime qué mapa está abierto y cuántos actores tiene. No cambies nada.
```

Si responde **LS_Aguirre_Faro** y un número, está conectado.

Si no conecta, escribe en la consola de Unreal (cuadro **Cmd**, abajo) `ModelContextProtocol.StartServer` y vuelve a abrir la sesión de Claude.

## Seguridad

- Con esta conexión la IA puede cambiar el proyecto abierto. Guarda antes una copia.
- La dirección `127.0.0.1` significa "este mismo computador". No la abras a internet.

Siguiente: [5. Las fotos](5_Fotos.md)
