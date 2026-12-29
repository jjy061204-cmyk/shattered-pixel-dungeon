# 도서관장의 전리품과 그것으로 만드는 막대 둘 (12-30, 사용자 요청) → items.png 64줄 3~7칸
#  3 축전의 주문책 · 4 도서관장의 흔적 · 5 책갈피 · 6 과충전의 마법 막대 · 7 뇌운의 마법 막대
#  원작 방식: 1배 굵기, 몸은 14x14칸 안, 둘레에 검정 40% 외곽선 한 겹, 재질마다 서너 단의 평평한 빛깔, 빛은 왼쪽 위
#  막대 둘은 relics/sculpt.py의 규칙대로 **바탕 막대의 색만** 쓰고 모양만 조형물로 (마탄: 갈색 나무·흰 띠·붉은 보석 / 번개: 흰 쇠·노란 띠)
#  python3 loot.py [write] [확인.png]
import os, sys
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'core/src/main/assets/sprites/items.png')
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
def g(rows, pal):
    on = {(x, y): hx(pal[ch]) for y, r in enumerate(rows) for x, ch in enumerate(r) if ch != '.'}; o = Image.new('RGBA', (16, 16))
    for x, y in on:
        for q in ((x + a, y + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            if 0 <= q[0] < 16 and 0 <= q[1] < 16 and q not in on: o.putpixel(q, (0, 0, 0, 102))
    for q, c in on.items(): o.putpixel(q, c + (255,))
    return o
MISSILE = dict(a='997838', b='886a2e', d='634b1c', W='ffffff', s='b8cccc', g='808080', R='ff0000', r='790000')
BOLT = dict(W='e6e6e6', s='b3b3b3', g='999999', Y='ffff58', y='dbc800', o='c7b500', p='998b00', q='807500')
def spellbook():
    # 축전의 주문책: 짙은 남빛 가죽에 황동 모서리, 표지에 갇힌 번개. 책배로 푸른 빛이 샘
    return g(['................',
              '..mnnnnnnnnk....',
              '..ncccccccckP...',
              '..nc.......kpP..'.replace('.......', 'ccccYcc'),
              '..nccccYYccckpP.'[:16],
              '..ncccYYcccckpP.',
              '..nccYYYYccckpP.',
              '..ncccccYYcckpP.',
              '..ncccccYccckpP.',
              '..nccccYcccckpP.',
              '..nccccccccckpP.',
              '..mnccccccckkpP.',
              '..kkkkkkkkkkppP.',
              '...ePPPPPPPPPe..',
              '................',
              '................'], dict(m='f0cc60', n='4a62b4', c='34468c', k='202c5c', Y='c8f8ff', P='e8dfc4', p='b4a688', e='f0cc60'))
def trace():
    # 도서관장의 흔적: 타다 만 금서의 쪽 한 장. 귀퉁이가 그을려 말리고, 그가 남긴 푸른 글자가 아직 식지 않음
    return g(['................',
              '...eePPPPP......',
              '..ePPPPPPPPe....',
              '..PPkkPkkPPPe...',
              '..PPPPPPPPPPP...',
              '..PkBBPkkkPPP...',
              '..PPBCBPPPPPb...',
              '..PkPBCBkkPbx...',
              '..PPPPBCPPPbx...',
              '..PkkPPBPkPPb...',
              '..bPPPPPPPPPPb..',
              '..xbPkkkPkkPPb..',
              '...xbPPPPPPPbx..',
              '....xxbbPbbxx...',
              '........x.......',
              '................'], dict(P='e6d8b0', e='f8f0d4', b='a87c4c', x='4a3424', k='8c7858', B='3c8cf0', C='a8f0ff'))
def bookmark():
    # 책갈피: 청록 비단 띠에 금실 테두리와 작은 별 무늬, 위에는 붉은 술
    return g(['................',
              '.........RR.....',
              '........R..R....',
              '........r.RR....',
              '.....GGGoG.rR...',
              '.....GTTTG..rR..',
              '.....GTYTo..RrR.',
              '.....GTTTo..R.r.',
              '.....GtYto......',
              '.....GYYYo......',
              '.....GtYto......',
              '.....Gttto......',
              '.....Gtdto......',
              '.....Gdodo......',
              '.....oo.oo......',
              '................'], dict(G='f4d470', o='b88830', T='3cb0a4', t='2a8a88', d='1c6068', Y='fff4c0', R='e84848', r='a02434'))
def overcharge():
    # 과충전: 자루 끝과 마주 뜬 판, 두 판 사이의 붉은 보석에 힘이 고임 (축전기 꼴). 판 끝에는 흰 띠
    return g(['................',
              '..........W.....',
              '..........sa....',
              '...........ba...',
              '......W..RR.ba..',
              '......sa.RRr.ba.',
              '.......bR.rr..Wg',
              '.......dba.....g'[:16],
              '.......abda.....',
              '......ab.dbW....',
              '.....abd..sg....',
              '....Wsg.........',
              '...abd..........',
              '..abd...........',
              '.Wsg............',
              '.bd.............'], MISSILE)
def thunder():
    # 뇌운: 흰 쇠자루 끝에서 노란 번개 두 줄기가 꺾여 솟아, 흰 구름 같은 쇳덩이를 움켜쥠
    return g(['................',
              '.......YY.......',
              '........Yy......',
              '.......Yy..WW...',
              '......Yy..WWss..',
              '......yo.WWssg..',
              '.......yo.sgg.Yy',
              '........yo...Yyo',
              '.......Wsoo.yo..',
              '......Wsg.yyop..',
              '.....Yoq...pp...',
              '....Wsg.........',
              '...Wsg..........',
              '..Yoq...........',
              '.Wsg............',
              '.sg.............'], BOLT)
ALL = [spellbook, trace, bookmark, overcharge, thunder]
if __name__ == '__main__':
    ims = [f() for f in ALL]
    for a in sys.argv[1:]:
        if a.endswith('.png'):
            W = Image.new('RGBA', (18 * len(ims) + 2, 18), (70, 66, 72, 255)); [W.alpha_composite(im, (1 + 18 * k, 1)) for k, im in enumerate(ims)]; W.resize((W.width * 14, W.height * 14), 0).save(a)
    if 'write' in sys.argv:
        S = Image.open(A).convert('RGBA')
        for k, im in enumerate(ims): S.paste(im, ((2 + k) * 16, 63 * 16))
        S.save(A)
    for f, im in zip(ALL, ims): print(f.__name__, im.getbbox())
