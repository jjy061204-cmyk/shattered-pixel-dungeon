# 고룡의 둥지 몹 그림
# 12-15: 와이번·용인 무녀·용인 사냥꾼·새끼 비룡·용골 망령은 손도트로 새로 그림 (wyvern2.py·kin.py·whelp2.py·bone2.py).
# 이 파일의 원작 다시 칠하기(make)는 예전 1차 판이라 쓰지 않음. 알 둥지(egg_nest)만 씀
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/vc')
from PIL import Image
from recolor import recolor, R, hx

IVORY = ['#3e3632', '#6e625a', '#a29486', '#cfc3b2', '#eee6d8', '#fffaf0']
GOLDR = ['#5a3a12', '#8c5e1c', '#c08a2c', '#e8b84c', '#ffe08a', '#fff4cc']
SKIN = ['#7a5a50', '#b08878', '#dcb8a4', '#f4dccc']
EMBER = ['#5a1a08', '#a8401a', '#e8782c', '#ffb050', '#ffe08a']
BONE = ['#2a2426', '#4e4644', '#7a706a', '#aaa094', '#d8d0c2', '#f4eee2']
TEAL = ['#123c40', '#1e6a6c', '#3aa8a0', '#8ae6d8']

def make():
    # 용 숭배 무녀: 서큐버스 바탕 — 푸른 머리는 금발, 옷은 흰 천에 금 장식, 살결은 따뜻하게
    recolor('succubus.png', 'dn_priestess.png', {'blue': GOLDR, 'neutral': IVORY, 'brown': SKIN, 'red': GOLDR, 'yellow': GOLDR, 'purple': GOLDR})
    # 와이번: 박쥐 바탕 — 검은 몸은 흰 비늘, 붉은 날개막·눈은 금빛
    wyvern()
    # 용인 사냥꾼: 놀 주술사(첫 줄) 바탕 — 털은 흰 비늘, 가면·장식은 금, 붉은 기는 불씨
    recolor('shaman.png', 'dn_hunter.png', {'brown': IVORY, 'yellow': GOLDR, 'red': EMBER, 'blue': EMBER, 'purple': EMBER, 'neutral': ['#3a302c', '#6a5c52', '#9a8a7c']})
    # 새끼 비룡: 리퍼 악마 바탕 — 붉은 몸은 흰 비늘, 회색 갑피는 금
    recolor('ripper.png', 'dn_whelp.png', {'red': IVORY, 'neutral': GOLDR, 'brown': GOLDR, 'black': ['#2e2622']})
    # 용골 망령: 리퍼 악마 바탕 — 뼈빛, 갑피는 검게, 눈은 청록 넋불
    lumi('ripper.png', 'dn_bone_dragon.png', ['#3a3234', '#b8ae9c', '#5c5452', '#d8d0c0', '#7a706a', '#f4eee2'], '#2a2224',
         lambda c: c[1] > c[0] + 30 or (c[2] > 150 and c[0] < 120), TEAL[1:], 15, 14)

