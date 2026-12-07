# 운명의 딜러 뽑기 테마 장비 그림 (12-07)
#  - 폭풍의 성(다크 판타지) 6종 + 스팀펑크 6종 + 폭풍 화살 → items.png 45줄(0부터 44) 1~13칸
#  - 스페이드 에이스·하트 퀸 다시 찍기 → items.png 44줄 11·12칸
#  - 원작 아이템 문법은 icons3.py와 같음 (반투명 외곽선, 대각선 자루, 원작 강철·금·나무 색)
# 실행: python3 icons4.py [preview]
import sys
from PIL import Image
import icons3
from icons3 import build, A

icons3.PAL.update({
    # 폭풍의 성: 먹구름빛 쇠, 번개, 보랏빛, 까마귀 깃
    'Q':'#5a6788','J':'#343c5c','x':'#1e2032','Z':'#e4f6ff','z':'#6cb4ff','V':'#a888ff','F':'#2c2838','f':'#504a6a',
    # 스팀펑크: 황동, 구리, 증기
    'A':'#f8dc8c','a':'#d8a64a','O':'#946426','C':'#ec9452','c':'#b45c2c','o':'#6c3418','S':'#f0f6f8','s':'#b4c2cc',
})

def g(*rows):
    rows = [r.ljust(16, '.')[:16] for r in rows]
    while len(rows) < 16: rows.append('.' * 16)
    return rows

def draw(grid, pts):
    """(x, y, 글자) 목록을 격자에 찍음"""
    g2 = [list(r) for r in grid]
    for x, y, ch in pts:
        if 0 <= x < 16 and 0 <= y < 16: g2[y][x] = ch
    return [''.join(r) for r in g2]

# ── 폭풍의 성 ──

# 폭풍 장궁: 흑단 활대(먹구름빛 쇠 테), 끝마다 번개 장식, 가운데 금빛 손잡이, 흰 시위
def tempest_bow():
    import math
    grid = g()
    pts = []
    # 활대: 위 끝(12,2) → 바깥으로 불룩(3.5,3.5) → 아래 끝(2,12)
    P0, C, P2 = (12.6, 1.6), (-0.6, -0.6), (1.6, 12.6)
    seen = set()
    for i in range(200):
        t = i / 199.0
        x = (1-t)**2*P0[0] + 2*(1-t)*t*C[0] + t*t*P2[0]
        y = (1-t)**2*P0[1] + 2*(1-t)*t*C[1] + t*t*P2[1]
        seen.add((int(round(x)), int(round(y)), t))
    cells = {}
    for (x, y, t) in seen: cells.setdefault((x, y), t)
    for (x, y), t in cells.items():
        mid = abs(t - 0.5) < 0.09
        pts.append((x, y, 'G' if mid else ('Q' if (x + y) % 3 else 'z')))
        # 안쪽(시위 쪽) 그림자
        ix, iy = x + 1, y + 1
        if (ix, iy) not in cells and ix + iy < 15:
            pts.append((ix, iy, 'g' if mid else 'J'))
    # 시위: 끝과 끝을 잇는 곧은 줄
    for x in range(3, 12):
        pts.append((x, 14 - x, 'L'))
    # 번개 장식 (양 끝)
    pts += [(13, 1, 'Z'), (14, 0, 'z'), (12, 1, 'z'), (1, 13, 'Z'), (0, 14, 'z'), (1, 12, 'z')]
    return draw(grid, pts)

BOW = tempest_bow()

# 까마귀 투척검: 검은 쇠 날(위쪽 날만 밝게), 보랏빛 보석 박힌 짧은 날밑, 손잡이 끝에 까마귀 깃
RAVEN_BLADE = g(
 "................",
 "............W...",
 "...........WLx..",
 "..........WLJx..",
 ".........WLJx...",
 "........WLJx....",
 ".......LLJx.....",
 "....JQ.LJx......",
 ".....QVJx.......",
 "......JQ........",
 ".....FfxQ.......",
 "....Ff..J.......",
 "...FfV..........",
 "..fF............",
 "................",
)

