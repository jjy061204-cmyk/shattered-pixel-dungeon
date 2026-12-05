import sys
sys.path.insert(0, '/home/claude/work/cv16')
from PIL import Image, ImageDraw, ImageFont
from compose import Sheet
from minirender import render, FRONT, SIDE
import mock16
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
E = A + 'environment/'
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n): return ImageFont.truetype(FONT, n, index=1)
BG = (30, 28, 34, 255); W_ = (235, 235, 240, 255); HI = (150, 200, 255, 255); RED = (255, 70, 70, 255); MAG = (255, 0, 255, 255); DIM = (170, 170, 180, 255)
def on(im, col=MAG):
    b = Image.new('RGBA', im.size, col); b.alpha_composite(im); return b
def big(im, k): return im.resize((im.width * k, im.height * k), Image.NEAREST)
def obj(sh, lo, up):
    ts = sh.ts; im = Image.new('RGBA', (ts, 2 * ts)); im.alpha_composite(sh.t(up), (0, 0)); im.alpha_composite(sh.t(lo), (0, ts)); return im

class Page:
    def __init__(s, w, title):
        s.im = Image.new('RGBA', (w, 6000), BG); s.d = ImageDraw.Draw(s.im); s.w = w; s.y = 16
        s.d.text((24, s.y), title, font=font(30), fill=W_); s.y += 50
    def head(s, t, sub=None):
        s.y += 10
        s.d.text((24, s.y), t, font=font(23), fill=HI); s.y += 34
        if sub: s.d.text((24, s.y), sub, font=font(16), fill=DIM); s.y += 26
    def row(s, items, gap=26, lab=15):
        """items: (image, label, red)"""
        x = 24; h = 0; rowy = s.y
        for (im, label, red) in items:
            lw = int(s.d.textlength(label, font=font(lab)))
            cw = max(im.width, lw)
            if x + cw > s.w - 20:
                s.y = rowy + h + 8; rowy = s.y; x = 24; h = 0
            s.im.alpha_composite(im, (x, rowy))
            if red: s.d.rectangle([x - 4, rowy - 4, x + im.width + 3, rowy + im.height + 3], outline=RED, width=4)
            s.d.text((x, rowy + im.height + 6), label, font=font(lab), fill=RED if red else W_)
            h = max(h, im.height + 30)
            x += cw + gap
        s.y = rowy + h + 8
    def done(s, path):
        out = s.im.crop((0, 0, s.w, s.y + 10)); out.save(path); print(path, out.size)

# ───────────────────────── 그림 1: 놀 제국 ─────────────────────────
ge = Sheet(E + 'tiles_gnoll_empire.png', 16); cav = Sheet(E + 'tiles_caves.png', 16)
props = Image.open(A + 'sprites/gnoll_empire_props.png').convert('RGBA')
arena = Image.open(E + 'custom_tiles/gnoll_arena.png').convert('RGBA')
exec(open('ge_scene.py').read().split('if __name__')[0].replace("A='","_A='"))
p = Page(1900, '그림 1 · 놀 제국 (지금 게임 그림)   빨간 테두리 = 꼭 다시 그릴 것, 나머지도 다듬어도 됨')
p.head('A. 지금 화면 (3배 · 한 칸 48픽셀)', '왼쪽: 놀 제국 지금 모습 / 오른쪽: 같은 방을 원작 광산 타일로 그린 것 (그림체 기준)')
p.row([(big(render(ge, GE), 3), 'A1 놀 제국 (지금)', False), (big(render(cav, GE), 3), 'A2 같은 방, 원작 광산 타일', False)], gap=40)
S = 5
p.head('B. 바닥 · 벽 타일 (16×16 · 한 픽셀 = 5×5)')
p.row([(big(on(ge.t(i)), S), l, r) for i, l, r in [
    (0, 'B1 기본 바닥', False), (6, 'B2 바닥 변형', False), (12, 'B3 드문 바닥', False), (1, 'B4 자갈', False), (2, 'B5 짓밟힌 짚', False),
    (4, 'B6 나무 발판', False), (80, 'B7 바위벽', False), (96, 'B8 바위벽 변형', False), (84, 'B9 부족 깃발 벽', False),
    (92, 'B10 책장 벽', True), (16, 'B11 입구', False), (17, 'B12 출구', False)]])
