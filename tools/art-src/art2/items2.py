# 현대 세계 물품 도트 (3차: 재질별 4~5단계 자동 명암 + 색조 이동 + 색 외곽선)
from px import M, render, preview, count_colors

I = {}
WHITE = (240, 238, 230)

# ===================== 음식 =====================
I['pudding'] = render("""
.....kkkk.....
...kkCCCCkk...
..kCCCCCCCCk..
..kCCCCCCCCk..
..kCdCCCdCCk..
.kYdYYYYdYYYk.
.kYYYYYYYYYYk.
.kYYYYYYYYYYk.
kYYYYYYYYYYYYk
kYYYYYYYYYYYYk
kkkkkkkkkkkkkk
kPPPPPPPPPPPPk
.kkkkkkkkkkkk.
""", {'C': M((150, 78, 30), 'sphere', gloss=True, light=(0.3, 0.2)),
      'd': ('C', 2),
      'Y': M((252, 214, 120), 'cyl', gloss=True),
      'P': M((226, 232, 242), 'hcyl', gloss=True)})

I['bananamilk'] = render("""
....kkkkkk....
....kFFhFk....
...kkLLLLkk...
...kYYYYYYk...
..kYhYYYYYYk..
.kYhYYYYYYYYk.
kYYbbbbbbbbYYk
kYYbwwbwwbbYYk
kYYbbbbbbbbYYk
kYhYYYYYYYYYYk
kYYYYYYYYYYYYk
kYYYYYYYYYYYYk
.kYYYYYYYYYYk.
..kkkkkkkkkk..
""", {'F': M((222, 226, 236), 'hcyl', gloss=True), 'h': ('Y', 5),
      'L': M((250, 200, 60), 'hcyl'),
      'Y': M((255, 226, 120), 'cyl', gloss=True),
      'b': M((150, 92, 40), 'even'),
      'w': ('Y', 5)})

I['butter'] = render("""
.....kkkkkkkkk.
....kTTTTTTTTk.
...kTTTTTTTTkS.
..kTTTTTTTTkSSk
.kkkkkkkkkkSSSk
.kFFFFFFFFFkSSk
.kFFFFFFFFFkSk.
kWkkkkkkkkkkkWk
kWWWWWWWWWWWWWk
.kkkkkkkkkkkkk.
""", {'T': M((255, 236, 150), 'top', gloss=True),
      'F': M((250, 214, 100), 'flat'),
      'S': M((222, 176, 66), 'side'),
      'W': M((214, 224, 240), 'hcyl', gloss=True)})

# ===================== 차원 카드 =====================
def card(main, stripe):
    return render("""
.kkkkkkkkkkkkk.
kBBBBBBBBBBBBBk
kBGGBBBBBHHHHBk
kBGgBBBBHHHHHBk
kBBBBBBBBBBBBBk
kSSSSSSSSSSSSSk
kBBBBBBBBBBBBBk
kBtttttBBBBBBBk
.kkkkkkkkkkkkk.
""", {'B': M(main, 'flat', gloss=True),
      'G': M((236, 196, 90), 'flat', gloss=True), 'g': ('G', 1),
      'H': M((200, 236, 255), 'flat', gloss=True),
      'S': M(stripe, 'even'),
      't': ('B', 5)})
I['ticket'] = card((70, 120, 220), (40, 54, 110))
I['ticket_return'] = card((236, 140, 50), (120, 60, 30))

# ===================== 편의점 =====================
I['kimbap'] = render("""
.......kk.......
......kRRk......
.....kRRRRk.....
....kRRsRRRk....
....kRRRRRsk....
...kRsRRRRRRk...
...kRRRRsRRsk...
..kRRsRRRRRRRk..
..kNNNNNLLNNNk..
.kNnNNNLwwLNnNk.
.kNNNnNLLLNNNNk.
kNNnNNNNNNNnNNNk
kkkkkkkkkkkkkkkk
""", {'R': M((246, 242, 232), 'sphere', gloss=True, light=(0.35, 0.15)),
      's': ('R', 2),
      'N': M((50, 80, 60), 'flat'),
      'n': ('N', 4),
      'L': M((228, 64, 50), 'flat'),
      'w': ('R', 5)})

