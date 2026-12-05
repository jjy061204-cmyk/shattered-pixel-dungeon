# 흡혈 군주 16x18 — 높이 솟은 깃의 검은 망토(안감은 진홍), 은관에 붉은 보석, 창백한 얼굴과 붉은 눈, 금 단추 조끼
from mobs_common import *

W, H = 16, 18

BASE = [
    "................",
    "........HIIH....",
    ".....k.HIzvzH.k.",
    ".....qtHAAAAH.tq",
    ".....quHEAEBHuq.",
    "....xqtIBAACItqw",
    "....wqtkCvBCktqw",
    "...xwqtuIiiIutqq",
    "...wqsutkhjwktsq",
    "..xwqsutwhihwtsq",
    "..wqqsutwiihtsAB",
    "..wqwsutwhhwtsBC",
    ".xqqqsutrqwrtsqw",
    ".wqwqsutrqwrtsqw",
    ".wqqqsutrqwrtsqq",
    "xqwqqsutrqwrtsqq",
    "wqqqwsutrqwrusqq",
    "kqqqssutrkkrutsk",
]
check(BASE, W)

def rows_of(rows, **subs):
    out = list(rows)
    for k, v in subs.items():
        out[int(k[1:])] = v
    check(out, W)
    return out

def F(rows):
    check(rows, W)
    return layer(rows, W, H)

def shift_rows(rows, y0, dx):
    """y0줄부터 아래를 dx만큼 옆으로 (망토 자락이 흔들림)"""
    out = list(rows)
    for y in range(y0, len(rows)):
        r = rows[y]
        if dx > 0:
            out[y] = ('.' * dx + r)[:W]
        elif dx < 0:
            out[y] = (r[-dx:] + '.' * (-dx))
    return out

IDLE = [
    F(BASE),
    F(rows_of(BASE, r15="xqwqqsutrqwrtsqq", r16=".wqqwsutrqwrusqw", r17="kqqqssutrkkrutsq")),
    F(rows_of(BASE, r4=".....quHFAFBHuq.")),
    F(rows_of(BASE, r16="wqqqwsutrqwrusqq", r17=".kqqssutrkkrutsk")),
]

# 달리기(미끄러지듯): 몸이 앞으로 기울고 망토 자락이 뒤로 날림
RUN_ROWS = [
    rows_of(BASE,
        r12=".xqqqsutrqwrtsqw", r13="xwqwqsutrqw.tsqw", r14="wwqqqsutrqw.tsq.",
        r15="wqwqqsutqw..tsq.", r16="kqqqwsutqw..usq.", r17=".kqssutrkk..ts.."),
    rows_of(BASE,
        r14=".wqqqsutrqwrtsqq", r15="xqwqqsut.qwrtsqq", r16="kwqqwsut.qwrusqq", r17="kkqqssut.kkrutsk"),
    rows_of(BASE,
        r12=".xqqqsutrqwrtsqw", r13="xwqwqsutr.qwtsqw", r14="wwqqqsutr.qwtsq.",
        r15="wqwqqsutr.qwtsq.", r16="kqqqwsut..qwusq.", r17=".kqssutr..kkts.."),
    rows_of(BASE,
        r14=".wqqqsutrqwrtsqq", r15="xqwqqsut.qwrtsqq", r16="kwqqwsut.qwrusqq", r17="kkqqssut.kkrutsk"),
]
RUN = []
for i, r in enumerate(RUN_ROWS):
    top = r[:12]
    im = blank(W, H)
    # 윗몸을 1칸 앞으로 기울임
    upper = F(top + ['.' * W] * 6)
    lower = F(['.' * W] * 12 + r[12:])
    im.alpha_composite(lower)
    tmp = blank(W, H); tmp.paste(upper, (1 if i % 2 == 0 else 0, 0), upper)
    im.alpha_composite(tmp)
    RUN.append(im)

# 공격: 망토를 걷으며 손톱으로 할큄
ATTACK = [
    F(rows_of(BASE,
        r5="....xqtIBAACItAB", r6="....wqtkCvBCktBC", r7="...xwqtuIiiIutq.",
        r8="...wqsutkhjwktsq", r9="..xwqsutwhihwtsq", r10="..wqqsutwiihtsq.", r11="..wqwsutwhhwtsq.")),
    F(rows_of(BASE,
        r6="....wqtkCvBCktqw", r7="...xwqtuIiiIutqD", r8="...wqsutkhjwkttu",
        r9="..xwqsutwhihwtuB", r10="..wqqsutwiihwtAB", r11="..wqwsutwhhwqsBC", r12=".xqqqsutrqwrtsCF",
        r13=".wqwqsutrqwrtsqD")),
    F(rows_of(BASE,
        r8="...wqsutkhjwktsq", r9="..xwqsutwhihwtsq", r10="..wqqsutwiihwtsq",
        r11="..wqwsutwhhwtsqq", r12=".xqqqsutrqwrtsAB", r13=".wqwqsutrqwrtsBC")),
    F(BASE),
]

