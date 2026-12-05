# 가게 새 상품 13종
from px import M, render, preview
N = {}
N['hotbar'] = render("""
.........kkkk.
........kFFFFk
.......kFFdFFk
......kFFFFFk.
.....kFFdFFk..
....kFFFFFk...
...kFFdFFk....
..kFFFFFk.....
..kWkkkk......
.kWk..........
kWk...........
kk............
""", {'F': M((214, 150, 80), 'sphere', gloss=True, light=(0.3, 0.3)), 'd': M((170, 90, 40), 'even'),
      'W': M((232, 210, 170), 'flat')})

N['chips'] = render("""
.kkkkkkkkkkk.
kSSSSSSSSSSSk
.kRRRRRRRRRk.
.kRRRRRRRRRk.
.kRYYYYYYYRk.
.kRYyYYyYYRk.
.kRYYYyYYYRk.
.kRYYYYYYYRk.
.kRwwwwwwwRk.
.kRRRRRRRRRk.
.kRRRRRRRRRk.
kSSSSSSSSSSSk
.kkkkkkkkkkk.
""", {'S': M((200, 206, 216), 'hcyl', gloss=True), 'R': M((220, 50, 50), 'cyl', gloss=True),
      'Y': M((250, 210, 90), 'sphere', gloss=True), 'y': M((200, 140, 40), 'even'), 'w': M((255, 250, 240), 'even')})

N['dosirak'] = render("""
.kkkkkkkkkkkkkk.
kCCCCCCCCCCCCCCk
kCkkkkkkkkkkkkCk
kCkRRRRkGGkOOkCk
kCkRRRRkGGkOOkCk
kCkRRRRkkkkkkkCk
kCkRRRRkMMMMkkCk
kCkRRRRkMMMMMkCk
kCkkkkkkkkkkkkCk
kBBBBBBBBBBBBBBk
.kkkkkkkkkkkkkk.
""", {'C': M((210, 236, 250), 'flat', gloss=True, lo=3), 'R': M((250, 250, 246), 'sphere', gloss=True),
      'G': M((90, 180, 80), 'sphere', gloss=True), 'O': M((250, 170, 60), 'sphere', gloss=True),
      'M': M((170, 80, 50), 'sphere', gloss=True), 'B': M((40, 40, 50), 'hcyl', gloss=True)})

N['americano'] = render("""
......kk.....
.....kSk.....
..kkkkSkkkk..
.kLLLLSLLLLk.
.kkkkkSkkkkk.
.kCCIICSIICk.
.kCIIICSCIIk.
..kCCCSCCCk..
..kCCSCCCCk..
..kCCSCCCCk..
..kCwwwwwCk..
...kCCCCCk...
...kCCCCCk...
...kkkkkkk...
""", {'S': M((60, 140, 90), 'even'), 'L': M((240, 244, 250), 'hcyl', gloss=True),
      'C': M((84, 46, 26), 'cyl', gloss=True), 'I': M((220, 240, 250), 'sphere', gloss=True),
      'w': M((240, 236, 226), 'even')})

N['waffle'] = render("""
..kkkkkkkkkkk..
.kWWWWWWWWWWWk.
kWWdWWdWWdWWdWk
kWWWWWWWWWWWWWk
kWWdWWdCCdWWdWk
kWWWWWCCCCWWWWk
kWWdWWdCCdWWdWk
kWWWWWWWWWWWWWk
kWWdWWdWWdWWdWk
.kWWWWWWWWWWWk.
..kkkkkkkkkkk..
""", {'W': M((236, 176, 90), 'flat', gloss=True), 'd': M((170, 110, 50), 'even'),
      'C': M((252, 246, 230), 'sphere', gloss=True)})

N['ointment'] = render("""
..........kkk
.kkkkkkkkkWWk
kTTTTTTTTkWWk
kTRRTTTTTkWWk
kTRRRTTTTkWWk
kTTRRTTTTkWWk
kTTTTTTTTkWWk
.kkkkkkkkkWWk
..........kkk
""", {'T': M((240, 240, 236), 'hcyl', gloss=True), 'R': M((230, 110, 40), 'even'),
      'W': M((60, 120, 200), 'cyl', gloss=True)})

N['motionpill'] = render("""
.kkkkkkkkkk.
kBBBBBBBBBBk
kBWWWWWWWWBk
kBWbbbbbbWBk
kBWWWWWWWWBk
kBBBBBBBBBBk
kBBooBBooBBk
kBBooBBooBBk
kBBBBBBBBBBk
.kkkkkkkkkk.
""", {'B': M((110, 170, 230), 'flat', gloss=True), 'W': M((250, 252, 255), 'flat'),
      'b': M((60, 90, 160), 'even'), 'o': M((250, 230, 120), 'sphere', gloss=True)})

