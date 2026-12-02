"""Coloca los componentes sobre la placa perforada (rejilla 2,54 mm, 180 x 120 mm) y genera:
  - Control_Acuario_Casera.kicad_pcb (colocación y redes; sin pistas: se cablea a mano)
  - Plano de colocación (cara de componentes) y plano de cableado (cara de soldadura, en espejo)
  - Lista de cableado por red con coordenadas de agujero (columna, fila)
Uso: python3 herramientas/generar_perforada.py netlist.net
Coordenadas: columna 1..71 de izquierda a derecha y fila 1..47 de arriba abajo, vistas desde la
cara de componentes. El agujero (1,1) es el de la esquina superior izquierda.
"""
import os, re, sys, math, pcbnew
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); PROJ = os.path.dirname(HERE)
PCB = os.path.join(PROJ, 'Control_Acuario_Casera.kicad_pcb')
FPROOT = '/usr/share/kicad/footprints'
P = 2.54; COLS, ROWS = 71, 47
W, H = 180.0, 120.0
OX0 = (W - (COLS - 1) * P) / 2; OY0 = (H - (ROWS - 1) * P) / 2   # margen hasta el primer agujero
mm = pcbnew.FromMM
ORG = 100.0

# ref: (columna, fila, rotación) del pad 1, en agujeros (1-based)
PLACE = {
    # Entrada y reparto (borde izquierdo, bornas con la entrada de cable hacia fuera)
    'J1': (3, 5, 90), 'J6': (3, 12, 90), 'J8': (3, 19, 90), 'J9': (3, 26, 90),
    'D1': (9, 3, 0), 'C1': (10, 7, 0),
    # Luz
    'J7': (3, 35, 90), 'J2': (3, 44, 90),
    'D3': (9, 46, 0), 'R19': (9, 40, 0),
    'Q1': (20, 44, 0), 'R17': (20, 36, 0), 'R18': (20, 39, 0),
    'U5': (30, 34, 0), 'R16': (30, 30, 0), 'C18': (36, 39, 0), 'C19': (36, 42, 0),
    # ESP32 (antena por encima del borde superior)
    'A1': (45, 2, 0), 'D5': (34, 24, 0), 'C20': (38, 20, 0), 'C3': (38, 16, 0),
    # DAC e INA226
    'U4': (20, 4, 0), 'R3': (23, 4, 0), 'J10': (29, 4, 0),
    'U6': (20, 13, 0), 'R9': (23, 13, 0),
    # Sonda y reloj (borde derecho)
    'J3': (69, 3, 0), 'J4': (69, 9, 0), 'R14': (60, 25, 0), 'R15': (60, 28, 0),
    # Mando SSR
    'J5': (69, 14, 0),
    'R20': (44, 28, 0), 'R21': (44, 31, 0), 'Q2': (50, 34, 0), 'R30': (44, 37, 0), 'R31': (44, 40, 0), 'Q4': (50, 41, 0), 'R32': (44, 44, 0),
    'R22': (56, 32, 0), 'R23': (56, 35, 0), 'Q3': (62, 34, 0), 'R33': (56, 38, 0), 'R34': (56, 41, 0), 'Q5': (62, 41, 0), 'R35': (56, 44, 0),
}

def hole(c, r):  # coordenadas KiCad (mm) del agujero columna c, fila r
    return ORG + OX0 + (c - 1) * P, ORG + OY0 + (r - 1) * P

def parse(netpath):
    t = open(netpath, encoding='utf8').read()
    comps = {m.group(1): dict(value=m.group(2), fp=m.group(3), uuid=m.group(5)) for m in re.finditer(
        r'\(comp \(ref "([^"]+)"\)\s*\(value "([^"]*)"\)\s*\(footprint "([^"]*)"\)(.*?)\(tstamps "([^"]+)"\)', t, re.S)}
    pads = {}
    for m in re.finditer(r'\(net \(code "\d+"\) \(name "([^"]+)"\)(.*?)(?=\(net \(code|\Z)', t, re.S):
        for r, p in re.findall(r'\(node \(ref "([^"]+)"\) \(pin "([^"]+)"\)', m.group(2)):
            pads[(r, p)] = m.group(1).lstrip('/')
    return comps, pads

def load_fp(fp):
    lib, name = fp.split(':')
    path = os.path.join(PROJ, 'Casera.pretty') if lib == 'Casera' else os.path.join(FPROOT, lib + '.pretty')
    f = pcbnew.FootprintLoad(path, name); f.SetFPID(pcbnew.LIB_ID(lib, name)); return f

