# Diseño de bloques Loxone: Persianas con actuador KNX de 4 canales

**4** funciones con diseño y **16** objetos KNX a crear. Trabaja sobre una copia del proyecto y prueba siempre en simulación antes de cargar al Miniserver.

Los datos marcados con ⚠ son supuestos que hay que confirmar en tu Config (tipos de dato del desplegable, significado de los pines, polaridad).

## PERSIANA 1 SALON VENTANAL SUR-OESTE

Actuador: Zennio MAXinBOX SHUTTER 4CH, canal 1.

### Esquema

```mermaid
flowchart LR
  f1b["Sombreado KNX<br/>PERSIANA 1 SALON VENTANAL SUR-OESTE"]
  f1i0["Pulsador subir"] -->|Po| f1b
  f1i1["Pulsador bajar"] -->|Pc| f1b
  f1b -->|Lo| f1o0["PERSIANA 1 SALON VENTANAL SUR-OESTE - SUBIR/BAJAR<br/>4/0/0 · DPT 1.008"]
  f1b -->|So| f1o1["PERSIANA 1 SALON VENTANAL SUR-OESTE - PARAR/PASO<br/>4/0/1 · DPT 1.007"]
  f1b -->|Pos| f1o2["PERSIANA 1 SALON VENTANAL SUR-OESTE - POSICION<br/>4/0/2 · DPT 5.001"]
  f1o3["PERSIANA 1 SALON VENTANAL SUR-OESTE - ESTADO<br/>4/0/3 · DPT 5.001"] -->|Pos| f1b
```

### Objetos KNX a crear

| Nombre | Espacio | Categoría | Tipo en Config | Dirección | DPT | Sentido |
|---|---|---|---|---|---|---|
| PERSIANA 1 SALON VENTANAL SUR-OESTE - SUBIR/BAJAR | Salón | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/0 | 1.008 | Actuador (salida) |
| PERSIANA 1 SALON VENTANAL SUR-OESTE - PARAR/PASO | Salón | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/1 | 1.007 | Actuador (salida) |
| PERSIANA 1 SALON VENTANAL SUR-OESTE - POSICION | Salón | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/2 | 5.001 | Actuador (salida) |
| PERSIANA 1 SALON VENTANAL SUR-OESTE - ESTADO | Salón | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/3 | 5.001 | Sensor (entrada) |

### Enlaces

| Pin del bloque | Sentido | Objeto | Dirección | Significado del pin |
|---|---|---|---|---|
| Lo | bloque → objeto | PERSIANA 1 SALON VENTANAL SUR-OESTE - SUBIR/BAJAR | 4/0/0 | orden de movimiento largo (subir/bajar) ⚠ |
| So | bloque → objeto | PERSIANA 1 SALON VENTANAL SUR-OESTE - PARAR/PASO | 4/0/1 | orden corta (parar o paso) ⚠ |
| Pos | bloque → objeto | PERSIANA 1 SALON VENTANAL SUR-OESTE - POSICION | 4/0/2 | posición objetivo ⚠ |
| Pos | objeto → bloque | PERSIANA 1 SALON VENTANAL SUR-OESTE - ESTADO | 4/0/3 | posición actual (realimentación) ⚠ |
| Po | entrada → bloque | Pulsador subir (tu entrada) | – | pulsador subir ⚠ |
| Pc | entrada → bloque | Pulsador bajar (tu entrada) | – | pulsador bajar ⚠ |

### Pasos de montaje

- [ ] **1.** Crea los 4 objetos KNX de la tabla, con su dirección y su tipo
  - **Dónde:** Pestaña KNX > Añadir Sensor KNX/EIB y Añadir Actuador KNX/EIB
- [ ] **2.** Añade el bloque «Sombreado KNX» y llámalo «PERSIANA 1 SALON VENTANAL SUR-OESTE»
  - **Dónde:** Pestaña Bloques de funciones > Sombreado
