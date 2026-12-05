# 현대 물품 도트 (2차: 명암 3~4단계, 외곽선을 검정 대신 각 색의 짙은 색으로, 세부 묘사 추가)
from PIL import Image

def make(A, P):
    rows = A.strip('\n').split('\n'); w = max(map(len, rows))
    im = Image.new('RGBA', (w, len(rows)))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.': im.putpixel((x, y), P[ch] + (255,))
    return im

ITEMS = {}

# ================= 편의점 =================
ITEMS['kimbap'] = make("""
......kk......
.....kWHk.....
....kWHWWk....
...kWWWsWWk...
...kWsWWWsk...
..kWWWWsWWWk..
..kWsWWWWWsk..
.kNNNNLLLNNNk.
.kNnNNLrLNnNk.
kNNNnNLLLNNNNk
kNnNNNNNNNnNNk
.kkkkkkkkkkkk.
""", {'k': (40, 52, 44), 'W': (246, 244, 236), 'H': (255, 255, 255), 's': (214, 208, 194),
      'N': (34, 48, 38), 'n': (74, 98, 78), 'L': (226, 70, 56), 'r': (255, 226, 214)})

ITEMS['ramen'] = make("""
...s...s......
..s...s...s...
...s...s.s....
.kkkkkkkkkkk..
kllllllllLLlk.
kLLLLLLLLLLLk.
.kWWWWWWWWWk..
.kRRRRRRRRRk..
.kRyyRyyRrRk..
.kRRRRRRRRrk..
.kWWWWWWWsWk..
..kWWWWWWsk...
..kWWWWWWsk...
...kkkkkkk....
""", {'k': (90, 40, 34), 's': (214, 218, 228), 'l': (250, 246, 236), 'L': (220, 214, 200),
      'W': (252, 250, 244), 'R': (214, 52, 44), 'r': (170, 34, 30), 'y': (252, 214, 80)})

ITEMS['chocobar'] = make("""
.kkk.kkkkkkkkkk.
kbBbkRRRRRRRRRRk
kbbBRRyYyRyYyRrk
kBbbRRRRRRRRRRrk
kbbBRRrrrrrrrRrk
.kkk.kkkkkkkkkk.
""", {'k': (60, 20, 22), 'b': (96, 56, 34), 'B': (140, 92, 58), 'R': (200, 44, 52), 'r': (150, 28, 36),
      'y': (250, 214, 110), 'Y': (255, 244, 190)})

ITEMS['water'] = make("""
...kbBk...
...kbBk...
...kkkk...
...kwck...
..kwcccK..
.kwHcccck.
.kwcccccK.
.kLLLLLLk.
.kLbbbbLk.
.kLLLLLLk.
.kwHaaaak.
.kwaaaaak.
.kwaaaaaK.
..kkkkkk..
""", {'k': (70, 96, 120), 'K': (110, 140, 166), 'b': (40, 110, 210), 'B': (110, 170, 240),
      'w': (236, 248, 255), 'c': (200, 232, 248), 'H': (255, 255, 255), 'L': (250, 252, 255),
      'a': (170, 214, 240)})

ITEMS['iondrink'] = make("""
...kWWk...
...kHWk...
...kkkk...
..kbBbbk..
.kbBbbbbk.
.kbHbbbdk.
.kLLLLLLk.
.kLwlwlLk.
.kLLLLLLk.
.kbHbbbdk.
.kbBbbbdk.
.kbbbbddk.
..kkkkkk..
""", {'k': (24, 60, 120), 'W': (236, 240, 248), 'H': (220, 240, 255), 'b': (70, 150, 230), 'B': (150, 200, 250),
      'd': (40, 104, 190), 'L': (250, 252, 255), 'w': (40, 100, 200), 'l': (120, 180, 240)})

# ================= 카페 =================
ITEMS['latte'] = make("""
...s..s.......
....s..s......
.kkkkkkkkkk...
kcccCWWCccckk.
kccWWccWWcckhk
kcCcWWWWcCck.k
kWWWWWWWWWWk.k
kWWWWWWWWWWkhk
kWWWWWWWWWskk.
.kWWWWWWWsk...
kkkkkkkkkkkk..
kssssssssssk..
.kkkkkkkkkk...
""", {'k': (90, 70, 60), 's': (214, 210, 204), 'c': (196, 148, 96), 'C': (166, 116, 70),
      'W': (248, 246, 240), 'h': (220, 214, 206)})