def lumi(src, dst, interior, outline, accent=None, accent_ramp=None, fw=None, fh=None):
    """밝기 순위로 다시 칠함: 바깥 테두리 칸은 outline, 안쪽은 interior 단계(어두운→밝은), accent(c)가 참인 칸은 accent_ramp"""
    import colorsys
    im = Image.open(R + src).convert('RGBA'); px = im.load(); W, H = im.size
    def edge(x, y):
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if not (0 <= nx < W and 0 <= ny < H) or px[nx, ny][3] == 0: return True
            if fw and (nx // fw != x // fw): return True
            if fh and (ny // fh != y // fh): return True
        return False
    cols = sorted(set(px[x, y][:3] for y in range(H) for x in range(W) if px[x, y][3]), key=lambda c: 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2])
    acc = [c for c in cols if accent and accent(c)]; nor = [c for c in cols if c not in acc]
    iv = [hx(c) for c in interior]; ar = [hx(c) for c in (accent_ramp or interior)]
    m = {}
    for i, c in enumerate(nor): m[c] = iv[min(len(iv) - 1, int(i * len(iv) / max(1, len(nor))))]
    for i, c in enumerate(acc): m[c] = ar[min(len(ar) - 1, int(i * len(ar) / max(1, len(acc))))]
    out = im.copy(); q = out.load()
    for y in range(H):
        for x in range(W):
            p = px[x, y]
            if not p[3]: continue
            q[x, y] = (hx(outline) if edge(x, y) and not (accent and accent(p[:3])) else m[p[:3]]) + (p[3],)
    out.save(R + dst)

def is_red(c):
    import colorsys
    h, s_, v = colorsys.rgb_to_hsv(*[t / 255 for t in c]); return s_ > 0.4 and (h < 0.08 or h > 0.9) and v > 0.25

def wyvern():
    """박쥐 바탕: 흰 비늘 몸, 짙은 갈색 테두리, 붉은 날개막·눈은 금"""
    lumi('bat.png', 'dn_wyvern.png', ['#a89a88', '#cec2ae', '#ece4d4', '#fffaf0'], '#4e4238', is_red, GOLDR[2:], 15, 15)

# 알 둥지 (16x16 x 8칸): 0~3 숨 쉬듯 빛나는 대기, 4~5 알이 흔들림(깨어날 때), 6~7 부서짐
def egg_nest():
    from PIL import ImageDraw
    sheet = Image.new('RGBA', (16 * 8, 16), (0, 0, 0, 0))
    straw = [(110, 80, 40), (150, 112, 56), (196, 156, 84), (232, 198, 116)]
    def nest(d):
        for x in range(1, 15):
            for y in range(10, 15):
                if ((x - 7.5) / 7) ** 2 + ((y - 12.5) / 2.8) ** 2 <= 1:
                    d.point((x, y), straw[(x * 3 + y) % 3 + (1 if y < 12 else 0)])
        for x in range(2, 14, 3): d.point((x, 10), straw[3])
    def egg(d, cx, cy, rx, ry, glow, tilt=0):
        for y in range(16):
            for x in range(16):
                dx = (x + .5 - cx - tilt * (cy - y) * 0.15) / rx; dy = (y + .5 - cy) / ry
                q = dx * dx + dy * dy
                if q <= 1:
                    if dx < -0.3 and dy < -0.2: c = (255, 250, 236)
                    elif dx > 0.4 or dy > 0.5: c = (196, 184, 162)
                    else: c = (238, 228, 208)
                    if abs(dx + dy * 0.4) < 0.18 and dy < 0.3: c = (232, 184, 76) if glow else (214, 168, 70)   # 금빛 무늬
                    d.point((x, y), c)
                elif q <= 1.45 and abs(dx) <= 1.25:
                    pass
    for f in range(8):
        fr = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
        glow = f in (1, 2)
        tilt = [0, 0, 0, 0, -1, 1, 0, 0][f]
        if f >= 6:
            nest(d)
            for (x, y) in ((5, 10), (6, 9), (9, 11), (10, 9), (7, 12)): d.point((x, y), (238, 228, 208))
            if f == 7:
                for (x, y) in ((3, 8), (12, 7), (8, 6)): d.point((x, y), (232, 184, 76))
        else:
            egg(d, 5.0, 9.5, 3.2, 4.2, glow, tilt)
            egg(d, 11.0, 9.8, 3.0, 4.0, glow, -tilt)
            nest(d)
            egg(d, 8.0, 11.0, 3.4, 4.0, glow, tilt)
        # 외곽선
        px = fr.load(); out = fr.copy(); q = out.load()
        for y in range(16):
            for x in range(16):
                if px[x, y][3]: continue
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 16 and 0 <= ny < 16 and px[nx, ny][3]:
                        q[x, y] = (60, 44, 30, 255); break
        if glow:
            for (x, y) in ((8, 4), (4, 5), (12, 5)): q[x, y] = (255, 236, 150, 255)
        sheet.alpha_composite(out, (f * 16, 0))
    sheet.save(R + 'dn_egg_nest.png')

if __name__ == '__main__':
    egg_nest()
    import subprocess
    for f in ('wyvern2.py', 'kin.py', 'whelp2.py', 'bone2.py'):
        subprocess.run([sys.executable, '/home/claude/shattered-pixel-dungeon/tools/art-src/dragon/' + f, '/tmp/_dn_' + f + '.png'], check=True)
    names = ['dn_priestess', 'dn_wyvern', 'dn_hunter', 'dn_whelp', 'dn_bone_dragon', 'dn_bone_tail', 'dn_egg_nest']
    ims = [Image.open(R + n + '.png').convert('RGBA') for n in names]
    H = sum(min(im.height, 32) + 4 for im in ims)
    out = Image.new('RGBA', (256, H), (70, 66, 74, 255)); y = 0
    for im in ims:
        out.alpha_composite(im.crop((0, 0, 256, min(im.height, 32))), (0, y)); y += min(im.height, 32) + 4
    out.resize((out.width * 3, out.height * 3), Image.NEAREST).save(sys.argv[1] if len(sys.argv) > 1 else '/tmp/dn_mobs.png')
