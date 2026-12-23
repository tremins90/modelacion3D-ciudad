# 7. Problemas frecuentes

Consejo general: copia el mensaje de error completo, pégalo en Claude y agrega qué estabas haciendo.

## Instalación

| Problema | Solución |
|---|---|
| `python`, `git` o `ffmpeg` "no se reconoce" | Cierra PowerShell y ábrelo de nuevo. Si sigue, reinicia el computador |
| `python` abre la Microsoft Store | Prueba con `py`. O busca "alias de ejecución" en Configuración y apaga los de Python |
| `claude` "no se reconoce" | Abre una ventana nueva. [Ayuda oficial](https://code.claude.com/docs/en/troubleshoot-install) |

## Descarga y Unreal

| Problema | Solución |
|---|---|
| No aparece `LaSerena` dentro de Unreal | Bajaste solo los programas. Descarga `modelacion3D-ciudad_completo.zip` desde [Releases](https://github.com/tremins90/modelacion3D-ciudad/releases/latest) |
| Error al extraer, "ruta demasiado larga" | Extrae en una carpeta corta, como `C:\Ciudad` |
| Un programa dice que falta `SourceArt` | Extrae también `modelacion3D-ciudad_fuentes.zip` en el mismo lugar |
| GitHub dice "Repository not found" al subir tu ciudad | Entraste con otra cuenta, o el nombre está mal escrito |
| Unreal pide convertir el proyecto | Tienes otra versión. Instala la 5.9 |
| Se abre otro mapa | Abre `LaSerena → Mapas → LS_Aguirre_Faro` |
| Va muy lento | Cierra otros programas. En la vista, baja **Scalability** a Medium |
| Play va a 3 cuadros por segundo | Unreal baja la velocidad cuando no es la ventana activa. Haz clic en él |
| Un edificio se movió por accidente | `Ctrl + Z`, o pide a la IA que ejecute `Migracion/ue_6_reparar.py` |

## La IA

| Problema | Solución |
|---|---|
| No ve Unreal | Abre Unreal primero. En su consola: `ModelContextProtocol.StartServer`. Luego abre una sesión nueva de Claude |
| Dice que terminó, pero no se ve | *"Muéstrame una foto y el resultado de la prueba que hiciste"* |
| Inventa edificios | *"Marca como supuesto todo lo que no salga de una foto o del mapa"* |
| Se llega al límite de uso | Espera a que se renueve o sigue con [otra IA gratis](8_Hacerlo_gratis.md). Pide antes un resumen en `AVANCE.md` para retomar |
| El modelo gratis desapareció de la lista | Eran por tiempo limitado. Elige otro que diga *Free* |
| La IA gratis se enreda o repite el error | Conversación nueva y un pedido más chico: un edificio, un cambio |
| La IA local va lentísima | Cierra Unreal o usa un modelo más pequeño |
| El servidor de mapas está ocupado | Es público y se llena. Pide a la IA que espere y reintente, sin insistir seguido |
| Olvidó lo anterior | *"Lee AGENTS.md y AVANCE.md y dime en qué quedamos"* |

## Resultado

| Problema | Causa habitual |
|---|---|
| Edificios que flotan o se hunden | El terreno es suave y la calle real no. Pide apoyar cada edificio en su punto más bajo |
| La ciudad sale reflejada, como en un espejo | Eje X invertido. Aquí **X crece hacia el oeste** |
| Un cerro sale plano | El relieve se suavizó demasiado, o se copió la regla de La Serena que aplana la zona de la playa |
| Todo se ve igual | Faltan fichas: los edificios sin foto usan un estilo genérico |

## Publicar tu ciudad

No es asesoría legal; revisa cada licencia.

| Material | Qué cuidar |
|---|---|
| Mapa de OpenStreetMap | Se puede usar citando a sus colaboradores. Licencia [ODbL](https://www.openstreetmap.org/copyright) |
| Fotos de Wikimedia o Mapillary | Cita autor y licencia |
| Tus fotos | No publiques caras ni patentes |
| Maniquíes, armas y animaciones de Epic | Se rigen por la [licencia de Unreal](https://www.unrealengine.com/eula/unreal). Al publicar esta guía, permitía compartir el contenido de sus carpetas de plantillas y ejemplos, también modificado, pero no el motor ni el editor. Lo de su tienda Fab tiene otras reglas |
| Este proyecto | Nombra al autor original y no lo uses con fines comerciales: [AUTORIA.md](../AUTORIA.md) |
| Rutas de tu computador | Unreal las guarda dentro de las texturas. `python herramientas/empaquetar.py` las borra en la copia que publicas |
| Murales, esculturas y logotipos | Pueden tener derechos de autor |