ITEMS['croissant'] = make("""
......kkkkk....
....kkyYYYykk..
...kyYOyYYOyYk.
..kyYOYyYYOYyYk
.kYyOYYyYYOYYyk
kYyOYYkkkkOYyOk
kYOOYk....kOYOk
kYOkk......kOOk
.kk.........kk.
""", {'k': (110, 62, 24), 'y': (252, 220, 130), 'Y': (236, 176, 80), 'O': (194, 116, 44)})

ITEMS['macaron'] = make("""
...kkkkkkk...
..kpHppppPk..
.kppppppppPk.
.kPPPPPPPPPk.
.kwWwWwWwWwk.
.kPPPPPPPPPk.
..kkkkkkkkk..
..kgHgggggk..
.kggggggggGk.
.kwWwWwWwWwk.
.kGGGGGGGGGk.
..kkkkkkkkk..
""", {'k': (120, 70, 90), 'p': (255, 196, 214), 'P': (240, 146, 178), 'H': (255, 236, 244),
      'w': (255, 250, 242), 'W': (240, 230, 220), 'g': (200, 238, 186), 'G': (136, 204, 136)})

ITEMS['bubbletea'] = make("""
......kk......
.....ksk......
...kkkskkkk...
..kHHHsHHHHk..
.kkkkksskkkkk.
.kwwwwwswwwwk.
.kcccccscccdk.
.kHcccscccddk.
..kccscccddk..
..kHcscccddk..
..kcspcpcpdk..
..kpcpcpcpdk..
...kppppppk...
...kkkkkkkk...
""", {'k': (80, 66, 70), 's': (240, 110, 150), 'H': (246, 246, 250), 'w': (238, 230, 220),
      'c': (214, 178, 146), 'd': (180, 140, 108), 'p': (46, 30, 26)})

# ================= 약국 =================
ITEMS['bandage'] = make("""
..kkkkkkkkkkkk..
.kbBbbbbbbbbbbk.
kbbdbbWWWWbbdbbk
kbBbbbWwwWbbbbBk
kbbdbbWWWWbbdbbk
.kbbbbbbbbbbbbk.
..kkkkkkkkkkkk..
""", {'k': (150, 104, 72), 'b': (238, 194, 156), 'B': (250, 216, 186), 'd': (210, 164, 128),
      'W': (252, 250, 246), 'w': (226, 220, 214)})

ITEMS['painkiller'] = make("""
.kkkkkkkkkkkkk.
kSHSSSSSSSSSSSk
kSoOSSoOSSoOSSk
kSOOSSOOSSOOSSk
kSSSSSSSSSSSSdk
kSoOSSoOSSoOSdk
kSOOSSOOSSOOSdk
kSSSSSSSSSSSSdk
kgggggggggggggk
.kkkkkkkkkkkkk.
""", {'k': (90, 96, 112), 'S': (196, 202, 214), 'H': (240, 244, 250), 'd': (160, 166, 180),
      'o': (255, 255, 255), 'O': (226, 230, 236), 'g': (80, 160, 120)})

ITEMS['antidote'] = make("""
...kkkk...
...kWWk...
...kwwk...
..kkkkkk..
..kbBbbk..
.kbHbbbbk.
.kLLLLLLk.
.kLgGGgLk.
.kLGGGGLk.
.kLgGGgLk.
.kLLLLLLk.
.kbHbbbdk.
..kkkkkk..
""", {'k': (60, 34, 20), 'W': (240, 240, 240), 'w': (200, 200, 204), 'b': (160, 96, 40), 'B': (200, 140, 70),
      'H': (230, 190, 120), 'd': (120, 70, 30), 'L': (250, 250, 244), 'g': (250, 250, 244), 'G': (70, 170, 100)})

ITEMS['painpatch'] = make("""
.kkkkkkkkkkkkk.
kWWWWWWWWWWWWck
kWbbbWWWWWbbbck
kWWWWWWWWWWWWck
kWbbbWWWWWbbbck
kWWWWWWWWWWWcWk
kWWWWWWWWWWcWWk
.kkkkkkkkkkkkk.
""", {'k': (130, 140, 160), 'W': (250, 252, 255), 'b': (90, 150, 220), 'c': (210, 216, 228)})