def build(netpath):
    comps, pads = parse(netpath)
    b = pcbnew.BOARD(); b.SetCopperLayerCount(2)
    nets = {}
    for n in sorted(set(pads.values())):
        ni = pcbnew.NETINFO_ITEM(b, '/' + n); b.Add(ni); nets[n] = ni
    missing = [r for r in comps if r not in PLACE]
    if missing: raise SystemExit('Sin colocación: %s' % missing)
    for ref, c in comps.items():
        f = load_fp(c['fp']); f.SetReference(ref); f.SetValue(c['value']); f.SetPath(pcbnew.KIID_PATH('/' + c['uuid']))
        col, row, rot = PLACE[ref]; b.Add(f)
        f.SetOrientationDegrees(rot)
        x, y = hole(col, row)
        p1 = [p for p in f.Pads() if p.GetNumber() == '1'][0]
        d = p1.GetPosition() - f.GetPosition()
        f.SetPosition(pcbnew.VECTOR2I(mm(x) - d.x, mm(y) - d.y))
        for p in f.Pads():
            n = pads.get((ref, p.GetNumber()))
            if n: p.SetNet(nets[n])
    pts = [(0, 0), (W, 0), (W, H), (0, H)]
    for i in range(4):
        s = pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1))
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 4]
        s.SetStart(pcbnew.VECTOR2I(mm(ORG + x1), mm(ORG + y1))); s.SetEnd(pcbnew.VECTOR2I(mm(ORG + x2), mm(ORG + y2))); b.Add(s)
    pcbnew.SaveBoard(PCB, b)
    return b

def pad_hole(p):
    x = p.GetPosition().x / 1e6 - ORG - OX0; y = p.GetPosition().y / 1e6 - ORG - OY0
    return x / P + 1, y / P + 1

POWER = {'+24V', 'GND', 'LED+', 'LED-'}
# Pads de masa que llevan la corriente de potencia (cable grueso)
GND_POT = {('J1', '2'), ('J6', '2'), ('J8', '2'), ('J9', '2'), ('J7', '2'), ('Q1', '3'), ('C1', '2'), ('D1', '2')}

def report(b):
    nets = {}
    for f in b.Footprints():
        for p in f.Pads():
            n = p.GetNetname().lstrip('/')
            if n and not n.startswith('unconnected'):
                nets.setdefault(n, []).append((f.GetReference(), p.GetNumber(), pad_hole(p)))
    return nets

def mst(points):
    if len(points) < 2: return []
    inside, edges = {0}, []
    while len(inside) < len(points):
        best = None
        for i in inside:
            for j in range(len(points)):
                if j in inside: continue
                d = math.dist(points[i], points[j])
                if best is None or d < best[0]: best = (d, i, j)
        edges.append((best[1], best[2])); inside.add(best[2])
    return edges

