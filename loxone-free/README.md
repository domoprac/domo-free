# Loxone-free

Componente Loxone de Domo-free. El usuario describe lo que quiere con sus palabras y la IA, a partir de la especificación de `spec/`, **programa el sistema o le entrega los pasos en una secuencia sencilla** para que lo programe él mismo, sin necesitar un profesional.

> Estado: **planificado**. Aún no hay código.

## Dos modos de uso

| Modo | Qué hace la IA | Qué hace el usuario | Requisito |
|---|---|---|---|
| **A. Automático** | Crea dispositivos y lógica en Loxone Config a través del Config MCP, probando antes en simulación | Revisa el resultado y lanza la carga al Miniserver | Config 17.3 o superior con el agente MCP activado |
| **B. Guiado** | Genera una secuencia numerada de pasos para hacerlos a mano en Config | Sigue los pasos y marca cada comprobación | Solo Loxone Config |

El modo B es la base: funciona sin depender del MCP y sirve también como documentación de lo que hace el modo A.

## Flujo

```
instrucción del usuario ─► spec/ (YAML validado) ─┬─► modo A: Config MCP ─► simulación ─► revisión ─► carga
                                                  └─► modo B: secuencia de pasos ─► el usuario ejecuta y comprueba
```

## Formato de la secuencia guiada (borrador)

Cada paso es pequeño, tiene un resultado esperable y una comprobación. Si la comprobación falla, el usuario sabe exactamente dónde se rompió.

```yaml
steps:
  - id: 1
    function: salon_luz_techo
    action: "Añadir el dispositivo de regulación del salón en el árbol de periferia"
    where: "Loxone Config > Periferia"
    inputs: { name: "Salón luz techo", channel: "A1" }
    expected: "El dispositivo aparece con su canal de salida regulable"
    check: "Nombre y canal coinciden con la especificación"
  - id: 2
    function: salon_luz_techo
    action: "Añadir un bloque de iluminación y conectar la salida al canal A1"
    where: "Loxone Config > Programa"
    expected: "El bloque queda conectado y sin entradas huérfanas"
    check: "Probar en simulación: pulsación corta enciende, larga regula"
```

El ejemplo es ilustrativo. Los nombres exactos de menús y bloques hay que ajustarlos a la versión de Config que use cada persona.

## Alcance previsto

| Fase | Entregable |
|---|---|
| 2 | Generador de la secuencia guiada (modo B) desde la especificación: lista de dispositivos, bloques, conexiones y comprobaciones por función |
| 3 | Modo A con el Config MCP, siempre con simulación previa y confirmación del usuario |

## Límites a tener claros

- **Programar no es instalar.** La lógica en Config es software; el cableado, el cuadro eléctrico y la puesta en marcha de la instalación eléctrica siguen requiriendo una persona cualificada según la normativa local.
- **Hay que comprobar quién puede usar el Config MCP.** La documentación de Loxone lo presenta como herramienta para partners, y no está claro si un usuario final puede activarlo. Se verifica antes de prometer el modo A.
- **Probar siempre en simulación** antes de cargar al Miniserver, y trabajar sobre una copia del proyecto.
- Calimero es solo KNX y no se usa aquí.