ITEMS['eyedrops'] = make("""
...kk...
...kk...
..kbBk..
..kbBk..
.kkkkkk.
.kWHWWk.
kWLLLLWk
kWLbbLWk
kWLLLLWk
kWHWWWWk
kWWWWWsk
.kkkkkk.
""", {'k': (80, 100, 130), 'b': (60, 130, 220), 'B': (130, 190, 250), 'W': (244, 248, 255), 'H': (255, 255, 255),
      'L': (210, 230, 250), 's': (200, 210, 224)})

# ================= 서점 =================
ITEMS['citymap'] = make("""
kkkkkkkkkkkkkk
kgggDbbbbDgggk
kgwgDbbwbDgGgk
kwwwwwwwwwwwwk
kgggDbwbbDgrgk
kbbbDbwbbDrrrk
kbbbDbwbbDgrgk
kbbbDbbbbDgggk
kkkkkkkkkkkkkk
""", {'k': (100, 90, 76), 'g': (176, 214, 154), 'G': (120, 172, 110), 'b': (176, 214, 240),
      'w': (252, 252, 244), 'r': (220, 50, 50), 'D': (150, 150, 140)})

ITEMS['encyclopedia'] = make("""
..kkkkkkkkkk.
.kRRRRRRRRRRk
kRRyyyyyyyyRk
kRRRRRRRRRRRk
kRRRyyyyyRRRk
kRRRyYYYyRRRk
kRRRyyyyyRRRk
kRRRRRRRRRRRk
kRRyyyyyyyyRk
kRRRRRRRRRRpk
kpppppppppppk
kPPPPPPPPPPk.
.kkkkkkkkkk..
""", {'k': (60, 20, 22), 'R': (156, 42, 44), 'y': (232, 192, 84), 'Y': (255, 230, 150),
      'p': (240, 234, 216), 'P': (214, 206, 186)})

ITEMS['workbook'] = make("""
.kkkkkkkkk......
kYYYYYYYYYk.....
kYbbbbbbYYk.....
kYYYYYYYYYk...kk
kYwwwwwYYYk..kpk
kYYYYYYYYYk.kRk.
kYwwwwYYYYkkRk..
kYYYYYYYYYkRk...
kYYYYYYYYYwk....
kppppppppkk.....
.kkkkkkkkk......
""", {'k': (70, 56, 28), 'Y': (252, 222, 92), 'b': (60, 100, 180), 'w': (250, 250, 240),
      'p': (240, 236, 220), 'R': (220, 70, 60)})

ITEMS['comic'] = make("""
.kkkkkkkkkkk.
kWWWWWWWWWWWk
kWyyyyWWWWWWk
kWyRRyWWkkkWk
kWyRRyWWkWkWk
kWyyyyWWWkWWk
kWWWWWWWWWWWk
kWbbbbbbbbbWk
kWbBBbbbBBbWk
kWbbbbbbbbbWk
kWWWWWWWWWWsk
.kkkkkkkkkkk.
""", {'k': (40, 30, 44), 'W': (252, 250, 244), 'y': (250, 210, 70), 'R': (240, 80, 70),
      'b': (100, 160, 240), 'B': (60, 110, 200), 's': (220, 214, 204)})

# ================= 철물점 =================
ITEMS['flashlight'] = make("""
........kkkk....
.kkkkkkkLLLLk...
kgGgGgkSLHLLLk..
kGgGgGkSLLLLLLk.
kgGgGgkSLLLLLLk.
kGgGgGkSLLLLLk..
.kkkkkkkLLLLk...
........kkkk....
""", {'k': (24, 24, 30), 'g': (50, 50, 58), 'G': (84, 84, 94), 'S': (170, 170, 180),
      'L': (255, 236, 140), 'H': (255, 255, 230)})

ITEMS['ducttape'] = make("""
....kkkkk....
..kkSSSSSkk..
.kSHSSSSSSdk.
kSSkkkkkkSddk
kSk.....kSddk
kSk.....kSddk
kSSkkkkkkSddk
.kSSSSSSSdkk.
..kkdddddkSSk
....kkkkk.kk.
""", {'k': (70, 74, 86), 'S': (196, 202, 212), 'H': (236, 240, 246), 'd': (150, 156, 168)})

