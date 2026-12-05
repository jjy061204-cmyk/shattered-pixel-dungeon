# 뱀파이어 갑옷 능력 아이콘 3개(hero_icons 35~37), 특성 아이콘 10개(talent_icons 273~282), 왕관 그림(effects/vampire_crown.png)
from PIL import Image
import icons2
from icons2 import P, draw, paste, A
P.update({'k': (40, 8, 16), 'g': (255, 236, 160)})
G = {}
G['PIERCE'] = [   # 심장을 꿰뚫는 핏빛 말뚝
"................",".............WW.","............WRRW","...........RRRW.","..........RRr...","...RR.RR.RRr....","..RHRRRRRRr.....","..RHRRRRRr......",
"..RRRRRRrR......","...RRRRrRR......","....RRrRR.......",".....rRR........","....rRr.........","...rr...........","..r.............","................"]
G['CROWN'] = [
"................","................","..Y....Y....Y...","..Y...YgY...Y...","..YY..YYY..YY...","..YYY.YYY.YYY...","..YYYYYYYYYYY...","..YRYYYRYYYRY...",
"..YRYYRRRYYRY...","..OYYYYRYYYYO...","..OOOOOOOOOOO...","..OYOYOYOYOYO...","..OOOOOOOOOOO...","................","................","................"]
G['UNDYING'] = [  # 날개 달린 심장
"................","................","......RR.RR.....",".W...RHRRRRR...W",".WW..RHRRRRR..WW","WWWW.RRRRRRR.WWW","WWSWWRRRRRRRWWSW","WS.WWWRRRRRWWS.W",
"S...WW.RRR.WW..S","........R.......","................","........R.......",".......RRR......","........R.......","................","................"]
# 특성
G['STAKE'] = [
"................","................","..............W.",".............WS.","............WS..","...........WS...","..........RS....",".........RR.....",
"........RR......",".......RR.......","..R...RR........","..RR.RR.........","...RRR..........","..RRRR..........",".RR..RR.........","................"]
G['HARVEST'] = [  # 낫 + 핏방울
"................","....SSSSSS......","..SSWWWWWWSS....",".SW........WS...",".S...........S..","..........B.....",".........B......","........B.......",
".......B........","......B......R..",".....B......RRR.","....B.......RHR.","...B.......RRRRR","..B.........RRR.","................","................"]
G['WOUND'] = [   # 찢긴 상처 세 줄
"................","..R.............","..RR...R........","...RR..RR.......","....RR..RR..R...",".....RR..RR.RR..","......RR..RR.RR.",".......RR..RR.R.",
"........RR..RR..",".........R...R..","................","...r.....r......","...r.....r...r..","..rrr...rrr..r..","..rrr...rrr.rrr.","................"]
G['PRESENCE'] = [  # 왕관 아래 빛나는 눈
"................","...Y..Y..Y......","...YY.YY.YY.....","...YYYYYYYY.....","...OOOOOOOO.....","................","...RRRRRRRR.....",".RR..WKKW..RR...",
"R...WWKKWW...R..",".RR..WKKW..RR...","...RRRRRRRR.....","................","..R..........R..",".R............R.","................","................"]
G['REIGN'] = [   # 모래시계 + 왕관
"................","..Y..Y..Y.......","..YYYYYYY.......","..OOOOOOO.......","................","..SSSSSSSSS.....","...SRRRRRS......","....SRRRS.......",
".....SRS........","....S.R.S.......","...S..R..S......","..S..RRR..S.....","..SRRRRRRRS.....","..SSSSSSSSS.....","................","................"]
G['TRIBUTE'] = [  # 왕관에서 떨어져 성배로 모이는 피
"................","..Y..Y..Y.......","..YYYYYYY.......","..OOOOOOO.......","....R...........","....R...R.......","........R.......","....R...........",
"..SWWWWWWWS.....","..SRRRRRRRS.....","..SRRHRRRRS.....","...SRRRRRS......","....SSRSS.......","......S.........","....SSSSS.......","................"]
G['FRESH'] = [   # 위로 솟는 하트와 십자
"................","...........G....","..........GGG...","...RR.RR...G....","..RHRRRRR..G....","..RHRRRRR.......","..RRRRRRR.......","...RRRRR........",
"....RRR.........",".....R..........","................","..G...G...G.....",".GGG.GGG.GGG....","..G...G...G.....","................","................"]
G['RETURN'] = [  # 원을 그리며 되돌아오는 화살표와 하트
"................",".....RRRRR......","...RR.....RR....","..R.........R...",".R...RR.RR...R..",".R..RHRRRRR..R..","R...RRRRRRR...RR","R....RRRRR...RRR",
"R.....RRR....RR.",".R.....R.....R..",".R..........R...","..R........R....","...RR....RR.....",".....RRRR.......","................","................"]
G['NIGHT'] = [   # 초승달과 핏방울
"................","....WWWW........","..WWW...........",".WW.............",".WW.........R...","WW.........RRR..","WW.........RHR..","WW........RRRRR.",
"WW.........RRR..",".WW.............",".WW.........WW..","..WWW......WW...","....WWWWWWWW....","................","................","................"]
G['ENERGY'] = [  # 영웅적인 에너지 (뱀파이어): 성배 속 붉은 번개
"................","..SWWWWWWWWWS...","..SRRRRYRRRRS...","..SRRRYYRRRRS...","...SRYYYYRRS....","...SRRRYYRRS....","....SRRYRRS.....",".....SSRSS......",
".......S........",".......S........","......SSS.......",".....SSSSS......","....SSSSSSS.....","................","................","................"]
for k, g in G.items(): assert len(g) == 16 and all(len(r) == 16 for r in g), k

R = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
h = Image.open(R + 'interfaces/hero_icons.png').convert('RGBA')
ABIL = [('PIERCE', (90, 10, 30)), ('CROWN', (60, 20, 50)), ('UNDYING', (30, 10, 22))]
for i, (k, bg) in enumerate(ABIL): paste(h, 35 + i, draw(G[k], bg, round_corners=True, outline=True), 8)
h.save(R + 'interfaces/hero_icons.png')

t = Image.open(R + 'interfaces/talent_icons.png').convert('RGBA')
TAL = [('STAKE', (110, 20, 36)), ('HARVEST', (60, 40, 50)), ('WOUND', (70, 10, 24)),
       ('PRESENCE', (60, 20, 50)), ('REIGN', (50, 36, 70)), ('TRIBUTE', (90, 30, 50)),
       ('FRESH', (40, 70, 50)), ('RETURN', (60, 14, 30)), ('NIGHT', (24, 20, 56)), ('ENERGY', (120, 20, 40))]
for i, (k, bg) in enumerate(TAL): paste(t, 273 + i, draw(G[k], bg, round_corners=False, outline=True), 32)
t.save(R + 'interfaces/talent_icons.png')

# 왕관 (11x9, 2장: 두 번째는 보석이 반짝임)
CR = ["...........", ".y...y...y.", ".Y..YgY..Y.", ".YY.YYY.YY.", ".YYYYYYYYY.", ".YRYYRYYRY.", ".OYOYOYOYO.", ".OOOOOOOOO.", "..........."]
pal = {'Y': (255, 210, 80), 'y': (255, 236, 150), 'g': (255, 250, 220), 'O': (196, 120, 30), 'R': (226, 30, 60)}
crown = Image.new('RGBA', (22, 9), (0, 0, 0, 0))
for f in range(2):
    im = Image.new('RGBA', (11, 9), (0, 0, 0, 0)); px = im.load()
    for y, row in enumerate(CR):
        for x, ch in enumerate(row):
            if ch in pal: px[x, y] = pal[ch] + (255,)
    if f == 1:
        px[5, 5] = (255, 200, 210, 255); px[2, 5] = (255, 120, 140, 255); px[8, 5] = (255, 120, 140, 255); px[5, 1] = (255, 255, 255, 255)
    o = im.copy(); po = o.load()
    for y in range(9):
        for x in range(11):
            if px[x, y][3] == 0 and any(0 <= x + dx < 11 and 0 <= y + dy < 9 and px[x + dx, y + dy][3] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                po[x, y] = (40, 16, 10, 255)
    crown.paste(o, (f * 11, 0))
pass  # 왕관 그림은 art2/crown.py가 만듦 (덮어쓰지 않음)

pv = Image.new('RGBA', (17 * 13 + 1, 35), (60, 56, 70, 255))
for i, (k, bg) in enumerate(ABIL): pv.alpha_composite(draw(G[k], bg, True, True), (1 + i * 17, 1))
pv.alpha_composite(crown, (1 + 3 * 17 + 2, 4))
for i, (k, bg) in enumerate(TAL): pv.alpha_composite(draw(G[k], bg, False, True), (1 + i * 17, 18))
pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save('icons3_pv.png')
