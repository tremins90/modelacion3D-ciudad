# 2. Instalar los programas y la IA

Hazlo en este orden y marca cada paso. Si algo falla, ve a [Problemas frecuentes](7_Problemas_frecuentes.md).

## A. Programas de apoyo

1. Abre el menú Inicio, escribe `PowerShell` y presiona Enter. Se abre una ventana para escribir órdenes.
2. Copia cada línea, pégala con clic derecho, presiona Enter y espera a que termine antes de seguir:

```powershell
winget install --id Git.Git -e
winget install --id GitHub.GitHubDesktop -e
winget install --id Python.Python.3.14 -e
winget install --id Gyan.FFmpeg -e
```

3. **Cierra PowerShell y ábrelo de nuevo.** Luego comprueba:

```powershell
git --version
python --version
ffmpeg -version
```

Cada orden debe responder con un número de versión.

| Programa | Para qué sirve |
|---|---|
| Git y GitHub Desktop | Guardar el historial de tu ciudad y subirla. No hacen falta para jugar |
| Python | Ejecutar los programas que dibujan la ciudad |
| FFmpeg | Preparar texturas, relieve e imágenes |

## B. Unreal Engine 5.9

1. Descarga el [Epic Games Launcher](https://store.epicgames.com/download), instálalo e inicia sesión.
2. Entra a **Unreal Engine** y luego a **Biblioteca** (Library).
3. Junto a **Versiones del motor** (Engine Versions) presiona **+** y elige **5.9**. Es importante que sea esa: una versión más antigua no abre el proyecto.
4. Presiona **Instalar**. Es la descarga más grande de todas.

## C. La inteligencia artificial

**Sin pagar:** salta esta parte e instala una opción de [8. Hacerlo gratis](8_Hacerlo_gratis.md). Después sigue con el [tutorial 3](3_Descargar_y_jugar.md).

**Con Claude (de pago):** es la IA con la que se hizo La Serena.

### Opción fácil: aplicación con ventanas

1. Descarga la aplicación para [Windows](https://claude.ai/claude-code/desktop-download?platform=win) o [Mac](https://claude.ai/claude-code/desktop-download?platform=mac) e instálala.
2. Ábrela e inicia sesión.
3. Entra a **Code**. Si te pide mejorar el plan, necesitas uno de pago.

No hay que instalar nada más: la aplicación ya incluye Claude Code. [Guía oficial](https://code.claude.com/docs/en/desktop-quickstart).

### Opción con terminal

En PowerShell:

```powershell
irm https://claude.ai/install.ps1 | iex
```

Abre una ventana nueva y comprueba con `claude --version`. [Guía oficial](https://code.claude.com/docs/en/quickstart).

### Permisos

Claude pregunta antes de cambiar archivos o ejecutar órdenes. Lee lo que pide y acepta solo si lo entiendes. Si no, escríbele: *"Explícame en palabras simples qué hace esto y si puede borrar algo"*.

**Nunca pegues contraseñas ni claves en el chat.**

Siguiente: [3. Descargar y jugar](3_Descargar_y_jugar.md)