p.head('C. 땅 위 사물 (16×32 · 아래 16픽셀은 선 칸, 위 16픽셀은 윗칸에 겹침 · 자주색 = 투명)')
p.row([(big(on(obj(ge, lo, up)), S), l, r) for lo, up, l, r in [
    (132, 244, 'C1 천막', False), (133, 245, 'C2 천막 2', False), (134, 246, 'C3 천막 3', False), (128, 240, 'C4 놀 토템', False),
    (129, 241, 'C5 모닥불', False), (130, 242, 'C6 고철 더미', True), (131, 243, 'C7 고철 더미 2', True),
    (121, 233, 'C8 나무 방책', False), (122, 234, 'C9 덤불', False), (125, 237, 'C10 덤불 2', False)]])
def pc(cx, cy, n=1): return props.crop((cx * 16, cy * 16, cx * 16 + 16 * n, cy * 16 + 16))
p.head('D. 움직이는 소품 (16×16 프레임 · 한 픽셀 = 5×5)', '여러 칸 = 움직임 프레임 (왼쪽부터 차례로)')
p.row([(big(on(pc(0, 0, 4)), S), 'D1 경보 북 (4프레임: 가만히·울림)', False), (big(on(pc(4, 0, 2)), S), 'D2 부서진 북', False),
       (big(on(pc(0, 1, 2)), S), 'D3 포로 우리 (2프레임)', False), (big(on(pc(2, 1, 3)), S), 'D4 부서진 우리', False)])
p.row([(big(on(pc(0, 2, 2)), S), 'D5 고철 바리케이드 (2프레임)', False), (big(on(pc(2, 2, 3)), S), 'D6 부서진 바리케이드', False),
       (big(on(pc(0, 3, 4)), S), 'D7 전투 깃발 (4프레임: 펄럭임)', False), (big(on(pc(4, 3, 3)), S), 'D8 쓰러지는 깃발', False)])
def ar(x, y, w, h): return arena.crop((x, y, x + w, y + h))
K = 4
p.head('E. 보스 투기장 구조물 (gnoll_arena · 한 칸 16픽셀 · 한 픽셀 = 4×4)', '여러 칸을 덮는 큰 그림. 크기(칸 수)는 바꾸지 말 것')
p.row([(big(on(ar(0, 0, 112, 64)), K), 'E1 대족장 왕좌 (7×4칸)', True), (big(on(ar(112, 0, 112, 64)), K), 'E2 부서진 왕좌', True)])
p.row([(big(on(ar(0, 64, 112, 16)), K), 'E3 왕좌 뒤 윗부분 (7×1칸)', False), (big(on(ar(112, 64, 112, 16)), K), 'E4 부서진 뒤 윗부분', False)])
p.row([(big(on(ar(0, 160, 80, 64)), K), 'E5 내려가는 곳: 놀 해골 계단 + 문턱 (5×4칸)', True),
       (big(on(ar(16, 92, 80, 64)), K), 'E6 바닥의 소환진', True)])
p.row([(big(on(ar(144, 80, 80, 40)), K), 'E7 입구 해골 아치', True), (big(on(ar(112, 80, 32, 48)), K), 'E8 해골 기둥', False),
       (big(on(ar(112, 128, 112, 16)), K), 'E9 작은 소품 (뼈·창·핏자국·방패·해골·발톱 자국)', False)])
p.head('F. 원작 그림체 기준 (녹픽던 광산 원본 · 한 픽셀 = 5×5)', '이 정도의 색 수, 외곽선, 명암 단계, 도트 밀도를 맞출 것')
p.row([(big(on(cav.t(i)), S), l, False) for i, l in [(0, 'F1 원작 바닥'), (6, 'F2 바닥 변형'), (1, 'F3 자갈'), (80, 'F4 원작 벽'), (84, 'F5 광맥 벽'), (92, 'F6 책장'), (112, 'F7 문')]] +
      [(big(on(obj(cav, lo, up)), S), l, False) for lo, up, l in [(128, 240, 'F8 석상'), (122, 234, 'F9 긴 풀'), (121, 233, 'F10 방책')]])