# 까마귀 깃 갑옷: 어깨에 겹친 검은 깃(보랏빛 윤), 먹구름빛 사슬 몸통, 깃 치마
RAVEN_MAIL = g(
 "................",
 "..FfF....FfF....",
 ".FfVfF..FfVfF...",
 ".FFfFJQQJFfFF...",
 ".fFFJQJJQJFFf...",
 "..fFJQJQJQJFf...",
 "...JQJQJQJQ.....",
 "...JJQJQJQJ.....",
 "...xJQJVJQx.....",
 "...xJJQJQJx.....",
 "...FfFJJJFf.....",
 "...FfFfFfFf.....",
 "...F.f.F.f......",
)

# 폭풍 군주의 대검: 넓은 쇠 날 가운데로 흐르는 번개 룬, 날개 모양 흑철 날밑과 보랏빛 보석, 쇠 폼멜
def stormlord():
    grid = g()
    pts = []
    for k in range(10):
        cx, cy = 5 + k, 10 - k
        if k <= 8:
            pts.append((cx - 1, cy, 'W' if k > 6 else 'L'))
            pts.append((cx, cy, ('Z' if k % 3 == 1 else 'z') if k < 8 else 'L'))
            pts.append((cx + 1, cy, 'Q' if k < 8 else 'M'))
            pts.append((cx + 1, cy + 1, 'J'))
        else:
            pts.append((cx, cy, 'W'))
            pts.append((cx, cy + 1, 'L'))
    # 날밑: 날 방향에 직각, 끝이 위로 휜 날개
    pts += [(2, 8, 'J'), (3, 9, 'Q'), (4, 10, 'J'), (5, 11, 'Q'), (6, 12, 'J'), (2, 7, 'Q'), (7, 12, 'Q'), (4, 11, 'V'), (5, 10, 'V')]
    # 손잡이와 폼멜
    pts += [(3, 12, 'b'), (2, 13, 'n'), (3, 11, 'B'), (2, 12, 'B'), (1, 14, 'Q'), (1, 13, 'J'), (2, 14, 'J')]
    return draw(grid, pts)

STORMLORD = stormlord()

# 황혼의 할버드: 긴 흑철 자루, 위로 뾰족한 창끝, 왼쪽 위로 펼친 초승달 도끼날(보랏빛 날), 뒤쪽 갈고리
HALBERD = g(
 "..............W.",
 ".......WLL...WL.",
 ".....VWLLMMDQx..",
 "....VWLLMMDQx...",
 "....WLLMMDQxQJ..",
 ".....VLMDQx.JQ..",
 "......VDQx......",
 ".......Qx.......",
 "......Qx........",
 ".....Qx.........",
 "....Qx..........",
 "...Qx...........",
 "..Qx............",
 ".Qx.............",
 "DK..............",
)

# 폭풍 군주의 판금: 먹구름빛 강철, 가시 돋은 큰 어깨, 가슴의 번개 문장, 금 테
STORM_PLATE = g(
 "..L........L....",
 "..JQQ.....QQJ...",
 ".JQLQJgggJQLQJ..",
 ".JQQJJQQQJJQQJ..",
 ".xJJxQJzJQxJJx..",
 "..xx.QJZzQ.xx...",
 "....xQQzJQx.....",
 "....xQzZJQx.....",
 "....xQJzJQx.....",
 "....xJQJQJx.....",
 "....xgggggx.....",
 "....xJJxJJx.....",
)

# ── 스팀펑크 ──

# 증기 피스톤 망치: 황동 원통 머리(구리 띠·리벳), 위쪽 압력계, 옆으로 새는 증기, 쇠 자루
PISTON_HAMMER = g(
 "...S............",
 "..sSKD..........",
 "....KDAA........",
 "....DaAAA.......",
 ".....OaAAA......",
 "......OcCCA.....",
 ".......OaaAA....",
 "......KOaaaAA...",
 "......LDOaaDK...",
 ".....LD..ODK....",
 "....LD....K.....",
 "...LD...........",
 "..LD............",
 ".cD.............",
 ".o..............",
)

