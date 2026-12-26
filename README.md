# Domo-free

Del **deseo del cliente** a la **programación** de instalaciones domóticas KNX y Loxone, con un agente que guía paso a paso y herramientas abiertas.

El destino es un **producto web (SaaS)**: la persona conversa con un agente que le hace preguntas, va construyendo la solución con sus respuestas y le entrega lo necesario para montarla, simularla y comprobarla antes de tocar la instalación real.

> Estado: la base de generación está hecha (especificación común, direcciones KNX para ETS, pasos guiados de Loxone en borrador). El agente y la web están por construir. Este documento fija cómo debe funcionar.

## Componentes del repositorio

| Componente | Qué hace | Estado |
|---|---|---|
| [`spec/`](spec/) | Especificación común del proyecto (esquema, ejemplo, validador) | Fase 1 hecha |
| [`knx-free/`](knx-free/) | KNX: direcciones de grupo para ETS 5.x | Fase 2a hecha, XML probado con ETS 5.7.7 |
| [`loxone-free/`](loxone-free/) | Loxone: pasos guiados para Config y diseño de bloques con su unión a KNX | Fase 2b en borrador, 2c primera versión (persianas) |

## Cómo funciona el producto

### Principio de diseño

| Quién | Qué hace | Qué no hace |
|---|---|---|
| **El agente** | Pregunta, propone valores por defecto, explica, resume y pide aprobación | No inventa direcciones, tipos de dato ni pines |
| **El código determinista** | Genera direcciones, esquemas y pasos a partir de la especificación y de catálogos con fuente, y valida todo | No toma decisiones de diseño por su cuenta |
| **La persona** | Responde, aprueba cada etapa, ejecuta lo manual (importar en ETS, montar en Config, simular) e informa del resultado | – |

```mermaid
flowchart LR
  U["Usuario en la web"] <--> A["Agente guiado"]
  A <--> S[("Estado: especificación YAML")]
  S --> V["Validadores"]
  S --> K["knx-free"]
  S --> L["loxone-free"]
  C[("Catálogos con fuente")] --> A
  C --> K
  C --> L
  K --> E["Ficheros para ETS"]
  L --> P["Esquema de bloques y pasos para Config"]
```

### Dos módulos

| Módulo | Pregunta que responde | ¿Propone dispositivos? | Estado |
|---|---|---|---|
| **A. Cálculo de instalación** | ¿Qué dispositivos necesito para estas entradas, salidas y presupuesto? | **Sí** | Pendiente (Fase 3) |
| **B. Diseño y simulación** | Con estos dispositivos ya elegidos, ¿qué direcciones, bloques y enlaces necesito, y cómo lo pruebo antes de cargarlo? | **No**: parte del dispositivo elegido | En marcha (Fases 2a a 2c) |

El módulo B arranca **de cero**, como hace `knx-free`: el usuario no aporta direcciones ni esquemas, los propone el sistema.

### Diálogo guiado (preguntas y respuestas)

Cada etapa termina con un **punto de aprobación**. Se puede volver atrás sin perder lo respondido.

| Etapa | El agente pregunta | El sistema genera | Aprobación |
|---|---|---|---|
| 0. Proyecto | ¿KNX, Loxone o mixto? ¿Qué Miniserver (Gen1, Gen2, Compact) y qué versión de ETS? ¿Convención de grupos principales (por ejemplo, 4 para persianas)? | Sección `project` de la especificación | Resumen del proyecto |
| 1. Espacios | ¿Qué plantas y estancias hay? | `rooms` | Lista de estancias |
| 2. Funciones | Por estancia, ¿qué debe hacer? Una función cada vez, con preguntas según el tipo (persiana: tiempo de recorrido, lamas, control por sol…) | `functions`, con necesidad, comportamiento y criterios de aceptación | Resumen en lenguaje natural de cada función |
| 3. Dispositivos | ¿Qué actuador o sensor usas para esta función? (si no está elegido, módulo A) | Dispositivo y canal asignados a cada función | Dispositivo y canal |
| 4. Direcciones KNX | ¿Aceptas esta numeración o la cambias? | Tabla de direcciones y ficheros XML/CSV para ETS | Revisión de la tabla, y que la persona importe en ETS y cuente el resultado |
| 5. Lógica Loxone | ¿Qué debe decidir el Miniserver (sol, horarios, escenas)? ¿Qué pulsadores intervienen? | Esquema de bloques, objetos KNX a crear, enlaces pin a objeto y pasos de montaje | Esquema aprobado **antes** de montarlo |
| 6. Simulación | ¿Qué resultado dio cada caso de prueba? (correcto, incorrecto, captura) | Casos de prueba derivados de los criterios de aceptación, y ajustes al esquema según resultados | Todos los casos correctos |
| 7. Puesta en marcha | ¿Copia hecha? ¿Cargado? ¿Funciona en real? | Lista de comprobación y documento final | Cierre |

