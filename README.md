# Domo-free

Del **deseo del cliente** a la **programación** de instalaciones domóticas KNX y Loxone, con un agente que guía paso a paso y herramientas abiertas.

El destino es un **producto web (SaaS)**: la persona conversa con un agente que le hace preguntas, va construyendo la solución con sus respuestas y le entrega lo necesario para montarla, simularla y comprobarla antes de tocar la instalación real.

> Estado: la base de generación está hecha (especificación común, direcciones KNX para ETS, pasos guiados de Loxone en borrador). El agente y la web están por construir. Este documento fija cómo debe funcionar.

## Componentes del repositorio

| Componente | Qué hace | Estado |
|---|---|---|
| [`spec/`](spec/) | Especificación común del proyecto (esquema, ejemplo, validador) | Fase 1 hecha |
| [`knx-free/`](knx-free/) | KNX: direcciones de grupo para ETS 5.x | Fase 2a hecha, XML probado con ETS 5.7.7 |
| [`loxone-free/`](loxone-free/) | Loxone: pasos guiados para Config; esquema de bloques en la siguiente fase | Fase 2b en borrador |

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

- **Hoy**: plantillas por tipo de función (`knx-free/mapping.yaml`), probadas con ETS 5.7.7.
- **Previsto (Fase 2c)**: mapa de objetos por actuador concreto, tomado de su programa de aplicación o de su exportación de ETS.

### Loxone

Loxone Config se programa con bloques en una aplicación de escritorio y no se maneja desde fuera (el Config MCP podría hacerlo, por verificar). Por eso el sistema **muestra cómo hacerlo** en lugar de hacerlo:

| Entregable | Qué contiene |
|---|---|
| **Objetos KNX a crear** | En Periferia, bajo Línea KNX/EIB: nombre según tu convención, dirección de grupo, tipo de dato y sentido (sensor o actuador) |
| **Enlaces** | Qué pin de qué bloque va con qué objeto |
| **Esquema de bloques** | El diagrama de bloques y sus uniones |
| **Pasos de montaje** | Secuencia numerada con comprobación en cada paso (ya generada en borrador) |
| **Casos de prueba** | Qué activar en la simulación de Config y qué resultado esperar |

## Estado actual y lo previsto

| Pieza | Hoy | Previsto |
|---|---|---|
| Especificación | Esquema v0.1 con estancias, funciones y escenas | Sección `devices` con el dispositivo y el canal de cada función |
| KNX | Direcciones por tipo de función | Direcciones por actuador elegido |
| Loxone | Pasos guiados, nombres de menú verificados en parte | Esquema de bloques, objetos KNX, enlaces y casos de prueba |
| Catálogos | No existen | Dispositivos y bloques, cada entrada con fuente, fecha y estado de verificación |
| Agente | Este documento | Flujo de preguntas en datos y agente conectado a la web |

## Uso rápido

```bash
pip install -r spec/requirements.txt pytest

python spec/tools/validate.py spec/examples/casa-ejemplo.yaml
python knx-free/generate.py spec/examples/casa-ejemplo.yaml -o out/knx
python loxone-free/generate_steps.py spec/examples/casa-ejemplo.yaml -o out/loxone

python -m pytest knx-free/tests loxone-free/tests
```

## Hoja de ruta

Cada fase termina con una revisión antes de pasar a la siguiente.

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Esquema de especificación común, ejemplo y validador | **Hecha** |
| 2a | `knx-free`: direcciones de grupo en XML/CSV importable en ETS | **Hecha, XML probado con ETS 5.7.7** |
| 2b | `loxone-free`: pasos guiados de montaje | **Borrador, pendiente de contrastar con Config** |
| 2c | `loxone-free`: esquema de bloques, objetos KNX y enlaces con los pines, casos de simulación. `knx-free`: direcciones desde el actuador elegido | **Siguiente** |
| 3 | Módulo A: catálogo de dispositivos con fuente y cálculo de instalación (propuesta de dispositivos) | Pendiente |
| 4 | Flujo de diálogo ejecutable (preguntas en datos) y agente para la web | Pendiente |
| 5 | Aplicación sobre sistemas reales: bus KNX con Calimero y MCP existentes, siempre con simulación y revisión previas | Pendiente |

## Para producción

- **Estado recuperable**: la conversación termina siempre en una especificación versionada, exportable y reanudable.
- **Datos de clientes**: RGPD. Nada de proyectos reales en el repositorio ni en los ejemplos.
- **Programar no es instalar**: la lógica en Config o ETS es software, pero el cableado y el cuadro eléctrico requieren una persona cualificada según la normativa local.
- **Fuentes de terceros**: se guardan datos técnicos y enlaces, no copias de manuales. Se respetan las condiciones de cada web: parte de la documentación de Loxone y de Zennio bloquea el acceso automático, así que esos datos entran por exportaciones oficiales o los aporta la persona.
- **Precios**: son datos de distribuidor, siempre con fecha. Nunca se inventan.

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
