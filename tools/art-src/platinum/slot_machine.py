# 하이 롤러 슬롯머신 몸체 (12-20): 사용자가 준 GPT 그림(slot_src.png)에서 동그란 단추 셋만 지우고(빨간 판으로 메움)
# 게임 안 1배 도트로 줄임(pixelize.py). 릴 창 셋은 뚫어 두고(위·아래 그늘만), 레버는 따로 떼어 세 장(올림·반쯤·내림)으로.
#  - interfaces/slot_machine.png : 몸체(왼쪽) + 레버 3장(오른쪽) — 좌표·릴 창·전구 자리는 실행하면 출력됨 → WndSlots 상수와 맞출 것
# 실행: python3 slot_machine.py [write]
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pixelize import pixelize

HERE = os.path.dirname(os.path.abspath(__file__))
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/interfaces/'
OUT = '/home/claude/work/px/'
X0, Y0, X1, Y1 = 241, 19, 1420, 997
LEVER_X = 1238            # 원본에서 이 오른쪽은 레버
F = 9.2                   # 원본 몇 픽셀이 게임 안 1칸인지

def clean_source():
    a = np.array(Image.open(os.path.join(HERE, 'slot_src.png')).convert('RGB')).copy()
    # 동그란 단추 셋: 단추 없는 세로줄(x=655)의 빨간 판으로 덮음 (y 725~842)
    src_col = a[725:843, 655:656].copy()
    for x0, x1 in ((455, 615), (690, 850), (925, 1085)):
        a[725:843, x0:x1] = np.repeat(src_col, x1 - x0, axis=1)
    return Image.fromarray(a)

def build():
    src = clean_source()
    body_src = src.crop((X0, Y0, LEVER_X, Y1))
    lever_src = src.crop((LEVER_X, Y0, X1, Y1))
    bw = round(body_src.width / F); bh = round(body_src.height / F)
    lw = round(lever_src.width / F)
    body = pixelize(body_src, bw, bh, colors=40)
    lever = pixelize(lever_src, lw, bh, colors=24)
    b = np.array(body)
    rgb = b[..., :3].astype(int)
    # 릴 창 (원본 좌표 → 1배): 흰 릴 면 x 410~628 · 660~880 · 910~1130, y 318~692
    win = []
    for sx0, sx1 in ((410, 638), (652, 888), (902, 1130)):
        win.append((round((sx0 - X0) / F), round((318 - Y0) / F), round((sx1 - X0) / F), round((692 - Y0) / F)))
    print('릴 창(x0,y0,x1,y1):', win)
    # 창 안을 투명하게 하고 위·아래에 그늘
    for (x0, y0, x1, y1) in win:
        b[y0:y1 + 1, x0:x1 + 1] = 0
        for k, al in ((0, 120), (1, 80), (2, 40)):
            b[y0 + k, x0:x1 + 1] = (0, 0, 0, al)
            b[y1 - k, x0:x1 + 1] = (0, 0, 0, al)
    # 꼭대기 전구: 위쪽 1/4에서 밝은 노랑·흰 덩어리 가운데
    bright = (rgb[..., 0] > 230) & (rgb[..., 1] > 200) & (rgb[..., 2] > 140) & (b[..., 3] > 0)
    bright[bh // 3:] = False
    seen = np.zeros_like(bright); bulbs = []
    for y in range(bh):
        for x in range(bw):
            if bright[y, x] and not seen[y, x]:
                st = [(y, x)]; pts = []
                while st:
                    yy, xx = st.pop()
                    if 0 <= yy < bh and 0 <= xx < bw and bright[yy, xx] and not seen[yy, xx]:
                        seen[yy, xx] = 1; pts.append((yy, xx)); st += [(yy + 1, xx), (yy - 1, xx), (yy, xx + 1), (yy, xx - 1)]
                if 2 <= len(pts) <= 12:
                    bulbs.append((round(sum(p[1] for p in pts) / len(pts)), round(sum(p[0] for p in pts) / len(pts))))
    print('전구(x,y) 자동:', bulbs, '— WndSlots.BULBS는 손으로 고른 가운데 값')
    body = Image.fromarray(b, 'RGBA')
    # 레버 세 장: 받침 원통(원본 y 470~) 아래는 그대로, 그 위(공·막대)를 원통 가운데(원본 y 555) 줄을 축으로 접음
    L = np.array(lever)
    occ = L[..., 3] > 0
    rows = [y for y in range(bh) if occ[y].any()]
    top = rows[0]
    cyl = round((470 - Y0) / F); mid = round((555 - Y0) / F)
    arm = L[top:cyl].copy()
    base = L.copy(); base[:cyl] = 0
    ballH = round((345 - 205) / F)
    ball = L[top:top + ballH].copy()
    print('레버 위', top, '원통', cyl, '축', mid, '공 높이', ballH)
    H2 = bh   # 내린 레버도 몸체 높이 안에 들어옴
    frames = []
    for mode in ('up', 'mid', 'down'):
        f = np.zeros((H2, lw, 4), np.uint8)
        def over(img, y):
            h = img.shape[0]
            seg = f[y:y + h]
            f[y:y + h] = np.where(img[:seg.shape[0], ..., 3:4] > 0, img[:seg.shape[0]], seg)
        if mode == 'up':
            over(arm, top)
        elif mode == 'mid':
            over(ball, cyl - ballH + 3)          # 앞으로 젖혀져 공만 원통 위로 보임
        else:
            fl = arm[::-1]
            over(fl, 2 * mid - (top + arm.shape[0]) + 1)
        over(base, 0)
        frames.append(f)
    fh = frames[0].shape[0]
    sheet = Image.new('RGBA', (bw + lw * 3 + 16, fh), (0, 0, 0, 0))
    # 꺼진 전구 덮개 5x5 (몸체 꼭대기 전구 위에 얹어 꺼진 것처럼) — 몸체+레버 오른쪽 (bw+lw*3, 0)
    off = ['.kkk.', 'kAaAk', 'kaBak', 'kAaAk', '.kkk.']
    pal = {'k': (74, 40, 12, 255), 'A': (122, 72, 20, 255), 'a': (150, 96, 34, 255), 'B': (176, 120, 46, 255)}
    for j, r in enumerate(off):
        for i, ch in enumerate(r):
            if ch != '.': sheet.putpixel((bw + lw * 3 + i, j), pal[ch])
    sheet.paste(body, (0, 0))
    for i, f in enumerate(frames):
        sheet.paste(Image.fromarray(f, 'RGBA'), (bw + i * lw, 0))
    print('몸체', bw, 'x', bh, ' 레버 한 장', lw, 'x', fh, ' 그림', sheet.size)
    return sheet, body, frames, win, bulbs

if __name__ == '__main__':
    sheet, body, frames, win, bulbs = build()
    pv = Image.new('RGBA', (sheet.width + 10, sheet.height + 10), (40, 34, 40, 255))
    pv.alpha_composite(sheet, (5, 5))
    pv.resize((pv.width * 5, pv.height * 5), Image.NEAREST).save(OUT + 'slot_machine_pv.png')
    if len(sys.argv) > 1 and sys.argv[1] == 'write':
        sheet.save(A + 'slot_machine.png')
        print('written')
