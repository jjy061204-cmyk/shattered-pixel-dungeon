# 용인 두 종 손도트 (14x16, 오른쪽을 봄)
#  용 숭배 무녀: 금빛 뿔과 면사포, 흰 비늘 얼굴, 금테 흰 예복에 붉은 띠, 꼬리, 불꽃 향로 지팡이
#    0~2 대기  3~8 걷기  9~11 노래(지팡이를 들어 불꽃이 커짐)  12~14 쓰러짐
#  용인 사냥꾼: 금 가면, 흰 비늘, 가죽 갑옷, 화살통, 꼬리, 활
#    0~1 대기  2~5 걷기  6~8 활 당기고 쏘기  9~11 쓰러짐
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon')
from px2 import draw, render, sheet, preview, shade, scales

W, H = 14, 16

PRIESTESS = [
    "...ooo......f.",   # 0  금빛 뿔 (뒤로 휨) / 불꽃 끝
    ".....oyWw..fF.",   # 1  머리 위 / 불꽃
    "....rqswWww.F.",   # 2  붉은 면사포 / 머리 (비늘은 크림빛, 옷보다 짙게)
    "...rrqswRwwkwY",   # 3  눈, 긴 주둥이(콧구멍) / 향로
    "...rqqs.ssSSSy",   # 4  턱
    "...qq..yssy..y",   # 5  금 목걸이
    "...q.yYRYCy..y",   # 6  어깨 금테
    "....cCCcCCCw.y",   # 7  옷 주름, 앞팔
    "....cCCcCCy.wy",   # 8  손이 지팡이를 쥠
    "....crrrrrc..y",   # 9  붉은 허리띠
    "....cCCcCrc..o",   # 10 띠 술
    "...cCCcCCrCc.y",   # 11
    "sw.cCCcCCCCc.y",   # 12 꼬리
    ".swcCCyCCyCCcy",   # 13
    "...xyyyyyyyx.y",   # 14 금 옷단
    "....ss...ss..o",   # 15 발
]

HUNTER = [
    "....oo........",   # 0  뿔
    ".....oWW......",   # 1
    "....wWWWWw....",   # 2  머리
    "....wWSRWWWw..",   # 3  눈, 주둥이
    "....swWWWsss.y",   # 4  턱 / 활 위끝
    ".rWr.syyss...o",   # 5  화살 깃 / 금 목걸이
    ".rlL.wWWWyo..o",   # 6  화살통 / 어깨
    ".llL.LLLLLLw.i",   # 7  가죽 갑옷, 앞팔
    ".llL.LlLlLL.wo",   # 8  손이 활을 쥠
    ".llL.LLLLLL..o",   # 9
    "..l..LyYoyL..i",   # 10 금 허리띠
    "s....wLLLLw..o",   # 11
    "sw...wl..lw..y",   # 12 꼬리 / 다리
    ".sw..ws..sw...",   # 13
    "..ss.ws..sw...",   # 14
    ".....oo..oo...",   # 15 발톱
]

def shift(c, dx, dy, cond=None):
    out = {}
    for (x, y), ch in c.items():
        if cond is None or cond(x, y): out[(x + dx, y + dy)] = ch
        else: out[(x, y)] = ch
    return out

def P(base=PRIESTESS):
    return draw({}, base)

