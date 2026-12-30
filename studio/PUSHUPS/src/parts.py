"""Copy the BodyParts3D meshes we need (CC BY-SA 2.1 JP) out of a clone.  parts.py <clone> <out dir>"""
import sys, subprocess, os
CLONE, OUT = sys.argv[1:3]; B = 'assets/BodyParts3D_data'
def git(*a): return subprocess.run(['git', '-C', CLONE, *a], capture_output=True, check=True).stdout
have = {l.split('/')[-1][:-4] for l in git('ls-tree', '-r', '--name-only', 'HEAD', B + '/stl').decode().split()}
comp = {}
for l in git('show', 'HEAD:%s/composite_parts.txt' % B).decode().splitlines()[1:]:
    f = l.split('\t')
    if len(f) >= 3: comp.setdefault(f[0], []).append(f[2])
def expand(i, seen=()):
    if i in have: return [i]
    return [p for c in comp.get(i, []) if c not in seen for p in expand(c, seen + (i,))]
WANT = dict(skin=['FMA7163'], pec=['FMA9627'], delt=['FMA32521'], tri=['FMA37688'], serr=['FMA13397'], abs=['FMA9628', 'FMA13335'], bi=['FMA37670'],
    bone=['FMA71331', 'FMA13321', 'FMA13394', 'FMA13303', 'FMA23463', 'FMA23466', 'FMA7485', 'FMA13478', 'FMA46565', 'FMA52748', 'FMA16585'])
os.makedirs(OUT, exist_ok=True)
for group, ids in WANT.items():
    got = sorted({p for i in ids for p in expand(i)})
    for p in got:
        d = '%s/%s_%s.stl' % (OUT, group, p)
        if not os.path.exists(d): open(d, 'wb').write(git('show', 'HEAD:%s/stl/%s.stl' % (B, p)))
    print(group, len(got), flush=True)