- [ ] **3.** Enlaza los pines con los objetos según la tabla de enlaces ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **4.** Conecta las entradas del bloque a tus pulsadores: Po (pulsador subir), Pc (pulsador bajar) ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **5.** Asigna el espacio «Salón» y la categoría «Persianas» a los objetos y al bloque ⚠
  - **Dónde:** Propiedades de cada elemento
- [ ] **6.** Prueba los casos de la tabla antes de cargar nada al Miniserver
  - **Dónde:** Pestaña Simulación

### Casos de prueba en simulación

| # | Qué hacer | Qué esperar |
|---|---|---|
| 1 | Activa la entrada Po (pulsador subir) | El objeto «PERSIANA 1 SALON VENTANAL SUR-OESTE - SUBIR/BAJAR» recibe el valor de subir (0 con la convención de Zennio) |
| 2 | Activa la entrada Pc (pulsador bajar) | El objeto «PERSIANA 1 SALON VENTANAL SUR-OESTE - SUBIR/BAJAR» recibe el valor de bajar (1 con la convención de Zennio) |
| 3 | Con la persiana en movimiento, vuelve a pulsar | Sale una orden por «PERSIANA 1 SALON VENTANAL SUR-OESTE - PARAR/PASO» y el movimiento se detiene |
| 4 | En la simulación, pon el sensor «PERSIANA 1 SALON VENTANAL SUR-OESTE - ESTADO» a 100 | La entrada Pos del bloque recibe 100 % (persiana abajo del todo con la convención de Zennio) |
| 5 | Compruébalo en la simulación | Una nueva pulsación durante el recorrido detiene la persiana. |

## PERSIANA 2 SALON VENTANAL SUR-ESTE

Actuador: Zennio MAXinBOX SHUTTER 4CH, canal 2.

### Esquema

```mermaid
flowchart LR
  f2b["Sombreado KNX<br/>PERSIANA 2 SALON VENTANAL SUR-ESTE"]
  f2i0["Pulsador subir"] -->|Po| f2b
  f2i1["Pulsador bajar"] -->|Pc| f2b
  f2b -->|Lo| f2o0["PERSIANA 2 SALON VENTANAL SUR-ESTE - SUBIR/BAJAR<br/>4/0/4 · DPT 1.008"]
  f2b -->|So| f2o1["PERSIANA 2 SALON VENTANAL SUR-ESTE - PARAR/PASO<br/>4/0/5 · DPT 1.007"]
  f2b -->|Pos| f2o2["PERSIANA 2 SALON VENTANAL SUR-ESTE - POSICION<br/>4/0/6 · DPT 5.001"]
  f2o3["PERSIANA 2 SALON VENTANAL SUR-ESTE - ESTADO<br/>4/0/7 · DPT 5.001"] -->|Pos| f2b
```

### Objetos KNX a crear

| Nombre | Espacio | Categoría | Tipo en Config | Dirección | DPT | Sentido |
|---|---|---|---|---|---|---|
| PERSIANA 2 SALON VENTANAL SUR-ESTE - SUBIR/BAJAR | Salón | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/4 | 1.008 | Actuador (salida) |
| PERSIANA 2 SALON VENTANAL SUR-ESTE - PARAR/PASO | Salón | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/5 | 1.007 | Actuador (salida) |
| PERSIANA 2 SALON VENTANAL SUR-ESTE - POSICION | Salón | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/6 | 5.001 | Actuador (salida) |
| PERSIANA 2 SALON VENTANAL SUR-ESTE - ESTADO | Salón | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/7 | 5.001 | Sensor (entrada) |

### Enlaces