def priestess_frames():
    fr = []
    # 대기: 0 기본, 1 불꽃 흔들림·꼬리 끝, 2 숨쉬기
    c = P(); fr.append(c)
    c = P(); c.pop((12, 0), None); c[(11, 0)] = 'f'; c[(11, 1)] = 'F'; c[(12, 1)] = 'f'; c.pop((0, 12), None); c[(0, 11)] = 's'; fr.append(c)
    c = shift(P(), 0, 1, lambda x, y: 6 <= y <= 13 and x < 12); fr.append(c)
    # 걷기 6장: 발이 엇갈리고 몸이 오르내림, 꼬리가 흔들림
    feet = ["....ss....s...", ".....s...ss...", "....s....ss...", "....ss...s....", "...ss.....s...", ".....ss..s...."]
    for i, f in enumerate(feet):
        c = P()
        for x in range(13): c.pop((x, 15), None)
        draw(c, [f], 0, 15)
        if i % 3 == 1: c = shift(c, 0, 1, lambda x, y: y <= 14)
        if i % 2: c.pop((0, 12), None); c[(0, 13)] = 's'
        fr.append(c)
    # 노래 3장: 향로 지팡이를 앞으로 기울여 들고 불꽃이 커짐, 입을 벌림
    for k in range(3):
        c = P()
        for (x, y) in list(c):
            if x >= 12 or (x == 11 and y <= 1): c.pop((x, y))
        c[(11, 7)] = 'w'; c[(12, 6)] = 'w'
        draw(c, ["...f", "..fF", ".FFY" if k else "..FY", ".yY.", "y..."], 10, 1 - min(k, 1))
        c[(10, 4)] = 'K'; c[(11, 4)] = 'y'
        if k == 2:
            for p in ((9, 0), (13, 0), (12, 3)): c[p] = 'f'
        fr.append(c)
    # 쓰러짐 3장: 무릎 꿇음 → 기울어짐 → 엎드림 (지팡이는 바닥에)
    c = shift(P(), 0, 2, lambda x, y: x < 12 and y < 14); fr.append(c)
    c = {}
    for (x, y), ch in P().items():
        if x >= 12 or ch in 'Ff': continue
        c[(x + (14 - y) // 3, y // 2 + 8)] = ch
    for x in range(2, 13): c[(x, 15)] = 'y'
    fr.append(c)
    c = {}
    for (x, y), ch in P().items():
        if x >= 12 or ch in 'Ff': continue
        c[(min(13, 1 + (15 - y) * 12 // 15), 11 + x * 4 // 12)] = ch
    for x in range(0, 9): c[(x, 15)] = 'y'
    fr.append(c)
    return [render(shade(scales(f)), W, H) for f in fr]

def hunter_frames():
    fr = []
    H0 = lambda: draw({}, HUNTER)
    c = H0(); fr.append(c)
    c = shift(H0(), 0, 1, lambda x, y: y >= 6 and y <= 12); c[(0, 13)] = 's'; fr.append(c)
    legs = [["s..wl.lw......", "...ws..sw.....", "..oo....oo...."],
            ["s..wll.w......", "....ws.w......", "....oo.oo....."],
            ["s..wl.lw......", "..sw..ws......", "..oo..oo......"],
            ["s..wl.wl......", "...w.sw.......", "...oo.oo......"]]
    for i, lg in enumerate(legs):
        c = H0()
        for y in (13, 14, 15):
            for x in range(14): c.pop((x, y), None)
        draw(c, lg, 0, 13)
        if i % 2: c = shift(c, 0, 1, lambda x, y: y <= 12)
        fr.append(c)
    # 활 당기기: 활이 앞으로, 시위가 당겨짐, 화살(쇠촉) 보임
    for k in range(3):
        c = H0()
        for (x, y) in list(c):
            if x >= 11 and 6 <= y <= 12: c.pop((x, y))
        bow = ["y..", "o.i", "o..i", "o..i", "o..i", "o.i", "y.."] if k == 0 else ["y..", ".o.i", ".o..i", ".o..i", ".o..i", ".o.i", "y.."]
        draw(c, bow, 11, 6)
        if k == 1:                          # 시위를 당김: 화살이 얹힘
            for x in range(7, 14): c[(x, 9)] = 'l' if x < 12 else 'I'
            c[(13, 9)] = 'i'
            c[(9, 8)] = 'w'; c[(8, 8)] = 'w'
        if k == 2:                          # 쏜 뒤: 시위 떨림
            c[(12, 9)] = 'i'
        fr.append(c)
    # 쓰러짐
    fr.append(shift(H0(), 0, 2))
    c = {}
    for (x, y), ch in H0().items():
        c[(x + y // 4, 6 + y // 2 + 3)] = ch
    fr.append(c)
    c = {}
    for (x, y), ch in H0().items():
        c[(1 + (15 - y) * 12 // 16, 11 + x * 4 // 14)] = ch
    fr.append(c)
    return [render(shade(scales(f)), W, H) for f in fr]

if __name__ == '__main__':
    A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
    p = sheet(priestess_frames(), W, H); p.save(A + 'dn_priestess.png')
    h = sheet(hunter_frames(), W, H); h.save(A + 'dn_hunter.png')
    preview([p, h], sys.argv[1] if len(sys.argv) > 1 else '/tmp/kin.png', 7)
