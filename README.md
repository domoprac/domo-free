# Domo-free

Soluciones de domótica profesional con **KNX** y **Loxone**: de la necesidad de la persona a la programación, **con el material que ya tiene instalado**, y con un agente que guía paso a paso.

> Este documento fija la **filosofía** del proyecto y cambia poco. El estado de cada pieza y las fases están en [`ROADMAP.md`](ROADMAP.md); los resultados de las pruebas, en [`pruebas/`](pruebas/).

## Para qué existe

En domótica profesional hay trabajo que hoy es lento, caro u opaco:

- En KNX la lógica vive repartida en parámetros y funciones lógicas anidadas dentro de los dispositivos, y muchas veces solo se comprueba en vivo.
- Cuando cambia el programa de aplicación de un dispositivo hay que reparametrizar y volver a enlazar todo: se hace pocas veces o resulta muy costoso para el usuario final.
- Loxone aporta lógica visual y simulación, pero montarla y enlazarla con KNX es manual y propenso a errores.

Domo-free busca **la mejor solución con lo que la persona ya tiene**, sin empezar de cero ni cambiar de marca.

## Las tres líneas de trabajo

| # | Línea | Qué resuelve |
|---|---|---|
| 1 | **Actualizar el programa de aplicación** de un dispositivo KNX | Pasar a una versión nueva conservando parámetros y enlaces de direcciones de grupo, algo que hoy se hace poco o cuesta mucho |
| 2 | **El Miniserver de Loxone como «inteligencia»** de un sistema KNX | KNX ejecuta y Loxone decide, con bloques de función visuales y simulación en real antes de cargar nada |
| 3 | **Hardware avanzado con gestión local por IA agéntica** | Configurar KNX **sin ETS en modo E** (E-mode, «Easy») desde un controlador de estancia fijo, acceder al bus con librerías abiertas como Calimero y mantener la instalación con agentes locales, dentro de la propia casa |

Las líneas 1 y 2 se exploran primero con **pruebas básicas** para medir los límites reales de cada sistema antes de prometer nada.

### Línea 3 · Asistente local que entiende el bus

La IA lee los telegramas del bus KNX (solo lectura) y, junto al listado de direcciones de grupo exportado de ETS, propone enlaces: qué actuador responde a qué pulsador, cuál es su estado y qué tipo de dato usa. Sobre ese modelo se pueden lanzar escenas y órdenes de voz en local.

Un prototipo con pantalla permitirá crear estancias, controles y direcciones propias. Se construye con hardware común (Raspberry Pi) y la pantalla será un producto comercial a elegir más adelante, con tres criterios: que se pueda comprar, que esté documentado y que funcione con la Pi.

**Alcance:** es un prototipo de investigación, no un producto comercial.

**Límites que conviene saber:**

