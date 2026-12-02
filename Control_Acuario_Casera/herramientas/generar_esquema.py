"""Genera el esquema KiCad 9 del Controlador de Acuario (versión casera, placa perforada).

Fuente única: la lista COMPONENTES (referencia, símbolo, valor, huella, conexiones).
Cada patilla se une a su red con una etiqueta; las patillas sin uso llevan marca de
no conexión. Uso: python3 herramientas/generar_esquema.py
"""
import os, re, uuid

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
OUT = os.path.join(PROJ, 'Control_Acuario_Casera.kicad_sch')
SYM = '/usr/share/kicad/symbols'
LOCAL = os.path.join(PROJ, 'Casera.kicad_sym')
ROOT_UUID = '6a1f0c2e-1d1e-4c9b-9a0e-0c0ffee0a001'

TB = 'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'
R_ = 'Resistor_THT:R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal'
C_ = 'Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm'
H = lambda n: 'Connector_PinHeader_2.54mm:PinHeader_1x%02d_P2.54mm_Vertical' % n
S = lambda n: 'Connector_PinSocket_2.54mm:PinSocket_1x%02d_P2.54mm_Vertical' % n

# (ref, símbolo, valor, huella, {patilla: red}, bloque)  — bloque = zona del dibujo
COMPONENTES = [
    # --- Entrada 24 V y reparto ---
    ('J1', 'Connector_Generic:Conn_01x02', 'ENTRADA 24V (fusible T5A en el cable)', TB, {'1': '+24V', '2': 'GND'}, 0),
    ('D1', 'Device:D_Zener', 'P6KE33A (TVS)', 'Diode_THT:D_DO-15_P10.16mm_Horizontal', {'1': '+24V', '2': 'GND'}, 0),
    ('C1', 'Device:C_Polarized', '470uF 35V', 'Capacitor_THT:CP_Radial_D10.0mm_P5.00mm', {'1': '+24V', '2': 'GND'}, 0),
    ('J6', 'Connector_Generic:Conn_01x02', 'A REGULADOR LUZ IN+ IN-', TB, {'1': '+24V', '2': 'GND'}, 0),
    ('J8', 'Connector_Generic:Conn_01x02', 'A LM2596 IN+ IN-', TB, {'1': '+24V', '2': 'GND'}, 0),
    ('J9', 'Connector_Generic:Conn_01x02', 'DE LM2596 OUT 5V', TB, {'1': '+5V', '2': 'GND'}, 0),
    # --- Salida de luz ---
    ('J7', 'Connector_Generic:Conn_01x02', 'DE INA226 IN- (LED+) / OUT- REGULADOR', TB, {'1': 'LED+', '2': 'GND'}, 1),
    ('J2', 'Connector_Generic:Conn_01x02', 'LAMPARA + -', TB, {'1': 'LED+', '2': 'LED-'}, 1),
    ('D3', 'Device:D_Schottky', 'SB560', 'Diode_THT:D_DO-201AD_P15.24mm_Horizontal', {'1': 'LED+', '2': 'LED-'}, 1),
    ('R19', 'Device:R', '10k', R_, {'1': 'LED+', '2': 'LED-'}, 1),
    ('Q1', 'Transistor_FET:IRLZ44N', 'IRLZ44N + disipador', 'Package_TO_SOT_THT:TO-220-3_Vertical', {'1': 'Q1_G', '2': 'LED-', '3': 'GND'}, 1),
    ('R17', 'Device:R', '22', R_, {'1': 'U5_OUTA', '2': 'Q1_G'}, 1),
    ('R18', 'Device:R', '47k', R_, {'1': 'Q1_G', '2': 'GND'}, 1),
    ('U5', 'Driver_FET:TC4427xOA', 'TC4427CPA (DIP-8 en zocalo)', 'Package_DIP:DIP-8_W7.62mm_Socket',
     {'1': None, '2': 'PWM', '3': 'GND', '4': 'GND', '5': None, '6': '+5V', '7': 'U5_OUTA', '8': None}, 1),
    ('R16', 'Device:R', '10k', R_, {'1': 'PWM', '2': 'GND'}, 1),
    ('C18', 'Device:C', '100nF', C_, {'1': '+5V', '2': 'GND'}, 1),
    ('C19', 'Device:C_Polarized', '47uF 16V', 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm', {'1': '+5V', '2': 'GND'}, 1),
    # --- ESP32 ---
    ('A1', 'Casera:ESP32-DevKitC-V4', 'ESP32-DevKitC-32E', 'Casera:ESP32_DevKitC_V4_Zocalo',
     {'1': '+3V3', '4': 'INA_ALERT', '7': 'SONDA_GPIO', '8': 'PWM', '14': 'GND', '19': 'ESP_5V', '20': 'GND',
      '22': 'SCL', '25': 'SDA', '26': 'GND', '30': 'SSR_HEAT_GPIO', '31': 'SSR_PUMP_GPIO'}, 2),
    ('D5', 'Device:D_Schottky', '1N5819', 'Diode_THT:D_DO-41_SOD81_P10.16mm_Horizontal', {'1': 'ESP_5V', '2': '+5V'}, 2),
    ('C20', 'Device:C_Polarized', '100uF 16V', 'Capacitor_THT:CP_Radial_D6.3mm_P2.50mm', {'1': '+5V', '2': 'GND'}, 2),
    ('C3', 'Device:C', '100nF', C_, {'1': '+3V3', '2': 'GND'}, 2),
    # --- Consigna (DAC) y medida (INA226) ---
    ('U4', 'Connector_Generic:Conn_01x06', 'MCP4725: OUT GND SCL SDA VCC GND', S(6),
     {'1': 'DAC_OUT', '2': 'GND', '3': 'SCL', '4': 'SDA', '5': '+3V3', '6': 'GND'}, 3),
    ('R3', 'Device:R', 'R_INY (calcular con el modulo)', R_, {'1': 'DAC_OUT', '2': 'FB_INY'}, 3),
    ('J10', 'Connector_Generic:Conn_01x02', 'CABLE A FB DEL REGULADOR / GND', H(2), {'1': 'FB_INY', '2': 'GND'}, 3),
    ('U6', 'Connector_Generic:Conn_01x05', 'INA226: VCC GND SDA SCL ALE', S(5),
     {'1': '+3V3', '2': 'GND', '3': 'SDA', '4': 'SCL', '5': 'INA_ALERT'}, 3),
    ('R9', 'Device:R', '10k', R_, {'1': '+3V3', '2': 'INA_ALERT'}, 3),
    # --- Sonda y reloj ---
    ('J3', 'Connector_Generic:Conn_01x04', 'RELOJ DS3231: 3V3 GND SDA SCL', H(4), {'1': '+3V3', '2': 'GND', '3': 'SDA', '4': 'SCL'}, 4),
    ('J4', 'Connector_Generic:Conn_01x03', 'SONDA DS18B20: 3V3 DQ GND', H(3), {'1': '+3V3', '2': 'SONDA_DQ', '3': 'GND'}, 4),
    ('R14', 'Device:R', '4.7k', R_, {'1': '+3V3', '2': 'SONDA_DQ'}, 4),
    ('R15', 'Device:R', '100', R_, {'1': 'SONDA_GPIO', '2': 'SONDA_DQ'}, 4),
    # --- Mando del módulo SSR (disparo a nivel alto, 5 V) ---
    ('J5', 'Connector_Generic:Conn_01x04', 'MODULO SSR: DC+ DC- CH1 CH2', H(4), {'1': '+5V', '2': 'GND', '3': 'SSR_CH1', '4': 'SSR_CH2'}, 5),
    ('R20', 'Device:R', '1k', R_, {'1': 'SSR_PUMP_GPIO', '2': 'Q2_B'}, 5),
    ('R21', 'Device:R', '47k', R_, {'1': 'Q2_B', '2': 'GND'}, 5),
    ('Q2', 'Transistor_BJT:BC547', 'BC547', 'Package_TO_SOT_THT:TO-92_Inline_Wide', {'1': 'Q2_C', '2': 'Q2_B', '3': 'GND'}, 5),
    ('R30', 'Device:R', '4.7k', R_, {'1': 'Q2_C', '2': 'Q4_B'}, 5),
    ('R31', 'Device:R', '10k', R_, {'1': 'Q4_B', '2': '+5V'}, 5),
    ('Q4', 'Transistor_BJT:BC557', 'BC557', 'Package_TO_SOT_THT:TO-92_Inline_Wide', {'1': 'SSR_CH1', '2': 'Q4_B', '3': '+5V'}, 5),
    ('R32', 'Device:R', '47k', R_, {'1': 'SSR_CH1', '2': 'GND'}, 5),
    ('R22', 'Device:R', '1k', R_, {'1': 'SSR_HEAT_GPIO', '2': 'Q3_B'}, 5),
    ('R23', 'Device:R', '47k', R_, {'1': 'Q3_B', '2': 'GND'}, 5),
    ('Q3', 'Transistor_BJT:BC547', 'BC547', 'Package_TO_SOT_THT:TO-92_Inline_Wide', {'1': 'Q3_C', '2': 'Q3_B', '3': 'GND'}, 5),
    ('R33', 'Device:R', '4.7k', R_, {'1': 'Q3_C', '2': 'Q5_B'}, 5),
    ('R34', 'Device:R', '10k', R_, {'1': 'Q5_B', '2': '+5V'}, 5),
    ('Q5', 'Transistor_BJT:BC557', 'BC557', 'Package_TO_SOT_THT:TO-92_Inline_Wide', {'1': 'SSR_CH2', '2': 'Q5_B', '3': '+5V'}, 5),
    ('R35', 'Device:R', '47k', R_, {'1': 'SSR_CH2', '2': 'GND'}, 5),
]
FLAGS = ['+24V', 'GND', '+5V', 'ESP_5V', 'LED+']
BLOQUES = ['1  Entrada 24 V y reparto', '2  Salida de luz: PWM y retorno', '3  ESP32 y 5 V',
           '4  Consigna (MCP4725) y medida (INA226)', '5  Sonda y reloj', '6  Mando del modulo SSR (nivel alto)']
NOTAS = [
    'Fusible T5A 5x20 en portafusibles de cable, antes de J1. Potencia (+24V, LED+, LED-, GND de Q1) con cable de 1-1,5 mm2.',
    'Regulador de luz: modulo 300 W CC-CV (7-40 V, 8 A). Potenciometro CC ajustado a 4,7 A. Potenciometro CV sustituido: cable FB a J10.',
    'INA226 (R010): IN+ = OUT+ del regulador, IN- = LED+ (a J7). Direcciones I2C: INA226 0x40, MCP4725 0x60, DS3231 0x68.',
    'Todas las salidas apagadas al arrancar: R16/R18 apagan Q1; R21/R23 y R32/R35 apagan los SSR.',
]

U = lambda: str(uuid.uuid4())
f = lambda v: ('%.2f' % v).rstrip('0').rstrip('.')

def block(s, i):
    d = 0; j = i
    while True:
        c = s[j]
        if c == '(': d += 1
        elif c == ')':
            d -= 1
            if d == 0: return s[i:j + 1]
        j += 1

_cache = {}
def lib_symbol(libid):
    """Devuelve (bloque lib_symbols renombrado, pines {num: (x, y, ang, tipo)})."""
    if libid in _cache: return _cache[libid]
    lib, name = libid.split(':')
    path = LOCAL if lib == 'Casera' else os.path.join(SYM, lib + '.kicad_sym')
    t = open(path, encoding='utf8').read()
    i = t.find('(symbol "%s"' % name); b = block(t, i)
    m = re.search(r'\(extends "([^"]+)"\)', b[:400])
    if m:  # aplanar símbolo derivado: gráficos y pines del padre, propiedades del hijo
        parent = block(t, t.find('(symbol "%s"' % m.group(1)))
        body = parent.replace('(symbol "%s_' % m.group(1), '(symbol "%s_' % name)
        props = re.findall(r'\(property .*?\n\t\t\)', b, re.S) or []
        b = '(symbol "%s"' % name + body[len('(symbol "%s"' % m.group(1)):]
        for p in props:
            key = re.match(r'\(property "([^"]+)"', p).group(1)
            b = re.sub(r'\(property "%s" .*?\n\t\t\)' % re.escape(key), lambda _: p, b, count=1, flags=re.S)
    pins = {}
    for pm in re.finditer(r'\(pin (\w+) \w+\s*\(at ([-\d.]+) ([-\d.]+) (\d+)\)', b):
        pb = block(b, pm.start())
        num = re.search(r'\(number "([^"]*)"', pb).group(1)
        pins.setdefault(num, (float(pm.group(2)), float(pm.group(3)), int(pm.group(4)), pm.group(1)))
    flat = re.sub(r'\s+', ' ', b).replace('(symbol "%s"' % name, '(symbol "%s"' % libid, 1)
    _cache[libid] = (flat, pins)
    return _cache[libid]

def main():
    libs, items = {}, []
    W, Hh = 594.0, 420.0  # A2 apaisado en mm (más sitio para etiquetas)
    cols = [(15, 40), (205, 40), (395, 40), (15, 230), (205, 230), (395, 230)]
    cursor = {k: [cols[k][0] + 25, cols[k][1] + 18] for k in range(6)}
    for k, title in enumerate(BLOQUES):
        x, y = cols[k]
        items.append('(text "%s" (at %s %s 0) (effects (font (size 2.4 2.4) (bold yes)) (justify left top)) (uuid %s))' % (title, f(x), f(y), U()))
    for ref, libid, val, fp, conns, blk in COMPONENTES:
        flat, pins = lib_symbol(libid); libs[libid] = flat
        span_y = max(abs(p[1]) for p in pins.values()) * 2 + 12
        span_x = max(abs(p[0]) for p in pins.values()) * 2 + 40
        cx, cy = cursor[blk]
        if cy + span_y > cols[blk][1] + 180:
            cursor[blk][0] += 62; cx = cursor[blk][0]; cy = cols[blk][1] + 18
        X = round(cx / 2.54) * 2.54; Y = round((cy + span_y / 2) / 2.54) * 2.54
        cursor[blk][1] = cy + span_y + 4
        pin_s = ' '.join('(pin "%s" (uuid %s))' % (n, U()) for n in pins)
        items.append(('(symbol (lib_id "%s") (at %s %s 0) (unit 1) (in_bom yes) (on_board yes) (dnp no) (uuid %s) '
                      '(property "Reference" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left))) '
                      '(property "Value" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (justify left))) '
                      '(property "Footprint" "%s" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes))) %s '
                      '(instances (project "Control_Acuario_Casera" (path "/%s" (reference "%s") (unit 1)))))') % (
            libid, f(X), f(Y), U(), ref, f(X + 6), f(Y - span_y / 2 + 2), val, f(X + 6), f(Y - span_y / 2 + 4.5),
            fp, f(X), f(Y), pin_s, ROOT_UUID, ref))
        for n, (px, py, ang, typ) in pins.items():
            ax, ay = X + px, Y - py
            netn = conns.get(n, None) if n in conns else None
            if n not in conns or netn is None:
                if typ != 'no_connect':
                    items.append('(no_connect (at %s %s) (uuid %s))' % (f(ax), f(ay), U()))
                continue
            # el pin apunta hacia el cuerpo con 'ang'; el tramo de cable sale en sentido contrario
            dx, dy = {0: (-1, 0), 180: (1, 0), 90: (0, 1), 270: (0, -1)}[ang]
            ex, ey = ax + dx * 2.54, ay + dy * 2.54
            items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))' % (f(ax), f(ay), f(ex), f(ey), U()))
            rot = {(-1, 0): 0, (1, 0): 0, (0, 1): 270, (0, -1): 90}[(dx, dy)]
            just = 'right' if dx < 0 or dy > 0 else 'left'
            items.append('(label "%s" (at %s %s %d) (effects (font (size 1.27 1.27)) (justify %s bottom)) (uuid %s))' % (netn, f(ex), f(ey), rot, just, U()))
    # Indicadores de alimentación para el ERC
    pf, ppins = lib_symbol('power:PWR_FLAG'); libs['power:PWR_FLAG'] = pf
    for k, n in enumerate(FLAGS):
        X, Y = 449.58 + k * 25.4, 398.78
        items.append('(symbol (lib_id "power:PWR_FLAG") (at %s %s 0) (unit 1) (in_bom no) (on_board no) (dnp no) (uuid %s) '
                     '(property "Reference" "#FLG0%d" (at %s %s 0) (effects (font (size 1.27 1.27)) (hide yes))) '
                     '(property "Value" "PWR_FLAG" (at %s %s 0) (effects (font (size 1.27 1.27)))) (pin "1" (uuid %s)) '
                     '(instances (project "Control_Acuario_Casera" (path "/%s" (reference "#FLG0%d") (unit 1)))))' % (
                         f(X), f(Y), U(), k + 1, f(X), f(Y - 4), f(X), f(Y + 4), U(), ROOT_UUID, k + 1))
        items.append('(wire (pts (xy %s %s) (xy %s %s)) (stroke (width 0) (type default)) (uuid %s))' % (f(X), f(Y), f(X), f(Y + 2.54), U()))
        items.append('(label "%s" (at %s %s 270) (effects (font (size 1.27 1.27)) (justify right bottom)) (uuid %s))' % (n, f(X), f(Y + 2.54), U()))
    for k, nota in enumerate(NOTAS):
        items.append('(text "%s" (at 15 %s 0) (effects (font (size 1.6 1.6)) (justify left top)) (uuid %s))' % (nota, f(395 + k * 5), U()))
    out = ['(kicad_sch (version 20250114) (generator "eeschema") (generator_version "9.0") (uuid %s) (paper "A2") '
           '(title_block (title "Controlador de Acuario - version casera (placa perforada)") (rev "C1 / preliminar") '
           '(comment 1 "24 V, modulos comerciales, montaje en placa perforada 12x18 cm"))' % ROOT_UUID,
           '(lib_symbols'] + list(libs.values()) + [')'] + items + [
           '(sheet_instances (path "/" (page "1"))) (embedded_fonts no))']
    open(OUT, 'w', encoding='utf8').write('\n'.join(out) + '\n')
    print('Esquema:', OUT, len(COMPONENTES), 'componentes')

if __name__ == '__main__':
    main()
