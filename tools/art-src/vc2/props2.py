# 흡혈귀의 성 장치 그림 (새 타일과 같은 그림체: 굵은 외곽선 없이 명암으로)
#  0 촛대(꺼짐) 1~3 촛대(켜짐) · 4 화로(꺼짐) 5~7 화로(켜짐) · 8 관 9 열린 관 10 부서진 관
#  11~12 샹들리에 13 떨어진 샹들리에 · 14 성배 제단 15 빈 제단 · 16~17 군주의 관 · 18~19 달빛 창 · 20 옥좌
import sys
sys.path.insert(0, '/home/claude/work/vc2')
from PIL import Image
from px import *
from castle_pal import CASTLE as P
import castle_tiles as CT

def art(rows):
    return img(rows, P)

def lay(base, rows, ox=0, oy=0):
    return CT.overlay(base, rows, ox, oy)

CANDELABRA = [
    "................",
    "................",
    "................",
    ".......NM.......",
    "...N...NM...N...",
    "...N...NM...N...",
    "...M...MM...M...",
    "..xyx.xyyx.xyx..",
    "...wxxxyyxxxw...",
    ".......yw.......",
    ".......xw.......",
    ".......xw.......",
    ".......xw.......",
    ".....xxyywq.....",
    "....yx....wq....",
    "...xq......qw...",
]

def candle_flames(phase):
    # 세 촛불 (가운데가 높음), 프레임마다 끝이 조금씩 흔들림
    tips = [(-1, 0, 1), (1, 0, -1), (0, -1, 0)][phase]
    rows = [list("................") for _ in range(4)]
    for (cx, top, t) in [(3, 2, tips[0]), (7, 1, tips[1]), (12, 2, tips[2])]:
        rows[top + 1][cx] = 'P'
        if cx == 7:
            rows[top + 1][8] = 'P'
            rows[top][7 + max(0, t)] = 'O'
        else:
            rows[top][cx + t if 0 <= cx + t < 16 else cx] = 'O'
    return ["".join(r) for r in rows]

BRAZIER = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "...RSRRSRRSRR...",
    "..xyyyyyyyyyyx..",
    "..qwxxxxxxxxwq..",
    "...qwwwwwwwwq...",
    "....qqqqqqqq....",
    "......qwwq......",
    ".....xq..qx.....",
    "....xq....qx....",
    "...xq......qx...",
    "..xq........qx..",
    "..q..........q..",
]

def brazier_fire(phase):
    f = [
        [
            "......O...O.....",
            ".....OP..OP.....",
            "...O.PQ.PPQ.O...",
            "...PQPPQPQQPP...",
            "..QQPQQPQQPQQQ..",
        ],
        [
            ".....O....O.....",
            "....PO...PO.O...",
            "...OPQ.PPQ.PP...",
            "...PPQPQQPQQP...",
            "..QQQPQQPQPQQQ..",
        ],
        [
            ".......O..O.....",
            "...O..OP.OP.....",
            "...PO.PQ.PQ.O...",
            "...QPPPQPPQPP...",
            "..QQPQQPQQQPQQ..",
        ],
    ][phase]
    return f

COFFIN = [
    "................",
    ".....lmmmml.....",
    "....lnoooonl....",
    "...lnooooooml...",
    "..lmnoxyyxonml..",
    "..lmnnxyyxnnml..",
    "..lmnnnyynnnml..",
    "..lmnnnyynnnml..",
    "..lmnutuutunml..",
    "..lmnnnyynnnml..",
    "..lmnnnyynnnml..",
    "...lmnnyynnml...",
    "...lmnnnnnnml...",
    "....lmmmmmml....",
    "....kkkkkkkk....",
    "................",
]

COFFIN_OPEN = [
    "................",
    ".....lmmmml.....",
    "....lk0000kl....",
    "...lk000000kl...",
    "..lk00C00C00kl..",
    "..lk00000000kl..",
    "..lmnnxyyxnoml..",
    "..lmnnxyyxnnml..",
    "..lmnnnyynnnml..",
    "..lmnutuutunml..",
    "..lmnnnyynnnml..",
    "...lmnnyynnml...",
    "...lmnnnnnnml...",
    "....lmmmmmml....",
    "....kkkkkkkk....",
    "................",
]

COFFIN_BROKEN = [
    "................",
    "................",
    "................",
    ".......lm.......",
    "....lm..nol.....",
    "...lno..onml....",
    "..lnk0..0knl..m.",
    "..lm00.000ml.no.",
    "...l0000ka0lk...",
    "..mnk000000kn...",
    ".lno.ntuun.on...",
    "...lmn..nmll....",
    "....lmm.mml.....",
    "....kkk.kkk.....",
    "................",
    "................",
]

CHANDELIER = [
    ".......xw.......",
    ".......wq.......",
    ".......xw.......",
    "......xyyw......",
    "...N...NM...N...",
    "...M...MM...M...",
    "..hih..hh..hih..",
    "..ijiiijjiiijih.",
    "...hiihhhhiih...",
    "....ghhhhhhg....",
    "......ghhg......",
    ".......hg.......",
    "................",
    "................",
    "................",
    "................",
]

def chand_flames(phase):
    return [
        "...O....O....O..",
        "...P...OP....P..",
    ] if phase == 0 else [
        "....O..O....O...",
        "...P...PO...P...",
    ]