### Reglas del agente

1. **Propone antes de preguntar.** Ofrece un valor por defecto razonable ("propongo 3 niveles de direcciones, ¿te vale?") en lugar de pedir datos en blanco.
2. **Una pregunta cada vez**, o un grupo corto de respuestas cerradas. No pregunta lo que ya puede deducir.
3. **Cada respuesta actualiza la especificación**, se valida de inmediato y se muestra qué ha cambiado.
4. **Los datos técnicos los genera el código**, desde catálogos con fuente. Lo que no está verificado se marca como "por verificar".
5. **"No lo sé"** no bloquea: propone un valor y lo deja marcado para confirmar.
6. **Las acciones manuales se tratan como respuestas.** Si hay que importar en ETS, montar en Config o simular, el agente da la instrucción exacta y pide el resultado.
7. Habla en el idioma de la persona.

### Ejemplo: persianas con un actuador Zennio

```
Agente:  ¿Qué actuador de persianas vas a usar?
Usuario: Zennio MAXinBOX SHUTTER 4CH.
Agente:  Perfecto. ¿Cuántas persianas cuelgan de él y cómo se llaman?
Usuario: Cuatro: salón sur-oeste, estudio, salón sur-este y dormitorio.
Agente:  ¿En qué grupo principal quieres sus direcciones? Propongo el 4.
Usuario: Vale, el 4.
Agente:  Te genero 16 direcciones (4 por persiana). ¿Las revisas? [tabla]
Usuario: Bien. Las he importado en ETS sin errores.
Agente:  Ahora el Miniserver: ¿quieres que baje solas según el sol?
...
```

## Qué entrega cada sistema

### KNX

Con el actuador ya elegido, direcciones de grupo con su tipo de dato (DPT) en un fichero que ETS importa.

