# KNX-free

Componente KNX de Domo-free. Toma una especificación de `spec/` y genera las **direcciones de grupo** para ETS 5.x.

> Estado: **Fase 2a hecha y probada con ETS 5.7.7**. Genera ficheros de importación. Aún no habla con el bus ni con dispositivos.

## Uso

```bash
pip install -r spec/requirements.txt pytest
python knx-free/generate.py spec/examples/casa-ejemplo.yaml -o out/
python -m pytest knx-free/tests
```

Salida en `out/`:

| Fichero | Para qué |
|---|---|
| `group_addresses.xml` | Importación en ETS (formato XML de direcciones de grupo). **Es el formato recomendado y el único probado.** |
| `group_addresses.csv` | Alternativa en CSV. **No está probado en ETS**: su disposición de columnas está reconstruida a partir de documentación y foros. |
| `objects.md` | Tabla para revisar antes de importar: dirección, nombre, DPT, función, número de escena y necesidad del cliente. |

En `examples/casa-ejemplo/` y `examples/persianas-zennio/` (grupo principal 4) hay salidas ya generadas.

## Importar en ETS 5.x

1. Crea un **proyecto nuevo y vacío** (o una copia del real).
2. En la vista de direcciones de grupo, usa la opción de importar y elige `group_addresses.xml`.
3. Comprueba que el número de direcciones coincide con `objects.md`.

## Reglas de direccionamiento (3 niveles)

| Nivel | Criterio | Límite |
|---|---|---|
| Principal | Categoría de la función (iluminación, persianas, climatización, sensores, energía, seguridad, genérico, escenas) | 0-31 |
| Medio | Planta de la estancia, en orden de aparición | 8 plantas |
| Sub | Contador por grupo principal y medio (en `0/0` empieza en 1: la dirección `0/0/0` está reservada en KNX y ETS la rechaza) | 0-255 |

Cualquiera se puede forzar por función con `x-knx.main_group` y `x-knx.middle_group`. El nombre de cada grupo principal sale de `project.knx.main_groups` si existe. Si algo no cabe, el generador falla con un mensaje claro en lugar de repartir mal.

## Qué objetos genera cada función

Se define en [`mapping.yaml`](mapping.yaml), sin tocar código: tipo de función, objetos de comunicación, DPT y condiciones (por ejemplo, las lamas solo si `slat_control` está activo). Para cambiar un DPT en una función concreta: `x-knx.dpt: { value: "5.010" }`.

Las escenas generan una dirección cada una (DPT 18.001) y reciben un número de escena correlativo, visible en `objects.md`.

## Límites actuales

- **Probado:** `group_addresses.xml` del ejemplo se importa sin errores en ETS 5.7.7 (14 direcciones, nombres con acentos correctos, tipos de dato asignados, por ejemplo 1.001 y 5.001). No se ha probado en otras versiones de ETS ni con el CSV.
- ETS rechaza la dirección `0/0/0` (reservada) y los rangos que empiezan en 0; el generador ya lo evita.
- El generador crea **direcciones de grupo, no asignaciones a dispositivos**. Enlazar objetos de comunicación con direcciones sigue siendo trabajo en ETS.
- Los DPT por defecto son una propuesta razonable, no una verdad universal: revisa que coincidan con los dispositivos reales.

## Funciones previstas

Dos capacidades que KNX-free debe tener. Ninguna está construida todavía.

### 1. Actualizar dispositivos cuando cambia el programa de aplicación

**Problema.** Cuando un fabricante publica un programa de aplicación nuevo (otra versión del firmware y de la base de datos del producto), el dispositivo puede quedar sin sus parámetros y sin sus enlaces con las direcciones de grupo. Hay que parametrizarlo de nuevo y volver a enlazar cada objeto de comunicación.

**Qué haría KNX-free.**

| | |
|---|---|
| **Entrada** | El dispositivo antiguo con sus parámetros y las direcciones de grupo enlazadas (del proyecto ETS) y el programa de aplicación nuevo |
| **Proceso** | Comparar las dos versiones, emparejar objetos de comunicación y parámetros, y señalar lo que no tiene equivalente |
| **Salida** | El dispositivo nuevo ya parametrizado y con los mismos enlaces, listo para subir a ETS, y un informe de cambios |

Se entregaría en dos pasos:

| Paso | Entregable |
|---|---|
| A | Informe con la tabla de equivalencias de parámetros y de objetos (enlaces conservados, cambiados y sin equivalente), para aplicarla a mano en ETS |
| B | Fichero aplicable a una **copia** del proyecto, a estudiar según los límites de abajo |

**Límites a tener claros.**

- ETS ya permite cambiar el programa de aplicación de un dispositivo conservando lo que puede (por verificar en cada versión). KNX-free se centra en lo que ETS no resuelve solo y en explicarlo.
- Necesita el programa de aplicación nuevo que publica el fabricante. KNX-free no lo crea.
- Los parámetros cambian de nombre y de significado entre versiones. Lo que no se pueda emparejar con seguridad se marca para que decida una persona: nunca se adivina.
- Generar un proyecto ETS modificado depende de un formato que no está documentado públicamente. Se probaría solo sobre copias.
- La descarga al dispositivo la lanza siempre una persona.

### 2. Agente local con IA abierta y servidor MCP de KNX-free

**Idea.** Un asistente que funciona en la propia casa, con un modelo de IA abierto, conectado a un servidor MCP de KNX-free. Ayuda a mantener y mejorar la instalación del cliente: actualizar dispositivos, avisar de mejoras de hardware y responder preguntas sobre la instalación.

