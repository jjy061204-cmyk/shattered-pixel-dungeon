# 소환사 게임 안 도트 (12-29, 지금 쓰는 것) — 사용자 요청: '선택 이미지를 기반으로 녹픽던 영웅식으로 다시'
#  원작 sprites/mage.png(12x15칸 21장 x 갑옷 7단계)의 몸·팔·동작 위에 1배 굵기로: 뒤로 처진 검은 두건, 그늘진 얼굴과 푸른 두 눈,
#  은테 두른 어깨 망토와 푸른 보석, 발목까지 덮는 로브(앞자락은 밝은 잿빛). 갑옷 단계는 로브 위에 겹친 갑옷 빛깔로 구별
# 실행: python3 summoner_px.py [확인.png] [write]  → sprites/summoner_px.png
import os, sys
from PIL import Image
from knight_px import D, lerp, preview, mir, SCROLL
from magus_px import HC as MH, OLD, POSE, FRAMES, SKIN

HC = {'k': (22, 19, 32), 'd': (44, 40, 60), 'D': (68, 62, 88), 's': (156, 152, 176), 'S': (214, 212, 228), '#': (10, 9, 18), 'e': (92, 196, 255), 'B': (64, 120, 255), 'b': (170, 214, 255)}
A = ['....kddk....',
     '..kkdDDDdk..',
     '.kddDDDDDsk.',
     'kkdDDssssSk.',
     'kddDs#####k.',
     '.kdDs#e##e..',
     '.kddS#####k.',
     '..kddS###Sk.',
     '..ksddBbdsk.']
C = ['....kddk....',
     '..kkdDDdkk..',
     '.kddDDDDddk.',
     '.kdDssssDdk.',
     '.kDs####sDk.',
     '.kDs#ee#sDk.',
     '.kdS####Sdk.',
     '..kdS##Sdk..',
     '..ksdBbdsk..']
C[5] = '.kDsehhesDk.'.replace('h', '#')
DD = C[:7] + ['..kd....dk..', '..ks........']
NEW = {'A': A, 'B': mir(A), 'C': C, 'D': DD}

LIT = {(255, 186, 143), (255, 218, 191), (220, 180, 151)}   # 원작 손의 밝은 칸 = 소매 끝, 어두운 칸 = 소매 속 그늘
ROBE = [(20, 17, 30), (42, 38, 58), (66, 60, 86), (96, 90, 120)]
FRONT = [(96, 92, 112), (150, 146, 166), (198, 196, 212)]
PLAIN = [(34, 32, 40), (66, 62, 74), (98, 94, 106), (132, 128, 138)]
#         (로브, 앞자락, 자락 끝, 소매 끝)
SET = {0: (PLAIN, PLAIN, (92, 88, 98), (58, 54, 64)),
       1: (ROBE, FRONT, (206, 204, 220), (206, 204, 220)),
       2: (ROBE, [(74, 44, 26), (126, 78, 44), (176, 118, 68)], (150, 96, 54), (176, 118, 68)),
       3: (ROBE, [(84, 92, 100), (134, 142, 150), (190, 198, 204)], (150, 158, 166), (170, 178, 186)),
       4: (ROBE, [(66, 26, 74), (124, 48, 128), (182, 88, 176)], (182, 88, 176), (182, 88, 176)),
       5: (ROBE, [(92, 104, 134), (150, 164, 192), (220, 230, 246)], (196, 208, 230), (220, 230, 246)),
       6: ([(26, 14, 58), (54, 32, 112), (90, 58, 168), (136, 100, 214)], [(166, 104, 34), (232, 170, 66), (255, 224, 142)], (244, 182, 72), (255, 214, 120))}

