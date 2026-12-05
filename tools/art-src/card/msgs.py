import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/items/'
K = 'items.weapon.missiles.pokercard.'
set_keys(M + 'items_ko.properties', {
 K + 'name': '포커 카드',
 K + 'desc': '날을 세운 금속 테두리를 두른 카드 한 벌. 손목을 튕기면 눈으로 좇기 힘들 만큼 빠르게 회전하며 날아갑니다.\n\n어떤 패가 나올지는 던져 봐야 압니다. 최소 피해는 낮지만 최대 피해는 높고, 그 사이 어디든 고르게 나옵니다. 가끔 _에이스_를 뽑으면 최대 피해를 줍니다. 종이라서 금방 닳습니다.'.replace('\n', '\\n'),
 K + 'ace': '에이스!',
})
set_keys(M + 'items.properties', {
 K + 'name': 'poker card',
 K + 'desc': 'A deck of playing cards edged with sharpened metal. A flick of the wrist sends one spinning faster than the eye can follow.\n\nYou never know what hand you will draw: the minimum damage is low but the maximum is high, and anything in between is equally likely. Now and then you draw an _ace_ for maximum damage. Being paper, they wear out quickly.'.replace('\n', '\\n'),
 K + 'ace': 'Ace!',
})
print('done')
