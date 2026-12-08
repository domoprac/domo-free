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

En `examples/casa-ejemplo/` hay una salida ya generada.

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

## Siguiente fase

Calimero (Java) para acceso al bus con hardware independiente. Calimero da acceso al bus y gestión de dispositivos, pero no sustituye a ETS para parametrizar dispositivos de fabricantes. Revisa su licencia antes de elegir la de este repositorio.
