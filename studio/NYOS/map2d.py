"""Sample with transitions: real map (Natural Earth via world-atlas, public domain) -> dive into the pin -> bottle -> lake.  map2d.py <frames dir> [snapshot seconds]"""
import sys, os, json, math; from PIL import Image, ImageDraw, ImageChops; import pressure2d as P2
from pressure2d import W, H, S, FPS, NAVY, ICE, AMB, CY, cl, ease, font
T = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/data/countries-50m.json')); sx, sy = T['transform']['scale']; tx, ty = T['transform']['translate']
ARCS = []
for a in T['arcs']:
    x = y = 0; pts = []
    for dx, dy in a: x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
    ARCS.append(pts)
def ring(r):
    out = []
    for i in r: out += ARCS[i] if i >= 0 else ARCS[~i][::-1]
    return out
C = []
for g in T['objects']['countries']['geometries']:
    polys = [g['arcs']] if g['type'] == 'Polygon' else g['arcs'] if g['type'] == 'MultiPolygon' else []
    for p in polys:
        r = ring(p[0]); xs = [v[0] for v in r]; ys = [v[1] for v in r]
        if max(xs) > -40 and min(xs) < 70 and max(ys) > -40 and min(ys) < 45 and max(xs) - min(xs) < 180: C.append((g['properties']['name'], r))
NYOS, YAO = (10.30, 6.44), (11.52, 3.87)
def mapframe(t):
    im = Image.new('RGB', (W * S, H * S), NAVY); d = ImageDraw.Draw(im, 'RGBA')
    a, b = ease((t - .8) / 2.0), ease((t - 3.0) / 1.8)
    lon = 18 + (12.5 - 18) * a + (10.7 - 12.5) * b; lat = 3 + (6.2 - 3) * a + (5.15 - 6.2) * b; k = 8.2 * (40 / 8.2) ** a * (150 / 40) ** b; k *= 1 + .02 * t
    P = lambda p: (((p[0] - lon) * k + W / 2) * S, (-(p[1] - lat) * k + H / 2) * S)
    for g in range(-40, 80, 10): d.line([P((g, -45)), P((g, 45))], fill=(53, 217, 232, 25), width=S); d.line([P((-45, g)), P((75, g))], fill=(53, 217, 232, 25), width=S)
    for name, r in C:
        pts = [P(p) for p in r]; cam = name == 'Cameroon' and t > 1.2
        d.polygon(pts, fill=(30, 74, 84) if cam else (20, 38, 56)); d.line(pts + pts[:1], fill=CY if cam else (70, 100, 128), width=(3 if cam else 1) * S)
    def label(p, s, sz, col, dy=0): x, y = P(p); d.text((x, y + dy * S), s, font=font('mono.ttf', sz * S), fill=col, anchor='mm', stroke_width=3 * S, stroke_fill=NAVY)
    if t < 2.2: label((19, 8), 'AFRICA', 34, ICE)
    if 2.2 < t: label((13.6, 4.9), 'CAMEROON', 30, CY)
    if t > 3.4:
        u = ease((t - 3.4) / 1.4); pts = [(YAO[0] + (NYOS[0] - YAO[0]) * i / 40 * u - .35 * math.sin(math.pi * i / 40 * u), YAO[1] + (NYOS[1] - YAO[1]) * i / 40 * u) for i in range(41)]
        d.line([P(p) for p in pts], fill=AMB, width=5 * S, joint='curve'); x, y = P(YAO); d.ellipse((x - 9 * S, y - 9 * S, x + 9 * S, y + 9 * S), fill=ICE); label(YAO, 'Yaoundé', 22, ICE, 28)
    if t > 4.6:
        p = cl((t - 4.6) / .45); drop = (1 - p * p) * 260 - (math.sin((t - 5.05) * 14) * 14 * math.exp(-(t - 5.05) * 7) if p >= 1 else 0); x, y = P(NYOS); y -= drop * S
        d.polygon([(x, y), (x - 17 * S, y - 36 * S), (x + 17 * S, y - 36 * S)], fill=(232, 72, 60)); d.ellipse((x - 22 * S, y - 66 * S, x + 22 * S, y - 22 * S), fill=(232, 72, 60)); d.ellipse((x - 8 * S, y - 52 * S, x + 8 * S, y - 36 * S), fill=ICE)
        if p >= 1:
            for j in range(3): r = ((t * .9 + j / 3) % 1) * 70 * S; d.ellipse((x - r, y - r * .45, x + r, y + r * .45), outline=(232, 72, 60, int(220 * (1 - r / (70 * S)))), width=3 * S)
            label(NYOS, 'LAKE NYOS', 32, ICE, -92)
    for s0, e0, parts in ((.2, 2.6, [('A lake in ', ICE), ('West-Central Africa', CY)]), (3.2, 6.0, [('In the highlands of ', ICE), ('Cameroon', AMB)])):
        if s0 <= t < e0:
            f = font('head.ttf', 46 * S * (.8 + .2 * cl((t - s0) / .2))); x = W * S / 2 - sum(d.textlength(s, font=f) for s, c in parts) / 2
            for s, c in parts: d.text((x, 662 * S), s, font=f, fill=c, anchor='lm', stroke_width=5 * S, stroke_fill=NAVY); x += d.textlength(s, font=f)
    return im, P(NYOS)
CUT, END = 6.0, 16.0
def frame(t):
    if t < CUT: return mapframe(t)[0].resize((W, H), Image.LANCZOS)
    m, pin = mapframe(min(t, CUT + .7)); base = m.resize((W, H), Image.LANCZOS); u = ease((t - CUT) / .8)
    if u >= 1: return P2.frame(t - CUT)
    cx, cy = pin[0] / S, pin[1] / S - 40; z = 1 + 2.5 * u * u                                  # dive: push into the pin while a round window opens
    base = base.transform((W, H), Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), Image.BILINEAR)
    mask = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mask); r = 30 + 1500 * u ** 2.2; md.ellipse((cx - r, cy - r, cx + r, cy + r), fill=255)
    out = Image.composite(P2.frame(t - CUT), base, mask); od = ImageDraw.Draw(out); od.ellipse((cx - r, cy - r, cx + r, cy + r), outline=AMB, width=6); return out
if __name__ == '__main__':
    OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 2:
        for s in sys.argv[2:]: frame(float(s)).save('%s/snap_%04.1f.png' % (OUT, float(s)))
    else:
        for i in range(int(END * FPS)): frame(i / FPS).save('%s/%04d.jpg' % (OUT, i), quality=93)
