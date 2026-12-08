# 어나더 마스터의 망가진 카드덱 (12-08): 도박사의 카드덱(items.png 44줄 2칸)을 바탕으로
#  초록 눈은 빛이 바랜 잿빛, 금테는 녹슨 놋쇠, 가운데를 가로지르는 금, 오른쪽 위 모서리가 찢겨 나감, 삐져나온 카드 조각
#  → items.png 46줄 15칸 (MOD_WEAPON4+14)
# 실행: python3 broken_deck.py [preview]
import colorsys, sys
from PIL import Image

A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/sprites/items.png'

def main():
    sheet = Image.open(A).convert('RGBA')
    src = sheet.crop((16, 43 * 16, 32, 44 * 16))
    im = src.copy(); px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a < 200: continue
            h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            deg = h * 360
            if 70 <= deg <= 170 and s > 0.2:          # 초록 눈 → 빛 바랜 잿빛
                nr, ng, nb = colorsys.hsv_to_rgb(260 / 360, 0.08, v * 0.75)
            elif 35 <= deg < 70 and s > 0.3:           # 금테 → 녹슨 놋쇠
                nr, ng, nb = colorsys.hsv_to_rgb(32 / 360, s * 0.55, v * 0.72)
            else:
                nr, ng, nb = r / 255, g / 255, b / 255
            px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    # 찢긴 오른쪽 위 모서리
    for x, y in [(12, 1), (13, 1), (13, 2), (14, 2), (14, 3), (13, 3), (12, 2)]:
        px[x, y] = (0, 0, 0, 0)
    for x, y in [(11, 1), (12, 3), (13, 4)]:
        if px[x, y][3]: px[x, y] = (0, 0, 0, 102)
    # 가운데를 가로지르는 금 (어두운 줄 + 밝은 가장자리 한 점씩)
    crack = [(3, 4), (4, 5), (5, 6), (6, 6), (7, 7), (8, 8), (9, 8), (10, 9), (11, 10), (12, 11)]
    for x, y in crack:
        if px[x, y][3] >= 200: px[x, y] = (24, 18, 28, 255)
    for x, y in [(5, 5), (8, 7), (11, 9)]:
        if px[x, y][3] >= 200: px[x, y] = (190, 170, 150, 255)
    # 삐져나온 카드 조각 (오른쪽 위로 비스듬히)
    for x, y, c in [(12, 1, (230, 222, 205)), (13, 1, (230, 222, 205)), (13, 0, (200, 190, 175)), (14, 0, (150, 140, 128))]:
        px[x, y] = c + (255,)
    return sheet, im, src

if __name__ == '__main__':
    sheet, im, src = main()
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        out = Image.new('RGBA', (38, 20), (58, 48, 40, 255))
        out.alpha_composite(src, (2, 2)); out.alpha_composite(im, (20, 2))
        out.resize((out.width * 8, out.height * 8), Image.NEAREST).save('/tmp/broken_deck.png'); print('preview')
    else:
        x, y = 14 * 16, 45 * 16
        sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        sheet.save(A); print('wrote')
