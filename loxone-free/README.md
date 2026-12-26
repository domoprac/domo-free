# Loxone-free

Componente Loxone de Domo-free. El usuario describe lo que quiere con sus palabras y la IA, a partir de la especificación de `spec/`, **programa el sistema o le entrega los pasos en una secuencia sencilla** para que lo programe él mismo, sin necesitar un profesional.

> Estado: **Fase 2b en borrador y Fase 2c en primera versión** (diseño de bloques para persianas). Los nombres de menú y de pines se han contrastado con capturas de Loxone Config solo en parte: ver "Qué está verificado". El modo A (Config MCP) está pendiente.

## Dos modos de uso

| Modo | Qué hace la IA | Qué hace el usuario | Requisito | Estado |
|---|---|---|---|---|
| **A. Automático** | Crea dispositivos y lógica en Loxone Config a través del Config MCP, probando antes en simulación | Revisa el resultado y lanza la carga al Miniserver | Config 17.3 o superior con el agente MCP activado | Pendiente |
| **B. Guiado** | Genera una secuencia numerada de pasos para hacerlos a mano en Config | Sigue los pasos y marca cada comprobación | Solo Loxone Config | **Borrador hecho** |

El modo B es la base: funciona sin depender del MCP y documenta lo que luego haría el modo A.

## Uso (modo B)

```bash
pip install -r spec/requirements.txt pytest
python loxone-free/generate_steps.py spec/examples/casa-ejemplo.yaml -o out/
python -m pytest loxone-free/tests
```

Salida en `out/`:

| Fichero | Para qué |
|---|---|
| `steps.md` | Lista de pasos con casillas, para seguirla en Config |
| `steps.yaml` | Los mismos pasos como datos, para otras herramientas |

En `examples/casa-ejemplo/` hay una salida ya generada.

## Diseño de bloques y unión con KNX (Fase 2c)

Loxone Config se programa con bloques y no se maneja desde fuera, así que este componente **muestra cómo montarlo**. Para una instalación mixta (KNX como bus y Miniserver para la lógica), `design.py` entrega, para cada función con diseño:

| Entregable | Qué contiene |
|---|---|
| Objetos KNX a crear | En Línea KNX/EIB: nombre según la convención del proyecto, espacio, categoría, tipo, dirección de grupo, DPT y sentido |
| Enlaces | Qué pin de qué bloque va con qué objeto |
| Esquema | Diagrama Mermaid del bloque y sus conexiones |
| Pasos de montaje | Seis pasos con dónde hacerlos |
| Casos de prueba | Qué activar en la simulación de Config y qué esperar |

```bash
python loxone-free/design.py spec/examples/persianas-zennio.yaml -o out/
python -m pytest loxone-free/tests
```

Las direcciones salen de `knx-free`, de modo que lo que se importa en ETS y lo que se crea en Config **coincide por construcción** (hay un test que lo comprueba). Los bloques y los diseños están en [`blocks.yaml`](blocks.yaml) y se editan sin tocar código. En `examples/persianas-zennio/` hay una salida ya generada.

Hoy hay diseño para **persianas** con el bloque «Sombreado KNX». Los tipos sin diseño se listan al final de `design.md`; no se ocultan.

### Qué está verificado en el diseño de bloques

| Dato | Estado |
|---|---|
| Título del bloque «Sombreado KNX», su categoría y los **nombres** de sus pines (Po, Pc, Pos; Lo, So, Pos) | Visto en capturas de Config |
| Tipo «Dimmer/Posición EIS6» para posición y estado | Visto en una captura |
| Convención de nombres («PERSIANA n …») | Tomada de un proyecto real |
| **Significado** de cada pin | Supuesto: confirmar con el icono (i) del bloque |
| Tipo del desplegable para los objetos de subir/bajar y parar | Supuesto (marcado con ⚠) |
| Polaridad (0 sube y 1 baja) y que 0 % sea persiana arriba | Tomado de manuales de la familia ACTinBOX de Zennio, no del manual de tu modelo ni de Loxone |

## Cómo es la secuencia

Para cada proyecto genera, en este orden:

1. **Preparación**: copia de seguridad del proyecto.
2. **Por estancia**: crear el espacio y la página de programa (`1-Salón`, `2-Dormitorio principal`…, siguiendo el orden de la especificación).
3. **Por función**: identificar el canal, añadir el bloque, conectarlo, ajustar opciones (tiempo de recorrido, consigna, nivel mínimo…) y **probarlo en simulación** con los criterios de aceptación de la especificación.
4. **Por escena**: lista de acciones con sus valores.
5. **Cierre**: repaso en simulación, copia final y carga al Miniserver.

Cada paso tiene **qué hacer, dónde, resultado esperado y comprobación**, de modo que si algo falla se sabe en qué paso.

Las plantillas están en [`mapping.yaml`](mapping.yaml) y se editan sin tocar código.

## Qué está verificado

Cada paso se marca como verificado o por verificar (⚠ en `steps.md`):

| Estado | Significa |
|---|---|
| Verificado | Todos los nombres de menú de «Dónde» se han visto en una captura de Loxone Config: pestañas *Añadir dispositivo* (familias Tree, Air, Link, Intercom), *Bloques de funciones* (categorías Iluminación, Clima, Sombreado, Energía, Acceso, Pulsadores e Interruptores), *Herramientas*, *Simulación*; *Copias Seguridad Proyecto*; *Nueva Página*; y el árbol Periferia (espacios, entradas y salidas, *Línea KNX/EIB*, *Entradas/Salidas virtuales*, *Grupos de iluminación*) |
| Por verificar | Nombres de bloques concretos y de propiedades, tomados de conocimiento general o de la versión en inglés (por ejemplo «Controlador de iluminación» / Lighting Controller). La categoría donde buscarlos sí está verificada (Iluminación, Clima, Sombreado, Energía) |

Pendiente de contrastar con capturas: el desplegable de cada categoría de bloques, las propiedades de un bloque, la línea KNX/EIB y el botón de carga al Miniserver.

## Límites a tener claros

- **Programar no es instalar.** La lógica en Config es software; el cableado, el cuadro eléctrico y la puesta en marcha de la instalación eléctrica siguen requiriendo una persona cualificada según la normativa local.
- **Hay que comprobar quién puede usar el Config MCP.** La documentación de Loxone lo presenta como herramienta para partners, y no está claro si un usuario final puede activarlo. Se verifica antes de prometer el modo A.
- **Probar siempre en simulación** antes de cargar al Miniserver, y trabajar sobre una copia del proyecto.
- Los pasos describen *qué* conectar, no los nombres exactos de cada entrada de un bloque, que dependen de la versión. Eso se afina con capturas.
- Calimero es solo KNX y no se usa aquí.

## Siguiente

- Contrastar con capturas de Config los pasos marcados como por verificar.
- Si el Miniserver tiene una línea KNX/EIB, enlazar con KNX-free: las direcciones de grupo generadas podrían usarse como entradas y salidas en Loxone. Por estudiar.
- Fase 2c: contrastar con Config el significado de los pines y los tipos del desplegable, y ampliar los diseños a iluminación, clima y otros tipos.
- Fase 5: modo A con el Config MCP, siempre con simulación previa y confirmación del usuario.
