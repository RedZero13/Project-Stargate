"""Small surface textures for the Blender props (own art): KEEP OUT tape, red carpet runner, teal curtain fabric.
Writes HollowKin/SourceArt/Surfaces/T_Surf_<name>.png; import_props.py turns them into MI_Surf_<name> (M_HK_Art)."""
import os, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = os.path.join(os.path.dirname(__file__), '..', 'HollowKin', 'SourceArt', 'Surfaces'); os.makedirs(OUT, exist_ok=True)
def noise(im, amt, seed):
    r = random.Random(seed); px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            d = r.randint(-amt, amt); c = px[x, y]; px[x, y] = tuple(max(0, min(255, v + d)) for v in c)
    return im
# tape: one strip along U (the tape mesh's UVs run along its length)
t = Image.new('RGB', (1024, 128), (238, 196, 30)); d = ImageDraw.Draw(t)
f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Black.ttf', 64) if os.path.exists('/System/Library/Fonts/Supplemental/Arial Black.ttf') else ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 64)
x = 10
while x < 1024: d.text((x, 26), 'KEEP OUT', font=f, fill=(20, 20, 20)); x += int(d.textlength('KEEP OUT', font=f)) + 60
d.rectangle((0, 0, 1024, 8), fill=(20, 20, 20)); d.rectangle((0, 120, 1024, 128), fill=(20, 20, 20))
noise(t, 8, 1).save(os.path.join(OUT, 'T_Surf_Tape.png'))
# red runner: deep red with a border pattern and woven noise
r = Image.new('RGB', (512, 512), (110, 18, 20)); d = ImageDraw.Draw(r)
for k, c in ((0, (60, 10, 10)), (22, (170, 130, 60)), (30, (60, 10, 10))): d.rectangle((k, -10, k + 8, 530), fill=c); d.rectangle((503 - k, -10, 511 - k, 530), fill=c)
noise(r, 14, 2).filter(ImageFilter.GaussianBlur(0.6)).save(os.path.join(OUT, 'T_Surf_Runner.png'))
# teal curtain fabric with soft vertical weave
c = Image.new('RGB', (512, 512), (92, 128, 126)); d = ImageDraw.Draw(c)
for x in range(0, 512, 4): d.line((x, 0, x, 512), fill=(84, 118, 116))
noise(c, 10, 3).save(os.path.join(OUT, 'T_Surf_Curtain.png'))
print('surfaces written')