**Cómo se plantea.**

| Aspecto | Planteamiento |
|---|---|
| **Local primero** | El modelo y los datos de la instalación (proyecto ETS, historial de telegramas) se quedan en la casa |
| **"Aprender de la casa"** | Conocimiento guardado en local (proyecto, historial, decisiones anteriores), no reentrenar el modelo |
| **Servidor MCP de KNX-free** | Herramientas para leer el proyecto, listar dispositivos y versiones, comparar versiones (función 1), proponer cambios y generar informes. De solo lectura por defecto |
| **Avisos** | Comparar los dispositivos instalados con información del fabricante (versiones, novedades, productos descatalogados) y avisar. Son informativos: decide la persona |

**Límites a tener claros.**

- Los modelos abiertos pequeños son menos fiables usando herramientas. Por eso los cálculos los hace código determinista y el agente explica y pregunta.
- Permisos por área y por clave, con acceso de solo lectura salvo que se conceda otra cosa. Cualquier cambio en la instalación real requiere aprobación de una persona.
- Los avisos de hardware dependen de fuentes de fabricantes con sus condiciones de uso, y de precios con fecha. Si no hay fuente fiable, el agente lo dice en lugar de suponer.
- La conexión al bus (Calimero) empezaría solo por lectura.

### Base de datos de hardware KNX (catálogo con procedencia)

Los avisos de hardware, las recomendaciones técnicas, las tablas de prestaciones y precio, y la ayuda en preinstalación y puesta en marcha necesitan un catálogo de dispositivos KNX. Principio: **cada dato lo mantiene quien lo conoce, y cada dato dice de dónde viene**.

| Nivel | Fuente | Qué aporta | Condiciones |
|---|---|---|---|
| 1 | **Fabricante**, con un feed propio o con el servidor MCP del catálogo | Producto, programas de aplicación y versiones, estado de ciclo de vida, sustituto | Es el dato de referencia, y lo actualiza el fabricante |
| 2 | **KNX Association**: buscador de productos certificados y catálogo en línea de ETS | Existencia, certificación y programas de aplicación | Permiso o acuerdo de uso, por confirmar con la asociación |
| 3 | **Fichero subido por el usuario** (`.knxprod` de su ETS) | Parámetros y objetos reales de los dispositivos que usa | Se procesa en local para esa persona. No se redistribuye sin permiso del fabricante |
| 4 | **Datos públicos de distribuidores** | Referencias, descripciones y disponibilidad | Solo con permiso o dentro de sus condiciones. Los precios entran como dato orientativo (ver más abajo) |

**Modelo.**

- Un esquema común de producto: dispositivo, programas de aplicación con versión, estado de ciclo de vida, sustituto, prestaciones y precio con país y fecha. Cada dato lleva su fuente, su fecha y quién lo afirma.
- El servidor MCP del catálogo se plantea como un componente **independiente de KNX-free**, que se pueda ofrecer a los fabricantes para que ellos lo mantengan. El MCP es la interfaz para agentes: el valor está en el esquema y en la procedencia. Conviene ofrecer también un formato de intercambio (JSON o un feed) por si un fabricante prefiere no exponer un servicio.
- Las recomendaciones y las tablas de prestaciones y precio las calcula **código sobre el catálogo**. El agente las explica y cita la fuente. No se entrena el modelo con el catálogo.

**Precio como variable de orientación.** Los integradores trabajan con descuentos de distribuidores y fabricantes, así que el precio no es el eje del catálogo. Se guarda como dato **estimado**, para orientar las comparaciones de prestaciones:

| Campo | Contenido |
|---|---|
| Importe, moneda y país | Los que publica la web |
| IVA | Si lo incluye o no |
| Tipo | PVP recomendado, precio público de distribuidor o tarifa del integrador |
| Fuente y fecha | Dirección de la página y día de consulta |
| Estimado | Siempre sí, salvo que sea la tarifa que aporta el integrador |

- Las tablas de prestaciones y precio muestran el precio como orientativo, con su fecha. No sirven para presupuestos.
- Un precio antiguo se marca como caducado (el plazo está por definir).
- Si el integrador aporta su tarifa o su descuento por fabricante, se aplica en local y sustituye a los estimados.
- Solo se recogen precios de webs que los publican y cuyas condiciones lo permiten.

**Condiciones de cumplimiento.**

- No se extrae información saltándose bloqueos ni condiciones de uso. Si una web lo prohíbe, se pide permiso o se usa una vía oficial.
- Los manuales y fichas se enlazan, no se copian.
- Los precios son orientativos, llevan país, fecha y fuente, y nunca se inventan. Solo se recogen de webs que los publican y cuyas condiciones lo permiten.
- Los ficheros y proyectos que sube una persona son datos suyos y de su cliente: RGPD.
- Antes de publicar nombres de producto con "KNX" o "Loxone", se revisan las normas de uso de esas marcas con sus titulares.

**Primer paso.** Un piloto con una instalación real: la lista de dispositivos de un proyecto ETS, sus programas de aplicación y su estado de ciclo de vida.

## Siguiente fase

Calimero (Java) para acceso al bus con hardware independiente. Calimero da acceso al bus y gestión de dispositivos, pero no sustituye a ETS para parametrizar dispositivos de fabricantes. Revisa su licencia antes de elegir la de este repositorio.