N['survivalguide'] = render("""
..kkkkkkkkkkk.
.kGGGGGGGGGGk.
kGGGGGGGGGGGkk
kGGGYYYYYGGGkP
kGGYYcYYYYGGkP
kGGYYYcRYYGGkP
kGGYYYYcYYGGkP
kGGGYYYYYGGGkP
kGGGGGGGGGGGkP
kGGwwwwwwwGGkP
kGGGGGGGGGGGkk
kkkkkkkkkkkkkP
.kPPPPPPPPPPPk
..kkkkkkkkkkk.
""", {'G': M((70, 120, 70), 'flat', gloss=True), 'Y': M((240, 220, 160), 'sphere', gloss=True),
      'c': M((40, 40, 50), 'even'), 'R': M((220, 50, 50), 'even'), 'w': M((240, 230, 200), 'even'),
      'P': M((248, 240, 220), 'side')})

N['crossword'] = render("""
.kkkkkkkkkkkk.
kWWWWWWWWWWWWk
kWRRRRRRRRRRWk
kWWWWWWWWWWWWk
kWkkkkkkkkkWWk
kWkqkqqkqqkWWk
kWkqqqkqqqkWWk
kWkkqkqqkqkWWk
kWkqqqqkqqkWWk
kWkkkkkkkkkWWk
kWWWWWWWWWWWWk
.kkkkkkkkkkkk.
""", {'W': M((250, 248, 236), 'flat', gloss=True), 'R': M((60, 120, 220), 'even'),
      'q': M((255, 255, 255), 'even')})

N['handwarmer'] = render("""
.kkkkkkkkkk.
kPPPPPPPPPPk
kPPRRRRRRPPk
kPRRYYYYRRPk
kPRYYwwYYRPk
kPRYYwwYYRPk
kPRRYYYYRRPk
kPPRRRRRRPPk
kPPPPPPPPPPk
kPdPdPdPdPPk
.kkkkkkkkkk.
""", {'P': M((250, 240, 230), 'flat', gloss=True), 'R': M((230, 70, 50), 'sphere', gloss=True),
      'Y': M((250, 180, 60), 'sphere', gloss=True), 'w': M((255, 240, 170), 'even'), 'd': ('P', 2)})

N['hammer'] = render("""
.....kkkkkk.....
....kMMMMMMkk...
...kMMMMMMMMMk..
...kkkkMMkkkMMk.
.......kMk..kMk.
......kWWk...k..
.....kWWk.......
....kWWk........
...kWWk.........
..kWWk..........
.kRRk...........
kRRk............
kRk.............
.k..............
""", {'M': M((170, 176, 190), 'flat', gloss=True), 'W': M((180, 120, 70), 'flat', gloss=True),
      'R': M((40, 40, 50), 'flat', gloss=True)})

N['tracksuit'] = render("""
....kkkkkk....
...kNNkkNNk...
..kNNkwwkNNk..
.kNwNNkkNNwNk.
kNNwNNzzNNwNNk
kNkwNNzzNNwkNk
kNkwNNzzNNwkNk
kNkwNNzzNNwkNk
kwkwNNzzNNwkwk
.kk.kNzzNk.kk.
....kNNNNk....
....kkkkkk....
""", {'N': M((40, 50, 110), 'flat', gloss=True), 'w': M((246, 246, 250), 'even'),
      'z': M((200, 204, 214), 'even')})

N['trenchcoat'] = render("""
....kkkkkk....
...kTTkkTTk...
..kTTTkkTTTk..
.kTTTTbkTTTTk.
kTTTTTbbTTTTTk
kTTkTTbbTTkTTk
kTTkBBBBBBkTTk
kTTkTTbbTTkTTk
kTTkTTbbTTkTTk
.kk.kTbbTk.kk.
....kTbbTk....
....kTTTTk....
....kkkkkk....
""", {'T': M((200, 170, 120), 'flat', gloss=True), 'b': M((150, 110, 70), 'even'),
      'B': M((110, 76, 50), 'hcyl', gloss=True)})

ORDER = ['hotbar', 'chips', 'dosirak', 'americano', 'waffle', 'ointment', 'motionpill', 'survivalguide',
         'crossword', 'handwarmer', 'hammer', 'tracksuit', 'trenchcoat']
if __name__ == '__main__':
    print({k: N[k].size for k in ORDER})
    preview([N[k] for k in ORDER], 'newgoods_preview.png', scale=7, cols=7)
