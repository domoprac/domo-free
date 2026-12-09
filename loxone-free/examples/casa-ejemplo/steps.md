# Pasos guiados en Loxone Config: Casa ejemplo

Total: **26** pasos (13 con nombres de menú verificados en una captura de Config, 13 por verificar).

Trabaja sobre una **copia** del proyecto y prueba siempre en simulación antes de cargar al Miniserver. Los pasos marcados con ⚠ usan nombres de bloques o menús que conviene confirmar en tu versión de Config.

## Preparación

- [ ] **Paso 1.** Haz una copia de seguridad del proyecto antes de tocar nada
  - **Dónde:** Pestaña Herramientas > Copias Seguridad Proyecto
  - **Resultado esperado:** Se crea una copia del proyecto actual
  - **Comprobación:** La copia aparece con la fecha y hora de hoy

## Estancia: Salón

- [ ] **Paso 2.** Crea el espacio «Salón» si no existe ya
  - **Dónde:** Árbol Periferia > Espacios, Categorías y Cuadros eléctricos
  - **Resultado esperado:** El espacio aparece en el árbol
  - **Comprobación:** El nombre coincide con la especificación: Salón
- [ ] **Paso 3.** Crea una página de programa para «Salón» y llámala «1-Salón»
  - **Dónde:** Pestaña Herramientas > Nueva Página
  - **Resultado esperado:** La página aparece en las pestañas de páginas, en la parte inferior
  - **Comprobación:** El nombre de la página es 1-Salón

## Estancia: Dormitorio principal

- [ ] **Paso 4.** Crea el espacio «Dormitorio principal» si no existe ya
  - **Dónde:** Árbol Periferia > Espacios, Categorías y Cuadros eléctricos
  - **Resultado esperado:** El espacio aparece en el árbol
  - **Comprobación:** El nombre coincide con la especificación: Dormitorio principal
- [ ] **Paso 5.** Crea una página de programa para «Dormitorio principal» y llámala «2-Dormitorio principal»
  - **Dónde:** Pestaña Herramientas > Nueva Página
  - **Resultado esperado:** La página aparece en las pestañas de páginas, en la parte inferior
  - **Comprobación:** El nombre de la página es 2-Dormitorio principal

## Función: Salón · Luz de techo

- [ ] **Paso 6.** Identifica la salida regulable de «Luz de techo»: actuador (canal A1)
  - **Dónde:** Árbol Periferia > tu Miniserver > Salidas regulables, o la extensión del regulador (pestaña Añadir dispositivo)
  - **Resultado esperado:** Sabes qué canal regula la luz
  - **Comprobación:** Anotas el nombre del canal para conectarlo después
- [ ] **Paso 7.** Añade el bloque de iluminación en la página «1-Salón» ⚠
  - **Dónde:** Pestaña Bloques de funciones > Iluminación (busca «Controlador de iluminación» / Lighting Controller)
  - **Resultado esperado:** El bloque aparece en la página
  - **Comprobación:** Lo nombras «Luz de techo»
- [ ] **Paso 8.** Conecta la entrada (pulsador) y la salida regulable (actuador (canal A1)) al bloque ⚠
  - **Dónde:** Página «1-Salón»
  - **Resultado esperado:** El bloque queda conectado sin entradas huérfanas
  - **Comprobación:** Cada conexión corresponde a un elemento de la especificación
- [ ] **Paso 9.** Ajusta el nivel mínimo de regulación a 10 % ⚠
  - **Dónde:** Propiedades del bloque o de la salida regulable
  - **Resultado esperado:** La luz no baja de ese nivel
  - **Comprobación:** En simulación o en vivo, el mínimo es 10 %
- [ ] **Paso 10.** Ajusta el encendido suave a 1 s ⚠
  - **Dónde:** Propiedades del bloque o de la salida regulable
  - **Resultado esperado:** El encendido tarda ese tiempo en alcanzar el nivel
  - **Comprobación:** El tiempo es 1 s
- [ ] **Paso 11.** Prueba «Luz de techo» en simulación
  - **Dónde:** Pestaña Simulación
  - **Resultado esperado:** El comportamiento coincide con la necesidad: Quiero poder bajar la luz del salón para ver la tele.
  - **Comprobación:** Regula de forma continua entre el mínimo y el 100 %.; Recuerda el último nivel al encender.

## Función: Salón · Persiana ventanal

- [ ] **Paso 12.** Identifica las salidas de subida y bajada de «Persiana ventanal»: sin definir en la especificación
  - **Dónde:** Árbol Periferia > tu Miniserver > Salidas digitales, o la extensión del actuador (pestaña Añadir dispositivo)
  - **Resultado esperado:** Sabes qué dos canales mueven la persiana
  - **Comprobación:** Anotas cuál sube y cuál baja