| Pin del bloque | Sentido | Objeto | Dirección | Significado del pin |
|---|---|---|---|---|
| Lo | bloque → objeto | PERSIANA 2 SALON VENTANAL SUR-ESTE - SUBIR/BAJAR | 4/0/4 | orden de movimiento largo (subir/bajar) ⚠ |
| So | bloque → objeto | PERSIANA 2 SALON VENTANAL SUR-ESTE - PARAR/PASO | 4/0/5 | orden corta (parar o paso) ⚠ |
| Pos | bloque → objeto | PERSIANA 2 SALON VENTANAL SUR-ESTE - POSICION | 4/0/6 | posición objetivo ⚠ |
| Pos | objeto → bloque | PERSIANA 2 SALON VENTANAL SUR-ESTE - ESTADO | 4/0/7 | posición actual (realimentación) ⚠ |
| Po | entrada → bloque | Pulsador subir (tu entrada) | – | pulsador subir ⚠ |
| Pc | entrada → bloque | Pulsador bajar (tu entrada) | – | pulsador bajar ⚠ |

### Pasos de montaje

- [ ] **1.** Crea los 4 objetos KNX de la tabla, con su dirección y su tipo
  - **Dónde:** Pestaña KNX > Añadir Sensor KNX/EIB y Añadir Actuador KNX/EIB
- [ ] **2.** Añade el bloque «Sombreado KNX» y llámalo «PERSIANA 2 SALON VENTANAL SUR-ESTE»
  - **Dónde:** Pestaña Bloques de funciones > Sombreado
- [ ] **3.** Enlaza los pines con los objetos según la tabla de enlaces ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **4.** Conecta las entradas del bloque a tus pulsadores: Po (pulsador subir), Pc (pulsador bajar) ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **5.** Asigna el espacio «Salón» y la categoría «Persianas» a los objetos y al bloque ⚠
  - **Dónde:** Propiedades de cada elemento
- [ ] **6.** Prueba los casos de la tabla antes de cargar nada al Miniserver
  - **Dónde:** Pestaña Simulación

### Casos de prueba en simulación

| # | Qué hacer | Qué esperar |
|---|---|---|
| 1 | Activa la entrada Po (pulsador subir) | El objeto «PERSIANA 2 SALON VENTANAL SUR-ESTE - SUBIR/BAJAR» recibe el valor de subir (0 con la convención de Zennio) |
| 2 | Activa la entrada Pc (pulsador bajar) | El objeto «PERSIANA 2 SALON VENTANAL SUR-ESTE - SUBIR/BAJAR» recibe el valor de bajar (1 con la convención de Zennio) |
| 3 | Con la persiana en movimiento, vuelve a pulsar | Sale una orden por «PERSIANA 2 SALON VENTANAL SUR-ESTE - PARAR/PASO» y el movimiento se detiene |
| 4 | En la simulación, pon el sensor «PERSIANA 2 SALON VENTANAL SUR-ESTE - ESTADO» a 100 | La entrada Pos del bloque recibe 100 % (persiana abajo del todo con la convención de Zennio) |

## PERSIANA 3 ESTUDIO VENTANA

Actuador: Zennio MAXinBOX SHUTTER 4CH, canal 3.

### Esquema

```mermaid
flowchart LR
  f3b["Sombreado KNX<br/>PERSIANA 3 ESTUDIO VENTANA"]
  f3i0["Pulsador subir"] -->|Po| f3b
  f3i1["Pulsador bajar"] -->|Pc| f3b
  f3b -->|Lo| f3o0["PERSIANA 3 ESTUDIO VENTANA - SUBIR/BAJAR<br/>4/0/8 · DPT 1.008"]
  f3b -->|So| f3o1["PERSIANA 3 ESTUDIO VENTANA - PARAR/PASO<br/>4/0/9 · DPT 1.007"]
  f3b -->|Pos| f3o2["PERSIANA 3 ESTUDIO VENTANA - POSICION<br/>4/0/10 · DPT 5.001"]
  f3o3["PERSIANA 3 ESTUDIO VENTANA - ESTADO<br/>4/0/11 · DPT 5.001"] -->|Pos| f3b
```

### Objetos KNX a crear