- **Hoy**: plantillas por tipo de función (`knx-free/mapping.yaml`), probadas con ETS 5.7.7. La función ya puede indicar su dispositivo y canal (`devices`), que se valida, pero los objetos siguen saliendo de la plantilla.
- **Previsto**: mapa de objetos por actuador concreto, tomado de su programa de aplicación o de su exportación de ETS.
- **Previsto**: actualizar dispositivos cuando cambia el programa de aplicación (parámetros y enlaces de direcciones conservados) y un agente local con IA abierta conectado a un servidor MCP de KNX-free. Detalle en [`knx-free/README.md`](knx-free/README.md#funciones-previstas).

### Loxone

Loxone Config se programa con bloques en una aplicación de escritorio y no se maneja desde fuera (el Config MCP podría hacerlo, por verificar). Por eso el sistema **muestra cómo hacerlo** en lugar de hacerlo:

| Entregable | Qué contiene |
|---|---|
| **Objetos KNX a crear** | En Periferia, bajo Línea KNX/EIB: nombre según tu convención, dirección de grupo, tipo de dato y sentido (sensor o actuador) |
| **Enlaces** | Qué pin de qué bloque va con qué objeto |
| **Esquema de bloques** | El diagrama de bloques y sus uniones |
| **Pasos de montaje** | Secuencia numerada con comprobación en cada paso |
| **Casos de prueba** | Qué activar en la simulación de Config y qué resultado esperar |

Hoy `loxone-free/design.py` entrega todo esto para **persianas** (bloque «Sombreado KNX»), con las direcciones tomadas de `knx-free`. Cada dato lleva su estado de verificación (⚠ si es un supuesto por confirmar en Config).

## Estado actual y lo previsto

| Pieza | Hoy | Previsto |
|---|---|---|
| Especificación | Esquema v0.2: estancias, funciones, escenas y dispositivos elegidos (`devices`), con validación de canales | Más tipos de función y catálogo de dispositivos |
| KNX | Direcciones por tipo de función | Direcciones por actuador elegido |
| Loxone | Pasos guiados (borrador) y diseño de bloques para persianas: objetos KNX, enlaces, esquema y casos de prueba | Más tipos de función y pines verificados con Config |
| Catálogos | No existen | Dispositivos y bloques, cada entrada con fuente, fecha y estado de verificación |
| Agente | Este documento | Flujo de preguntas en datos y agente conectado a la web |
| Mantenimiento de la instalación | No existe | Migración de dispositivos al cambiar de programa de aplicación y agente local con servidor MCP |

## Uso rápido

```bash
pip install -r spec/requirements.txt pytest

python spec/tools/validate.py spec/examples/casa-ejemplo.yaml
python knx-free/generate.py spec/examples/casa-ejemplo.yaml -o out/knx
python loxone-free/generate_steps.py spec/examples/casa-ejemplo.yaml -o out/loxone

# Persianas con actuador de 4 canales: direcciones para ETS y diseño de bloques para Config
python knx-free/generate.py spec/examples/persianas-zennio.yaml -o out/knx-persianas
python loxone-free/design.py spec/examples/persianas-zennio.yaml -o out/loxone-persianas

python -m pytest spec/tests knx-free/tests loxone-free/tests
```

## Hoja de ruta

Cada fase termina con una revisión antes de pasar a la siguiente.

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Esquema de especificación común, ejemplo y validador | **Hecha** |
| 2a | `knx-free`: direcciones de grupo en XML/CSV importable en ETS | **Hecha, XML probado con ETS 5.7.7** |
| 2b | `loxone-free`: pasos guiados de montaje | **Borrador, pendiente de contrastar con Config** |
| 2c | `loxone-free`: esquema de bloques, objetos KNX y enlaces con los pines, casos de simulación. `spec`: dispositivos elegidos | **Primera versión (persianas), pendiente de contrastar con Config.** Falta el mapa de objetos por actuador en `knx-free` |
| 3 | Módulo A: catálogo de dispositivos con procedencia (fabricante, KNX Association, ficheros del usuario y datos públicos; ver `knx-free/README.md`) y cálculo de instalación (propuesta de dispositivos) | Pendiente |
| 4 | Flujo de diálogo ejecutable (preguntas en datos) y agente para la web | Pendiente |
| 5 | Aplicación sobre sistemas reales: bus KNX con Calimero y MCP existentes, siempre con simulación y revisión previas | Pendiente |
| 6 | `knx-free`: actualizar dispositivos al cambiar el programa de aplicación (informe de equivalencias y, después, fichero para una copia del proyecto) | Pendiente |
| 7 | `knx-free`: servidor MCP y agente local con IA abierta para mantener la instalación del cliente (actualizaciones, avisos de hardware) | Pendiente |

## Para producción

- **Estado recuperable**: la conversación termina siempre en una especificación versionada, exportable y reanudable.
- **Datos de clientes**: RGPD. Nada de proyectos reales en el repositorio ni en los ejemplos.
- **Programar no es instalar**: la lógica en Config o ETS es software, pero el cableado y el cuadro eléctrico requieren una persona cualificada según la normativa local.
- **Fuentes de terceros**: se guardan datos técnicos y enlaces, no copias de manuales. Se respetan las condiciones de cada web: parte de la documentación de Loxone y de Zennio bloquea el acceso automático, así que esos datos entran por exportaciones oficiales o los aporta la persona.
- **Precios**: orientativos y marcados como estimados, con país, fecha y fuente. Nunca se inventan.
- **Marcas**: «KNX», «Loxone» y los nombres de fabricantes pertenecen a sus titulares. Se revisan sus normas de uso antes de publicar el nombre del producto.

## Fuentes y herramientas relacionadas

- Base de conocimiento de Loxone: [EIB/KNX – Introducción](https://www.loxone.com/eses/kb/loxone-config-eibknx-introduccion/), [Información esencial](https://www.loxone.com/eses/kb/loxone-config-eibknx-informacion-esencial/), [Tipos de datos](https://www.loxone.com/eses/kb/loxone-config-eibknx-tipos-de-datos/) y [KNX Extension](https://www.loxone.com/eses/kb/knx-extension/).
- Fichas de producto de fabricantes KNX, por ejemplo Zennio: [MAXinBOX SHUTTER 4CH](https://www.zennio.com/es/producto/maxinbox-shutter-4ch/) y [Z50](https://www.zennio.com/product/z50/).
- Calimero (Java): pila KNX abierta para KNXnet/IP, USB, TP-UART y FT1.2.
- Config MCP de Loxone (desde Config 17.3, para partners).
- `knx-ai/knx-ets-mcp` y `NickoScope/nickol-knx-mcp`: servidores MCP para ETS.
- `xknxproject`, `xknx`: lectura de `.knxproj` y comunicación con el bus desde Python.

Comprueba en cada una la versión soportada y la licencia antes de depender de ella.

## Seguridad

- Trabaja siempre sobre **copias** de los proyectos ETS o Loxone.
- La carga a dispositivos reales (actuadores, Miniserver) la revisa y lanza una persona.
- No subas datos de clientes reales ni credenciales. Usa nombres ficticios en los ejemplos.

## Licencia

Pendiente. Si `knx-free` enlaza con Calimero, la licencia de esa librería condiciona la tuya: revisa su `LICENSE` antes de elegir.
