# 자판기 음료 6종 + 한국 편의점식 삼각김밥
from px import M, render, preview, count_colors
D = {}
SILVER = M((200, 206, 218), 'hcyl', gloss=True)
def can(art, body):
    m = {'S': SILVER, 's': ('S', 1)}
    m.update(body)
    return render(art, m)

D['cola'] = can("""
..kkkkkk..
.kSSSSSSk.
.kSSsSSSk.
kRRRRRRRRk
kRRRRRRRRk
kRRRRRWWRk
kRWWRWWRRk
kWWRWWRRRk
kRRRRRRRRk
kRwwwwwRRk
kRRRRRRRRk
kRRRRRRRRk
.kSSSSSSk.
..kkkkkk..
""", {'R': M((206, 30, 40), 'cyl', gloss=True), 'W': M((250, 248, 244), 'cyl'), 'w': M((250, 230, 200), 'even')})

D['cider'] = can("""
..kkkkkk..
.kSSSSSSk.
.kSSsSSSk.
kGGGGGGGGk
kGbGGGGbGk
kGGWWWWGGk
kGWWyyWWGk
kGWyYYyWGk
kGWWyyWWGk
kGGWWWWGGk
kGbGGGGGbk
kGGGbGGGGk
.kSSSSSSk.
..kkkkkk..
""", {'G': M((60, 170, 90), 'cyl', gloss=True), 'W': M((248, 252, 244), 'cyl'), 'y': M((200, 230, 70), 'even'),
      'Y': M((240, 250, 150), 'even'), 'b': ('G', 5)})

D['cancoffee'] = can("""
.kkkkkk.
kSSSSSSk
kSSsSSSk
kNNNNNNk
kNCCCCNk
kCCbbCCk
kCbbbbCk
kCCbbCCk
kNCCCCNk
kNNNNNNk
kNNyNNNk
kSSSSSSk
.kkkkkk.
""", {'N': M((40, 50, 100), 'cyl', gloss=True), 'C': M((236, 214, 180), 'cyl'), 'b': M((120, 72, 40), 'sphere', gloss=True),
      'y': M((230, 190, 80), 'even')})

D['sikhye'] = can("""
..kkkkkk..
.kSSSSSSk.
.kSSsSSSk.
kYYYYYYYYk
kRRRRRRRRk
kRoRoRoRok
kRRRRRRRRk
kYYYYYYYYk
kYYwYYwYYk
kYwYYwYYwk
kYYYwYYYYk
kRRRRRRRRk
.kSSSSSSk.
..kkkkkk..
""", {'Y': M((236, 196, 90), 'cyl', gloss=True), 'R': M((170, 50, 40), 'cyl', gloss=True), 'o': M((240, 210, 120), 'even'),
      'w': M((252, 250, 240), 'even')})

D['grape'] = can("""
..kkkkkk..
.kSSSSSSk.
.kSSsSSSk.
kPPPPPPPPk
kPPPPLLPPk
kPPPgLgPPk
kPPgggggPk
kPPgggggPk
kPPPgggPPk
kPPPPgPPPk
kPWWWWWWPk
kPPPPPPPPk
.kSSSSSSk.
..kkkkkk..
""", {'P': M((120, 60, 150), 'cyl', gloss=True), 'L': M((110, 190, 80), 'even'),
      'g': M((90, 40, 130), 'sphere', gloss=True, light=(0.3, 0.3)), 'W': M((250, 246, 252), 'even')})

D['barleytea'] = render("""
...kkkk...
...kWWk...
...kkkk...
..kTTTTk..
.kTTTTTTk.
kTTTTTTTTk
kLLLLLLLLk
kLbLLLLbLk
kLbbLLbbLk
kLLbbbbLLk
kLLLLLLLLk
kTTTTTTTTk
kTTTTTTTTk
kTTTTTTTTk
.kkkkkkkk.
""", {'W': M((246, 246, 250), 'hcyl', gloss=True), 'T': M((196, 120, 50), 'cyl', gloss=True),
      'L': M((244, 230, 196), 'cyl'), 'b': M((214, 160, 60), 'even')})

# 한국 편의점 삼각김밥: 김이 전부 감싸고, 빨간 뜯는 띠, 가운데 상품 스티커, 비닐 모서리
D['kimbap'] = render("""
.......kk.......
......kRRk......
.....kNRRNk.....
....khNRRNNk....
....kNhRRNNk....
...kNNNRRNNNk...
...kNNNRRNNNk...
..kLLLLLLLLLLk..
..kLttLttLttLk..
..kLLLLLLLLLLk..
.kNNNNNRRNNNNNk.
.kNnNNNRRNNNnNk.
kFNNNNNRRNNNNNFk
kkkkkkkkkkkkkkkk
""", {'N': M((36, 54, 44), 'flat', gloss=True), 'h': ('N', 5), 'n': ('N', 4),
      'R': M((220, 40, 44), 'flat', gloss=True),
      'L': M((250, 150, 40), 'flat', gloss=True), 't': M((255, 250, 236), 'even'),
      'F': M((214, 226, 236), 'even', gloss=True)})

ORDER = ['barleytea', 'cider', 'cola', 'cancoffee', 'sikhye', 'grape', 'kimbap']
if __name__ == '__main__':
    preview([D[k] for k in ORDER], 'drinks_preview.png', scale=8, cols=7)
    print({k: D[k].size for k in ORDER})
