# Domo-free: contexto para el agente

Lee este fichero al empezar. Resume lo decidido en la conversación de diseño, para continuar el trabajo desde Claude Code (por ejemplo, en Orca) sin perder el hilo. Lo detallado está en `README.md`, `knx-free/README.md` y `loxone-free/README.md`.

## Qué es

Producto (SaaS, a futuro) donde un agente guía con preguntas y respuestas desde la necesidad del cliente hasta la programación de instalaciones KNX y Loxone. En este repositorio está la base de generación: una especificación común y generadores deterministas.

Principio: **el agente propone y explica, el código genera y valida, la persona aprueba y ejecuta lo manual.** El agente nunca inventa direcciones, tipos de dato ni pines.

## Estructura

```
spec/          esquema (v0.2), ejemplos y validador
knx-free/      direcciones de grupo para ETS (generate.py, mapping.yaml)
loxone-free/   pasos guiados (generate_steps.py) y diseño de bloques (design.py, blocks.yaml)
```

## Comandos

```bash
pip install -r spec/requirements.txt pytest
python -m pytest spec/tests knx-free/tests loxone-free/tests
python spec/tools/validate.py spec/examples/persianas-zennio.yaml
python knx-free/generate.py spec/examples/persianas-zennio.yaml -o out/knx
python loxone-free/design.py spec/examples/persianas-zennio.yaml -o out/loxone
```

## Estado

| Pieza | Estado |
|---|---|
| `spec` | Hecha. Incluye `devices` y validación de canales |
| `knx-free` | XML de direcciones probado con ETS 5.7.7 (14 direcciones importadas, DPT correctos). El CSV no está probado |
| `loxone-free` pasos guiados | Borrador, parcialmente contrastado con capturas de Config |
| `loxone-free` diseño de bloques | Primera versión solo para persianas (bloque «Sombreado KNX») |
| Catálogo de hardware, agente, servidor MCP | Solo documentados en los README |

## Lo verificado y lo supuesto

Verificado con evidencia:

- ETS rechaza la dirección `0/0/0` y los rangos que empiezan en 0. El generador ya lo evita.
- Zennio MAXinBOX 8, objeto Subir/Bajar: 0 = subir, 1 = bajar. Tiene además un objeto de movimiento invertido con la polaridad contraria (visto en una captura de ETS).
- Nombres de pestañas, categorías de bloques y nodos del árbol de Loxone Config que aparecen en `loxone-free/blocks.yaml` y en los README.

Supuesto, marcado con ⚠ en las salidas:

- El **significado** de los pines Po, Pc, Pos, Lo y So del bloque «Sombreado KNX».
- El tipo del desplegable de Config para los objetos de subir/bajar y parar.
- Que 0 % sea persiana arriba.
- Qué objetos (parada, posición) ofrece cada actuador, hasta leer su `.knxprod` o sus parámetros.

## Reglas de trabajo

1. Responde en **español**.
2. **Puntos de aprobación**: haz entregas pequeñas y espera confirmación antes de la siguiente fase.
3. **Nunca toques la instalación real**: no cargues al Miniserver, no descargues a dispositivos, no pulses «Programar» en ETS. Se trabaja sobre copias, y la carga la lanza siempre la persona.
4. Si usas git: propón el mensaje de commit y espera confirmación antes de `git push`.
5. No inventes datos técnicos. Si no hay fuente, márcalo como supuesto.
6. Fuentes de terceros: se enlazan, no se copian. No se extraen datos saltándose bloqueos ni condiciones de uso. Los precios, si los hay, son orientativos y llevan país, fecha y fuente.
7. No subas datos de clientes ni de la instalación real al repositorio. Los datos de la instalación del autor están en `CONTEXTO-INSTALACION.local.md`, que **no se versiona** (`*.local.md` está en `.gitignore`). Léelo si existe.
8. Marcas: «KNX», «Loxone» y los fabricantes son de sus titulares. Antes de publicar el nombre del producto hay que consultar sus normas de uso.

## Siguientes pasos

1. Ver los **parámetros** de un canal de persiana del MAXinBOX 8 (qué objetos de parada y posición se pueden habilitar). Decide el diseño de Loxone.
2. Exportar el `.knxprod` del MAXinBOX 8 y leerlo en local, para sacar el mapa real de objetos por actuador.
3. Observar sin riesgo en Config: Monitor KNX/EIB al pulsar subir y bajar, y la ayuda (i) del bloque «Sombreado KNX». Sirve para confirmar pines y polaridad.
4. Caso piloto: mejorar la escena de persianas de verano desde el Miniserver (ver `CONTEXTO-INSTALACION.local.md`).
5. Modelo de dispositivos: distinguir salidas físicas y canales funcionales (un MAXinBOX 8 tiene 8 salidas y hace 4 persianas).
6. Esquema del catálogo de hardware con procedencia de cada dato.
7. Cambiar el ejemplo `persianas-zennio.yaml` para que use el dispositivo real del autor.