ITEMS['extinguisher'] = make("""
....kkkk.....
...kbbbbkkk..
....kkkk..kk.
....kgGk...k.
...kRRRRk..k.
..kRrRRRRk.k.
..kRrRRRRkk..
..kRWWWWRk...
..kRWkkWRk...
..kRWWWWRk...
..kRrRRRdk...
..kRRRRRdk...
..kRRRRddk...
...kkkkkk....
""", {'k': (50, 24, 24), 'b': (56, 56, 64), 'g': (200, 200, 210), 'G': (120, 200, 120),
      'R': (214, 40, 40), 'r': (250, 120, 110), 'd': (160, 24, 30), 'W': (250, 250, 250), 'K': (60, 60, 60)})

ITEMS['whistle'] = make("""
.kk..........
kOOk.........
kOkkkkkkkkk..
.kSHHSSSSSSk.
.kSSSkkSSSSSk
.kSSkddkSSSdk
.kSSkddkSSddk
..kSSkkSSddk.
...kkkkkkkk..
""", {'k': (60, 60, 70), 'O': (250, 140, 40), 'S': (200, 204, 214), 'H': (246, 248, 252), 'd': (140, 144, 156)})

# ================= 무기 =================
ITEMS['crowbar'] = make("""
............kkk.
...........kRHk.
..........kRRk..
.........kRRk...
........kRRk....
.......kRRk.....
......kRRk......
.....kRRk.......
....kRRk........
...kRRk.........
..kRRk..........
.kRrk...........
kRrk............
kKKk............
.kKKk...........
..kkk...........
""", {'k': (40, 16, 16), 'R': (204, 42, 42), 'H': (250, 130, 120), 'r': (150, 28, 28), 'K': (60, 60, 70)})

# ================= 옷 (방어구) =================
ITEMS['hoodie'] = make("""
....kkkkkk....
...kgGGGGgk...
..kgGkkkkGgk..
.kggGGGGGGggk.
kgggggWgWggggk
kgkgggWgWgggkk
kgkggggggggkgk
kgkgkkkkkkgkgk
.k.kgGGGGgk.k.
...kgggggdk...
...kGGGGGGk...
...kkkkkkkk...
""", {'k': (52, 54, 62), 'g': (156, 160, 168), 'G': (124, 128, 136), 'W': (236, 236, 240), 'd': (110, 114, 122)})

ITEMS['padded'] = make("""
....kkkkkk....
...kNNNNNNk...
..kNnkkkknNk..
.kNnnnznnnnNk.
kNnnnnznnnnnNk
kNNNNNzNNNNNNk
knnnnnznnnnnnk
kNkNNNzNNNNkNk
knknnnznnnnknk
.k.kNNzNNNk.k.
...knnznnnk...
...kkkkkkkk...
""", {'k': (16, 20, 44), 'N': (46, 64, 124), 'n': (80, 104, 176), 'z': (200, 206, 220)})

ITEMS['leather'] = make("""
....kkkkkk....
...kbbbbbbk...
..kbLkwwkLbk..
.kbbLkwwkLbbk.
kbbbbLwwLbbbbk
kbkbbLzzLbbkbk
kbkbbbzzbbbkbk
kbkbBbzzbBbkbk
.k.kbbzzbbk.k.
...kGGGGGGk...
...kbbbbbbk...
...kkkkkkkk...
""", {'k': (6, 6, 8), 'b': (44, 40, 46), 'B': (96, 90, 100), 'L': (70, 66, 74), 'w': (226, 226, 230),
      'z': (196, 196, 206), 'G': (150, 150, 160)})

ORDER = ['kimbap', 'ramen', 'chocobar', 'water', 'iondrink', 'latte', 'croissant', 'macaron', 'bubbletea',
         'bandage', 'painkiller', 'antidote', 'painpatch', 'eyedrops',
         'citymap', 'encyclopedia', 'workbook', 'comic',
         'flashlight', 'ducttape', 'extinguisher', 'whistle',
         'crowbar', 'hoodie', 'padded', 'leather']

if __name__ == '__main__':
    bad = [(k, ITEMS[k].size) for k in ORDER if ITEMS[k].width > 16 or ITEMS[k].height > 16]
    assert not bad, bad
    cols = 9
    pv = Image.new('RGBA', (cols*80, ((len(ORDER)+cols-1)//cols)*80), (58, 49, 34, 255))
    for i, k in enumerate(ORDER):
        im = ITEMS[k].resize((ITEMS[k].width*4, ITEMS[k].height*4), Image.NEAREST)
        pv.paste(im, ((i % cols)*80 + 8, (i // cols)*80 + 8), im)
    pv.save('/home/claude/work/spr/modern_items_preview.png')
    print({k: ITEMS[k].size for k in ORDER})
