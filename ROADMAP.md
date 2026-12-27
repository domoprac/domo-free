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