# 톱니 회전검: 위쪽 날을 따라 톱니가 돋은 강철 검, 톱니바퀴 날밑(황동), 구리 손잡이
def gear_saw():
    grid = g()
    pts = []
    for k in range(9):
        cx, cy = 6 + k, 9 - k
        pts += [(cx, cy, 'L'), (cx + 1, cy, 'D'), (cx + 1, cy + 1, 'K')]
        if k < 8:
            pts.append((cx - 1, cy, 'W' if k % 2 == 0 else 'M'))     # 톱니: 밝은 이·어두운 홈이 번갈아
            if k % 2 == 0 and k > 0: pts.append((cx - 2, cy, 'M'))
    pts += [(14, 0, 'W')]
    # 톱니바퀴 날밑 (가운데 (4,10))
    gear = [".a.a.", "aAAAa", ".AOA.", "aAAAa", ".a.a."]
    for j, r in enumerate(gear):
        for i, ch in enumerate(r):
            if ch != '.': pts.append((2 + i, 8 + j, ch))
    # 구리 손잡이
    pts += [(2, 12, 'C'), (1, 13, 'C'), (2, 13, 'c'), (1, 14, 'o'), (0, 14, 'c')]
    return draw(grid, pts)

GEAR_SAW = gear_saw()

# 황동 리벳 갑옷: 황동 흉갑에 리벳 점, 구리 어깨판, 가슴 압력계, 옆구리 관
RIVET_ARMOR = g(
 "................",
 "..cCc.....cCc...",
 ".cCCCca.acCCCc..",
 ".occcaAAAacccо..".replace('о','o'),
 "..oo.aSsSa.oo...",
 "....DaSRsaD.....",
 "....DaASAaD.....",
 "....DOaaaOD.....",
 "....DaOaOaD.....",
 "....DaaaaaD.....",
 "....OaOaOaO.....",
 "....OOO.OOO.....",
)

# 엔진 대검: 톱니 사슬이 감긴 넓은 강철 날, 손잡이 쪽의 구리 엔진 상자와 배기관, 피어오르는 증기
ENGINE_BLADE = g(
 ".............LK.",
 "............LWDK",
 "...........LWLDK",
 "..........KWLDK.",
 ".........LWLDK..",
 "........KWLDK...",
 ".......LWLDK....",
 "......KWLDK.....",
 ".S...cCWDK......",
 "SsS.cCCCo.......",
 ".DD.cCacCo......",
 "..D.ocCCo.......",
 "...DooCo........",
 "....Kn..........",
 "...Kn...........",
)

# 피스톤 건틀릿: 황동 주먹, 손등에서 앞으로 뻗은 피스톤 셋, 구리 손목 덮개
PISTON_GAUNTLET = g(
 "................",
 "....L..L..L.....",
 "....M..M..M.....",
 "...aAAaAAaAAa...",
 "...aAOaAOaAOa...",
 "...OaaOaaOaaO...",
 ".a.aAAAAAAAAAO..",
 "aAaaAaaaaaaaaO..",
 "aAOaAOaaaaaaOO..",
 ".OaaaaaaaaaaaO..",
 "..OOOOOOOOOOOO..",
 "...cCCcCCcCCc...",
 "...cCoCCoCCoc...",
 "...occccccccо...".replace('о','o'),
 "....oooooooo....",
)

# 태엽 갑옷: 청동 몸통, 가슴의 커다란 금 톱니바퀴와 시곗바늘, 어깨 뒤로 솟은 태엽 열쇠
CLOCKWORK = g(
 "...........aAa..",
 "............a...",
 "..cCc.....cCa...",
 ".cCCCcCCCcCCCc..",
 ".occcaAaAacccо..".replace('о','o'),
 "..oocAOAOAcoo...",
 "....aAaxaAa.....",
 "....cAxAxAc.....",
 "....aAaxaAa.....",
 "....cAOAOAc.....",
 "....occacco.....",
 "....oCcCcCo.....",
 "....ooo.ooo.....",
)

