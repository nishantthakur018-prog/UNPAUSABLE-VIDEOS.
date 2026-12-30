"""Does the test really work on a phone? Right-eye blind spot (typical values): centre about 15.5 deg outward,
about 5.5 deg wide, about 7.5 deg high, centre about 1.5 deg below eye level. People differ by a degree or two."""
import math
CX,DX,Y,R=150,930,700,44           # cross x, dot x, both y, dot radius in the 1080x1920 frame
near,far=15.5+2.75,15.5-2.75
print("cross-dot distance",DX-CX,"px of 1080")
print("screen width | gap  | best distance | dot fully hidden between")
for name,w in(("small phone 62 mm",62),("normal phone 68 mm",68),("large phone 72 mm",72),("large phone, sides cropped by the app",72*1.18)):
    mm=w/1080; gap=(DX-CX)*mm; r=R*mm
    best=gap/math.tan(math.radians(15.5)); lo=(gap+r)/math.tan(math.radians(near)); hi=(gap-r)/math.tan(math.radians(far))
    v=math.degrees(math.atan((r)/best))
    print(f"{name:38s}| {gap:4.0f} mm | {best/10:4.1f} cm | {lo/10:4.1f} to {hi/10:4.1f} cm | dot radius {v:.1f} deg (blind spot half height 3.75, offset 1.5 -> {'ok' if v+1.5<3.75 else 'TOO BIG'})")
print("\nBest distance if the blind spot sits at 12, 13.5 or 15.5 degrees (people differ):")
for name,w in(("small phone 62 mm",62),("normal phone 68 mm",68),("large phone 72 mm",72)):
    print(f"{name:20s}",*(f"{(DX-CX)*w/1080/math.tan(math.radians(a))/10:5.1f} cm" for a in(12,13.5,15.5)))