I['ramen'] = render("""
...s...s......
..s...s...s...
...s..s..s....
.kkkkkkkkkkkk.
kLLLLLLLLLLLLk
kkkkkkkkkkkkkk
.kWWWWWWWWWWk.
.kRRRRRRRRRRk.
.kRyyRRyyRRRk.
.kRRRRRRRRRRk.
.kWWWWWWWWWWk.
..kWWWWWWWWk..
..kWWWWWWWWk..
...kkkkkkkk...
""", {'L': M((246, 240, 226), 'hcyl', gloss=True),
      'W': M((250, 248, 242), 'cyl', gloss=True),
      'R': M((214, 52, 44), 'cyl'),
      'y': M((255, 214, 80), 'even')},
    fixed={'s': (206, 214, 228)})

I['chocobar'] = render("""
.kkkk.kkkkkkkkk.
kBBBBkRRRRRRRRRk
kBbBBRRRRYYYRRRk
kBBbBRRRYyyyYRRk
kBbBBRRRRYYYRRRk
kBBBBRRRRRRRRRRk
.kkkk.kkkkkkkkk.
""", {'B': M((120, 74, 42), 'hcyl'),
      'b': ('B', 1),
      'R': M((204, 44, 54), 'hcyl', gloss=True),
      'Y': M((250, 214, 110), 'even'), 'y': ('Y', 5)})

I['water'] = render("""
....kkkk....
....kBBk....
....kBBk....
....kkkk....
...kWWWWk...
..kWWWWWWk..
.kWWWWWWWWk.
.kLLLLLLLLk.
.kLbbbbbbLk.
.kLLLLLLLLk.
.kWWWWWWWWk.
.kAAAAAAAAk.
.kAAAAAAAAk.
.kAAAAAAAAk.
..kkkkkkkk..
""", {'B': M((50, 120, 220), 'cyl', gloss=True),
      'W': M((216, 238, 250), 'cyl', gloss=True),
      'A': M((150, 204, 236), 'cyl', gloss=True),
      'L': M((250, 252, 255), 'cyl'),
      'b': M((50, 120, 220), 'even')})

I['iondrink'] = render("""
....kkkk....
....kWWk....
....kkkk....
...kBBBBk...
..kBBBBBBk..
.kBBBBBBBBk.
.kLLLLLLLLk.
.kLwwlwwlLk.
.kLLLLLLLLk.
.kBBBBBBBBk.
.kBBBBBBBBk.
.kBBBBBBBBk.
.kBBBBBBBBk.
..kkkkkkkk..
""", {'W': M((236, 240, 248), 'cyl', gloss=True),
      'B': M((64, 146, 230), 'cyl', gloss=True),
      'L': M((248, 250, 255), 'cyl'),
      'w': M((40, 100, 200), 'even'), 'l': ('B', 4)})

# ===================== 카페 =====================
I['latte'] = render("""
...s..s.........
....s..s........
.kkkkkkkkkkkk...
kCCCCWWCCCCCk...
kCCCWWWWCCCCkkk.
kCCWWCCWWCCCkHHk
kkkkkkkkkkkkk.Hk
kWWWWWWWWWWWk.Hk
kWWWWWWWWWWWkHHk
.kWWWWWWWWWk.kk.
..kWWWWWWWk.....
kkkkkkkkkkkkkk..
kPPPPPPPPPPPPk..
.kkkkkkkkkkkk...
""", {'C': M((196, 146, 92), 'flat'),
      'W': M((248, 246, 238), 'cyl', gloss=True),
      'H': M((236, 232, 222), 'even'),
      'P': M((230, 226, 220), 'hcyl', gloss=True)},
    fixed={'s': (216, 214, 222)})

I['croissant'] = render("""
.......kkkkk....
.....kkYYYYYkk..
....kYYOYYYOYYk.
...kYYOYYYYOYYYk
..kYYOYYYYYYOYYk
.kYYOYYkkkkkOYYk
kYYOYYk.....kOYk
kYOYkk.......kOk
kOkk..........kk
.k..............
""", {'Y': M((240, 180, 84), 'sphere', gloss=True, light=(0.4, 0.2)),
      'O': M((196, 116, 44), 'even')})

I['macaron'] = render("""
...kkkkkkkkk...
..kPPPPPPPPPk..
.kPPPPPPPPPPPk.
.kPPPPPPPPPPPk.
.kcCcCcCcCcCck.
.kPPPPPPPPPPPk.
..kkkkkkkkkkk..
..kGGGGGGGGGk..
.kGGGGGGGGGGGk.
.kcCcCcCcCcCck.
.kGGGGGGGGGGGk.
..kkkkkkkkkkk..
""", {'P': M((250, 160, 190), 'hcyl', gloss=True),
      'G': M((168, 222, 150), 'hcyl', gloss=True),
      'c': M((255, 248, 236), 'even'), 'C': ('c', 2)})

