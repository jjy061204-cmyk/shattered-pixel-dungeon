# 마법 기사 다리 다듬기 (좌우 뒤집은 최종 밑그림 위에서): 원본 GPT 그림의 다리를 64칸에 맞게 다시 찍음
#  원본: 치마 아래 살짝 보이는 허벅지 → 금테 두른 검은 롱부츠(정강이에 금 별 장식) → 발목 금 버클 → 금테 밑창
#  줄인 그림에서는 부츠가 검은 덩어리로 뭉개지고 두 다리 사이가 막혀 다리처럼 안 보였음
#  - 허벅지 46~48줄 (살색 3단, 치마 그늘), 부츠 49~63줄 (왼쪽이 밝은 4단 + 안쪽 선), 앞코는 진행 방향(오른쪽)으로 1칸
#  - 두 다리 사이: 55줄까지는 망토 안감(짙은 남보라), 그 아래는 비움
import numpy as np

LINE = (16, 10, 32)
BOOT = [(35, 23, 43), (52, 36, 69), (71, 49, 98), (98, 74, 128)]      # 그림자·중간·밝음·윤기 (보랏빛 검정)
GOLD = [(150, 100, 52), (206, 156, 82), (246, 214, 140), (255, 244, 206)]
SKIN = [(210, 150, 166), (236, 192, 200), (250, 228, 228)]
INNER = [(29, 23, 56), (42, 36, 86), (58, 52, 112)]                   # 망토 안감

LEGS = ((20, 'L'), (32, 'R'))      # 부츠 왼쪽 끝 x
W = 6

def put(o, x, y, c):
    if 0 <= x < 64 and 0 <= y < 64: o[y, x, :3] = c; o[y, x, 3] = 255

def mk_legs(o):
    o = o.copy()
    # 다리 자리 비우기 (치마 아래 ~ 바닥, 두 다리와 그 사이)
    for y in range(46, 64):
        for x in range(19, 40):
            o[y, x] = 0
    # 두 다리 사이: 망토 안감 — 위는 치마 그늘에 묻히고, 아래 끝은 들쭉날쭉한 자락, 가운데 접힌 주름 한 줄
    hem = {26: 53, 27: 55, 28: 54, 29: 56, 30: 54, 31: 53}
    for x in range(26, 32):
        for y in range(46, hem[x] + 1):
            if x in (26, 31) or y >= hem[x] - 0: c = INNER[0]
            elif x == 29 and y < hem[x] - 1: c = INNER[0]                  # 주름 골
            elif x == 28 and 47 <= y <= 51: c = INNER[2]                   # 주름 등 (빛)
            else: c = INNER[1]
            if y == 46: c = INNER[0]                                       # 치마 그늘
            put(o, x, y, c)
    for x0, side in LEGS:
        # 허벅지 (치마 그늘 → 밝음)
        th = [[SKIN[0], SKIN[1], SKIN[1], SKIN[0], SKIN[0]],
              [SKIN[1], SKIN[2], SKIN[2], SKIN[1], SKIN[0]],
              [SKIN[1], SKIN[2], SKIN[1], SKIN[1], SKIN[0]]]
        for j, row in enumerate(th):
            for i, c in enumerate(row): put(o, x0 + 1 + i - (1 if side == 'L' else 0), 46 + j, c)
        # 바깥쪽 허벅지 가장자리 선
        put(o, x0 - 1 if side == 'L' else x0 + W - 1, 47, LINE); put(o, x0 - 1 if side == 'L' else x0 + W - 1, 48, LINE)
        # 부츠 몸통 49~59: 무릎 쪽은 밝고 발목으로 갈수록 어두움, 중간 칸은 군데군데 섞어 가죽 결
        for y in range(49, 60):
            put(o, x0, y, LINE); put(o, x0 + W - 1, y, LINE)
            k = (y - 49) / 10
            row = [BOOT[2] if k < 0.7 else BOOT[1], BOOT[1] if (y % 3) else BOOT[2], BOOT[1] if k < 0.5 else BOOT[0], BOOT[0]]
            if (x0 + y) % 4 == 0 and 51 <= y <= 57: row[2] = BOOT[1]
            for i, c in enumerate(row): put(o, x0 + 1 + i, y, c)
        # 윤기 (무릎·정강이 앞쪽)
        for y in (50, 51): put(o, x0 + 1, y, BOOT[3])
        put(o, x0 + 2, 50, BOOT[2])
        # 부츠 윗단 금테
        for i, c in enumerate((GOLD[2], GOLD[1], GOLD[1], GOLD[0])): put(o, x0 + 1 + i, 49, c)
        put(o, x0, 49, GOLD[0]); put(o, x0 + W - 1, 49, LINE)
        # 정강이 금 별 (네 갈래)
        cx = x0 + 2
        for (dx, dy, c) in ((0, -1, GOLD[2]), (-1, 0, GOLD[1]), (0, 0, GOLD[3]), (1, 0, GOLD[1]), (0, 1, GOLD[2])):
            put(o, cx + dx, 53 + dy, c)
        # 발목 금 버클
        for i, c in enumerate((GOLD[1], GOLD[2], GOLD[1], GOLD[0])): put(o, x0 + 1 + i, 58, c)
        # 발 (60~63): 앞코가 오른쪽으로 1칸
        for y in range(60, 64):
            wide = y >= 61
            xr = x0 + W - 1 + (1 if wide else 0)
            put(o, x0, y, LINE); put(o, xr, y, LINE)
            inner = [BOOT[2], BOOT[1], BOOT[1], BOOT[0]] + ([BOOT[0]] if wide else [])
            for i, c in enumerate(inner): put(o, x0 + 1 + i, y, c)
        put(o, x0 + 1, 61, BOOT[3])
        # 금테 밑창 + 바닥
        for i in range(W - 1): put(o, x0 + 1 + i, 62, GOLD[0] if i in (0, W - 2) else GOLD[1])
        for i in range(W + 1): put(o, x0 + i, 63, LINE)
    return o

if __name__ == '__main__':
    import sys
    sys.path.insert(0, '/home/claude/work/heroes3')
    from down3 import show
    b = np.load('/home/claude/work/heroes3/base_magic_knight.npy')
    show([b, mk_legs(b)], '/tmp/mk_legs_cmp.png', 8)
