# 성의 호위 기사 16x16 — 검게 그을린 판금 갑옷, 붉게 빛나는 투구 틈, 진홍 겉옷, 성배 문장 방패
from mobs_common import *

W, H = 16, 16

HEAD = part([
    "......uv........",
    ".....utxyx......",
    "....stwyzyw.....",
    ".....swxEFE.....",
    "......qxxwq.....",
    ".......qwq......",
])
HEAD_DIM = part([   # 투구 틈 불빛이 잠깐 잦아듦
    "......uv........",
    ".....utxyx......",
    "....stwyzyw.....",
    ".....swxuEu.....",
    "......qxxwq.....",
    ".......qwq......",
])
PLUME_B = part([    # 깃털이 뒤로 날림 (달릴 때)
    ".....uv.........",
    "....ut.xyx......",
    "...st.wyzyw.....",
    "....s.wxEFE.....",
])
TORSO = part([
    "....yzxwxw......",
    "...xyxuvuq......",
    "...wxwuiuq......",
    "...qwqtutq......",
    "....hiihg.......",
    "....qtutsq......",
], top=6)
SHIELD = part([
    "..........xyzyx.",
    "..........xuvuw.",
    "..........xjjiw.",
    "..........xuitw.",
    "..........xijiw.",
    "..........wttsq.",
    "...........wsq..",
    "............q...",
], top=6)
SWORD_DOWN = part([
    "..q.............",
    ".hih............",
    "..z.............",
    "..z.............",
    "..z.............",
    "..z.............",
    "..y.............",
], top=8)
LEGS = part([
    "....xw.xw.......",
    "....yw.xq.......",
    "....xq.wq.......",
    "...wxwqxwwq.....",
], top=12)
LEGS_RUN = [
    part([
        "....xw..xw......",
        "...yw....xq.....",
        "..xq.....wq.....",
        ".wxw......xwq...",
    ], top=12),
    part([
        ".....xww........",
        ".....ywq........",
        ".....xwq........",
        "....wxwwq.......",
    ], top=12),
    part([
        "....xw.xw.......",
        ".....yw.xq......",
        ".....xq.wq......",
        "....wxwqxwq.....",
    ], top=12),
    part([
        ".....xwx........",
        "....ywqxq.......",
        "...xq...wq......",
        "..wxw...xwq.....",
    ], top=12),
]

def idle():
    base = compose(W, H, (SWORD_DOWN, 0, 0), (LEGS, 0, 0), (TORSO, 0, 0), (HEAD, 0, 0), (SHIELD, 0, 0))
    dim = compose(W, H, (SWORD_DOWN, 0, 0), (LEGS, 0, 0), (TORSO, 0, 0), (HEAD_DIM, 0, 0), (SHIELD, 0, 0))
    return [base, dim]

def run():
    out = []
    bob = [0, -1, 0, -1]
    for i in range(4):
        b = bob[i]
        out.append(compose(W, H, (SWORD_DOWN, 0, b), (LEGS_RUN[i], 0, 0), (TORSO, 0, b), (PLUME_B, 0, b),
                           (part(["", "", "", "", "......qxxwq.....", ".......qwq......"]), 0, b), (SHIELD, 0, b)))
    return out

# 공격: 칼을 뒤로 치켜들고 → 머리 위로 휘둘러 → 방패 앞으로 내리침
SWORD_UP = part([
    "z...............",
    "yz..............",
    ".yz.............",
    "..yz............",
    "...zi...........",
    "...iq...........",
    ".....h..........",
])
ARM_UP = part([
    "....xy..........",
    "....wx..........",
], top=5)
SWORD_OVER = part([
    "..........yyzz..",
    "......qhizzy....",
    ".......h........",
])
SWORD_STRIKE = part([
    "..........qi....",
    "...........hz...",
    "............zy..",
    ".............zy.",
    "..............zy",
    "...............z",
], top=6)
SHIELD_BACK = part([
    ".........xyzyx..",
    ".........xuvuw..",
    ".........xjjiw..",
    ".........xuitw..",
    ".........xijiw..",
    ".........wttsq..",
    "..........wsq...",
    "...........q....",
], top=7)

def attack():
    f0 = compose(W, H, (SWORD_UP, 0, 0), (LEGS, 0, 0), (TORSO, 0, 0), (ARM_UP, 0, 0), (HEAD, 0, 0), (SHIELD, 0, 0))
    f1 = compose(W, H, (LEGS_RUN[2], 0, 0), (TORSO, 1, 0), (HEAD, 1, 0), (SWORD_OVER, 0, 0), (SHIELD_BACK, 0, 0))
    f2 = compose(W, H, (LEGS_RUN[2], 0, 0), (TORSO, 1, 1), (HEAD, 1, 1), (SHIELD_BACK, -1, 1), (SWORD_STRIKE, 0, 0))
    return [f0, f1, f2]

# 방패 막기: 방패를 들어 올려 앞으로 내밀고, 테두리가 번쩍
SHIELD_FLASH = part([
    "..........zzzzz.",
    "..........zuvuz.",
    "..........zjjiz.",
    "..........zuitz.",
    "..........zijiz.",
    "..........zttsz.",
    "...........zsz..",
    "............z...",
], top=6)

def block():
    f0 = compose(W, H, (SWORD_DOWN, 0, 0), (LEGS, 0, 0), (TORSO, 1, 0), (HEAD, 1, 1), (SHIELD, 0, -2))
    f1 = compose(W, H, (SWORD_DOWN, 0, 0), (LEGS, 0, 0), (TORSO, 1, 0), (HEAD, 1, 1), (SHIELD_FLASH, 0, -2))
    return [f0, f1, f0]

# 쓰러짐: 무릎이 꺾이고 → 주저앉고 → 갑옷 더미가 되고 → 투구의 불빛이 꺼짐
def die():
    kneel_legs = part([
        "...xwq.xww......",
        "..wxwqxwwq......",
    ], top=14)
    f0 = compose(W, H, (SWORD_DOWN, 1, 1), (LEGS, 0, 1), (TORSO, 0, 1), (HEAD, 0, 1), (SHIELD, 0, 2))
    f1 = compose(W, H, (TORSO, 0, 3), (HEAD_DIM, 0, 3), (kneel_legs, 0, 0), (SHIELD, 0, 3),
                 (part([".hihzzzzy......."], top=15), 0, 0))
    pile = part([
        "......qxyx......",
        ".....wxuEux.....",
        "....qwqxxwq.xyzx",
        "..yzxwuvuxwqxuvw",
        ".xwxqtutsqwqwjiw",
        "hihzzzzyqwxwqttq",
    ], top=10)
    pile_dark = part([
        "......qxyx......",
        ".....wxuruw.....",
        "....qwqxxwq.xyzx",
        "..yzxwuvuxwqxuvw",
        ".xwxqtutsqwqwjiw",
        "hihzzzzyqwxwqttq",
    ], top=10)
    return [f0, f1, pile, pile_dark, pile_dark]

def frames():
    return {'idle': idle(), 'run': run(), 'attack': attack(), 'block': block(), 'die': die()}

if __name__ == '__main__':
    fr = frames()
    preview(list(fr.items()), '/home/claude/work/vc2/knight_prev.png', W, H, 8)
