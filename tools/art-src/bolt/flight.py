# 정령 탄이 날아가는 모습 흉내 (게임과 같은 규칙: 북동쪽 그림을 날아가는 쪽으로 돌림, 정령마다 도는 빠르기·속도·궤도·터짐)
import math, random, sys
sys.path.insert(0, '/home/claude/work/bolt')
from bolts import all_bolts, SPIRITS
from PIL import Image, ImageDraw, ImageFont
import numpy as np

Z = 3
A = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/'
tiles = Image.open(A + 'environment/tiles_caves.png').convert('RGBA')
floor = [tiles.crop((i*16, 0, i*16+16, 16)) for i in range(3)]
FONT = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc', 11*Z//2, index=1)

COL = {'WATER':0x55B8FF,'WIND':0xD8FFF0,'NATURE':0x55DD33,'FIRE':0xFF8833,'EARTH':0xB08850,'ROCK':0x9A9AA6,'GOLD':0xFFD54A,
       'DARK':0x8A66CC,'FLAME':0xFF3311,'FROST':0x99E6FF,'SHOCK':0xFFF566,'CHAOS':0xD077FF,'RUNE':0x3FE0C8,'UNDINE':0x3FA8FF,
       'SALAMANDER':0xFF5A1E,'GNOME':0xD9A55A,'SYLPH':0x9CFFC8,'ICE':0xBFEFFF}
STRONG = {'FLAME','FROST','SHOCK','CHAOS','RUNE','UNDINE','SALAMANDER','GNOME','SYLPH'}
KO = {'WATER':'물','WIND':'바람','NATURE':'자연','FIRE':'불','EARTH':'땅','ROCK':'바위','GOLD':'황금','DARK':'어둠','FLAME':'화염',
      'FROST':'서리','SHOCK':'전기','CHAOS':'혼돈','RUNE':'룬','UNDINE':'운디네','SALAMANDER':'샐러맨더','GNOME':'노움','SYLPH':'실피드','ICE':'얼음'}
SPIN = lambda s: {'EARTH':540,'ROCK':540,'GNOME':540,'NATURE':540,'GOLD':900,'CHAOS':720,'RUNE':360}.get(s, 0)
SPEED = lambda s: {'SHOCK':2.2,'WIND':1.7,'SYLPH':1.7,'EARTH':1.0,'ROCK':1.0,'GNOME':1.0}.get(s, 1.35)
DIM = {'DARK','EARTH','ROCK','GNOME'}

def rgb(c): return ((c>>16)&255, (c>>8)&255, c&255)

bolts = dict(zip(SPIRITS, all_bolts()))
LANE_W, LANE_H = 7*16, 26
COLS, ROWS = 3, 6
W = COLS*LANE_W + (COLS+1)*6
H = ROWS*LANE_H + (ROWS+1)*4
dt = 1/30
FR = 36

class P: pass
lanes = []
for i, s in enumerate(SPIRITS):
    c, r = i % COLS, i // COLS
    lanes.append(dict(s=s, ox=6 + c*(LANE_W+6), oy=4 + r*(LANE_H+4) + 9, parts=[], t=0.0, ang=45.0, k=0, hit=-1, fired=False))

def add_particle(L, x, y, main):
    s = L['s']; col = COL[s]
    p = P(); p.x = x; p.y = y; p.vx = p.vy = p.ay = 0
    p.life = p.left = random.uniform(0.25, 0.5) if main else random.uniform(0.35, 0.7)
    p.size = 2.0 if main else 1.4
    p.col = rgb(col)
    if s in ('FIRE','FLAME','SALAMANDER'): p.vy = -random.uniform(6, 12); p.col = rgb(0xFFC050) if main else rgb(col)
    elif s in ('WATER','UNDINE'): p.vy = random.uniform(2, 5); p.ay = 25
    elif s in ('FROST','ICE'): p.vy = random.uniform(2, 4); p.col = (235, 250, 255) if main else rgb(col)
    elif s in ('WIND','SYLPH'): p.vx = -random.uniform(6, 12)
    elif s == 'SHOCK': p.life = p.left = random.uniform(0.1, 0.25); p.col = (255, 255, 230) if main else rgb(col)
    elif s == 'DARK': p.vy = -random.uniform(2, 5); p.size = 2.2
    elif s in ('EARTH','ROCK','GNOME'): p.vy = -random.uniform(1, 4); p.ay = 30
    elif s == 'CHAOS': p.col = random.choice([(255,90,120),(255,213,74),(85,224,255),(176,112,255)])
    elif s == 'GOLD': p.col = (255, 240, 160) if main else rgb(col)
    else: p.vy = -random.uniform(2, 5)
    L['parts'].append(p)