I['bubbletea'] = render("""
.......kk......
......kSk......
....kkkSkkkk...
...kLLLSLLLLk..
..kkkkkSSkkkkk.
..kTTTTTSTTTTk.
..kTTTTTSTTTTk.
..kTTTTSTTTTTk.
...kTTTSTTTTk..
...kTTSTTTTTk..
...kTSpTpTpTk..
...kpTpTpTpTk..
....kpppppppk..
....kkkkkkkkk..
""", {'S': M((240, 110, 150), 'even'),
      'L': M((246, 246, 252), 'hcyl', gloss=True),
      'T': M((214, 176, 140), 'cyl', gloss=True),
      'p': M((70, 44, 36), 'sphere', gloss=True)})

# ===================== 약국 =====================
I['bandage'] = render("""
..kkkkkkkkkkkk..
.kBBBBBBBBBBBBk.
kBBdBBkWWWkBBdBk
kBBBBBkWWWkBBBBk
kBBdBBkWWWkBBdBk
.kBBBBBBBBBBBBk.
..kkkkkkkkkkkk..
""", {'B': M((240, 196, 156), 'hcyl'), 'd': ('B', 1),
      'W': M((252, 250, 246), 'flat', gloss=True)})

I['painkiller'] = render("""
.kkkkkkkkkkkkkk.
kSSSSSSSSSSSSSSk
kSoOSSoOSSoOSSSk
kSOOSSOOSSOOSSSk
kSSSSSSSSSSSSSSk
kSoOSSoOSSoOSSSk
kSOOSSOOSSOOSSSk
kSSSSSSSSSSSSSSk
kRRRRRRRRRRRRRRk
.kkkkkkkkkkkkkk.
""", {'S': M((196, 204, 214), 'flat', gloss=True),
      'o': M((250, 250, 252), 'sphere', gloss=True), 'O': ('o', 3),
      'R': M((230, 80, 70), 'even')})

I['antidote'] = render("""
...kkkk...
...kCCk...
..kkkkkk..
..kGGGGk..
.kBBBBBBk.
kBBBBBBBBk
kBLLLLLLBk
kBLLrLLLBk
kBLrrrLLBk
kBLLrLLLBk
kBLLLLLLBk
kBBBBBBBBk
kBBBBBBBBk
.kkkkkkkk.
""", {'C': M((240, 240, 236), 'cyl', gloss=True),
      'G': M((200, 200, 196), 'cyl'),
      'B': M((150, 82, 36), 'cyl', gloss=True),
      'L': M((252, 250, 244), 'flat'),
      'r': M((60, 170, 100), 'even')})

I['painpatch'] = render("""
.kkkkkkkkkkkkk.
kPPPPPPPPPPPPPk
kPPkkkkkkkkPPPk
kPPkGGGGGGkPPPk
kPPkGGGGGGkPPPk
kPPkkkkkkkkPPPk
kPPPPPPPPPPPPPk
.kkkkkkkkkkkkk.
""", {'P': M((236, 222, 214), 'flat', gloss=True),
      'G': M((120, 200, 190), 'flat', gloss=True)})

I['eyedrops'] = render("""
...kk...
...kWk..
..kWWk..
..kWWk..
.kkkkkk.
.kCCCCk.
kBBBBBBk
kBLLLLBk
kBLbbLBk
kBLLLLBk
kBBBBBBk
kBBBBBBk
.kkkkkk.
""", {'W': M((246, 248, 252), 'cyl', gloss=True),
      'C': M((80, 140, 230), 'cyl', gloss=True),
      'B': M((200, 228, 246), 'cyl', gloss=True),
      'L': M((252, 252, 255), 'flat'),
      'b': M((80, 140, 230), 'even')})

# ===================== 서점 =====================
I['citymap'] = render("""
.kkkkkkkkkkkkk.
kGGGGkBBBBkYYYk
kGrGGkBBrBkYrYk
krrrrkrrrrkrrrk
kGGrGkBBrBkYYYk
kGGrGkBBrBkYPYk
kGGrGkBBrBkYYYk
kGGGGkBBBBkYYYk
.kkkkkkkkkkkkk.
""", {'G': M((150, 210, 140), 'flat'), 'B': M((150, 200, 240), 'flat'),
      'Y': M((250, 236, 170), 'flat'), 'r': M((250, 250, 246), 'even'),
      'P': M((230, 60, 60), 'even')})

