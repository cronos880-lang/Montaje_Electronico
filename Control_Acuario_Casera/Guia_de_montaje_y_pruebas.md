# Guía de montaje y pruebas (versión casera)

> Ve de fase en fase. No conectes la lámpara, el ESP32 ni el módulo SSR hasta que la fase anterior esté bien. Usa un polímetro.

## Fase 0 · Preparar los módulos (sin la placa)
1. **LM2596:** conéctalo a la fuente de 24 V y gira su potenciómetro hasta medir **5,0 V** a la salida. Desconéctalo.
2. **Regulador de 300 W:** sin carga, gira el potenciómetro **CV** hasta unos 10 V. Para fijar el límite **CC**, pon como carga una resistencia de potencia o una lámpara conocida y ajusta el CC hasta que limite en **4,7 A**: lo verás en el polímetro en serie o en el INA226 más adelante.
3. **Modificación del CV:** **todavía no.** Mándame primero una foto de cerca de tu regulador, por las dos caras, para identificar el chip, el punto FB y el valor de R_INY (R3). Hasta entonces la luz se puede probar con el potenciómetro CV.

## Fase 1 · Montaje en la placa perforada
- Sigue `Plano_colocacion_cara_componentes.png`: cada componente va con su **pad 1 (rojo)** en el agujero indicado (columna, fila).
- Orden recomendado: resistencias y diodos → zócalo DIP-8 y tiras hembra → transistores → condensadores (respeta la polaridad) → bornas → Q1 con disipador.
- **Diodos:** la banda del diodo es el cátodo (pad 1). **Electrolíticos:** la patilla larga es el + (pad 1).
- **BC547 y BC557:** con la cara plana hacia ti, las patas son C-B-E de izquierda a derecha.
- **Cableado:** sigue `Lista_de_cableado.md` red a red y tacha cada unión al hacerla. `Plano_cableado_cara_soldadura.png` te sirve de guía visual; está **en espejo** porque se mira por debajo.
- **Potencia** (+24V, GND de potencia, LED+ y LED−): cable de 1,5 mm² soldado por debajo, nunca puentes de estaño.

## Fase 2 · Primera tensión (sin ESP32, sin módulo SSR, sin lámpara)
1. Conecta la fuente de 24 V a J1 a través del portafusibles con el fusible T5A.
2. Mide: +24 V en J6/J8, y **5,0 V** en J9, en la patilla 6 del zócalo DIP-8 y en J5.1.
3. Comprueba que en el zócalo del ESP32 la patilla 19 tiene unos 4,6–4,7 V (5 V menos la caída de D5).

## Fase 3 · ESP32, DAC, INA226, sonda y reloj
1. Desconecta la fuente. Pincha el ESP32 (**USB hacia abajo**), el MCP4725, el INA226, la sonda y el reloj.
2. Conecta la fuente y carga un programa de prueba que busque dispositivos en el bus I²C. Deben aparecer **0x40** (INA226), **0x60** (MCP4725) y **0x68** (DS3231).

## Fase 4 · Mandos SSR (con el módulo SSR, SIN 230 V)
- Conecta el módulo SSR a J5 sin cargas de 230 V.
- Al poner en alto GPIO16 debe encenderse el LED del CH1, y con GPIO17 el del CH2. Al reiniciar el ESP32, los dos deben quedar apagados.
- La conexión de la bomba y el calentador a 230 V la valida un profesional cualificado.

## Fase 5 · Luz
1. Primero con una carga de prueba (resistencia de potencia o una sola dicroica), luego con todas.
2. Con PWM al 100 %, comprueba la tensión en la lámpara y la corriente (INA226).
3. Pasados unos minutos a plena carga, toca con cuidado Q1, el regulador y los cables: deben estar templados, no quemar.

## Riesgos y límites
- Es un montaje sin probar: ninguna de estas fases se ha ensayado todavía.
- La modificación del CV del regulador se definirá al ver tu módulo.
- Con 24 V de entrada, la salida máxima ronda los 21–22 V.
