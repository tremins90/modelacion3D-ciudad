# 5. Las fotos: cuáles sacar, dónde ponerlas y cómo usarlas

Son lo que más mejora el parecido. Una foto simple y de frente vale más que una artística.

## Qué fotografiar

Por cada **edificio**:

| Foto | Cómo |
|---|---|
| 1. Fachada completa | Desde la vereda de enfrente, de frente, horizontal, del suelo al techo |
| 2. Primer piso | Puertas, vitrinas y letreros |
| 3. Remate | Cornisa, techo o torre, si tiene adornos |

Por cada **esquina**, una donde se vean las dos calles. Por cada **cuadra**, una desde cada extremo. Por cada **plaza**, una desde cada lado, una del centro y una de cada tipo de banco, farol, árbol y estatua. En **cerros**, una mirando hacia arriba y otra hacia abajo.

Consejos:
- Activa la ubicación en la cámara: la foto guarda dónde se tomó y hacia dónde miraba.
- Mejor temprano o con día nublado, sin sol de frente y con poca gente.
- Que aparezca algo de tamaño conocido, como una puerta o una persona. Ayuda a calcular alturas.

## Dónde ponerlas

1. Pásalas al computador **por cable o por la nube**. WhatsApp borra la ubicación y baja la calidad.
2. Cópialas en `Fotos_calles/`.
3. Ponles un nombre que se entienda:

| Caso | Nombre |
|---|---|
| Edificio con número en el plano | `23.jpg`, `23_puerta.jpg`, `23_techo.jpg` |
| Todavía no hay plano | `prat_esquina_cochrane.jpg` |
| Plaza u objeto | `plaza_sotomayor_norte.jpg`, `farol_tipo1.jpg` |

Git ignora el contenido de esa carpeta, así que tus fotos no se publican por accidente. Pueden mostrar caras y patentes.

## El plano numerado

En La Serena, `Migracion/cuadras.py` dibuja un [plano con un número por fachada](../Migracion/Cuadras_plaza.svg) y una [lista de las que tienen foto y las que faltan](../Migracion/Cuadras_plaza.md). Se actualiza así:

```powershell
cd C:\Ciudad\modelacion3D-ciudad\Migracion
python cuadras.py
```

Para otra ciudad, la IA hace su propio plano en el [paso 3 del tutorial siguiente](6_Crear_tu_ciudad.md).

## Si no puedes ir al lugar

| Fuente | Qué ofrece |
|---|---|
| [Wikimedia Commons](https://commons.wikimedia.org/) | Fotos con licencia libre. Anota autor y licencia |
| [Mapillary](https://www.mapillary.com/app/) y [Panoramax](https://panoramax.fr/) | Fotos de calle subidas por personas, con licencia abierta |
| Municipio y [Consejo de Monumentos](https://www.monumentos.gob.cl/) | Fichas con alturas, materiales y fotos. Fue la mejor fuente en La Serena |
| Amistades o vecinos | Pídeles permiso y las tres fotos por edificio |

**Google Street View:** sus [condiciones](https://developers.google.com/maps/documentation/tile/policies) restringen descargar sus imágenes y crear modelos a partir de ellas. No lo uses como fuente.

## Convertirlas en datos

Copia el prompt que corresponda de [Traducir fotos](../prompts/Traducir_fotos.md), adjunta la foto y guarda la respuesta. Sirve un [chat gratis](8_Hacerlo_gratis.md#c-fotos-con-un-chat-gratis). Con Claude Code puedes pedirlo todo de una vez; con un modelo gratis, hazlo foto por foto:

```text
Lee prompts/Traducir_fotos.md. Mira todas las fotos de Fotos_calles y haz la ficha de cada una con el prompt que corresponda. Guárdalas en Fichas/ con el mismo nombre de la foto. Al final dime qué fotos no sirvieron y por qué.
```

Siguiente: [6. Crear tu ciudad paso a paso](6_Crear_tu_ciudad.md)