I['encyclopedia'] = render("""
..kkkkkkkkkkk.
.kRRRRRRRRRRk.
kRRRRRRRRRRRkk
kRRGGGGGGGRRkP
kRRGRRRRRGRRkP
kRRGGGGGGGRRkP
kRRRRRRRRRRRkP
kRRRRGGGRRRRkP
kRRRRRRRRRRRkP
kRRRRRRRRRRRkP
kRRRRRRRRRRRkk
kkkkkkkkkkkkkP
.kPPPPPPPPPPPk
..kkkkkkkkkkk.
""", {'R': M((176, 44, 50), 'flat', gloss=True),
      'G': M((236, 196, 90), 'even'),
      'P': M((248, 240, 220), 'side')})

I['workbook'] = render("""
.kkkkkkkkkkk....
kssssssssssskk..
kYYYYYYYYYYYk.k.
kYbbbbbbbYYYk.kk
kYYYYYYYYYYYkkPk
kYWWWWWWWWYYkPk.
kYWlllllWWYYPk..
kYWWWWWWWWYkk...
kYYYYYYYYYYYk...
kYYYYYYYYYYYk...
.kkkkkkkkkkk....
""", {'s': M((170, 176, 188), 'even', gloss=True),
      'Y': M((250, 214, 70), 'flat', gloss=True),
      'b': M((60, 100, 180), 'even'),
      'W': M((252, 250, 244), 'flat'), 'l': ('W', 1),
      'P': M((236, 96, 60), 'even')})

I['comic'] = render("""
.kkkkkkkkkkkk.
kWWWWWWWWWWWWk
kWRRRRRRRWWWWk
kWRRRYYRRWbbWk
kWRRYYYYRWbbWk
kWRRRYYRRWWWWk
kWRRRRRRRWWWWk
kWBBBBBBBBBBWk
kWBBlBBBlBBBWk
kWBBBBBBBBBBWk
kWWWWWWWWWWWWk
.kkkkkkkkkkkk.
""", {'W': M((250, 248, 240), 'flat', gloss=True),
      'R': M((236, 80, 70), 'flat', gloss=True),
      'Y': M((255, 220, 80), 'sphere', gloss=True),
      'b': M((40, 40, 50), 'even'),
      'B': M((80, 150, 230), 'flat'), 'l': ('W', 4)})

# ===================== 철물점 =====================
I['flashlight'] = render("""
.kkkkkkkkkk.....
kBBBBBBBBBBkkk..
kBBRRBBBBBBkMMk.
kBBRRBBBBBBkMMLL
kBBBBBBBBBBkMMLL
kBBBBBBBBBBkMMk.
.kkkkkkkkkkkkk..
""", {'B': M((60, 64, 76), 'hcyl', gloss=True),
      'R': M((230, 60, 50), 'even'),
      'M': M((190, 196, 206), 'hcyl', gloss=True),
      'L': M((255, 240, 150), 'even', gloss=True, hi=5, lo=4)})

I['ducttape'] = render("""
...kkkkkkk...
.kkSSSSSSSkk.
kSSSkkkkkSSSk
kSSk.....kSSk
kSSk.....kSSk
kSSSkkkkkSSSk
.kkSSSSSSSkk.
kSSSSSSSSSSSk
.kkkkkkkkkkk.
""", {'S': M((176, 182, 192), 'hcyl', gloss=True)})

I['extinguisher'] = render("""
....kkkk.....
...kBBBBkkkk.
..kkkHHkkHHHk
...kkRRkk..k.
..kRRRRRRk.k.
.kRRRRRRRRk..
.kRRRRRRRRk..
.kRLLLLLLRk..
.kRLwwwwLRk..
.kRLLLLLLRk..
.kRRRRRRRRk..
.kRRRRRRRRk..
.kRRRRRRRRk..
..kkkkkkkk...
""", {'B': M((50, 50, 58), 'hcyl'),
      'H': M((60, 60, 70), 'even'),
      'R': M((220, 40, 44), 'cyl', gloss=True),
      'L': M((250, 250, 246), 'flat'), 'w': M((40, 40, 50), 'even')})

