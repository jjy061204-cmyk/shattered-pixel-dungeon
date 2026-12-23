# 진화 계통표 그림: 게임 안 비율 그대로(던전 한 칸 = 64px, 확대 4배). python3 evo_table.py 출력.png
import os, re, sys
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..', '..', 'core', 'src', 'main')
J = open(os.path.join(R, 'java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')).read()
S = open(os.path.join(R, 'java/com/shatteredpixel/shatteredpixeldungeon/actors/mobs/summons/SummonMob.java')).read()
KO = dict(re.findall(r'summonmob\$(\w+)\.name=(.*)', open(os.path.join(R, 'assets/messages/actors/actors_ko.properties'), encoding='utf8').read()))
def sprite(c):
    kind, a = re.search(r'class %s extends (\w+) \{ public %s\(\)\{ super\( (.*?) \); \}' % (c, c), J).groups(); a = [x.strip() for x in a.split(',')]
    im = Image.open(os.path.join(R, 'assets', a[0].strip('"'))).convert('RGBA')
    if kind == 'ClassicSlime': w, h = (int(a[2]), int(a[3])) if len(a) > 2 else (14, 12); s = 1
    else: w, h = int(a[1]), int(a[2]); s = 1
    if kind == 'Epic': v = a[5] if len(a) > 5 else '0.375f'; s = 1/3 if '/' in v else float(v[:-1])
    f = im.crop((0, 0, w, h)); f = f.crop(f.getbbox()); k = 4*s
    return f.resize((round(f.width*k), round(f.height*k)), Image.NEAREST if k == int(k) else Image.LANCZOS)
def tier(c): return int(re.search(r'class %s extends SummonMob.*?setup\( (\d)' % c, S, re.S).group(1))
rows = []
for l in re.findall(r'\n\t\t(line\( .*)', S): p = re.findall(r'line\( (\w+)\.class, (\w+)\.class', l); rows.append([p[0][0]] + [q[1] for q in p])
def main(out, rows=rows):
    F = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 19) if os.path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc') else ImageFont.truetype(os.popen('fc-match -f %{file} :lang=ko').read(), 19)
    W, Hh = 230, 192; im = Image.new('RGBA', (W*4, Hh*len(rows)+34), (52, 48, 60, 255)); d = ImageDraw.Draw(im)
    for t in range(4): d.text((W*t+W//2, 17), '%d성' % (t+1), font=F, fill=(255, 224, 112), anchor='mm')
    for j, r in enumerate(rows):
        y = 34+j*Hh; d.rectangle((0, y, W*4, y+Hh-3), fill=(70, 66, 80, 255) if j % 2 else (62, 58, 72, 255))
        for i, c in enumerate(r):
            x = (tier(c)-1)*W; s = sprite(c); im.alpha_composite(s, (x+(W-s.width)//2, y+Hh-36-s.height)); d.text((x+W//2, y+Hh-19), KO[c.lower()], font=F, fill='white', anchor='mm')
            if i: d.text((x, y+100), '▶', font=F, fill=(144, 240, 192), anchor='mm')
    im.convert('RGB').save(out)
if __name__ == '__main__': main(sys.argv[1]) if len(sys.argv) < 3 else (main(sys.argv[1], rows[:9]), main(sys.argv[2], rows[9:]))
