# 운명의 딜러 뽑기 3차 추가 그림 (12-07 밤)
#  - 로열 카지노 3성 음식 3종 → items.png 45줄(0부터 44) 14~16칸
#  - 폭풍의 성 5성 3종 · 스팀펑크 5성 2종 · 태엽식 강화 외골격 → items.png 46줄(0부터 45) 1~6칸
#  - 원작 아이템 문법은 icons3.py와 같음 (반투명 외곽선, 대각선 자루)
# 실행: python3 icons5.py [preview]
import sys
from PIL import Image
import icons4  # 팔레트(폭풍·스팀펑크 색)를 icons3.PAL에 더해 둠
from icons3 import build, A
from icons4 import g

# 포춘 쿠키: 반달처럼 접힌 노릇한 쿠키, 가운데 틈으로 빨간 글씨의 흰 쪽지
COOKIE = g(
 "................",
 "................",
 "................",
 "................",
 "......tTTTt.....",
 "....tTTAATTTt...",
 "...tTAATTTTTTt..",
 "..tTATTTBBTTTTt.",
 "..TTTTBSSSBTTTb.",
 "..tTTBSRSRSBTt..",
 "...bTTBSSSBTb...",
 "....bbTTBTTb....",
 "......bbbb......",
)

# 금박 초콜릿 코인: 칩 무늬가 새겨진 금박 동전, 오른쪽 위를 한 입 베어 물어 초콜릿이 드러남
CHOCO = g(
 "................",
 "................",
 "................",
 ".....GGGGG......",
 "....GYYYYYGn....",
 "...GYGYYYGon....",
 "...GYYGGYon.....",
 "...GYGYYGYon....",
 "...GYYGGYYGg....",
 "...gGYYYYYGg....",
 "....gGGGGGgH....",
 ".....gHHHHH.....",
)

# VIP 스테이크: 금테 두른 흰 접시 위의 두툼한 스테이크(석쇠 자국), 초록 허브
STEAK = g(
 "................",
 "................",
 "................",
 ".......LW.......",
 "....cCCCLWo.....",
 "...cCnCCnLo.E...",
 "..cCCnCCnCco.Ee.",
 "..oCnCCnCCcoE...",
 ".LoocCnCCcooL...",
 "GWWoocccccooWWG.",
 "GLWWWoooooWWWLG.",
 ".GLLWWWWWWWLLG..",
 "..GGGLLLLLLGG...",
 "....GGGGGGG.....",
)

# 뇌신의 투창: 가는 흑철 자루, 금 끈, 번개 갈래 모양 창끝
JAVELIN = g(
 ".............Z..",
 "............ZzW.",
 "...........ZzLz.",
 "..........zLQ...",
 ".........GgZ....",
 "........QxG.....",
 ".......Qx.......",
 "......Qx........",
 ".....Qx.........",
 "....Qx..........",
 "...Qx...........",
 "..Gg............",
 ".Qx.............",
 ".J..............",
)

# 폭풍 방벽: 먹구름빛 강철 큰 방패(은 테·리벳), 가운데 번개 문장
AEGIS = g(
 "..LLLLLLLLLLL...",
 ".LQQQQQQQQQQJL..",
 ".LQJQQQQQQJQJL..",
 ".LQQQQQZzQQQJL..",
 ".LQQQQZzQQQQJL..",
 ".LQQQZzzzzQQJL..",
 ".LQQQQQzZQQQJL..",
 ".LQQQQzZQQQQJL..",
 ".LQJQQzQQQJQJL..",
 "..LQQQQQQQQJL...",
 "..LQQQQQQQQJL...",
 "...LQQQQQQJL....",
 "....LQQQQJL.....",
 ".....LJJJL......",
 "......LLL.......",
)

# 그림자 송곳: 바늘처럼 가는 검은 날(보랏빛 날끝), 작은 흑철 날밑, 검은 손잡이와 보라 보석 폼멜
STILETTO = g(
 "..............V.",
 ".............VF.",
 "............fF..",
 "...........fF...",
 "..........fF....",
 ".........fF.....",
 "........fF......",
 ".......fF.......",
 "....Q.fF........",
 ".....JJ.........",
 "....xQJQ........",
 "...xx..Q........",
 "..xx............",
 ".Vx.............",
 ".V..............",
)

# 용광로 도끼: 쇠 자루, 두툼한 구리 도끼머리 가운데 불타는 용광로 창(주황빛), 굴뚝
FURNACE = g(
 "................",
 ".........KK.....",
 "......o.cDK.....",
 ".....oocCCCa....",
 "....occCKKKCaW..",
 "...occKCARKCCLW.",
 "...occKRAAKCCLW.",
 "...occCKKKCCLW..",
 "....occcCCCLW...",
 ".....oo.LDcW....",
 "........LD......",
 ".......LD.......",
 "......LD........",
 ".....LD.........",
 "....LD..........",
 "...cO...........",
)

# 압력 랜스: 긴 원뿔 창날(강철), 자루의 황동 증기 실린더와 압력 관, 손 보호대
LANCE = g(
 "...............W",
 "..............WL",
 ".............WLD",
 "............WLDK",
 "...........WLDK.",
 "..........WLDK..",
 ".........aLDK...",
 "........aAaK....",
 ".......aAaO.....",
 "......SOaO......",
 ".....LDO........",
 "....aAa.........",
 "...aAaO.........",
 "..LD.O..........",
 ".LD.............",
 ".O..............",
)

# 태엽식 강화 외골격: 황동 뼈대 두 줄과 관절, 가운데 톱니바퀴, 등 쪽 태엽 열쇠, 구리 피스톤
EXO = g(
 ".......aAa......",
 "........a.......",
 "...aA..aAa..Aa..",
 "...OaAaAOAaAaO..",
 "....c..OaO..c...",
 "....c.aAaAa.c...",
 "...aAaAOxOAaAa..",
 "...Oa.aAaAa.aO..",
 "....c..OaO..c...",
 "....C...a...C...",
 "...aAa..a..aAa..",
 "...OaO.aAa.OaO..",
 "....c...O...c...",
 "...aAa.....aAa..",
 "...OOO.....OOO..",
)

FOODS = [COOKIE, CHOCO, STEAK]
ROW4 = [JAVELIN, AEGIS, STILETTO, FURNACE, LANCE, EXO]

if __name__ == '__main__':
    fims = [build(r) for r in FOODS]
    wims = [build(r) for r in ROW4]
    if len(sys.argv) > 1 and sys.argv[1] == 'preview':
        allims = fims + wims
        out = Image.new('RGBA', (len(allims) * 18 + 2, 20), (58, 48, 40, 255))
        for i, im in enumerate(allims):
            out.alpha_composite(im, (2 + i * 18, 2))
        out.resize((out.width * 6, out.height * 6), Image.NEAREST).save('/tmp/icons5_preview.png')
    else:
        sheet = Image.open(A).convert('RGBA')
        if sheet.height < 736:
            big = Image.new('RGBA', (256, 736), (0, 0, 0, 0)); big.paste(sheet, (0, 0)); sheet = big
        for i, im in enumerate(fims):
            x, y = (13 + i) * 16, 44 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        for i, im in enumerate(wims):
            x, y = i * 16, 45 * 16
            sheet.paste(Image.new('RGBA', (16, 16), (0, 0, 0, 0)), (x, y)); sheet.alpha_composite(im, (x, y))
        sheet.save(A)
        print('wrote', len(fims) + len(wims))
