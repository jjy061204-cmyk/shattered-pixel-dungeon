# 평타(단순)와 배운 기술 이펙트 확인 GIF — SkillFx·LegendFx·SummonFx.Fine의 자리와 시간표를 흉내.   python3 mock_skill_fx.py 출력.gif 글꼴.ttf
import os, re, sys
from PIL import Image, ImageDraw, ImageFont
import skill_fx as K, summon_fx as S, legend_fx as L
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core', 'src', 'main'); A = lambda p: Image.open(os.path.join(M, 'assets', p)).convert('RGBA'); J = open(os.path.join(M, 'java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')).read()
FILE = {'slime_king': 'slime_king', 'glacier_slime': 'slime_glacier', 'volcano_slime': 'slime_volcano', 'abyss_slime': 'slime_abyss'}
Z = 4; W, H = 84, 62; DT = .05; FT = ImageFont.truetype(sys.argv[2], 22); rat = A('sprites/rat.png').crop((0, 0, 16, 15)).transpose(0)
B, O, SK = [{q: A('effects/skill/%s_%s.png' % (n, q)) for q in ('fine', 'coarse')} for n in ('basic', 'bolt', 'skill')]
zm = lambda i, s: i.resize((max(1, round(i.width*s*Z)), max(1, round(i.height*s*Z))), 0)
# 이름, 원거리?, [(기술 이름, 종류, 값, 빛깔)…]  종류: k 공용 그림 / l 5성 시트 줄 / h·b 4성 정밀 평타·전용타
LIST = [('astrea', 0, [('섬광 이연격', 'l', (0, 1), 0), ('일섬', 'l', (3,), 0)]), ('lunaris', 1, [('별자리 저주', 'l', (2,), 0), ('밤하늘 장막', 'k', 'ward', 0x8060C0)]), ('garon', 0, [('갑주 깨기', 'l', (2,), 0), ('대검 휩쓸기', 'l', (0,), 0)]),
 ('freya', 1, [('얼음 화살', 'l', (2,), 0), ('서리 족쇄', 'k', 'roots', 0)]), ('kael', 0, [('쌍단검', 'l', (0,), 0), ('죽음의 표식', 'k', 'mark', 0xD060F0)]), ('dullahan', 0, [('목 베기', 'h', 0, 0), ('공포의 칼날', 'k', 'terror', 0)]),
 ('siren', 1, [('홀리는 노래', 'h', 0, 0), ('물결 장막', 'k', 'ward', 0x70C0E0)]), ('fenrir', 0, [('신을 문 이빨', 'k', 'bleed', 0), ('삼키는 턱', 'k', 'execute', 0x80D8FF)]), ('volcano_slime', 1, [('화산탄', 'k', 'burn', 0), ('끓는 분노', 'k', 'rage', 0xFF5020)])]
