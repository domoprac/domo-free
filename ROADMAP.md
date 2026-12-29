# Hoja de ruta de Domo-free

Estado de cada pieza y fases del proyecto; la filosofía y el uso están en [`README.md`](README.md).

## Estado actual y lo previsto

| Pieza | Hoy | Previsto |
|---|---|---|
| Especificación | Esquema v0.2: estancias, funciones, escenas y dispositivos elegidos (`devices`), con validación de canales | Más tipos de función y catálogo de dispositivos |
| KNX | Direcciones por tipo de función | Direcciones por actuador elegido |
| Loxone | Pasos guiados (borrador) y diseño de bloques para persianas: objetos KNX, enlaces, esquema y casos de prueba | Más tipos de función y pines verificados con Config |
| Catálogos | No existen | Dispositivos y bloques, cada entrada con fuente, fecha y estado de verificación |
| Agente | Descrito en README.md | Flujo de preguntas en datos y agente conectado a la web |
| Mantenimiento de la instalación | No existe | Migración de dispositivos al cambiar de programa de aplicación y agente local con servidor MCP |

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

## Línea 3 · Asistente local (propuesta)

Plataforma de referencia: Raspberry Pi 4 como cerebro, conectada por tunneling IP en solo lectura; Raspberry Pi 3 para la interfaz del prototipo.

| Etapa | Objetivo | Criterio de «hecho» |
|---|---|---|
| L3.0 | Lector y descodificador de telegramas | Reproduce un diagnóstico real sin ayuda manual |
| L3.1 | Modelo de estancias y controles desde ETS, con DPT | Una instalación ficticia se entiende de punta a punta |
| L3.2 | Escenas y voz local, en línea de pruebas | Escena de 3 persianas lanzada por voz |
| L3.3 | Prototipo con pantalla (Pi 3 + Pi 4) | Crea y exporta 5 direcciones nuevas |
| L3.4 | Estudio del modo E como controlador | Decisión escrita: sí o no, y por qué |
| L3.5 | S-mode sin ETS | Depende de la línea 1 |
| L3.6 (opcional) | Transferencia del MCP a un fabricante | Solo si pasan L3.0–L3.4; incluye revisar la licencia |

Decisiones abiertas:

- Voz local: reutilizar la integración KNX de Home Assistant o construir una propia.
- Modelo: API durante el desarrollo, solo con datos ficticios o anonimizados; los telegramas reales no salen de local.
- Licencia: la pila KNX abierta habitual es GPL-3.0; decidirlo antes de que haya mucho código.

Referencias: [pila KNX abierta](https://github.com/OpenKNX/knx) · [knxd](https://github.com/knxd/knxd) · [integración KNX de Home Assistant](https://www.home-assistant.io/integrations/knx)
