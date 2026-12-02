# Controlador de Acuario · versión casera (placa perforada 12 × 18 cm)

> **EN PAUSA (02/12/2026).** El usuario ha optado por fabricar la revisión B en JLCPCB: 2 placas montadas por 116 €, frente a unos 85 € solo en componentes para esta versión. Se conserva como alternativa; R_INY y la modificación del regulador quedan sin definir.

**Rama `acuario-placa-casera`, independiente de la revisión B (JLCPCB).** Revisión C1, preliminar. **No aprobada y no probada.** Montaje a mano sobre placa perforada de puntos (sourcing map, FR4 de una cara, paso 2,54 mm, agujeros de 1,0 mm) con módulos comerciales.

## Qué hace (igual que la revisión B; solo cambia la forma de montarlo)
- **Luz monocolor:** tensión continua ajustable por software y PWM en la misma salida. Límite de corriente de 4,7 A por hardware (potenciómetro CC del regulador), con medida de tensión y corriente.
- **Mandos de 5 V** para tu módulo de 2 SSR: bomba (CH1) y calentador (CH2).
- **Sonda DS18B20, reloj DS3231 y ESP32-DevKitC-32E** en zócalo.
- **Entrada general de 24 V CC** (tu fuente de 24 V y 5 A).

## Archivos
| Archivo | Contenido |
|---|---|
| `Control_Acuario_Casera_Esquema.pdf` | Esquema completo |
| `Plano_colocacion_cara_componentes.png` | Dónde va cada componente (columna, fila); pad 1 en rojo |
| `Plano_cableado_cara_soldadura.png` | Qué se une con qué, visto por debajo (en espejo) |
| `Lista_de_cableado.md` | Las mismas uniones en texto, red a red, con coordenadas |
| `Lista_de_materiales.md` | Qué comprar, con términos de búsqueda |
| `Guia_de_montaje_y_pruebas.md` | Montaje paso a paso y pruebas por fases |
| `Notas_firmware.md` | Lo que cambia para el programa (sesión Acuaris) |
| `Control_Acuario_Casera.kicad_pro/.kicad_sch/.kicad_pcb` | Proyecto KiCad 9 |
| `herramientas/` | Scripts que generan esquema, colocación y planos |

## Arquitectura
```
24 V ─ fusible T5A (en el cable) ─ J1 ─┬─ J6 → regulador 300 W CC-CV → OUT+ → INA226 IN+ → IN− → J7 (LED+) → J2 lámpara
                                       ├─ J8 → LM2596 (ajustado a 5,0 V) → J9 (+5V) → ESP32 (por D5), TC4427, módulo SSR
                                       └─ D1 (TVS) y C1 (470 µF)
Lámpara (−) → J2.2 → Q1 IRLZ44N (PWM, gobernado por TC4427) → GND
MCP4725 → R3 (R_INY) → J10 → cable al FB del regulador (sustituye al potenciómetro CV)
```

Verificación: el ERC de KiCad 9.0.9 da **0 errores**. Hay 4 avisos de "símbolo distinto a la librería" en BC547/BC557/IRLZ44N: el esquema guarda su símbolo aplanado y no afecta a las conexiones. Todas las patas caen en la rejilla de 2,54 mm.