- Un telegrama no lleva nombre, estancia ni tipo de dato. Sin el listado de ETS, las propuestas son hipótesis con un nivel de confianza.
- En dispositivos S-mode las direcciones de grupo se asignan con ETS, o reescribiendo sus tablas por el bus (línea 1) (por verificar). El modo E asigna direcciones automáticamente, pero solo a dispositivos E-mode. [Más información](https://support.knx.org/hc/en-us/articles/360000160020-Programming-modes).
- La IA no escribe en el bus por su cuenta: primero lectura, después una línea de pruebas, y siempre con confirmación humana.
- Los registros de telegramas son datos de la instalación y se quedan en local.

## Principios

1. **Con lo que la persona tiene.** Parte del actuador y del Miniserver que ya existen, no de un catálogo ajeno.
2. **Probado antes de afirmado.** Cada dato técnico lleva su estado: verificado en un ETS o un Config reales, o «por verificar». Nada se da por cierto porque lo diga un documento.
3. **Nunca sobre la instalación real.** Se trabaja con copias y proyectos de prueba. La carga a dispositivos la revisa y la lanza una persona.
4. **El agente guía; el código decide los datos.** Las direcciones, los tipos de dato y los pines los genera código determinista desde fuentes citadas, no un modelo de lenguaje.
5. **Abierto, local y sin datos de clientes.** Los ejemplos son ficticios. Los datos de una instalación real se quedan en local.

## Cómo se usa

La persona pide un resultado, por ejemplo *«un control de sombreado de persianas en Loxone Config con mis actuadores de persianas KNX»*, y dice qué hardware KNX usa y qué Miniserver tiene. Domo-free:

1. Convierte la petición en una **especificación** (YAML con esquema validable).
2. Calcula direcciones de grupo, objetos, valores y enlaces.
3. Entrega lo necesario para **ETS** (direcciones importables) y para **Loxone Config** (diseño de bloques y pasos de montaje).
4. Pide a la persona que importe, monte, simule y cuente el resultado.

### Quién hace qué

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

| Módulo | Pregunta que responde | ¿Propone dispositivos? |
|---|---|---|
| **A. Cálculo de instalación** | ¿Qué dispositivos necesito para estas entradas, salidas y presupuesto? | **Sí** |
| **B. Diseño y simulación** | Con estos dispositivos ya elegidos, ¿qué direcciones, bloques y enlaces necesito, y cómo lo pruebo antes de cargarlo? | **No**: parte del dispositivo elegido |

El módulo B arranca **de cero**: la persona no aporta direcciones ni esquemas, los propone el sistema.

### Diálogo guiado

Cada etapa termina con un **punto de aprobación** y se puede volver atrás sin perder lo respondido.

| Etapa | El agente pregunta | El sistema genera |
|---|---|---|
| 0. Proyecto | ¿KNX, Loxone o mixto? ¿Qué Miniserver y qué versión de ETS? ¿Convención de grupos principales? | Sección `project` |
| 1. Espacios | ¿Qué plantas y estancias hay? | `rooms` |
| 2. Funciones | Por estancia, ¿qué debe hacer? Una función cada vez | `functions`, con criterios de aceptación |
| 3. Dispositivos | ¿Qué actuador o sensor usas para esta función? | Dispositivo y canal asignados |
| 4. Direcciones KNX | ¿Aceptas esta numeración o la cambias? | Tabla de direcciones y ficheros para ETS |
| 5. Lógica Loxone | ¿Qué debe decidir el Miniserver? | Esquema de bloques, objetos, enlaces y pasos |
| 6. Simulación | ¿Qué resultado dio cada caso de prueba? | Casos de prueba y ajustes |
| 7. Puesta en marcha | ¿Copia hecha? ¿Cargado? ¿Funciona en real? | Lista de comprobación y documento final |

### Reglas del agente

1. **Propone antes de preguntar**, con un valor por defecto razonable.
2. **Una pregunta cada vez**, o un grupo corto de respuestas cerradas. No pregunta lo que ya puede deducir.
3. **Cada respuesta actualiza la especificación**, se valida de inmediato y se muestra qué ha cambiado.
4. **Lo no verificado se marca como «por verificar»**; los datos técnicos los genera el código.
5. **«No lo sé» no bloquea**: propone un valor y lo deja para confirmar.
6. **Las acciones manuales cuentan como respuestas**: da la instrucción exacta y pide el resultado.
7. Habla en el idioma de la persona.

### Ejemplo

```
Agente:  ¿Qué actuador de persianas vas a usar?
Usuario: Un Zennio MAXinBOX 8 (ZN1IO-MB8).
Agente:  Tiene 8 salidas, o sea 4 persianas. ¿Cómo se llaman y en qué estancias están?
Usuario: Comedor, despacho, biblioteca y habitación de invitados.
Agente:  ¿En qué grupo principal quieres sus direcciones? Propongo el 4.
Usuario: Vale, el 4.
Agente:  Te genero las direcciones con su tipo de dato. ¿Las revisas? [tabla]
Usuario: Bien. Las he importado en ETS sin errores.
Agente:  Ahora el Miniserver: ¿quieres que las persianas bajen solas según el sol?
...
```

## Qué entrega cada sistema

### KNX

Direcciones de grupo con su tipo de dato (DPT) en ficheros que importa ETS, a partir del actuador ya elegido. A medio plazo, mapa de objetos por actuador concreto y migración de dispositivos cuando cambia el programa de aplicación.

### Loxone

Loxone Config se programa con bloques en una aplicación de escritorio, y no se sabe todavía qué admite importar de fuera. Por eso el sistema ofrece **tres vías, de menor a mayor riesgo**, y cada una se prueba antes de pasar a la siguiente:

| Vía | Qué contiene | Estado de verificación |
|---|---|---|
| **1. Receta guiada** | Objetos KNX a crear, enlaces pin a objeto, esquema de bloques, pasos de montaje y casos de prueba | Base del proyecto |
| **2. Plantillas XML** | Lo que Config importa (dispositivos y objetos) | Por verificar qué cubre |
| **3. Proyecto generado** | Fichero de proyecto producido por programa, solo como experimento sobre una **copia vacía de pruebas** | Experimental. Nunca sobre el proyecto real |

## Componentes del repositorio

| Componente | Qué hace |
|---|---|
| [`spec/`](spec/) | Especificación común del proyecto (esquema, ejemplos, validador) |
| [`knx-free/`](knx-free/) | KNX: direcciones de grupo para ETS |
| [`loxone-free/`](loxone-free/) | Loxone: pasos guiados y diseño de bloques con su unión a KNX |

## Para producción

- **Estado recuperable**: la conversación termina siempre en una especificación versionada, exportable y reanudable.
- **Datos de clientes**: RGPD. Nada de proyectos reales en el repositorio ni en los ejemplos.
- **Programar no es instalar**: la lógica en Config o ETS es software, pero el cableado y el cuadro eléctrico requieren una persona cualificada según la normativa local.
- **Fuentes de terceros**: se guardan datos técnicos y enlaces, no copias de manuales. Se respetan las condiciones de cada web; lo que no se puede leer automáticamente entra por exportaciones oficiales o lo aporta la persona.
- **Precios**: orientativos y marcados como estimados, con país, fecha y fuente. Nunca se inventan.
- **Marcas**: «KNX», «Loxone» y los nombres de fabricantes pertenecen a sus titulares. Se revisan sus normas de uso antes de publicar el nombre del producto.

## Seguridad

- Trabaja siempre sobre **copias** de los proyectos ETS o Loxone.
- La carga a dispositivos reales (actuadores, Miniserver) la revisa y lanza una persona.
- No subas datos de clientes reales ni credenciales. Usa nombres ficticios en los ejemplos.

## Uso rápido

```bash
pip install -r spec/requirements.txt pytest

python spec/tools/validate.py spec/examples/casa-ejemplo.yaml
python knx-free/generate.py spec/examples/casa-ejemplo.yaml -o out/knx
python loxone-free/generate_steps.py spec/examples/casa-ejemplo.yaml -o out/loxone

python -m pytest spec/tests knx-free/tests loxone-free/tests
```

## Fuentes y herramientas relacionadas

- Base de conocimiento de Loxone: [EIB/KNX – Introducción](https://www.loxone.com/eses/kb/loxone-config-eibknx-introduccion/), [Información esencial](https://www.loxone.com/eses/kb/loxone-config-eibknx-informacion-esencial/), [Tipos de datos](https://www.loxone.com/eses/kb/loxone-config-eibknx-tipos-de-datos/), [KNX Extension](https://www.loxone.com/eses/kb/knx-extension/) y [Plantillas](https://www.loxone.com/eses/kb/plantillas/).
- Fichas de producto de fabricantes KNX, por ejemplo Zennio.
- Calimero (Java): pila KNX abierta para KNXnet/IP, USB, TP-UART y FT1.2.
- Config MCP de Loxone (desde Config 17.3, para partners), `knx-ai/knx-ets-mcp` y `NickoScope/nickol-knx-mcp` (servidores MCP para ETS), `xknxproject` y `xknx` (lectura de `.knxproj` y bus KNX desde Python).
- KNX2LOX (comercial): importa direcciones de grupo de ETS a un proyecto de Loxone Config.

Comprueba en cada una la versión soportada y la licencia antes de depender de ella.

## Licencia

Pendiente. Si `knx-free` enlaza con Calimero, la licencia de esa librería condiciona la tuya: revisa su `LICENSE` antes de elegir.