- [ ] **Paso 13.** Añade el bloque de persiana en la página «1-Salón» ⚠
  - **Dónde:** Pestaña Bloques de funciones > Sombreado (busca «Persiana automática» / Automatic Blinds)
  - **Resultado esperado:** El bloque aparece en la página
  - **Comprobación:** Lo nombras «Persiana ventanal»
- [ ] **Paso 14.** Conecta la entrada (sin definir en la especificación) y las salidas de subida y bajada al bloque ⚠
  - **Dónde:** Página «1-Salón»
  - **Resultado esperado:** El bloque queda conectado sin entradas huérfanas
  - **Comprobación:** Subida y bajada no están cruzadas
- [ ] **Paso 15.** Ajusta el tiempo de recorrido a 38 s ⚠
  - **Dónde:** Propiedades del bloque de persiana
  - **Resultado esperado:** El bloque conoce el recorrido completo
  - **Comprobación:** El tiempo es 38 s
- [ ] **Paso 16.** Prueba «Persiana ventanal» en simulación
  - **Dónde:** Pestaña Simulación
  - **Resultado esperado:** El comportamiento coincide con la necesidad: Que baje sola cuando da el sol fuerte por la tarde.
  - **Comprobación:** Se detiene al recibir una nueva pulsación durante el recorrido.

## Función: Dormitorio principal · Termostato dormitorio

- [ ] **Paso 17.** Identifica el sensor de temperatura y la salida de calor/frío de «Termostato dormitorio»: sin definir en la especificación; sin definir en la especificación
  - **Dónde:** Árbol Periferia > tu Miniserver > Entradas analógicas (sensor) y Salidas digitales o regulables (válvula)
  - **Resultado esperado:** Sabes qué canales usa la zona
  - **Comprobación:** Anotas sensor y válvula
- [ ] **Paso 18.** Añade el bloque de regulación de habitación en la página «2-Dormitorio principal» ⚠
  - **Dónde:** Pestaña Bloques de funciones > Clima (busca «Regulador inteligente de habitación» / Intelligent Room Controller)
  - **Resultado esperado:** El bloque aparece en la página
  - **Comprobación:** Lo nombras «Termostato dormitorio»
- [ ] **Paso 19.** Conecta el sensor de temperatura y la salida de la válvula al bloque ⚠
  - **Dónde:** Página «2-Dormitorio principal»
  - **Resultado esperado:** El bloque queda conectado sin entradas huérfanas
  - **Comprobación:** La temperatura medida llega al bloque
- [ ] **Paso 20.** Fija la temperatura de consigna por defecto en 19 °C ⚠
  - **Dónde:** Propiedades del bloque de regulación
  - **Resultado esperado:** La zona arranca con esa consigna
  - **Comprobación:** La consigna es 19 °C
- [ ] **Paso 21.** Selecciona el modo de funcionamiento: heating ⚠
  - **Dónde:** Propiedades del bloque de regulación
  - **Resultado esperado:** El bloque solo actúa en el modo elegido
  - **Comprobación:** Modo = heating
- [ ] **Paso 22.** Prueba «Termostato dormitorio» en simulación
  - **Dónde:** Pestaña Simulación
  - **Resultado esperado:** El comportamiento coincide con la necesidad: Noches frescas, 19 grados para dormir.
  - **Comprobación:** Comprueba cada entrada y cada salida de la función

## Escena: Ver la tele

- [ ] **Paso 23.** Crea la escena «Ver la tele» con estas acciones ⚠
  - Salón · Luz de techo: 20
  - Salón · Persiana ventanal: 100
  - **Dónde:** Página de programa correspondiente; las escenas de iluminación suelen definirse en el bloque de iluminación, y las demás acciones, con los valores de entrada del bloque de cada función
  - **Resultado esperado:** Al activar la escena, cada función toma el valor indicado
  - **Comprobación:** Los valores de la lista se cumplen en simulación

## Cierre

- [ ] **Paso 24.** Repasa el proyecto completo en simulación
  - **Dónde:** Pestaña Simulación
  - **Resultado esperado:** Todas las funciones responden y no hay conexiones sueltas
  - **Comprobación:** Has marcado como hechas todas las comprobaciones anteriores
- [ ] **Paso 25.** Guarda el proyecto y haz una copia de seguridad final
  - **Dónde:** Pestaña Herramientas > Copias Seguridad Proyecto
  - **Resultado esperado:** Queda una copia del estado que vas a cargar
  - **Comprobación:** La copia aparece con la fecha y hora de hoy
- [ ] **Paso 26.** Carga el proyecto en el Miniserver solo cuando la simulación sea correcta ⚠
  - **Dónde:** Barra superior de Config (botón de guardar en el Miniserver)
  - **Resultado esperado:** El Miniserver recibe la configuración
  - **Comprobación:** Compruebas el funcionamiento real, función por función
