# 선택 화면(기사단장·마도사)을 나노바나나로 뽑을 때 첨부할 그림 셋 (12-25)
#  1_구도.png  : 16:9 화면에서 인물의 크기와 자리 (밝은 띠 = 세로 휴대폰에서 보이는 폭, 가운데 25%)
#  2_화풍_결투자.png · 3_화풍_성직자.png : 원작 선택 화면 그림 두 장을 두 배로 키운 것 (여성·남성, 천·판금 채색 기준)
import os
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'splashes')
def guide():
    S = 2; W, H = 1600 * S, 900 * S; im = Image.new('RGB', (W, H), (126, 131, 138)); d = ImageDraw.Draw(im); X = lambda v: v * S
    d.rectangle((X(600), 0, X(1000), H), fill=(158, 163, 170)); d.rectangle((0, X(760), X(600), H), fill=(112, 117, 124)); d.rectangle((X(600), X(760), X(1000), H), fill=(142, 147, 154)); d.rectangle((X(1000), X(760), W, H), fill=(112, 117, 124))
    c = (64, 69, 77); P = lambda pts: d.polygon([(X(a), X(b)) for a, b in pts], fill=c)
    def limb(pts, w):
        d.line([(X(a), X(b)) for a, b in pts], fill=c, width=X(w), joint='curve')
        for a, b in pts: d.ellipse((X(a - w / 2.), X(b - w / 2.), X(a + w / 2.), X(b + w / 2.)), fill=c)
    d.ellipse((X(757), X(36), X(843), X(146)), fill=c); limb([(800, 130), (800, 180)], 44)
    P([(704, 186), (760, 166), (840, 166), (896, 186), (882, 300), (862, 400), (874, 480), (726, 480), (738, 400), (718, 300)])
    limb([(712, 206), (686, 330), (694, 446)], 46); limb([(888, 206), (914, 330), (906, 446)], 46)
    limb([(762, 480), (748, 650), (742, 826)], 66); limb([(838, 480), (852, 650), (858, 826)], 66)
    P([(706, 832), (776, 832), (778, 864), (690, 864)]); P([(824, 832), (894, 832), (910, 864), (822, 864)])
    im.resize((1600, 900), Image.LANCZOS).save(os.path.join(HERE, '1_구도.png'))
for a, b in (('duelist.jpg', '2_화풍_결투자.png'), ('cleric.jpg', '3_화풍_성직자.png')):
    Image.open(os.path.join(SP, a)).convert('RGB').resize((1600, 900), Image.LANCZOS).save(os.path.join(HERE, b))
guide()
