# Domo-free

Del **deseo del cliente** a la **programación** de instalaciones domóticas, con herramientas abiertas y sin depender de hardware de un solo fabricante donde sea posible.

Un solo repositorio, un componente por sistema:

| Componente | Sistema | Estado |
|---|---|---|
| [`spec/`](spec/) | Especificación común (esquema, ejemplo, validador) | Fase 1 hecha, pendiente de revisión |
| [`knx-free/`](knx-free/) | KNX: direcciones de grupo para ETS 5.5 (hecho) y acceso al bus con hardware independiente (Calimero, pendiente) | Fase 2 hecha, pendiente de revisión |
| [`loxone-free/`](loxone-free/) | Loxone: la IA programa en Config o entrega pasos guiados para quien no es profesional | Planificado |

## Idea

```
necesidad del cliente ──► spec/ (YAML validado) ──┬──► knx-free    ──► ETS 5.5 / bus KNX
                                                  └──► loxone-free ──► Loxone Config / Miniserver
```

La especificación describe **qué** debe hacer la instalación. Cada componente la traduce a **cómo** se programa en su sistema.

## Uso rápido (Fase 1)

```bash
pip install -r spec/requirements.txt
python spec/tools/validate.py spec/examples/casa-ejemplo.yaml
```

Salida esperada: `Especificación válida.`

El validador comprueba el esquema y las referencias cruzadas (estancias, funciones, escenas, `id` repetidos).

## Hoja de ruta

Cada fase termina con una revisión antes de pasar a la siguiente.

| Fase | Contenido | Estado |
|---|---|---|
| 1 | Esquema de especificación común, ejemplo y validador | **Hecha (pendiente de revisión)** |
| 2a | `knx-free`: direcciones de grupo en XML/CSV importable en ETS | **Hecha (pendiente de revisión)** |
| 2b | `loxone-free`: secuencia guiada de pasos (dispositivos, bloques, conexiones y comprobaciones) | Pendiente |
| 3 | Aplicación sobre sistemas reales: bus KNX con Calimero, y MCP existentes (ETS, Loxone Config MCP), siempre con simulación y revisión previas | Pendiente |

## Herramientas relacionadas

Domo-free las complementa, no las sustituye:

- Calimero (Java): pila KNX abierta para acceso por KNXnet/IP, USB, TP-UART y FT1.2.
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

## Publicar en GitHub

```bash
cd domo-free
git init
git add .
git commit -m "Fase 1: esquema de especificación común v0.1"
git branch -M main
git remote add origin https://github.com/<tu-usuario>/domo-free.git
git push -u origin main
```

Crea antes el repositorio vacío en GitHub (sin README ni licencia) y sustituye `<tu-usuario>`.