# 피의 화살: 손을 들어 핏방울을 모아 날림
CAST = [
    F(rows_of(BASE, r8="...wqsutkhjwktAB", r9="..xwqsutwhihwtBC", r10="..wqqsutwiihtsq.", r11="..wqwsutwhhwtsq.")),
    F(rows_of(BASE, r7="...xwqtuIiiIutvE", r8="...wqsutkhjwktAB", r9="..xwqsutwhihwtBC",
              r10="..wqqsutwiihtsq.", r11="..wqwsutwhhwtsq.")),
    F(rows_of(BASE, r8="...wqsutkhjwktsq", r9="..xwqsutwhihwtsA", r10="..wqqsutwiihtsBA")),
]

# 안개: 아래부터 붉은 안개로 흩어짐 → 눈만 남은 안개 덩어리
MIST_MAP = {}
for ch in 'kqwxHIJ':
    MIST_MAP[ch] = 'R'
for ch in 'rstuv':
    MIST_MAP[ch] = 'T'
for ch in 'ABCDGhijzF':
    MIST_MAP[ch] = 'U'

def mistify(rows, from_row, holes):
    out = []
    for y, r in enumerate(rows):
        nr = list(r)
        for x, ch in enumerate(r):
            if ch in '.E':
                continue
            if y >= from_row:
                nr[x] = MIST_MAP.get(ch, ch)
                if (x * 7 + y * 3) % holes == 0:
                    nr[x] = '.'
        out.append(''.join(nr))
    return out

CLOUD = [
    [
        "................",
        "................",
        "................",
        "................",
        "................",
        "......RRT.......",
        "....RTTURTR.....",
        "...RTUUTTUTR....",
        "..RTUEUTUEURR...",
        "..RTTUTTTUTTR...",
        "...RTTURTTUTR...",
        "..RRTTUTTUTTRR..",
        ".RTTRTTUTRTTTR..",
        ".RTUTTRTTTUTTRR.",
        "..RTTUTRTTUTTR..",
        "...RRTTTUTTRR...",
        "....RRRTTRRR....",
        "......RRRR......",
    ],
    [
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......RTR......",
        ".....RTTURTR....",
        "...RRTUUTTUTR...",
        "..RTUEUTUEUTR...",
        "..RTTUTTTUTTRR..",
        "..RRTTURTTUTR...",
        "...RTTUTTUTTRR..",
        "..RTTRTTUTRTTR..",
        ".RTTUTTRTTTUTR..",
        ".RRTTUTRTTUTTR..",
        "..RRRTTTUTTRR...",
        "...RRRRTTRRR....",
        ".....RRRRRR.....",
    ],
]
CLOUD[0] = [r.replace('E', 'E') for r in CLOUD[0]]

def cloud(i):
    rows = CLOUD[i % 2]
    if i >= 2:
        rows = [r.replace('U', 'V') if (y % 3 == i % 3) else r for y, r in enumerate(rows)]
    return F(rows)

MIST_IN = [
    F(mistify(BASE, 13, 5)),
    F(mistify(BASE, 8, 4)),
    F(mistify([r if y < 2 else r for y, r in enumerate(BASE)], 2, 3)),
    cloud(0),
]
MIST_IDLE = [cloud(0), cloud(1), cloud(2), cloud(1)]

# 쓰러짐: 휘청 → 무릎 꿇음 → 잿빛으로 굳어 → 망토만 남고 재가 흩어짐
ASH = {'A': 'W', 'B': 'S', 'C': 'X', 'E': 'S', 'F': 'W', 'H': 'X', 'I': 'S', 'J': 'S', 'z': 'W', 'v': 'S'}

def ashen(rows):
    return [''.join(ASH.get(c, c) for c in r) for r in rows]

KNEEL = [
    "................",
    "................",
    "................",
    "................",
    "........HIIH....",
    ".....k.HIzvzH.k.",
    ".....qtHAAAAH.tq",
    ".....quHEAEBHuq.",
    "....xqtIBAACItqw",
    "....wqtkCvBCktqw",
    "...xwqtuIiiIutAB",
    "...wqsutkhjwktBC",
    "..xwqsutwhihwtsq",
    "..wqqsutwiihtsqq",
    ".wqqqsutrqwrtsqq",
    "xqwqqsutrkkrtsqq",
    "wqqqwsuuttssusqq",
    "kkqqssuuttsuutsk",
]
PILE = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "........WSW.....",
    ".......SWXSW....",
    "......xSXWSXq...",
    "....xwqSWXWSqq..",
    "...xwqsutWSutqq.",
    "..xwqqsutSWsutqq",
    ".wqqqwsuuttssusq",
    "kkqqssuuttsuutsk",
]
DIE = [
    F(rows_of(BASE, r4=".....quHFAFBHuq.", r10="..wqqsutwiihtsq.", r11="..wqwsutwhhwtsq.",
              r9="..xwqsutwhihwtAB", r8="...wqsutkhjwktBC")),
    F(KNEEL),
    F(ashen(KNEEL)),
    F(PILE),
    F([r.replace('W', 'S').replace('X', 'S') if y < 13 else r for y, r in enumerate(PILE)]),
    F(['.' * W] * 13 + PILE[13:]),
]

def frames():
    return {'idle': IDLE, 'run': RUN, 'attack': ATTACK, 'cast': CAST, 'mist_in': MIST_IN,
            'mist_idle': MIST_IDLE, 'die': DIE}

if __name__ == '__main__':
    preview(list(frames().items()), '/home/claude/work/vc2/lord_prev.png', W, H, 8)
