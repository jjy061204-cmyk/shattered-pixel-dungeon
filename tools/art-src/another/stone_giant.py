# 대지학파 '바위 거인'(12-26) — 원작 골렘 도트의 빛깔만 흙빛 바위와 이끼로 → sprites/stone_giant.png
import os
from PIL import Image
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../core/src/main/assets/sprites/')
MAP = {(51, 44, 43): (104, 80, 54), (102, 90, 87): (182, 150, 108), (89, 79, 76): (152, 122, 84), (72, 63, 61): (126, 98, 66), (10, 8, 7): (44, 31, 20), (197, 163, 1): (150, 186, 78), (165, 102, 7): (98, 134, 50)}
i = Image.open(A + 'golem.png').convert('RGBA'); i.putdata([MAP.get(p[:3], p[:3]) + (p[3],) if p[3] else p for p in i.getdata()]); i.save(A + 'stone_giant.png')
