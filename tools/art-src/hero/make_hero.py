# 캐릭터 도트에 현대 옷 3종(후드티, 패딩 점퍼, 가죽 재킷) 줄 추가
# 각 직업의 방어구 줄과 기본 줄(0번)을 비교해 '옷 부분'만 찾아 색을 바꿈
from PIL import Image
SRC = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/'
FH = 15

def lum(p): return 0.30*p[0] + 0.59*p[1] + 0.11*p[2]
def ramp(stops, t):
    t = max(0.0, min(1.0, t)); n = len(stops) - 1
    i = min(int(t*n), n-1); f = t*n - i
    a, b = stops[i], stops[i+1]
    return tuple(int(a[k] + (b[k]-a[k])*f) for k in range(3))

HOODIE  = [(58, 60, 68), (104, 108, 116), (150, 154, 162), (196, 198, 206)]
PADDED  = [(20, 26, 56), (40, 56, 110), (72, 96, 168), (128, 156, 220)]
LEATHER = [(8, 8, 12), (22, 20, 26), (40, 38, 46), (74, 70, 82)]
TRACK   = [(14, 18, 50), (30, 40, 96), (52, 66, 140), (90, 110, 190)]
TRENCH  = [(96, 70, 40), (150, 118, 76), (198, 168, 118), (232, 210, 166)]

def outfit_row(sheet, base_row, armor_row, stops, style):
    W = sheet.width
    out = Image.new('RGBA', (W, FH), (0, 0, 0, 0))
    b = sheet.crop((0, base_row*FH, W, base_row*FH+FH)).load()
    a = sheet.crop((0, armor_row*FH, W, armor_row*FH+FH)).load()
    o = out.load()
    # 방어구 줄의 밝기 범위로 정규화
    lums = [lum(a[x, y]) for y in range(FH) for x in range(W) if a[x, y][3] > 0 and a[x, y] != b[x, y]]
    lo, hi = (min(lums), max(lums)) if lums else (0, 255)
    for y in range(FH):
        for x in range(W):
            p = a[x, y]
            o[x, y] = p
            if p[3] == 0 or p == b[x, y]: continue
            if max(p[:3]) < 30: continue                       # 외곽선 유지
            t = (lum(p) - lo) / max(1, hi - lo)
            c = ramp(stops, t)
            fx = x % 12
            if style == 'padded' and y % 3 == 2:                # 누빔 줄
                c = tuple(max(0, v - 26) for v in c)
            if style == "leather" and t > 0.82:                 # 가죽 광택
                c = tuple(min(255, v + 30) for v in c)
            if style == 'leather' and fx == 6 and 7 <= y <= 11:  # 지퍼
                c = (200, 200, 210)
            if style == 'hoodie' and fx in (5, 7) and y in (7, 8):  # 끈
                c = (236, 236, 240)
            if style == 'track':                                  # 옆줄 두 개와 흰 지퍼
                left = x - 1 >= 0 and (a[x-1, y][3] == 0 or a[x-1, y] == b[x-1, y] or max(a[x-1, y][:3]) < 30)
                right = x + 1 < W and (a[x+1, y][3] == 0 or a[x+1, y] == b[x+1, y] or max(a[x+1, y][:3]) < 30)
                if ((left and fx <= 4) or (right and fx >= 7)) and 8 <= y <= 11 and (fx <= 3 or fx >= 8): c = (236, 238, 246)
                if fx == 6 and 7 <= y <= 11: c = (210, 214, 226)
            if style == 'trench':                                 # 허리띠와 단추
                if y == 10: c = (96, 62, 34)
                if fx in (5, 7) and y in (8, 12): c = (70, 50, 30)
            o[x, y] = c + (p[3],)
    return out

CLASSES = ['warrior', 'mage', 'rogue', 'huntress', 'duelist', 'cleric', 'tester']
if __name__ == '__main__':
    preview = Image.new('RGBA', (288*len(CLASSES), 60), (58, 49, 34, 255))
    for ci, cls in enumerate(CLASSES):
        sheet = Image.open(SRC + cls + '.png').convert('RGBA')
        base = sheet.crop((0, 0, sheet.width, 7*FH))
        new = Image.new("RGBA", (sheet.width, 192), (0, 0, 0, 0))   # 192: 15/192가 딱 떨어져 줄 나누기 오류가 없는 높이
        new.paste(base, (0, 0))
        new.paste(outfit_row(sheet, 0, 1, HOODIE, 'hoodie'), (0, 7*FH))
        new.paste(outfit_row(sheet, 0, 2, PADDED, 'padded'), (0, 8*FH))
        new.paste(outfit_row(sheet, 0, 3, LEATHER, 'leather'), (0, 9*FH))
        new.paste(outfit_row(sheet, 0, 1, TRACK, 'track'), (0, 10*FH))
        new.paste(outfit_row(sheet, 0, 3, TRENCH, 'trench'), (0, 11*FH))
        new.save('/home/claude/work/hero/' + cls + '.png')
        for k in range(4):
            r = 0 if k == 0 else 6 + k
            fr = new.crop((0, r*FH, 12, r*FH+FH)).resize((48, 60), Image.NEAREST) if False else None
        row = Image.new('RGBA', (72, 15), (0, 0, 0, 0))
        for k, r in enumerate((0, 7, 8, 9, 10, 11)):
            row.paste(new.crop((0, r*FH, 12, r*FH+FH)), (k*12, 0))
        row = row.resize((72*4, 60), Image.NEAREST)
        preview.paste(row, (ci*288, 0), row)
    preview.save('/home/claude/work/hero/hero_outfits.png')
    print('ok')
