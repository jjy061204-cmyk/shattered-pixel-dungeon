# 피의 하수인 12x14 — 관에서 갓 깨어난 등 굽은 하인. 해진 진홍 조끼, 움푹한 붉은 눈, 긴 촛불 끄개(놋쇠 고깔)를 들고 다님
from mobs_common import *

W, H = 12, 14

def F(rows):
    check(rows, W)
    return layer(rows, W, H)

IDLE = [
    F([
        "..........i.",
        ".........hig",
        "..........x.",
        ".....OOP..w.",
        "....OOOOP.x.",
        "...QOuOuP.x.",
        "...PQOZOQ.w.",
        "..PtsQPQ.Ox.",
        "..tstMNMOO..",
        "..sts.M...w.",
        "...sts....x.",
        "...wq.wq..x.",
        "...wq..wq.w.",
        "..PP...PP.y.",
    ]),
    F([
        "..........i.",
        ".........hig",
        "..........x.",
        "..........w.",
        ".....OOP..x.",
        "....OOOOP.x.",
        "...QOuOuP.w.",
        "..PPQOZOQOx.",
        "..tsts.MOO..",
        "..stsMNM..w.",
        "...sts....x.",
        "...wq.wq..x.",
        "...wq..wq.w.",
        "..PP...PP.y.",
    ]),
    F([
        ".........i..",
        "........hig.",
        ".........x..",
        ".....OOP.w..",
        "....OOOOPx..",
        "...QOuOuPx..",
        "...PQOZOQw..",
        "..PtsQPQOx..",
        "..tstMNMO...",
        "..sts.M...w.",
        "...sts....x.",
        "...wq.wq..x.",
        "...wq..wq.w.",
        "..PP...PP.y.",
    ]),
]

RUN = [
    F([
        "...........i",
        "..........hi",
        "..........x.",
        "......OOP.w.",
        ".....OOOOPx.",
        "....QOuOuPx.",
        "....PQOZOQw.",
        "...PtsQPQOx.",
        "..ttstMNMO..",
        "..sts.M...w.",
        "..sts.....x.",
        "..wq...wq.x.",
        ".wq.....wqw.",
        "PP.......Py.",
    ]),
    F([
        "..........i.",
        ".........hig",
        "..........x.",
        "..........w.",
        ".....OOP..x.",
        "....OOOOP.x.",
        "...QOuOuP.w.",
        "..PPQOZOQOx.",
        "..tstsMNOO..",
        "..stsMNM..w.",
        "...sts....x.",
        "....wqwq..x.",
        "....wqwq..w.",
        "...PP.PP..y.",
    ]),
    F([
        "...........i",
        "..........hi",
        "..........x.",
        "......OOP.w.",
        ".....OOOOPx.",
        "....QOuOuPx.",
        "....PQOZOQw.",
        "...PtsQPQOx.",
        "..ttstMNMO..",
        "..sts.M...w.",
        "..sts.....x.",
        "...wq.wq..x.",
        "...wq.wq..w.",
        "...PP..PP.y.",
    ]),
    F([
        "..........i.",
        ".........hig",
        "..........x.",
        "..........w.",
        ".....OOP..x.",
        "....OOOOP.x.",
        "...QOuOuP.w.",
        "..PPQOZOQOx.",
        "..tstsMNOO..",
        "..stsMNM..w.",
        "...sts....x.",
        "...wq..wq.x.",
        "..wq....wqw.",
        ".PP......Py.",
    ]),
]

ATTACK = [
    # 끄개를 뒤로 치켜듦
    F([
        "..ig........",
        "..hix.......",
        "....x.......",
        ".....xOOP...",
        "....OOxOOP..",
        "...QOuOuP...",
        "...PQOZOQ...",
        "..PtsQPQ....",
        "..tstMNM....",
        "..sts.M.....",
        "...sts......",
        "...wq.wq....",
        "...wq..wq...",
        "..PP...PP...",
    ]),
    # 앞으로 내리침
    F([
        "............",
        "............",
        "............",
        "......OOP...",
        ".....OOOOP..",
        "....QOuOuP..",
        "....PQOZOQ..",
        "...PtsQPQOOx",
        "..ttstMNMO.w",
        "..sts.M....x",
        "..sts......w",
        "..wq...wq.hi",
        ".wq.....wqgi",
        "PP.......PP.",
    ]),
    IDLE[0],
]

SNUFF = [
    # 끄개를 높이 들고
    F([
        ".........hig",
        "..........x.",
        "..........w.",
        ".....OOP..x.",
        "....OOOOPOx.",
        "...QOuOuPO..",
        "...PQOZOQ...",
        "..PtsQPQ....",
        "..tstMNM....",
        "..sts.M.....",
        "...sts......",
        "...wq.wq....",
        "...wq..wq...",
        "..PP...PP...",
    ]),
    # 눌러 끄면 연기 한 줄
    F([
        "..........W.",
        ".........W..",
        "..........S.",
        ".........hig",
        ".....OOP..x.",
        "....OOOOP.x.",
        "...QOuOuPOw.",
        "..PPQOZOQO..",
        "..tstsMN....",
        "..stsMNM....",
        "...sts......",
        "...wq.wq....",
        "...wq..wq...",
        "..PP...PP...",
    ]),
    IDLE[0],
]

DIE = [
    F([
        "............",
        "..........i.",
        ".........hig",
        "..........x.",
        "......OOP.w.",
        ".....OOOOPx.",
        "....QOEOEPx.",
        "....PQOZOQw.",
        "...PtsQPQOx.",
        "..ttstMNMO..",
        "..sts.M.....",
        "...sts.wq...",
        "...wq..wq...",
        "..PP...PP...",
    ]),
    F([
        "............",
        "............",
        "............",
        "............",
        "............",
        "......OOP...",
        ".....OOuOP..",
        "....PQOuOQ..",
        "...tsQZQ....",
        "..tstMNMO...",
        "..stsMwqO...",
        "...wqwq.....",
        "..PPwq......",
        ".hixwxwxwy..",
    ]),
    F([
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "......SW....",
        "....SOWPS...",
        "...StsSWXS..",
        "..SXtsMSWSX.",
        ".SWSXSWSXSW.",
        ".hixwxwxwy..",
    ]),
    F([
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        "............",
        ".......W....",
        "....SW..S...",
        "...XSts.WX..",
        "..SWSXSWSXS.",
        ".hixwxwxwy..",
    ]),
]

def brighten_rod(im, x0=9):
    """끄개 손잡이를 조금 밝게 (어두운 바닥에서도 보이게)"""
    out = im.copy()
    px_ = out.load()
    m = {P['x'][:3]: P['y'], P['w'][:3]: P['x']}
    for y in range(H):
        for x in range(x0, W):
            c = px_[x, y]
            if c[3] and c[:3] in m:
                px_[x, y] = m[c[:3]]
    return out

def frames():
    f = {'idle': IDLE, 'run': RUN, 'attack': ATTACK, 'snuff': SNUFF, 'die': DIE}
    out = {}
    for k, v in f.items():
        out[k] = [brighten_rod(im, 10 if k in ('run', 'idle', 'snuff') else 12) if not (k == 'die' and i >= 1) else im
                  for i, im in enumerate(v)]
    return out

if __name__ == '__main__':
    preview(list(frames().items()), '/home/claude/work/vc2/thrall_prev.png', W, H, 10)
