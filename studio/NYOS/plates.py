"""3D plates from heroes.py.  plates.py <out dir> bulge|stills [frame count]
bulge: the lake surface swells (opening and ending). stills: heroes 3, 4, 5 for the 2D film to move over."""
import sys, os, math, time
OUT, WHAT = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 60
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(HERE + '/heroes.py').read(); src = src[:src.index("for n in (A[3]")]
sys.argv = ['heroes', OUT, '960', '12']; exec(src)
os.makedirs(OUT, exist_ok=True)
if WHAT == 'stills':
    for n, f in (('3', h3), ('4', h4), ('5', h5)):
        start(1280, 720, 12); f(); shoot('%s/hero%s.png' % (OUT, n)); print('DONE', n, flush=True)
else:
    os.environ['THR'] = '2'; start(960, 540, 8); h1(); o = bpy.data.objects['lake']
    co = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', co); co = co.reshape(-1, 3); X, Y = co[:, 0].copy(), co[:, 1].copy()
    base = 1.9 * np.exp(-((X ** 2 + Y ** 2) / 2.6) ** 1.3); ripple = co[:, 2] - base
    for i in range(N):
        t0 = time.time(); u = i / (N - 1); amp = .12 + .88 * u ** 1.6
        r = np.sqrt(X ** 2 + Y ** 2); co[:, 2] = base * amp * (1 + .06 * math.sin(u * 22)) + ripple + .035 * np.sin(r * 5 - u * 26) * np.exp(-r / 2.5) * (.3 + u)
        o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
        cam((1.2 - .5 * u, -10.5 + 1.6 * u, 3.4 - .3 * u), (0, .2, .8), 46)
        if not os.path.exists('%s/%03d.png' % (OUT, i)): shoot('%s/%03d.png' % (OUT, i))
        print('FRAME', i, round(time.time() - t0, 1), flush=True)