CHAND_FALLEN = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "........O.......",
    ".......OP..O....",
    "......PQQ..P....",
    "..hih.QQ.N.hih..",
    ".ihjiiihhMiijih.",
    "..hiihghhhhiih..",
    "...ghhgghhhhg...",
    "....gg..ggg.....",
    "................",
    "................",
]

GRAIL = [
    "................",
    "................",
    "................",
    "......jiih......",
    "......iuth......",
    ".......ih.......",
    ".......ih.......",
    "......jiih......",
    "..777777777776..",
    "..6ttttttttts5..",
    "..6uvuuuuuuts5..",
    "..5s.i...i.s44..",
    "..54444444443...",
    "..55555555554...",
    "..44444444443...",
    "...222222222....",
]

GRAIL_USED = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "....ihhj........",
    "...iihhjiu......",
    "..777777777776..",
    "..6ttttttsttt5..",
    "..6uvuuuutuuu5..",
    "..5s.i...i.s44..",
    "..54444444443...",
    "..55555555554...",
    "..44444444443...",
    "...222222222....",
]

LORD_COFFIN = [
    "................",
    ".....hiiiih.....",
    "....hlmmmmlh....",
    "...hlnoooonlh...",
    "..hlnoojjoonlh..",
    "..ilnootuoonli..",
    "..ilnojuujonli..",
    "..ilnootuoonli..",
    "..ilnootuoonli..",
    "..ilnootuoonli..",
    "..ilnoouuoonli..",
    "...hlnootonlh...",
    "...hlnnoonnlh...",
    "....hlmmmmlh....",
    "....gkkkkkkg....",
    "................",
]

LORD_COFFIN_OPEN = [
    "................",
    ".....hiiiih.....",
    "....hk0000kh....",
    "...hk000000kh...",
    "..hk00000000kh..",
    "..ik00rssr00ki..",
    "..ik0rsttsr0ki..",
    "..ik0sttts r0ki..",
    "..ilnootuoonli..",
    "..ilnootuoonli..",
    "..ilnoouuoonli..",
    "...hlnootonlh...",
    "...hlnnoonnlh...",
    "....hlmmmmlh....",
    "....gkkkkkkg....",
    "................",
]
LORD_COFFIN_OPEN[7] = "..ik0sttsr0ki..."[:16]

THRONE = [
    "......jiih......",
    ".....jhsshi.....",
    "....ihsttshi....",
    "....hstuutsh....",
    "....hstuutsh....",
    "....hstuutsh....",
    "....hstuutsh....",
    "....hsttttsh....",
    "...jhhhhhhhhi...",
    "..ihssssssssshi.",
    "..ihtuuuuuutthh.",
    "..hhsssssssssgh.",
    "..hg.l....l.gg..",
    "..hg.k....k.gg..",
    "..g..........g..",
    "................",
]

def window(blood):
    # 성 타일의 장식 벽과 같은 창, 유리만 달빛(푸른 보라) 또는 핏빛
    face = CT.face('window', False, False, False)
    remap = {'A': '#2a2f63', 'B': '#4a5aa8', 'C': '#c8d4ff', 'D': '#1e2350', 'E': '#3c4890', 'F': '#a6b6f0'} if not blood else \
            {'A': '#4a0c14', 'B': '#8c1a26', 'C': '#ff5a5a', 'D': '#3a0a12', 'E': '#6e1420', 'F': '#c43a44'}
    src = {k: P[k] for k in remap}
    out = face.copy()
    px_ = out.load()
    inv = {v[:3]: k for k, v in src.items()}
    for y in range(16):
        for x in range(16):
            c = px_[x, y]
            k = inv.get(c[:3])
            if k:
                px_[x, y] = hexc(remap[k])
    return out

def build():
    frames = []
    base = art(CANDELABRA)
    frames.append(base)
    for ph in range(3):
        frames.append(lay(base, candle_flames(ph), 0, 1))
    b = art(BRAZIER)
    frames.append(b)
    for ph in range(3):
        f = lay(b, brazier_fire(ph), 0, 1)
        f = lay(f, ["...QPQQPQQPQQ..."], 0, 5)
        frames.append(f)
    frames += [art(COFFIN), art(COFFIN_OPEN), art(COFFIN_BROKEN)]
    ch = art(CHANDELIER)
    frames += [lay(ch, chand_flames(0), 0, 2), lay(ch, chand_flames(1), 0, 2), art(CHAND_FALLEN)]
    frames += [art(GRAIL), art(GRAIL_USED)]
    frames += [art(LORD_COFFIN), art(LORD_COFFIN_OPEN)]
    frames += [window(False), window(True)]
    frames += [art(THRONE)]
    sheet = Image.new('RGBA', (256, 32), (0, 0, 0, 0))
    for i, f in enumerate(frames):
        sheet.alpha_composite(f, ((i % 16) * 16, (i // 16) * 16))
    return sheet

if __name__ == '__main__':
    CT.use_palette(P)
    s = build()
    s.save('/home/claude/work/vc2/vc_props.png')
    bg = Image.new('RGBA', s.size, (40, 42, 52, 255)); bg.alpha_composite(s)
    zoom(bg, 5).save('/home/claude/work/vc2/props2_prev.png')