def frame_img(f):
    img = Image.new('RGBA', (W, H), (18, 16, 15, 255))
    # 바닥
    for L in lanes:
        for k in range(7):
            img.alpha_composite(floor[(k + L['oy']) % 3], (L['ox'] + k*16, L['oy']))
    big = img.resize((W*Z, H*Z), Image.NEAREST)
    d = ImageDraw.Draw(big)
    add = np.zeros((H*Z, W*Z, 3), dtype=np.int32)    # 빛 섞기 층
    norm = Image.new('RGBA', big.size, (0, 0, 0, 0))   # 보통 층
    nd = ImageDraw.Draw(norm)
    for L in lanes:
        s = L['s']
        d.text(((L['ox']+1)*Z, (L['oy']-9)*Z), KO[s], font=FONT, fill=rgb(COL[s]) + (255,))
        t = f*dt
        start, end = L['ox'] + 6, L['ox'] + LANE_W - 14
        fly = (end - start) / (240*SPEED(s))
        y = L['oy'] + 2
        if t < fly:
            x = start + (end - start) * t/fly
            ang = 45 + SPIN(s) * t        # 오른쪽으로 날 때 시작 각 45도
            # 궤도 입자
            L['acc'] = L.get('acc', 0) + dt
            interval = 0.008 if s in STRONG else 0.012
            while L['acc'] > interval * 3.0:    # 화면 흉내라 조금 덜 뿌림
                L['acc'] -= interval * 3.0
                L['k'] += 1
                add_particle(L, x + 6, y + 6, L['k'] % 2 == 0)
            spr = bolts[s].resize((12*Z, 12*Z), Image.NEAREST).rotate(-ang, resample=Image.NEAREST, expand=True)
            cx, cy = (x + 6)*Z, (y + 6)*Z
            big.alpha_composite(spr, (int(cx - spr.width/2), int(cy - spr.height/2)))
        elif t < fly + 0.4:
            # 닿은 자리: 빛줄기 6개 + 튀는 입자
            if not L['fired']:
                L['fired'] = True
                for _ in range(8 if s in STRONG else 5): 
                    add_particle(L, end + 6 + random.uniform(-3, 3), y + 6 + random.uniform(-3, 3), True)
            p = (t - fly) / 0.4
            R = (14 if s in STRONG else 10) * (1 - abs(p*2 - 1)) * 1.2
            cx, cy = (end + 6)*Z, (y + 6)*Z
            col = np.array(rgb(COL[s]))
            lay = Image.new('L', big.size, 0); ld = ImageDraw.Draw(lay)
            for k in range(6):
                a = k*math.pi/3 + 0.3
                ld.line((cx, cy, cx + math.cos(a)*R*Z, cy + math.sin(a)*R*Z), fill=200, width=max(1, Z))
            ld.ellipse((cx - R*Z*0.35, cy - R*Z*0.35, cx + R*Z*0.35, cy + R*Z*0.35), fill=220)
            m = np.array(lay)[..., None] / 255.0
            add += (m * col).astype(np.int32)
        # 입자 갱신·그리기
        alive = []
        for pp in L['parts']:
            pp.left -= dt
            if pp.left <= 0: continue
            pp.vy += pp.ay*dt; pp.x += pp.vx*dt; pp.y += pp.vy*dt
            k = pp.left/pp.life; sz = pp.size*k
            if sz >= 0.4:
                x0, y0 = (pp.x - sz/2)*Z, (pp.y - sz/2)*Z
                if s in DIM:
                    nd.rectangle((x0, y0, x0 + sz*Z, y0 + sz*Z), fill=pp.col + (int(230*k),))
                else:
                    x0i, y0i = int(x0), int(y0); x1i, y1i = int(x0 + sz*Z), int(y0 + sz*Z)
                    add[max(0,y0i):max(0,y1i), max(0,x0i):max(0,x1i)] += np.array(pp.col)
            alive.append(pp)
        L['parts'] = alive
        if t >= fly + 0.9:
            pass
    big.alpha_composite(norm)
    arr = np.array(big)[..., :3].astype(np.int32) + add
    out = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'))
    return out

random.seed(3)
frames = [frame_img(f) for f in range(FR)]
frames[0].save('/home/claude/work/bolt/bolts_flight.gif', save_all=True, append_images=frames[1:], duration=int(dt*1000*1.6), loop=0)
frames[5].save('/home/claude/work/bolt/bolts_flight_still.png')
print(W*Z, H*Z)