I['whistle'] = render("""
...........kkk.
..kkkkkkkkkA.k.
.kMMMMMMMMkkAk.
kMhMMMMMMMMkk..
kMMMMMMMMMMMMk.
.kkkkkkMMMMMMMk
......kMMoMMMMk
......kMMMMMMMk
.......kMMMMMk.
........kkkkk..
""", {'M': M((206, 210, 222), 'sphere', gloss=True, light=(0.3, 0.25)),
      'A': M((250, 196, 50), 'even'), 'h': ('M', 5), 'o': ('M', 1)})

# ===================== 무기 / 옷 =====================
I['crowbar'] = render("""
...........kkk..
..........kMMMk.
..........kMkMMk
...........k.kMk
............kRRk
...........kRRk.
..........kRRk..
.........kRRk...
........kRRk....
.......kRRk.....
......kRRk......
.....kRRk.......
....kRRk........
...kMMk.........
..kMkk..........
.kMk............
""", {'R': M((210, 44, 50), 'flat', gloss=True), 'M': M((190, 196, 208), 'flat', gloss=True)})

I['hoodie'] = render("""
....kkkkkk....
...kHHkkHHk...
..kHHkiikHHk..
.kHHHHkkHHHHk.
kHHHHHsHsHHHHk
kHHkHHsHsHHkHk
kHHkHHHlHHHkHk
kHHkHPPPPHHkHk
kRRkHPPPPHHkRk
.kk.kHHHHHk.k.
....kRRRRRk...
....kkkkkkk...
""", {'H': M((150, 154, 168), 'flat', gloss=True),
      'P': ('H', 2), 'R': ('H', 1), 'i': ('H', 1),
      's': M((250, 248, 240), 'even'), 'l': M((90, 170, 230), 'even')})

I['padded'] = render("""
....kkkkkk....
...kFFFFFFk...
..kPPPkkPPPk..
.kPPPPkkPPPPk.
kPPPPPkkPPPPPk
kQQQQQkkQQQQQk
kPPkPPkkPPkPPk
kPPkPPkkPPkPPk
kQQkQQkkQQkQQk
kPPkPPkkPPkPPk
.kk.kPkkPk.kk.
....kkkkkk....
""", {'F': M((210, 190, 160), 'even'),
      'P': M((50, 90, 170), 'hcyl', gloss=True),
      'Q': ('P', 1)})

I['leather'] = render("""
....kkkkkk....
...kLLkkLLk...
..kBBLkkLBBk..
.kBBBLkkLBBBk.
kBBBBLzzLBBBBk
kBBkBBzzBBkBBk
kBBkBBzzBBkBBk
kBBkBBzzBBkBBk
kBBkBBzzBBkBBk
.kk.kBzzBk.kk.
....kGGGGk....
....kkkkkk....
""", {'B': M((52, 48, 58), 'flat', gloss=True),
      'L': M((80, 74, 88), 'flat', gloss=True),
      'z': M((200, 200, 212), 'even'),
      'G': M((150, 150, 160), 'even')})

# ===================== 새 물품 =====================
I['coin'] = render("""
...kkkkkk...
..kRRRRRRk..
.kRCCCCCCRk.
kRCCSSSSCCRk
kRCSCCCCSCRk
kRCSCssCSCRk
kRCSCssCSCRk
kRCSCCCCSCRk
kRCCSSSSCCRk
.kRCCCCCCRk.
..kRRRRRRk..
...kkkkkk...
""", {'R': M((186, 196, 214), 'sphere', gloss=True, light=(0.3, 0.25)),
      'C': M((214, 224, 238), 'sphere', gloss=True, light=(0.3, 0.25)),
      'S': ('C', 1),
      's': M((120, 200, 220), 'even', gloss=True)})

ORDER = ['pudding', 'bananamilk', 'butter', 'ticket', 'ticket_return',
         'kimbap', 'ramen', 'chocobar', 'water', 'iondrink', 'latte', 'croissant', 'macaron', 'bubbletea',
         'bandage', 'painkiller', 'antidote', 'painpatch', 'eyedrops',
         'citymap', 'encyclopedia', 'workbook', 'comic',
         'flashlight', 'ducttape', 'extinguisher', 'whistle',
         'crowbar', 'hoodie', 'padded', 'leather', 'coin']

if __name__ == '__main__':
    bad = [(k, I[k].size) for k in ORDER if I[k].width > 16 or I[k].height > 16]
    print('too big:', bad)
    preview([I[k] for k in ORDER], '/home/claude/work/art2/items_preview.png', scale=5, cols=8)
    print({k: (I[k].size, count_colors(I[k])) for k in ORDER})