def build():
    src = Image.open(os.path.join(D, 'mage.png')).convert('RGBA'); out = src.copy()
    for r in range(7):
        robe, front, hem, cuff = SET[r]
        for f in FRAMES:
            pose, dx, dy = POSE.get(f, ('A', 0, 0)); g = {}
            s = src.crop((f * 12, 15, f * 12 + 12, 30))                         # 몸의 모양은 언제나 천 갑옷 줄(소매가 넓음)
            for y in range(15):
                for x in range(12):
                    c = s.getpixel((x, y))
                    if c[3]: g[x, y] = c[:3]
            for y, row in enumerate(OLD[pose]):
                for x, ch in enumerate(row):
                    if ch != '.' and g.get((x + dx, y + dy)) == MH[ch]: del g[x + dx, y + dy]
            mirror = pose == 'B'; o = {}; hands = []
            top = 8 + dy
            for (x, y), c in g.items():
                if y < 5: hands.append((x, y))
                if c in SCROLL: o[x, y] = c; continue
                v = max(c) / 255.; skin = c in SKIN
                o[x, y] = (cuff if c in LIT else lerp(robe, .0)) if skin and y <= 11 else lerp(robe, .15 + (v - .3) * (.75 if skin else 1.0))
            # 로브: 허리 아래를 넓게 채워 발목까지. 걸음마다 발이 나간 쪽으로 자락 끝이 따라감
            feet = [x for x in range(12) if (x, 14) in g] or [x for x in range(12) if (x, 13) in g] or [4, 8]
            lo, hi = min(min(feet), 4 + dx), max(max(feet), 8 + dx); base = 14 if any((x, 14) in g for x in range(12)) else 13
            mid = (lo + hi) / 2.
            for y in range(11 + min(dy, 1), base + 1):
                k = (y - 10) / float(base - 10); a = round(4 + dx + (lo - 4 - dx) * k); b = round(8 + dx + (hi - 8 - dx) * k)
                for x in range(a, b + 1):
                    if o.get((x, y)) == cuff or g.get((x, y)) in SCROLL: continue
                    t = (x - a) / float(max(1, b - a)); t = 1 - t if mirror else t
                    side = .62 - abs(t - .62) * 1.1
                    o[x, y] = lerp(robe, max(.04, side)) if y < base else tuple(int(q * (.62 if x in (a, b) else 1.0 if .48 <= t <= .78 else .82)) for q in hem)
                    if .48 <= t <= .78 and y < base: o[x, y] = lerp(front, .25 + .6 * (t - .4) / .4)
                for x in range(12):                                             # 자락 밖으로 삐져나온 원작 다리는 지움
                    if y >= 12 and (x < a or x > b) and (x, y) in o and o[x, y] != cuff and g.get((x, y)) not in SCROLL: del o[x, y]
            if r not in (0,):                                                   # 허리띠
                y = 10 + dy
                for x in range(5 + dx, 9 + dx):
                    if (x, y) in o and o[x, y] != cuff and g.get((x, y)) not in SCROLL: o[x, y] = lerp(front, .85 if r != 1 else .55) if x in (6 + dx, 7 + dx) else lerp(robe, .1)
            if r in (3, 4, 5):                                                  # 가슴의 갑옷
                for x in range(5 + dx, 9 + dx):
                    for y in (9 + dy,):
                        if (x, y) in o and o[x, y] != cuff and g.get((x, y)) not in SCROLL: o[x, y] = lerp(front, .35 + .45 * ((x + y) % 2) if r != 5 else .55 + .1 * (x - 5 - dx))
            for y, row in enumerate(NEW[pose]):
                if y >= 8 and f == 14: row = row[:0]
                for x, ch in enumerate(row):
                    if ch != '.' and 0 <= x + dx < 12 and y + dy < 15:
                        c = HC[ch]
                        if r == 0 and ch in 'sSBb': c = lerp(PLAIN, .8 if ch in 's' else .95) if ch in 'sS' else HC['d']
                        if r == 6 and ch in 'sS': c = lerp(front, .5 if ch == 's' else .9)
                        if r == 6 and ch in 'kdD': c = lerp(robe, {'k': .05, 'd': .35, 'D': .62}[ch])
                        o[x + dx, y + dy] = c
            if f == 14:                                                         # 치켜든 소매는 두건 앞에
                for p in ((1, 5), (2, 5), (1, 6), (2, 6), (2, 7), (1, 7)):
                    if p in g: o[p] = cuff if p[1] == 5 else lerp(robe, .55)
            cell = Image.new('RGBA', (12, 15))
            for (x, y), c in o.items():
                if 0 <= x < 12 and 0 <= y < 15: cell.putpixel((x, y), c + (255,))
            out.paste(cell, (f * 12, r * 15))
    return out

if __name__ == '__main__':
    im = build()
    for a in sys.argv[1:]:
        if a.endswith('.png'): preview(im, a, bg=(112, 104, 92, 255))
    if 'write' in sys.argv: im.save(os.path.join(D, 'summoner_px.png')); print('write')
