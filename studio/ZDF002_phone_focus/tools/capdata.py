"""words.json -> src/capdata.js : caption groups with per-word timings and accent flags"""
import json, re, sys
sys.path.insert(0, '.')
from captions import chunks
words = json.load(open('audio/vo.words.json'))
ACC = {'second', 'machine', 'lenses', 'bend', 'never', 'coil', 'magnets', 'current', 'slides', 'half', 'millimeter', 'pixels', 'sensor', 'perfectly', 'click', 'sharp', 'hook', 'lab'}
# custom breaks: force a break after these word indices' text
SIZES = [3,2,3,2,2,2,3,1,3,2,3,3,3,3,1,4,3,2,2,3,3,3,3,2,2,3,3,3,3,2,1,2,2,1,3,2]
assert sum(SIZES) == len(words), (sum(SIZES), len(words))
groups, k = [], 0
for n in SIZES: groups.append(words[k:k + n]); k += n
out = []
for i, g in enumerate(groups):
    s = g[0]['s'] - 0.05
    e = groups[i + 1][0]['s'] - 0.05 if i + 1 < len(groups) else g[-1]['e'] + 0.6
    ws = [[re.sub(r'[.,;:]+$', '', w['w']).upper(), round(w['s'], 2), int(re.sub(r'\W', '', w['w']).lower() in ACC)] for w in g]
    out.append([round(s, 2), round(e, 2), ws])
open('src/capdata.js', 'w').write('export const CAPS = ' + json.dumps(out) + ';\n')
for o in out: print(o[0], ' '.join(w[0] for w in o[2]))
print('dur', words[-1]['e'] + 0.9)