mobs = []
for f, w_, h_, l in [('gnoll.png', 12, 15, 'F11 놀'), ('brute.png', 12, 16, 'F12 놀 병정'), ('shaman.png', 12, 15, 'F13 놀 주술사'), ('gnoll_guard.png', 12, 16, 'F14 놀 경비병')]:
    try:
        sp = Image.open('/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/' + f).convert('RGBA').crop((0, 0, w_, h_)); mobs.append((big(on(sp), S), l, False))
    except Exception as e: print(e)
p.row(mobs)
p.done('그림1_놀제국.png')

# ───────────────────────── 그림 2: 수정 광맥 + 흡혈귀의 성 문 ─────────────────────────
cv = Sheet(E + 'tiles_crystal_vein.png', 16); cq = Sheet(E + 'tiles_caves_crystal.png', 16)
vc = Sheet(E + 'tiles_vampire_castle.png', 24); city = Sheet(E + 'tiles_city.png', 16)
q = Page(1900, '그림 2 · 수정 광맥 구조물 + 버려진 탐사 장비(새로) + 흡혈귀의 성 문')
ROOM = [
    "##############################",
    "###DD###B####D###DD####D###D##",
    "##,.,..TTT..,##.,_.,.D#.,,...#",
    "#D,<....Tt...##..___..s...>.,#",
    "#D,.~~~.....,,R',.._.....,..,D",
    "##.~~~~~..\"\"\"..##.......#..,D#",
    "###..~~..\"\"\"\"..##+####'###+###",
    "####....S.\"\"..RRRR..T...X...D#",
    "#D,..P...W..,.,,,,.,TT.......##",
    "##..X....,...w.##...t...  ...#",
    "####+####D####+####L###c#..###",
    "##############################",
]
room = mock16.render(ROOM, E + 'tiles_crystal_vein.png', E + 'water2.png', 1, TS=16, carpet=False, water_k=1, seed=3)
q.head('A. 수정 광맥 지금 화면 (3배 · 한 칸 48픽셀)', '수정 기둥·덤불·석상이 방 안에 따로 놓여 이질적. 광산 바닥·벽과 자연스럽게 섞이지 않음')
q.row([(big(room, 3), 'A1 수정 광맥 방 예시 (지금)', False)])
q.head('B. 수정 광맥 지금 구조물 (16×32 사물 · 한 픽셀 = 5×5 · 자주색 = 투명)')
q.row([(big(on(obj(cv, lo, up)), S), l, r) for lo, up, l, r in [
    (132, 244, 'B1 푸른 수정 기둥', True), (134, 245, 'B2 초록 수정 기둥', True), (136, 246, 'B3 붉은 수정 기둥', True),
    (122, 234, 'B4 수정 덤불', True), (125, 237, 'B5 수정 덤불 2', False), (123, 235, 'B6 부서진 덤불', False),
    (128, 240, 'B7 석상', False), (129, 241, 'B8 수정 석상', True), (121, 233, 'B9 방책', False)]])
q.row([(big(on(cv.t(i)), S), l, False) for i, l in [(84, 'B10 수정맥 벽'), (100, 'B11 수정맥 벽 2'), (104, 'B12 이음 벽(왼)'), (105, 'B13 이음 벽(오)'), (80, 'B14 바위벽'), (0, 'B15 바닥'), (1, 'B16 돋아난 수정')]])
cqi = Image.open(E + 'custom_tiles/caves_quest.png').convert('RGBA')
q.head('C. 원작 참고 (녹픽던 원본 · 한 픽셀 = 5×5)', 'C1~C3: 원작 수정 채굴 퀘스트의 수정 / C4~C7: 원작 대장장이 광산의 기계·광차 그림체 → 탐사 장비는 이 느낌으로')
q.row([(big(on(obj(cq, lo, up)), S), l, False) for lo, up, l in [(132, 244, 'C1 원작 푸른 수정'), (134, 245, 'C2 원작 초록 수정'), (136, 246, 'C3 원작 붉은 수정')]] +
      [(big(on(cqi.crop((0, 0, 16, 16))), S), 'C4 원작 사다리 구멍', False), (big(on(cqi.crop((48, 16, 64, 32))), S), 'C5 원작 화로', False),
       (big(on(cqi.crop((0, 64, 48, 80))), S), 'C6 원작 광석 실은 수레·틀', False), (big(on(cqi.crop((0, 80, 32, 96))), S), 'C7 원작 기계 상자', False),
       (big(on(cqi.crop((0, 32, 48, 48))), S), 'C8 원작 철판 바닥', False)])