def clip(n, far, skills):
    lg = n in L.ORDER; row = S.ORDER.index(n); co = 8 <= row < 24; q = 'coarse' if co else 'fine'; f = 'legend_'+n if lg else FILE.get(n, n); sh = A('sprites/summons/%s.png' % f); m = re.search(r'summons/%s\.png", (\d+), (\d+), (\d+), (\d+)(?:, ([\d.]+)f)?' % f, J)
    w, h, sc = (int(m[1]), int(m[2]), float(m[5] or .375)) if m else (48, 48, .5); atk = [14, 15, 16, 17, 18, 19] if m else [13, 14, 15, 0]; fps = 14 if m else 15; hit = .3; ev = [('평타', None), ('평타', None)]+[(s[0], s) for s in skills]; T = 1.15; out = []
    own = A('effects/legend/%s.png' % n) if lg else A('effects/summon4/%s.png' % n) if row < 8 else None
    for k in range(int(T*len(ev)/DT)):
        t = k*DT; e = min(len(ev)-1, int(t/T)); u = t-e*T; name, sk = ev[e]; c = Image.new('RGBA', (W*Z, H*Z), (68, 64, 74, 255)); X0, Y = 26, 36; X1 = X0+(34 if far else 16); selfs = sk and sk[2] in ('ward', 'rage')
        for gx in range(-1, 7):
            for gy in range(-1, 6):
                if (gx+gy) % 2: c.paste((74, 70, 80, 255), ((X0-8+gx*16)*Z, (Y-40+gy*16)*Z, (X0+8+gx*16)*Z, (Y-24+gy*16)*Z))
        def put(i, x, y): z = Image.new('RGBA', c.size); z.paste(i, (round(x*Z-i.width/2), round(y*Z-i.height/2))); c.alpha_composite(z)
        fi = int(u*fps); fr = atk[fi] if fi < len(atk) else 0; col = sh.width//w; b = zm(rat, 1); put(b, X1, Y+7-7.5); sp = zm(sh.crop(((fr % col)*w, (fr//col)*h, (fr % col+1)*w, (fr//col+1)*h)), sc); put(sp, X0, Y+7-sp.height/Z/2)
        def show(im, s, cols, i, sz, x, y): 
            if i is not None: put(zm(im.crop((i % cols*sz[0], i//cols*sz[1], i % cols*sz[0]+sz[0], i//cols*sz[1]+sz[1])), s), x, y)
        a = 24 if co else 48; s1 = 1 if co else .5; land = hit
        if far:
            fly = (X1-X0)/260; land = .1+fly
            if .1 <= u < land: bw = 16 if co else 32; show(O[q], s1, 4, row*4+int(u/.06) % 4, (bw, bw//2), X0+(X1-X0)*(u-.1)/fly-3, Y-1)
        i = int((u-land)/.04)
        if u >= land and i < 6: show(B[q], s1, 6, row*6+i, (a, a), X1, Y-2)
        if sk:
            v = u-land-.02
            if v >= 0:
                if sk[1] == 'k':
                    i = int(v/.055)
                    if i < 8:
                        key = K.KEYS.index(sk[2]); im = SK[q]; z = 32 if co else 64; g = im.crop(((key*8+i) % 16*z, (key*8+i)//16*z, (key*8+i) % 16*z+z, (key*8+i)//16*z+z))
                        if sk[3]: r = g.split(); g = Image.merge('RGBA', [r[j].point(lambda p, j=j: p*(sk[3] >> (16-8*j) & 255)//255) for j in range(3)]+[r[3]])
                        put(zm(g, s1), X0 if selfs else X1, Y-2)
                elif sk[1] == 'l':
                    for j, r in enumerate(sk[2]):
                        d = {0: .028, 1: .028, 2: .032, 3: .052}[r]; i = int((v-j*.16)/d); show(own, .5, 14, r*14+i if 0 <= i < 14 and v >= j*.16 else None, (128, 128), X1 if r > 1 else X0+16, Y-3)
                else: i = int(v/.036); put(zm(own.crop((i*96, 512, i*96+96, 608)), .5), X1, Y-3) if i < 9 else None
        d = ImageDraw.Draw(c); tx = name if not sk else '배운 기술 – '+name; d.text((W*Z/2, H*Z-20), tx, font=FT, fill=(255, 216, 120) if sk else (200, 200, 210), anchor='mm', stroke_width=2, stroke_fill=(30, 26, 36)); out.append(c.convert('RGB'))
    return out
CL = [clip(*x) for x in LIST]; N = len(CL[0]); F = []
for k in range(N):
    im = Image.new('RGB', (W*Z*3, H*Z*3)); [im.paste(c[k], (i % 3*W*Z, i//3*H*Z)) for i, c in enumerate(CL)]; F.append(im)
P = [f.quantize(200, dither=0) for f in F]; P[0].save(sys.argv[1], save_all=True, append_images=P[1:], duration=50, loop=0)
st = Image.new('RGB', (W*2*3, H*2*3*4))
for j, k in enumerate((8, 23+3, 46+10, 69+10)): st.paste(F[k].resize((W*6, H*6), 0), (0, j*H*6))
st.save(sys.argv[1].replace('.gif', '_still.png'))
