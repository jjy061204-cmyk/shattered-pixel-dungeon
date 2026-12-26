"""테이머·소환사 갑옷 능력 아이콘 (12-26): hero_icons 121~126, talent_icons 463~480 — 엔진은 ../another/icons8.py
python3 icons.py [확인.png] [write]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '../another'))
from icons8 import *
UI = os.path.join(HERE, '../../../core/src/main/assets/interfaces/')
P = lambda m, pts: (m, 'poly', pts)
poly = lambda m, *p: (m, 'poly', list(p))
ell = lambda m, a, b, c, d: (m, 'ell', [(a, b), (c, d)])
rect = lambda m, a, b, c, d: (m, 'rect', [(a, b), (c, d)])
line = lambda m, *p, w=1.2: (m, 'line', list(p), w)
PAL['fur'] = ((44, 24, 12), (142, 86, 44), (190, 124, 66), (232, 176, 112))
PAL['orange'] = ((66, 26, 6), (206, 96, 24), (244, 142, 44), (255, 204, 116))
PAL['night'] = ((10, 8, 28), (30, 22, 70), (46, 34, 104), (84, 66, 164))
def box(m, x, y, w, h): return rect(m, x + .06, y + .06, x + w - .14, y + h - .14)      # 칸에 딱 맞는 네모
def paw(m, x, y):
    """큰 발자국 12x12"""
    return [box(m, x, y + 3, 2, 3), box(m, x + 3, y, 2, 4), box(m, x + 7, y, 2, 4), box(m, x + 10, y + 3, 2, 3), box(m, x + 3, y + 6, 6, 3), box(m, x + 2, y + 8, 8, 3), box(m, x + 3, y + 11, 6, 1)]
def print_(m, x, y):
    """작은 발자국 7x6"""
    return [box(m, x, y + 1, 1, 2), box(m, x + 2, y, 1, 2), box(m, x + 4, y, 1, 2), box(m, x + 6, y + 1, 1, 2), box(m, x + 1, y + 3, 5, 2), box(m, x + 2, y + 5, 3, 1)]
def runner(m, x, y):
    """내달리는 짐승 9x6"""
    return [box(m, x + 1, y + 1, 6, 3), box(m, x + 6, y, 3, 2), box(m, x, y, 1, 2), box(m, x, y + 4, 2, 1), box(m, x + 2, y + 4, 1, 1), box(m, x + 6, y + 4, 1, 1), box(m, x + 7, y + 4, 2, 1)]
def wolf(m, cx=8, cy=8.6):
    """앞을 보는 짐승 머리"""
    return [poly(m, (cx - 6, cy - 7), (cx - 2.4, cy - 4), (cx + 2.4, cy - 4), (cx + 6, cy - 7), (cx + 5.8, cy + 0.6), (cx + 2.6, cy + 5.6), (cx - 2.6, cy + 5.6), (cx - 5.8, cy + 0.6)),
            ell('hot', cx - 3.8, cy - 1.8, cx - 1.6, cy + 0.2), ell('hot', cx + 1.6, cy - 1.8, cx + 3.8, cy + 0.2), poly('dark', (cx - 1.5, cy + 2.4), (cx + 1.5, cy + 2.4), (cx, cy + 4.6))]
book = [rect('night', 2, 2.4, 14, 14), rect('paper', 3.8, 11.8, 14, 13.2), P('volt', star(8, 7, 3.8, 1.5, 5))]
def scroll(seal='red'):
    return [rect('paper', 3.4, 2.4, 12.6, 13.6), rect('bread', 2, 1, 14, 3.2), rect('bread', 2, 12.8, 14, 15), line('dark', (5.2, 5.6), (10.8, 5.6), w=0.9), line('dark', (5.2, 7.8), (9.4, 7.8), w=0.9)] + ([ell(seal, 8.2, 8.2, 12.2, 12.2)] if seal else [])
gate = [ell('arc', 3.2, 0.6, 12.8, 15.4), ell('night', 5, 2.6, 11, 13.4), P('white', star(7.4, 6.2, 1.8, 0.6, 4)), P('white', star(9, 10, 1.4, 0.5, 4))]
crystal = lambda m, x, y, s: [poly(m, (x, y - 4 * s), (x + 2.4 * s, y - 1.4 * s), (x + 1.8 * s, y + 3 * s), (x, y + 4.4 * s), (x - 1.8 * s, y + 3 * s), (x - 2.4 * s, y - 1.4 * s))]
HERO = {
 121: [poly('fur', (0.8, 9.4), (3, 7.4), (10.4, 7.4), (12, 3.6), (15.4, 5.6), (15, 8), (12.6, 9), (12.4, 14.8), (10.6, 14.8), (10, 11.6), (5, 11.6), (4.4, 14.8), (2.6, 14.8), (2.4, 11)), ell('orange', 5, 0.6, 8.8, 4.2), poly('orange', (4.6, 4), (9.2, 4), (9, 8.2), (4.8, 8.2))],
 122: runner('orange', 1, 1) + runner('fur', 6, 5.0) + runner('orange', 2, 10),
 123: wolf('fur', 8, 8.4) + [line('red', (0.8, 4.6), (0.8, 0.8), (4.6, 0.8), w=1.4), line('red', (11.4, 0.8), (15.2, 0.8), (15.2, 4.6), w=1.4), line('red', (0.8, 11.4), (0.8, 15.2), (4.6, 15.2), w=1.4), line('red', (11.4, 15.2), (15.2, 15.2), (15.2, 11.4), w=1.4)],
 124: gate,
 125: scroll('violet') + [line('steel', (0.8, 9.4), (4, 9.4), w=1.5), line('steel', (12.6, 9.4), (15.4, 9.4), w=1.5)],
 126: [P('gold', star(8, 6.4, 7.2, 3.0, 5)), ell('hot', 6, 4.6, 10, 8.4), ell('arc', 1, 11.6, 15, 15.6), ell('night', 3.4, 12.6, 12.6, 14.6)],
}
TAL = {
 # 맹수 기승: 짓밟기 · 함께 물기 · 오랜 호흡
 463: paw('fur', 2, 1) + [box('earth', 1, 14, 4, 1), box('earth', 6, 14, 4, 1), box('earth', 11, 14, 4, 1)],
 464: [poly('red', (1, 5.6), (15, 5.6), (13, 10.8), (3, 10.8)), poly('white', (2, 3.4), (4.6, 3.4), (3.6, 8.6)), poly('white', (5.4, 3.4), (7.6, 3.4), (6.6, 7.2)), poly('white', (8.4, 3.4), (10.6, 3.4), (9.4, 7.2)), poly('white', (11.4, 3.4), (14, 3.4), (12.4, 8.6)), poly('white', (3.6, 12.8), (6, 12.8), (4.9, 8.6)), poly('white', (6.9, 12.8), (9.1, 12.8), (8, 9.2)), poly('white', (10, 12.8), (12.4, 12.8), (11.1, 8.6))],
 465: [poly('fur', (2.4, 6.4), (7, 3.6), (12.6, 4.4), (14.8, 8.8), (12.8, 12), (8, 10.4), (3.2, 12), (1.2, 9.4)), line('gold', (4.6, 11.4), (4.6, 14.6), w=1.4), line('gold', (11.6, 11.4), (11.6, 14.6), w=1.4), line('red', (3, 8.2), (13.4, 7.6), w=1.4)],
 # 짐승 떼의 질주: 넓은 초원 · 천둥 발굽 · 앞장서기
 466: print_('orange', 1, 1) + print_('fur', 8, 5) + print_('orange', 2, 9),
 467: [poly('iron', (3, 1.4), (6, 1.4), (5.6, 8), (8, 10.8), (10.4, 8), (10, 1.4), (13, 1.4), (13.6, 8.6), (11, 13.6), (8, 14.8), (5, 13.6), (2.4, 8.6)), poly('storm', (8.6, 0.8), (6, 6), (8, 6), (6.8, 10.4), (10.8, 4.6), (8.6, 4.6))],
 468: [line('wood', (3.5, 1), (3.5, 15), w=1.6), poly('orange', (4.2, 1.2), (14.6, 4.4), (4.2, 7.8))] + print_('fur', 8, 9),
 # 사냥 개시: 포위 · 목덜미 물기 · 사냥의 흥분
 469: [poly('fur', (0.8, 0.8), (6.4, 2), (2, 6.4)), poly('fur', (15.2, 0.8), (9.6, 2), (14, 6.4)), poly('fur', (0.8, 15.2), (6.4, 14), (2, 9.6)), poly('fur', (15.2, 15.2), (9.6, 14), (14, 9.6)), P('red', star(8, 8, 4.6, 1.9, 4)), ell('white', 7, 7, 9, 9)],
 470: [P('red', arc(8, 5, 6, 20, 160, 2.6)), poly('white', (3.6, 1), (6.6, 1), (5.4, 8.6)), poly('white', (9.4, 1), (12.4, 1), (10.6, 8.6)), poly('red', (8, 9.4), (10, 12.6), (8, 15.2), (6, 12.6))],
 471: wolf('orange', 8, 9.2) + [line('gold', (8, 0.6), (8, 3), w=1.4), line('gold', (3.4, 1), (4.6, 2.6), w=1.2), line('gold', (12.6, 1), (11.4, 2.6), w=1.2)],
 # 이차원의 문: 넓은 문 · 쏟아지는 군세 · 이차원의 인력
 472: [ell('arc', 4.6, 1.4, 11.4, 14.6), ell('night', 6.2, 3.2, 9.8, 12.8), poly('white', (0.6, 8), (3.6, 5.4), (3.6, 10.6)), poly('white', (15.4, 8), (12.4, 5.4), (12.4, 10.6))],
 473: [ell('arc', 0.8, 1, 7.8, 15), ell('night', 2.4, 3, 6.2, 13), ell('violet', 6.4, 5.4, 10, 9), ell('violet', 11, 2, 15, 6), ell('violet', 11, 9.6, 15.2, 13.8), ell('white', 12.2, 3, 13.4, 4.2), ell('white', 12.2, 10.6, 13.6, 12)],
 474: [ell('night', 5, 5, 11, 11), P('violet', arc(8, 8, 7.4, 180, 330, 2.6)), P('violet', arc(8, 8, 7.4, 0, 150, 2.6)), ell('white', 7.2, 7.2, 8.8, 8.8)],
 # 강제 계약: 강압적인 조건 · 연장 조항 · 이면 계약
 475: scroll('red') + [line('steel', (0.8, 4.4), (15.2, 12), w=1.7), line('steel', (15.2, 4.4), (0.8, 12), w=1.7)],
 476: scroll(None)[:3] + [ell('gold', 4.4, 4.2, 11.6, 11.6), ell('paper', 5.8, 5.6, 10.2, 10.2), line('dark', (8, 8), (8, 6), w=0.9), line('dark', (8, 8), (9.6, 8.6), w=0.9)],
 477: scroll(None)[:3] + crystal('volt', 6.4, 8.6, 1.05) + crystal('arc', 10.4, 9.8, 0.85),
 # 전설 현현: 길어진 현현 · 강림의 충격 · 불러 본 이름
 478: [P('gold', star(8, 5.4, 5.6, 2.3, 5)), poly('violet', (3.4, 9.6), (12.6, 9.6), (8.6, 12.4), (12.6, 15.4), (3.4, 15.4), (7.4, 12.4))],
 479: [P('gold', star(8, 9.4, 7.4, 3.0, 8)), ell('hot', 5.6, 7, 10.4, 11.8), rect('hot', 7, 0.4, 9, 7)],
 480: [rect('night', 1.6, 2, 14.4, 14.2), rect('paper', 3, 3.2, 13, 13), P('gold', star(5.4, 6, 2.1, 0.8, 5)), P('gold', star(5.4, 10.4, 2.1, 0.8, 5)), line('dark', (8.2, 6), (12, 6), w=0.9), line('dark', (8.2, 10.4), (11.2, 10.4), w=0.9)],
}
def main():
    H = {k: paint(v) for k, v in HERO.items()}; T = {k: paint(v) for k, v in TAL.items()}
    args = [a for a in sys.argv[1:] if a != 'write']
    if args:
        S_ = 6; im = Image.new('RGBA', (9 * 20 * S_, 3 * 20 * S_), (58, 56, 60, 255))
        for i, k in enumerate(sorted(H)): im.alpha_composite(H[k].resize((16 * S_, 16 * S_), 0), (i * 20 * S_ + 8, 8))
        for i, k in enumerate(sorted(T)): im.alpha_composite(T[k].resize((16 * S_, 16 * S_), 0), (i % 9 * 20 * S_ + 8, (i // 9 + 1) * 20 * S_ + 8))
        im.save(args[0])
    if 'write' not in sys.argv: return
    for f, d, cols in (('hero_icons.png', H, 8), ('talent_icons.png', T, 32)):
        im = Image.open(UI + f).convert('RGBA')
        for k, t in d.items():
            x, y = k % cols * 16, k // cols * 16
            im.paste((0, 0, 0, 0), (x, y, x + 16, y + 16)); im.alpha_composite(t, (x, y))
        im.save(UI + f)
main()