q.head('D. 버려진 탐사 장비 — 새로 그릴 칸 (지금은 비어 있음)', '드워프가 수정을 캐다 버리고 떠난 장비. 16×32(위 16픽셀은 윗칸에 겹침) 또는 16×16 바닥 그림')
slots = [('D1 광석 실은 광차', 32), ('D2 엎어진 빈 광차', 32), ('D3 광차 레일 (가로)', 16), ('D4 광차 레일 (세로)', 16), ('D5 레일 모서리', 16),
         ('D6 부러진 곡괭이 더미', 32), ('D7 꺼진 광산 랜턴', 32), ('D8 측량 삼각대', 32), ('D9 보급 상자', 32), ('D10 밧줄 더미', 16),
         ('D11 나무 갱목(버팀목)', 32), ('D12 버려진 야영 흔적', 32)]
items = []
for l, hgt in slots:
    box = Image.new('RGBA', (16 * S, hgt * S), (55, 52, 62, 255)); dd = ImageDraw.Draw(box)
    for k in range(0, box.width, 10): dd.line([(k, 0), (k + 4, 0)], fill=(200, 200, 210, 255)); dd.line([(k, box.height - 1), (k + 4, box.height - 1)], fill=(200, 200, 210, 255))
    for k in range(0, box.height, 10): dd.line([(0, k), (0, k + 4)], fill=(200, 200, 210, 255)); dd.line([(box.width - 1, k), (box.width - 1, k + 4)], fill=(200, 200, 210, 255))
    if hgt == 32: dd.line([(0, 16 * S), (box.width, 16 * S)], fill=(120, 120, 130, 255))
    items.append((box, l, False))
q.row(items)
D3 = 2
q.head('E. 흡혈귀의 성 문 (지금 · 24픽셀 타일 · 한 픽셀 = 2×2)', '같은 문인데 열고 닫을 때 문틀(돌 아치·기둥·윗부분) 모양이 바뀌어 어색함. 문짝만 바뀌고 문틀은 그대로여야 함')
q.row([(big(render(vc, FRONT(d)), D3), l, False) for d, l in [('+', 'E1 앞문 닫힘'), ("'", 'E2 앞문 열림'), ('L', 'E3 앞문 잠김')]] +
      [(big(render(vc, SIDE(d)), D3), l, True) for d, l in [('+', 'E4 옆문 닫힘'), ("'", 'E5 옆문 열림'), ('L', 'E6 옆문 잠김')]], gap=30)
q.row([(big(on(vc.t(i)), 4), l, False) for i, l in [(112, 'E7 앞문'), (113, 'E8 열린 앞문'), (114, 'E9 잠긴 앞문'), (224, 'E10 앞문 위'), (225, 'E11 열린 앞문 위'),
       (116, 'E12 옆문 칸'), (88, 'E13 옆문 위 벽'), (227, 'E14 옆문 문짝 위'), (228, 'E15 잠긴 옆문 위'), (215, 'E16 옆문 덮개(닫힘)'), (211, 'E17 옆문 덮개(열림)'), (219, 'E18 옆문 덮개(잠김)')]], gap=18, lab=14)
q.head('F. 원작 참고: 녹픽던 도시 타일의 같은 문 (16픽셀 · 한 픽셀 = 3×3)', '원작은 열고 닫아도 문틀이 그대로이고 문짝만 바뀜')
q.row([(big(render(city, FRONT(d)), 3), l, False) for d, l in [('+', 'F1 원작 앞문 닫힘'), ("'", 'F2 열림')]] +
      [(big(render(city, SIDE(d)), 3), l, False) for d, l in [('+', 'F3 원작 옆문 닫힘'), ("'", 'F4 열림')]], gap=30)
q.done('그림2_수정광맥_성문.png')
