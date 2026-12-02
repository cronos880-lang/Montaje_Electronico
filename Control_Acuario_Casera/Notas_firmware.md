# Notas para el firmware (versión casera) — para la sesión Acuaris

Se mantienen los pines de la revisión B siempre que es posible.

| Función | Pin ESP32 | Cambio respecto a la revisión B |
|---|---|---|
| PWM de la luz (TC4427 → IRLZ44N) | GPIO33 | Igual |
| I²C SDA / SCL | GPIO21 / GPIO22 | Igual |
| Sonda DS18B20 | GPIO32 | Igual |
| SSR bomba (CH1) / calentador (CH2), activo alto | GPIO16 / GPIO17 | Igual |
| Alerta del INA226 (activa baja, pull-up de 10 kΩ) | GPIO39 | Antes era el fallo del eFuse |
| Habilitación del buck / del eFuse | — | **Ya no existen** (GPIO26/27 libres). La lámpara se desconecta con Q1 |
| Medida de V e I | I²C | **INA226 en 0x40**, en lugar de los ADC de GPIO34/35 |
| DAC de consigna | I²C | **MCP4725 en 0x60** (módulo con A0 a masa), en lugar de 0x62 |
| Reloj DS3231 | I²C | 0x68, igual |

## Seguridad
- El regulador no tiene pin de habilitación: siempre hay tensión en su salida. **La lámpara solo recibe tensión si Q1 está activado (PWM > 0).** Al arrancar, R16 y R18 mantienen Q1 apagado.
- Grabar en la EEPROM del MCP4725 el código que da la **tensión mínima**. La relación consigna-código depende de R_INY: se calibrará con el INA226.
- Apagar el PWM si la tensión o la corriente medidas por el INA226 superan lo configurado para la luminaria, o si se activa la alerta.
- El límite de 4,7 A lo pone el potenciómetro CC del regulador (hardware). El firmware solo vigila.
- Luminarias actuales: 7 dicroicas en continua a 10 V (PWM al 100 %).
