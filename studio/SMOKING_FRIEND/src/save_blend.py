# Saves an editable .blend of three key shots: python src/save_blend.py blend 1080 6 none
import sys; import film, bpy, os
OUT = os.path.abspath(sys.argv[1])
for name, t in (('friend_desk', 2.0), ('xray_body', 14.5), ('hemoglobin', 37.5)):
    i = max(j for j, s in enumerate(film.SHOT) if t >= s[0])
    film.start(1080, 1920, 6); sh = film.SHOT[i][1](); sh.setup(); sh.draw(t)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{name}.blend', compress=True)
