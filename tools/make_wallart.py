"""Wall artwork for the clinic, wards and labs (own art, procedural, no AI imagery). Writes
HollowKin/SourceArt/WallArt/T_Art_<name>.png and a contact sheet _sheet.png. Kinds (prefix of the name):
  paint_*   framed paintings: landscapes, sea, forest, night town, still life (waiting rooms, lounges, offices)
  notice_*  clinic notices / health posters (clinical rooms, corridors)
  lantern_* Project LANTERN 'patient wellness' posters (story; wards and labs)
  kid_*     children's crayon drawings (children's areas, isolation)
Imported by unreal_mcp/import_wallart.py; placed by dress_floors.py ('art' props). Run with tools/voice/.venv/bin/python."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(R, 'HollowKin', 'SourceArt', 'WallArt'); os.makedirs(OUT, exist_ok=True)
F = lambda n, s: ImageFont.truetype('/System/Library/Fonts/Supplemental/' + n, s)
SANS_B = lambda s: F('Arial Bold.ttf', s); SANS = lambda s: F('Arial.ttf', s); SERIF = lambda s: F('Georgia.ttf', s)
HAND = lambda s: F('Chalkduster.ttf', s) if os.path.exists('/System/Library/Fonts/Supplemental/Chalkduster.ttf') else F('Comic Sans MS.ttf', s)
TEAL = (70, 140, 132); RED = (170, 40, 46); NAVY = (28, 48, 78); CREAM = (236, 230, 214)
W, H = 1024, 768          # landscape canvas (paintings); posters use 768x1024
def grain(im, amt=10, seed=0):
    rnd = random.Random(seed); px = im.load(); w, h = im.size
    for _ in range(w * h // 6):
        x, y = rnd.randrange(w), rnd.randrange(h); c = px[x, y]; d = rnd.randint(-amt, amt)
        px[x, y] = tuple(max(0, min(255, v + d)) for v in c[:3]) + c[3:]
    return im
def age(im, seed=0):
    """yellowed, slightly stained paper / varnish"""
    rnd = random.Random(seed); w, h = im.size
    over = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(over)
    for _ in range(6):
        r = rnd.randint(w // 10, w // 4); x, y = rnd.randrange(w), rnd.randrange(h)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(120, 95, 50, rnd.randint(10, 26)))
    over = over.filter(ImageFilter.GaussianBlur(40))
    v = Image.new('RGBA', im.size, (0, 0, 0, 0)); vd = ImageDraw.Draw(v)
    for i in range(30):
        vd.rectangle((i, i, w - i, h - i), outline=(40, 30, 15, 6))
    return Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'), over), v).convert('RGB')
def frame(im, col=(52, 38, 26), mat=(230, 226, 214), fw=34, mw=40):
    w, h = im.size
    out = Image.new('RGB', (w + 2 * (fw + mw), h + 2 * (fw + mw)), col)
    d = ImageDraw.Draw(out)
    d.rectangle((fw, fw, out.width - fw, out.height - fw), fill=mat)
    out.paste(im, (fw + mw, fw + mw))
    for i in range(6):   # bevel
        d.rectangle((i, i, out.width - 1 - i, out.height - 1 - i), outline=tuple(min(255, c + 25 - i * 5) for c in col))
    return out.resize((W, H) if w >= h else (H, W), Image.LANCZOS)
def grad(w, h, top, bot):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1); d.line((0, y, w, y), fill=tuple(int(a + (b - a) * t) for a, b in zip(top, bot)))
    return im
def ridge(d, w, base, amp, col, seed, rough=6):
    rnd = random.Random(seed); pts = [(0, base)]; y = base
    for x in range(0, w + 40, 40):
        y = base + amp * math.sin(x / (w / (2 + seed % 3)) + seed) + rnd.uniform(-rough, rough); pts.append((x, y))
    pts += [(w, 2000), (0, 2000)]; d.polygon(pts, fill=col)
# ---------------- paintings ----------------
def paint_hills(seed, sky, sun, hills):
    w, h = 900, 640; im = grad(w, h, sky[0], sky[1]); d = ImageDraw.Draw(im)
    d.ellipse((w * 0.68, h * 0.18, w * 0.68 + 90, h * 0.18 + 90), fill=sun)
    for i, c in enumerate(hills):
        ridge(d, w, h * (0.45 + i * 0.13), 30 + i * 12, c, seed + i)
    im = im.filter(ImageFilter.GaussianBlur(1.2)); return frame(grain(im, 8, seed))
def paint_sea(seed):
    w, h = 900, 640; im = grad(w, h, (176, 198, 214), (226, 214, 190)); d = ImageDraw.Draw(im)
    d.rectangle((0, h * 0.55, w, h), fill=(52, 84, 104))
    rnd = random.Random(seed)
    for i in range(140):
        y = rnd.uniform(h * 0.56, h); x = rnd.uniform(0, w); L = rnd.uniform(20, 70)
        d.line((x, y, x + L, y), fill=(150, 176, 190), width=2)
    d.polygon([(w * 0.2, h * 0.55), (w * 0.27, h * 0.38), (w * 0.31, h * 0.55)], fill=(232, 228, 216))   # sail
    d.line((w * 0.27, h * 0.36, w * 0.27, h * 0.56), fill=(60, 50, 40), width=3)
    d.polygon([(w * 0.18, h * 0.56), (w * 0.34, h * 0.56), (w * 0.31, h * 0.59), (w * 0.2, h * 0.59)], fill=(90, 60, 40))
    return frame(grain(im.filter(ImageFilter.GaussianBlur(1)), 8, seed), col=(30, 30, 32))
def paint_forest(seed):
    w, h = 900, 640; im = grad(w, h, (196, 206, 190), (120, 140, 118)); d = ImageDraw.Draw(im); rnd = random.Random(seed)
    for layer, (col, sc) in enumerate([((150, 168, 146), 0.6), ((96, 120, 96), 0.8), ((54, 78, 60), 1.0)]):
        for i in range(26):
            x = rnd.uniform(-40, w + 40); base = h * (0.62 + layer * 0.12); th = rnd.uniform(160, 300) * sc
            d.polygon([(x, base - th), (x - th * 0.22, base), (x + th * 0.22, base)], fill=col)
    d.rectangle((0, h * 0.86, w, h), fill=(60, 70, 50))
    return frame(grain(im.filter(ImageFilter.GaussianBlur(0.8)), 8, seed))
def paint_night(seed):
    w, h = 900, 640; im = grad(w, h, (16, 22, 40), (54, 50, 70)); d = ImageDraw.Draw(im); rnd = random.Random(seed)
    for i in range(80): x, y = rnd.uniform(0, w), rnd.uniform(0, h * 0.5); d.point((x, y), fill=(230, 230, 210))
    d.ellipse((w * 0.15, h * 0.12, w * 0.15 + 70, h * 0.12 + 70), fill=(236, 230, 200))
    x = 0
    while x < w:
        bw = rnd.uniform(50, 120); bh = rnd.uniform(120, 300); d.rectangle((x, h - bh, x + bw, h), fill=(20, 22, 30))
        for wy in range(int(h - bh + 15), h - 20, 28):
            for wx in range(int(x + 10), int(x + bw - 14), 22):
                if rnd.random() < 0.3: d.rectangle((wx, wy, wx + 9, wy + 13), fill=(230, 190, 110))
        x += bw + 4
    return frame(grain(im, 6, seed), col=(24, 24, 26), mat=(200, 196, 186))
def paint_flowers(seed):
    w, h = 640, 860; im = grad(w, h, (70, 66, 60), (40, 38, 36)); d = ImageDraw.Draw(im); rnd = random.Random(seed)
    d.polygon([(w * 0.38, h * 0.62), (w * 0.62, h * 0.62), (w * 0.58, h * 0.92), (w * 0.42, h * 0.92)], fill=(150, 160, 170))
    for i in range(14):
        x, y = w / 2 + rnd.uniform(-170, 170), h * 0.35 + rnd.uniform(-160, 120)
        d.line((w / 2, h * 0.62, x, y), fill=(70, 100, 60), width=4)
        r = rnd.uniform(24, 44); c = rnd.choice([(200, 70, 70), (230, 200, 90), (230, 230, 220), (190, 110, 150)])
        for k in range(6):
            a = k * math.pi / 3; d.ellipse((x + math.cos(a) * r * 0.6 - r * 0.5, y + math.sin(a) * r * 0.6 - r * 0.5, x + math.cos(a) * r * 0.6 + r * 0.5, y + math.sin(a) * r * 0.6 + r * 0.5), fill=c)
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(80, 60, 30))
    return frame(grain(im.filter(ImageFilter.GaussianBlur(1.0)), 9, seed), col=(80, 60, 34))
# ---------------- notices / posters (portrait) ----------------
PW, PH = 768, 1024
def poster(bg, band, title, lines, foot, icon=None, seed=0, title_col=(255, 255, 255)):
    im = Image.new('RGB', (PW, PH), bg); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, PW, 230), fill=band)
    y = 60
    for ln in title.split('\n'):
        f = SANS_B(70 if len(ln) < 14 else 54); tw = d.textlength(ln, font=f); d.text(((PW - tw) / 2, y), ln, font=f, fill=title_col); y += 78
    if icon: icon(d)
    y = 640
    for ln in lines:
        f = SANS(34); tw = d.textlength(ln, font=f); d.text(((PW - tw) / 2, y), ln, font=f, fill=(40, 44, 48)); y += 50
    d.rectangle((0, PH - 90, PW, PH), fill=band); f = SANS_B(28); tw = d.textlength(foot, font=f); d.text(((PW - tw) / 2, PH - 64), foot, font=f, fill=(255, 255, 255))
    return age(grain(im, 6, seed), seed)
def ico_hands(d):
    for dx in (-110, 110):
        cx = PW / 2 + dx; d.rounded_rectangle((cx - 70, 330, cx + 70, 560), 50, fill=(230, 190, 160))
        for k in range(4): d.rounded_rectangle((cx - 64 + k * 34, 280, cx - 38 + k * 34, 360), 12, fill=(230, 190, 160))
    for i in range(12): x, y = PW / 2 + random.Random(i).uniform(-200, 200), 300 + random.Random(i + 9).uniform(0, 260); d.ellipse((x, y, x + 22, y + 22), outline=(80, 150, 200), width=4)
def ico_shush(d):
    d.ellipse((PW / 2 - 150, 280, PW / 2 + 150, 580), fill=(232, 200, 170)); d.rounded_rectangle((PW / 2 - 18, 380, PW / 2 + 18, 560), 16, fill=(210, 170, 140))
    d.ellipse((PW / 2 - 70, 380, PW / 2 - 40, 410), fill=(40, 40, 40)); d.ellipse((PW / 2 + 40, 380, PW / 2 + 70, 410), fill=(40, 40, 40))
def ico_cross(d):
    d.rectangle((PW / 2 - 60, 290, PW / 2 + 60, 590), fill=RED); d.rectangle((PW / 2 - 150, 380, PW / 2 + 150, 500), fill=RED)
def ico_heart(d):
    cx = PW / 2; d.ellipse((cx - 170, 300, cx, 460), fill=RED); d.ellipse((cx, 300, cx + 170, 460), fill=RED); d.polygon([(cx - 165, 410), (cx + 165, 410), (cx, 590)], fill=RED)
    pts = [(cx - 230, 470), (cx - 80, 470), (cx - 50, 420), (cx - 10, 530), (cx + 30, 440), (cx + 60, 470), (cx + 230, 470)]; d.line(pts, fill=(255, 255, 255), width=10)
def ico_lantern(d):
    cx = PW / 2; d.rectangle((cx - 90, 300, cx + 90, 560), outline=(230, 190, 90), width=10); d.rectangle((cx - 120, 280, cx + 120, 300), fill=(230, 190, 90))
    d.rectangle((cx - 120, 560, cx + 120, 580), fill=(230, 190, 90)); d.ellipse((cx - 45, 370, cx + 45, 490), fill=(255, 220, 130))
def ico_child(d):
    cx = PW / 2; d.ellipse((cx - 60, 290, cx + 60, 410), fill=(240, 210, 180)); d.rounded_rectangle((cx - 90, 420, cx + 90, 590), 40, fill=TEAL)
    d.arc((cx - 35, 340, cx + 35, 390), 20, 160, fill=(60, 40, 40), width=5)
def ico_evac(d):
    d.rectangle((90, 270, PW - 90, 600), outline=(30, 120, 60), width=6)
    for x0, y0, x1, y1 in ((120, 300, 330, 420), (360, 300, 640, 420), (120, 470, 640, 570)): d.rectangle((x0, y0, x1, y1), outline=(40, 40, 40), width=4)
    d.line((200, 520, 600, 520), fill=(30, 140, 60), width=8); d.polygon([(600, 500), (640, 520), (600, 540)], fill=(30, 140, 60))
    d.ellipse((180, 505, 210, 535), fill=RED)
# ---------------- children's drawings ----------------
def kid(seed, words, scene):
    im = Image.new('RGB', (W, H), (246, 244, 236)); d = ImageDraw.Draw(im); rnd = random.Random(seed)
    def wob(pts, col, w=7):
        q = [(x + rnd.uniform(-4, 4), y + rnd.uniform(-4, 4)) for x, y in pts]; d.line(q + [q[0]] if len(q) > 2 else q, fill=col, width=w, joint='curve')
    def stick(x, y, s, col, hair=None):
        d.ellipse((x - 26 * s, y - 120 * s, x + 26 * s, y - 68 * s), outline=col, width=6)
        wob([(x, y - 68 * s), (x, y)], col); wob([(x, y), (x - 30 * s, y + 70 * s)], col); wob([(x, y), (x + 30 * s, y + 70 * s)], col)
        wob([(x - 45 * s, y - 40 * s), (x + 45 * s, y - 40 * s)], col)
        if hair: d.arc((x - 30 * s, y - 128 * s, x + 30 * s, y - 80 * s), 180, 360, fill=hair, width=10)
    d.ellipse((W - 220, 40, W - 90, 170), outline=(240, 180, 30), width=10)
    for k in range(10): a = k * math.pi / 5; d.line((W - 155 + math.cos(a) * 80, 105 + math.sin(a) * 80, W - 155 + math.cos(a) * 120, 105 + math.sin(a) * 120), fill=(240, 180, 30), width=7)
    wob([(0, H - 120), (W, H - 130)], (60, 160, 60), 12)
    scene(d, wob, stick, rnd)
    f = HAND(58); d.text((70, 60), words, font=f, fill=(200, 50, 60))
    return grain(im, 5, seed)
def scene_house(d, wob, stick, rnd):
    wob([(150, 600), (150, 380), (420, 380), (420, 600)], (180, 60, 60), 9); wob([(130, 390), (285, 250), (440, 390)], (130, 70, 40), 9)
    wob([(260, 600), (260, 500), (320, 500), (320, 600)], (90, 60, 40), 7); stick(600, 560, 1.4, (40, 60, 180), (90, 60, 30)); stick(760, 600, 1.0, (200, 60, 140), (200, 140, 40))
def scene_lantern(d, wob, stick, rnd):
    wob([(380, 230), (640, 230), (640, 560), (380, 560)], (230, 180, 40), 9); d.ellipse((460, 330, 560, 450), fill=(255, 210, 90))
    for i in range(5): stick(140 + i * 180 if i != 2 else 900, 640, 0.8, (40, 40, 40))
def scene_window(d, wob, stick, rnd):
    wob([(200, 180), (820, 180), (820, 560), (200, 560)], (80, 80, 90), 9); wob([(510, 180), (510, 560)], (80, 80, 90)); wob([(200, 370), (820, 370)], (80, 80, 90))
    stick(350, 620, 1.1, (200, 60, 140), (60, 40, 20)); d.ellipse((620, 230, 700, 310), fill=(230, 230, 240))
def scene_dog(d, wob, stick, rnd):
    d.ellipse((450, 470, 700, 590), outline=(120, 80, 40), width=9); d.ellipse((660, 410, 760, 500), outline=(120, 80, 40), width=9)
    for x in (480, 540, 620, 670): wob([(x, 580), (x, 650)], (120, 80, 40))
    stick(260, 580, 1.2, (40, 60, 180), (90, 60, 30))
ART = {
    'paint_hills_dawn': lambda: paint_hills(1, ((214, 190, 170), (236, 222, 196)), (240, 200, 150), [(150, 150, 140), (110, 120, 104), (70, 86, 70)]),
    'paint_hills_dusk': lambda: paint_hills(5, ((90, 70, 110), (220, 140, 110)), (250, 190, 120), [(110, 80, 100), (70, 60, 80), (40, 36, 52)]),
    'paint_hills_green': lambda: paint_hills(9, ((170, 200, 220), (220, 232, 236)), (250, 246, 220), [(140, 170, 120), (100, 140, 90), (60, 100, 60)]),
    'paint_sea': lambda: paint_sea(3), 'paint_forest': lambda: paint_forest(4), 'paint_night': lambda: paint_night(6), 'paint_flowers': lambda: paint_flowers(7),
    'notice_hands': lambda: poster((244, 246, 244), TEAL, 'CLEAN HANDS\nSAVE LIVES', ['Wash for twenty seconds.', 'Before and after every patient.'], "ST. BRIGID'S CLINIC  //  INFECTION CONTROL", ico_hands, 11),
    'notice_quiet': lambda: poster((240, 242, 246), NAVY, 'QUIET\nPLEASE', ['Patients are resting.', 'Thank you for your patience.'], "ST. BRIGID'S CLINIC", ico_shush, 12),
    'notice_firstaid': lambda: poster((246, 244, 240), RED, 'FIRST AID', ['Report any injury at once.', 'Kits on every floor, by the lifts.'], 'HEALTH AND SAFETY', ico_cross, 13),
    'notice_heart': lambda: poster((244, 240, 240), (120, 30, 40), 'KNOW YOUR\nHEARTBEAT', ['Free checks at reception,', 'Mondays and Thursdays.'], 'CARDIOLOGY  //  GROUND FLOOR', ico_heart, 14),
    'notice_evac': lambda: poster((242, 246, 242), (30, 110, 60), 'FIRE\nEVACUATION', ['Do not use the lifts.', 'Follow the green signs to the stairs.'], 'YOU ARE HERE', ico_evac, 15),
    'lantern_wellness': lambda: poster((236, 232, 220), (40, 34, 30), 'PROJECT\nLANTERN', ['Every child deserves a light.', 'A state wellness initiative.'], 'HALVORSEN PAEDIATRIC RESEARCH', ico_lantern, 16, (240, 200, 110)),
    'lantern_calm': lambda: poster((230, 236, 236), (30, 60, 66), 'A CALM CHILD\nIS A WELL CHILD', ['Report changes in behaviour', 'to your ward lead. Always.'], 'PROJECT LANTERN  //  WARD PROTOCOL 7', ico_child, 17),
    'lantern_staff': lambda: poster((238, 234, 226), (90, 20, 26), 'STAFF ONLY\nBEYOND B8', ['Clearance L-3 or higher.', 'Do not discuss the program.'], 'SECURITY  //  LANTERN FACILITY', ico_cross, 18),
    'kid_house': lambda: kid(21, 'ME AND MAX', scene_house), 'kid_lantern': lambda: kid(22, 'THE LITE ROOM', scene_lantern),
    'kid_window': lambda: kid(23, 'I CAN SEE THE MOON', scene_window), 'kid_dog': lambda: kid(24, 'ROFUS', scene_dog),
}
if __name__ == '__main__':
    imgs = {}
    for name, fn in ART.items():
        im = fn().convert('RGB'); im.save(os.path.join(OUT, 'T_Art_%s.png' % name)); imgs[name] = im
    sheet = Image.new('RGB', (6 * 230, 4 * 230), (20, 20, 22))
    for i, (n, im) in enumerate(imgs.items()):
        t = im.copy(); t.thumbnail((220, 220)); sheet.paste(t, (5 + (i % 6) * 230, 5 + (i // 6) * 230))
    sheet.save(os.path.join(OUT, '_sheet.png')); print('wrote', len(imgs), 'artworks to', OUT)