def draw(b, nets, mirror, path, title):
    S = 14; M = 60
    img = Image.new('RGB', (int(COLS * S + 2 * M), int(ROWS * S + 2 * M + 40)), 'white'); d = ImageDraw.Draw(img)
    try:
        fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 13)
        fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 10)
        ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
    except Exception:
        fb = fs = ft = ImageFont.load_default()
    X = lambda c: M + ((COLS - c) if mirror else (c - 1)) * S + S / 2
    Y = lambda r: M + 40 + (r - 1) * S + S / 2
    d.text((M, 10), title, fill='black', font=ft)
    d.rectangle([M - 4, M + 36, M + COLS * S + 4, M + 40 + ROWS * S + 4], outline='black', width=2)
    for c in range(1, COLS + 1):
        for r in range(1, ROWS + 1):
            d.ellipse([X(c) - 2, Y(r) - 2, X(c) + 2, Y(r) + 2], fill=(205, 175, 120))
    for c in range(1, COLS + 1, 5):
        d.text((X(c) - 6, M + 20), str(c), fill='gray', font=fs)
    for r in range(1, ROWS + 1, 5):
        d.text((M - 30, Y(r) - 6), str(r), fill='gray', font=fs)
    if not mirror:  # contornos y nombres de componentes
        for f in b.Footprints():
            hs = [pad_hole(p) for p in f.Pads()]
            if not hs: continue
            cs = [h[0] for h in hs]; rs = [h[1] for h in hs]
            d.rectangle([X(min(cs)) - S / 2, Y(min(rs)) - S / 2, X(max(cs)) + S / 2, Y(max(rs)) + S / 2], outline=(30, 90, 200), width=2)
            for p in f.Pads():
                c, r = pad_hole(p); col = (220, 40, 40) if p.GetNumber() == '1' else (30, 90, 200)
                d.rectangle([X(c) - 4, Y(r) - 4, X(c) + 4, Y(r) + 4], fill=col)
            d.text((X(min(cs)) - S / 2, Y(min(rs)) - S / 2 - 13), f.GetReference(), fill=(0, 0, 0), font=fb)
    else:
        palette = [(0, 120, 0), (150, 0, 150), (0, 110, 160), (180, 90, 0), (90, 90, 90), (0, 150, 120), (120, 60, 0), (60, 0, 160)]
        k = 0
        groups = []
        for n, items in nets.items():
            if n == 'GND':  # masa de potencia (gruesa) y masa de señal (fina, unida al punto de potencia más cercano)
                pw = [it for it in items if (it[0], it[1]) in GND_POT]; sg = [it for it in items if (it[0], it[1]) not in GND_POT]
                groups.append(('GND', pw)); groups.append(('GND señal', pw[:1] + sg))
            else:
                groups.append((n, items))
        for n, items in sorted(groups, key=lambda kv: kv[0] not in POWER):
            pts = [(h[0], h[1]) for _, _, h in items]
            if n in POWER:
                col = {'+24V': (220, 0, 0), 'GND': (0, 0, 0), 'LED+': (240, 120, 0), 'LED-': (120, 70, 20)}[n]; w = 5
            else:
                col = palette[k % len(palette)]; k += 1; w = 2
            for i, j in mst(pts):
                d.line([X(pts[i][0]), Y(pts[i][1]), X(pts[j][0]), Y(pts[j][1])], fill=col, width=w)
            for (c, r) in pts:
                d.ellipse([X(c) - 4, Y(r) - 4, X(c) + 4, Y(r) + 4], outline=col, width=2)
            c, r = pts[0]; d.text((X(c) + 5, Y(r) - 14), n, fill=col, font=fs)
    img.save(path)

def main(netpath):
    b = build(netpath)
    nets = report(b)
    off = [(r, n, h) for n, items in nets.items() for r, n2, h in items if abs(h[0] - round(h[0])) > 0.05 or abs(h[1] - round(h[1])) > 0.05]
    lines = ['# Lista de cableado (cara de soldadura)', '',
             'Coordenadas (columna, fila) vistas desde la cara de componentes; en la cara de soldadura la columna se ve en espejo.',
             'Redes en **negrita**: potencia, con cable de 1–1,5 mm². El resto, con hilo fino rígido o puentes de estaño entre agujeros contiguos.', '']
    for n, items in sorted(nets.items(), key=lambda kv: (kv[0] not in POWER, kv[0])):
        if n == 'GND':
            pw = ['%s.%s (%d,%d)' % (r, p, round(h[0]), round(h[1])) for r, p, h in sorted(items) if (r, p) in GND_POT]
            sg = ['%s.%s (%d,%d)' % (r, p, round(h[0]), round(h[1])) for r, p, h in sorted(items) if (r, p) not in GND_POT]
            lines.append('- **GND de potencia** (cable grueso, con J1.2 en un extremo y Q1.3 en el otro): ' + ' · '.join(pw))
            lines.append('- GND de señal (hilo fino, unido a cualquier punto de la GND de potencia): ' + ' · '.join(sg))
            continue
        pts = ['%s.%s (%d,%d)' % (r, p, round(h[0]), round(h[1])) for r, p, h in sorted(items)]
        lines.append(('- **%s**: ' if n in POWER else '- %s: ') % n + ' · '.join(pts))
    open(os.path.join(PROJ, 'Lista_de_cableado.md'), 'w', encoding='utf8').write('\n'.join(lines) + '\n')
    draw(b, nets, False, os.path.join(PROJ, 'Plano_colocacion_cara_componentes.png'), 'Controlador de Acuario - colocacion (cara de componentes) - pad 1 en rojo')
    draw(b, nets, True, os.path.join(PROJ, 'Plano_cableado_cara_soldadura.png'), 'Controlador de Acuario - cableado (cara de soldadura, en espejo)')
    print('Pads fuera de rejilla (patas a doblar):', sorted(set((r, round(h[0], 2), round(h[1], 2)) for r, n, h in off)))

if __name__ == '__main__':
    main(sys.argv[1])
