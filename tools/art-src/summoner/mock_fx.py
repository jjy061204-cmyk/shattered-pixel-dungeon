# 전용 평타·고유기 확인 GIF: 게임 파일(시트·이펙트)을 그대로 읽어 시간표대로 겹침.   python3 mock_fx.py 출력.gif [이름…]
import os, re, sys
from PIL import Image, ImageDraw
import summon_fx as F
H = os.path.dirname(os.path.abspath(__file__)); M = os.path.join(H, '..', '..', '..', 'core', 'src', 'main'); A = lambda p: Image.open(os.path.join(M, 'assets', p)).convert('RGBA')
J = open(os.path.join(M, 'java/com/shatteredpixel/shatteredpixeldungeon/sprites/SummonSprite.java')).read()
FILE = {'slime_king': 'slime_king', 'glacier_slime': 'slime_glacier', 'volcano_slime': 'slime_volcano', 'abyss_slime': 'slime_abyss'}
def info(n):
    m = re.search(r'"sprites/summons/%s\.png", (\d+), (\d+), (\d+), (\d+), ([\d.]+)f' % FILE.get(n, n), J) or re.search(r'"sprites/summons/%s\.png", (\d+), (\d+), (\d+), (\d+)()' % FILE.get(n, n), J); return [int(m[i]) for i in (1, 2)]+[float(m[5] or .375)]
names = sys.argv[2:] or ['slime_king', 'glacier_slime', 'volcano_slime', 'abyss_slime', 'goblin_king', 'mush_lord', 'dragon_kobold', 'frog_king', 'fairy_queen', 'earth_lord', 'elder_treant', 'aurora_fly']
FINE = names[0] in F.ORDER[:8]; Z = 4; CW, CH = (132, 104) if FINE else (96, 72); COL = 4; hit, ult, bo = A('effects/summon_hit.png'), A('effects/summon_ult.png'), A('effects/summon_bolt.png'); rat = A('sprites/rat.png').crop((0, 0, 16, 15))
def big(im, s): k = s*Z if s < .74 else max(1, round(s*Z)); return im.resize((round(im.width*k), round(im.height*k)), 0)
out = []; T = 74                                    # 0.05초마다: 0-20 근접(atk2), 22-44 원거리, 46-73 고유기
FN = {n: A('effects/summon4/%s.png' % n) for n in names if n in F.ORDER[:8]}
for t in range(T):
    im = Image.new('RGBA', (CW*Z//2*COL, CH*Z//2*((len(names)+COL-1)//COL)), (66, 62, 72, 255)); 
    for q, n in enumerate(names):
        c = Image.new('RGBA', (CW*Z, CH*Z), (72, 68, 78, 255) if (q+q//COL) % 2 else (64, 60, 70, 255)); w, h, sc = info(n); s = A('sprites/summons/%s.png' % FILE.get(n, n)); r = F.ORDER.index(n); base = 84 if FINE else 58
        far = t >= 22; ex = (78 if far else 56)+20*FINE; sx = 26+24*FINE
        fr = 36+t//2 if 4 <= t//1 < 12 and False else (36+(t-3)//2 if 3 <= t < 15 else 42+(t-24)//2 if 24 <= t < 36 else 42+(t-47)//2 if 47 <= t < 59 else (t//5) % 6)
        if s.height < h*4: fr = [27, 28, 29, 30, 31, 14, 15, 16, 17, 18, 19][min(10, t-47)] if 47 <= t < 59 else 14+fr % 6 if fr >= 36 else fr
        def paste(i, x, y): c.alpha_composite(i, (max(0, int(x)), max(0, int(y)))) if x >= 0 and y >= 0 else c.alpha_composite(i.crop((max(0, -int(x)), max(0, -int(y)), i.width, i.height)), (max(0, int(x)), max(0, int(y))))
        sp = big(s.crop(((fr % 12)*w, (fr//12)*h, (fr % 12+1)*w, (fr//12+1)*h)), sc); e = big(rat, 1).transpose(0)
        paste(e, ex*Z-e.width/2, base*Z-e.height); paste(sp, sx*Z-sp.width/2, base*Z-sp.height)
        def fx(sheet, size, f, row, x, y, sc2): i = big(sheet.crop((f*size, row*size, f*size+size, row*size+size)), sc2); paste(i, x*Z-i.width/2, y*Z-i.height/2)
        if n in FN:
            def fine(ty, f, x, gy):
                z, N, top, co, g = {'u': (192, 16, 0, 8, 46), 'b': (128, 12, 384, 16, 33), 'h': (96, 9, 512, 16, 0)}[ty]
                if 0 <= f < N: i = big(FN[n].crop((f % co*z, top+f//co*z, f % co*z+z, top+f//co*z+z)), .5); paste(i, x*Z-i.width/2, gy*Z-i.height/2-g*Z*.5)
            fine('h' if t < 22 else 'b', t-9 if t < 22 else t-34, ex, base-8 if t < 22 else base-2)
            if 28 <= t < 34: u = (t-28)/5; f = t % 4; b = big(FN[n].crop((864+f % 2*48, 512+f//2*32, 912+f % 2*48, 544+f//2*32)), .5); (n in ('siren', 'mermaid', 'unicorn')) and paste(b, (sx+(ex-sx)*u-15)*Z, (base-18)*Z)
            fine('u', t-50, sx if n in ('monolith_golem', 'harpy', 'siren', 'mermaid', 'unicorn') else ex, base-2); im.alpha_composite(c.resize((CW*Z//2, CH*Z//2), 0), ((q % COL)*CW*Z//2, (q//COL)*CH*Z//2)); continue
        if 10 <= t < 17: fx(hit, 32, t-10, r, ex, base-8, 1.5)
        if 28 <= t < 34:
            u = (t-28)/5; b = bo.crop(((t % 4)*24, r*16, (t % 4)*24+24, r*16+16))
            if n in ('frog_king', 'abyss_slime'): u = u if u <= .6 else 1.2-u; L = max(4, int((ex-sx)*Z*u)); paste(b.resize((L, 16*Z), 0), sx*Z, (base-20)*Z)
            else: paste(big(b, 1), (sx+(ex-sx)*u-15)*Z, (base-19)*Z)
        if 34 <= t < 41: fx(hit, 32, t-34, r, ex, base-8, 1)
        k = (t-51)*5//7
        if t >= 51 and k < 10:
            nova = n in ('slime_king', 'glacier_slime', 'earth_lord', 'mush_lord', 'elder_treant', 'fairy_queen'); fx(ult, 64, k, r, sx if nova else ex, base-13, 1.25 if nova else 1)
        im.alpha_composite(c.resize((CW*Z//2, CH*Z//2), 0), ((q % COL)*CW*Z//2, (q//COL)*CH*Z//2))
    out.append(im.convert('RGB').quantize(160, dither=0))
out[0].save(sys.argv[1], save_all=True, append_images=out[1:], duration=60, loop=0)
if len(sys.argv) > 1:
    S = [out[i].convert('RGB') for i in (12, 38, 60)]; st = Image.new('RGB', (S[0].width, S[0].height*3))
    for i, x in enumerate(S): st.paste(x, (0, i*S[0].height))
    st.save(sys.argv[1].replace('.gif', '_still.png'))
