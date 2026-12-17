"""40-second cut of the V12 video: new hook (car, x-ray) + reused engine frames."""
import os, json
import ito_post_cel as P
RND = os.path.join(P.ROOT, "RENDERS"); FE = os.path.join(RND, "frames_engine"); FH = os.path.join(RND, "frames_hook2")
SEG = [("H", 1, 120), ("E", 91, 330), ("E", 331, 450), ("E", 571, 700), ("E", 881, 1000), ("E", 1201, 1560), ("E", 1741, 1800)]
MAP = []                                  # index n-1 -> (kind, src frame, is_contiguous_with_previous)
for kind, a, b in SEG:
    for i, s in enumerate(range(a, b + 1)): MAP.append((kind, s, i > 0 or (kind == "E" and MAP and MAP[-1][0] == "E" and False)))
# segment 2 continues segment 1 (330 -> 331): mark as contiguous
_pos = 120 + 240; MAP[_pos] = (MAP[_pos][0], MAP[_pos][1], True)
NF = len(MAP)
def load_info():
    E, H = {}, {}
    for fn in ("an_1.json", "an_901.json"):
        p = os.path.join(FE, fn)
        if os.path.exists(p): E.update({int(k): v for k, v in json.load(open(p)).items()})
    p = os.path.join(FH, "an_1.json")
    for fn in os.listdir(FH):
        if fn.startswith("an_") and fn.endswith(".json"): H.update({int(k): v for k, v in json.load(open(os.path.join(FH, fn))).items()})
    return E, H