# 폭풍 화살 (날아가는 화살): 번개빛 촉, 흑단 살, 보랏빛 깃
STORM_ARROW = g(
 "................",
 "................",
 "...........Zz...",
 "..........ZzJ...",
 ".........zQ.....",
 "........Qb......",
 ".......Bb.......",
 "......Bb........",
 ".....Bb.........",
 "...VFb..........",
 "...VVF..........",
 "....V...........",
)

# ── 카지노 다시 찍기 ──

# 스페이드 에이스: 흑철 낫. 위쪽으로 휘어 내려오는 검은 날(안쪽 날은 희게 갈림), 날 가운데 흰 스페이드 무늬,
# 금 고리를 두른 흑단 자루, 자루 끝은 작은 스페이드 폼멜
ACE = g(
 "................",
 "....DKKKKKKK....",
 "..DKkkkkkkkkKk..",
 ".DkkWWWWWWWLkXG.",
 ".kkW......LkXGH.",
 ".kW.......kXH...",
 ".W.......kX.....",
 "........KX......",
 ".......GH.......",
 "......KX........",
 ".....KX.........",
 "...DkX..........",
 "..DkkkX.........",
 ".Dkkkkkk........",
 "..kkXkk.........",
 "....X...........",
)

# 하트 퀸: 금 자루(꼬인 띠무늬) 위에 금테 두른 루비 하트, 하트 위에 보석 박힌 작은 왕관, 아래 금 고리
QUEEN = g(
 "..........Y.Y.Y.",
 "..........GRGRG.",
 "........GGGGGGG.",
 ".......GRRGGRRrG",
 "......GRWRRRRRRr",
 "......GRWRRRRRrq",
 "......GrRRRRRrq.",
 ".......GrRRRrq..",
 "........GrRqg...",
 ".......YGGqg....",
 "......GHg.......",
 ".....HGH........",
 "....GHg.........",
 "...HGH..........",
 "..YrH...........",
 "..rr............",
)

ROW3 = [BOW, RAVEN_BLADE, RAVEN_MAIL, STORMLORD, HALBERD, STORM_PLATE,
        PISTON_HAMMER, GEAR_SAW, RIVET_ARMOR, ENGINE_BLADE, PISTON_GAUNTLET, CLOCKWORK, STORM_ARROW]

if __name__ == '__main__':
    ims = [build(r) for r in ROW3]
    redo = [build(ACE), build(QUEEN)]
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        sheet = Image.open(A).convert('RGBA')
        allims = ims + redo
        out = Image.new('RGBA', (len(allims) * 18 + 2, 2 * 18 + 2), (58, 48, 40, 255))
        for i, im in enumerate(allims):
            out.alpha_composite(im, (2 + i * 18, 2))
        # 아랫줄: 원작 비교 (활·장검·판금·할버드·도끼 등)
        ref = [(0, 7), (2, 7), (9, 7), (10, 7), (4, 7), (13, 6), (3, 8), (0, 11), (5, 11), (6, 11), (3, 7), (1, 8)]
        for i, (cx, cy) in enumerate(ref):
            out.alpha_composite(sheet.crop((cx * 16, cy * 16, cx * 16 + 16, cy * 16 + 16)), (2 + i * 18, 20))
        out.resize((out.width * 5, out.height * 5), Image.NEAREST).save('/tmp/icons4_preview.png')
    else:
        sheet = Image.open(A).convert('RGBA')
        if sheet.height < 720:
            big = Image.new('RGBA', (256, 720), (0, 0, 0, 0)); big.paste(sheet, (0, 0)); sheet = big
        for i, im in enumerate(ims):
            x, y = i * 16, 44 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        #44줄의 MOD_WEAPON2+10(스페이드 에이스) · +11(하트 퀸)
        for slot, im in ((10, redo[0]), (11, redo[1])):
            x, y = slot * 16, 43 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        sheet.save(A)
        print('wrote', len(ims) + 2)