| Nombre | Espacio | Categoría | Tipo en Config | Dirección | DPT | Sentido |
|---|---|---|---|---|---|---|
| PERSIANA 3 ESTUDIO VENTANA - SUBIR/BAJAR | Estudio | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/8 | 1.008 | Actuador (salida) |
| PERSIANA 3 ESTUDIO VENTANA - PARAR/PASO | Estudio | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/9 | 1.007 | Actuador (salida) |
| PERSIANA 3 ESTUDIO VENTANA - POSICION | Estudio | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/10 | 5.001 | Actuador (salida) |
| PERSIANA 3 ESTUDIO VENTANA - ESTADO | Estudio | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/11 | 5.001 | Sensor (entrada) |

### Enlaces

| Pin del bloque | Sentido | Objeto | Dirección | Significado del pin |
|---|---|---|---|---|
| Lo | bloque → objeto | PERSIANA 3 ESTUDIO VENTANA - SUBIR/BAJAR | 4/0/8 | orden de movimiento largo (subir/bajar) ⚠ |
| So | bloque → objeto | PERSIANA 3 ESTUDIO VENTANA - PARAR/PASO | 4/0/9 | orden corta (parar o paso) ⚠ |
| Pos | bloque → objeto | PERSIANA 3 ESTUDIO VENTANA - POSICION | 4/0/10 | posición objetivo ⚠ |
| Pos | objeto → bloque | PERSIANA 3 ESTUDIO VENTANA - ESTADO | 4/0/11 | posición actual (realimentación) ⚠ |
| Po | entrada → bloque | Pulsador subir (tu entrada) | – | pulsador subir ⚠ |
| Pc | entrada → bloque | Pulsador bajar (tu entrada) | – | pulsador bajar ⚠ |

### Pasos de montaje

- [ ] **1.** Crea los 4 objetos KNX de la tabla, con su dirección y su tipo
  - **Dónde:** Pestaña KNX > Añadir Sensor KNX/EIB y Añadir Actuador KNX/EIB
- [ ] **2.** Añade el bloque «Sombreado KNX» y llámalo «PERSIANA 3 ESTUDIO VENTANA»
  - **Dónde:** Pestaña Bloques de funciones > Sombreado
- [ ] **3.** Enlaza los pines con los objetos según la tabla de enlaces ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **4.** Conecta las entradas del bloque a tus pulsadores: Po (pulsador subir), Pc (pulsador bajar) ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **5.** Asigna el espacio «Estudio» y la categoría «Persianas» a los objetos y al bloque ⚠
  - **Dónde:** Propiedades de cada elemento
- [ ] **6.** Prueba los casos de la tabla antes de cargar nada al Miniserver
  - **Dónde:** Pestaña Simulación

### Casos de prueba en simulación

| # | Qué hacer | Qué esperar |
|---|---|---|
| 1 | Activa la entrada Po (pulsador subir) | El objeto «PERSIANA 3 ESTUDIO VENTANA - SUBIR/BAJAR» recibe el valor de subir (0 con la convención de Zennio) |
| 2 | Activa la entrada Pc (pulsador bajar) | El objeto «PERSIANA 3 ESTUDIO VENTANA - SUBIR/BAJAR» recibe el valor de bajar (1 con la convención de Zennio) |
| 3 | Con la persiana en movimiento, vuelve a pulsar | Sale una orden por «PERSIANA 3 ESTUDIO VENTANA - PARAR/PASO» y el movimiento se detiene |
| 4 | En la simulación, pon el sensor «PERSIANA 3 ESTUDIO VENTANA - ESTADO» a 100 | La entrada Pos del bloque recibe 100 % (persiana abajo del todo con la convención de Zennio) |

## PERSIANA 4 DORMITORIO PRINCIPAL VENTANA

Actuador: Zennio MAXinBOX SHUTTER 4CH, canal 4.

### Esquema

