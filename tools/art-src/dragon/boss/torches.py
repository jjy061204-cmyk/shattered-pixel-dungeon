# 25층 고룡 보스 방 횃불 (입장 컷씬에서 차례로 켜짐)
#  environment/custom_tiles/dragon_torch.png — 16x32 칸 넷: 벽 횃불 꺼짐 · 켜짐 · 용암 화로 기둥 꺼짐 · 켜짐
#  벽 횃불: 북쪽 흰 대리석 벽 면(아래 16줄)에 금 받침대 + 감은 횃대. 불꽃은 게임 안 불꽃 입자(원작 감옥 횃불처럼)
#  화로 기둥: 양옆 용암 수로에서 솟은 흰 대리석 기둥 + 금 화로. 아래 칸(용암 칸)에 서고 위 칸으로 솟음
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from PIL import Image
from px2 import PAL, render, draw, grid

A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', '..', 'core', 'src', 'main', 'assets') + '/'
PAL.update({
    'a': (255, 214, 120),   # 달아오른 금
    'e': (120, 40, 22),     # 타다 남은 숯 (빨강 기)
    'z': (70, 44, 34),      # 숯 어둠
    'Z': (40, 28, 24),
})

# 벽 횃불 (16x16, 아래 칸)
SCONCE = grid([
    "................",
    "................",
    "......zZZz......",
    ".....zZzzZz.....",
    ".....ZzkkzZ.....",
    "......zZZz......",
    "......YyyY......",
    ".......oo.......",
    "......YLlY......",
    ".....yoLloy.....",
    "....Yy.Ll.yY....",
    "....yYyyyyYy....",
    ".....oyOOyo.....",
    "......oyyo......",
    ".......oo.......",
    "................",
])
SCONCE_LIT = grid([
    "................",
    "................",
    "......RFFR......",
    ".....RFffFR.....",
    ".....FfffaF.....",
    "......eFFe......",
    "......YaaY......",
    ".......yo.......",
    "......YLlY......",
    ".....yaLlay.....",
    "....Ya.Ll.aY....",
    "....yYaayaYy....",
    ".....oyOOyo.....",
    "......oyyo......",
    ".......oo.......",
    "................",
])

# 화로 기둥 (16x32): 0~3 불꽃 자리, 4~9 화로, 10~25 기둥, 26~29 받침, 30~31 용암에 잠김
POST = grid([
    "................",
    "................",
    "................",
    "................",
    "...OyyyyyyyyO...",
    "...yzZzZzZzZy...",
    "....oyYyyYyo....",
    ".....oyyyyo.....",
    "......oyyo......",
    ".......yy.......",
    "......YyyY......",
    "......wWWs......",
    "......wWWs......",
    "......wWws......",
    "......wWWs......",
    "......YyyO......",
    "......wWWs......",
    "......wWWs......",
    "......wWws......",
    "......wWWs......",
    "......wWWs......",
    "......YyyO......",
    "......wWWs......",
    "......wWWs......",
    "......wWws......",
    ".....YyyyyO.....",
    ".....wWWWws.....",
    "....swWWWwss....",
    "....sswwwsSS....",
    "....SSssSSSS....",
    ".....eekkee.....",
    "................",
])
POST_LIT = [r for r in POST]
POST_LIT[4] = "...OaaYaaYaaO..."
POST_LIT[5] = "...yeFfFfFfey..."
POST_LIT[6] = "....oyYaaYyo...."
POST_LIT[10] = "......YaaY......"
POST_LIT[15] = "......YayO......"
POST_LIT[21] = "......YayO......"
POST_LIT[25] = ".....YaaayO....."

def frame(rows, oy):
    c = draw({}, rows, 0, oy)
    return render(c, 16, 32)

def main():
    fr = [frame(SCONCE, 16), frame(SCONCE_LIT, 16), frame(POST, 0), frame(POST_LIT, 0)]
    sheet = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
    for i, f in enumerate(fr): sheet.alpha_composite(f, (i * 16, 0))
    out = sys.argv[1] if len(sys.argv) > 1 else A + 'environment/custom_tiles/dragon_torch.png'
    sheet.save(out)
    print('saved', out)

if __name__ == '__main__':
    main()