```mermaid
flowchart LR
  f4b["Sombreado KNX<br/>PERSIANA 4 DORMITORIO PRINCIPAL VENTANA"]
  f4i0["Pulsador subir"] -->|Po| f4b
  f4i1["Pulsador bajar"] -->|Pc| f4b
  f4b -->|Lo| f4o0["PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - SUBIR/BAJAR<br/>4/0/12 · DPT 1.008"]
  f4b -->|So| f4o1["PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - PARAR/PASO<br/>4/0/13 · DPT 1.007"]
  f4b -->|Pos| f4o2["PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - POSICION<br/>4/0/14 · DPT 5.001"]
  f4o3["PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - ESTADO<br/>4/0/15 · DPT 5.001"] -->|Pos| f4b
```

### Objetos KNX a crear

| Nombre | Espacio | Categoría | Tipo en Config | Dirección | DPT | Sentido |
|---|---|---|---|---|---|---|
| PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - SUBIR/BAJAR | Dormitorio principal | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/12 | 1.008 | Actuador (salida) |
| PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - PARAR/PASO | Dormitorio principal | Persianas | Interruptor EIS1 (DPT1) ⚠ | 4/0/13 | 1.007 | Actuador (salida) |
| PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - POSICION | Dormitorio principal | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/14 | 5.001 | Actuador (salida) |
| PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - ESTADO | Dormitorio principal | Persianas | Dimmer/Posición EIS6 (DPT5) | 4/0/15 | 5.001 | Sensor (entrada) |

### Enlaces

| Pin del bloque | Sentido | Objeto | Dirección | Significado del pin |
|---|---|---|---|---|
| Lo | bloque → objeto | PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - SUBIR/BAJAR | 4/0/12 | orden de movimiento largo (subir/bajar) ⚠ |
| So | bloque → objeto | PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - PARAR/PASO | 4/0/13 | orden corta (parar o paso) ⚠ |
| Pos | bloque → objeto | PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - POSICION | 4/0/14 | posición objetivo ⚠ |
| Pos | objeto → bloque | PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - ESTADO | 4/0/15 | posición actual (realimentación) ⚠ |
| Po | entrada → bloque | Pulsador subir (tu entrada) | – | pulsador subir ⚠ |
| Pc | entrada → bloque | Pulsador bajar (tu entrada) | – | pulsador bajar ⚠ |

### Pasos de montaje

- [ ] **1.** Crea los 4 objetos KNX de la tabla, con su dirección y su tipo
  - **Dónde:** Pestaña KNX > Añadir Sensor KNX/EIB y Añadir Actuador KNX/EIB
- [ ] **2.** Añade el bloque «Sombreado KNX» y llámalo «PERSIANA 4 DORMITORIO PRINCIPAL VENTANA»
  - **Dónde:** Pestaña Bloques de funciones > Sombreado
- [ ] **3.** Enlaza los pines con los objetos según la tabla de enlaces ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **4.** Conecta las entradas del bloque a tus pulsadores: Po (pulsador subir), Pc (pulsador bajar) ⚠
  - **Dónde:** Página de programa de la estancia
- [ ] **5.** Asigna el espacio «Dormitorio principal» y la categoría «Persianas» a los objetos y al bloque ⚠
  - **Dónde:** Propiedades de cada elemento
- [ ] **6.** Prueba los casos de la tabla antes de cargar nada al Miniserver
  - **Dónde:** Pestaña Simulación

### Casos de prueba en simulación

| # | Qué hacer | Qué esperar |
|---|---|---|
| 1 | Activa la entrada Po (pulsador subir) | El objeto «PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - SUBIR/BAJAR» recibe el valor de subir (0 con la convención de Zennio) |
| 2 | Activa la entrada Pc (pulsador bajar) | El objeto «PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - SUBIR/BAJAR» recibe el valor de bajar (1 con la convención de Zennio) |
| 3 | Con la persiana en movimiento, vuelve a pulsar | Sale una orden por «PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - PARAR/PASO» y el movimiento se detiene |
| 4 | En la simulación, pon el sensor «PERSIANA 4 DORMITORIO PRINCIPAL VENTANA - ESTADO» a 100 | La entrada Pos del bloque recibe 100 % (persiana abajo del todo con la convención de Zennio) |
