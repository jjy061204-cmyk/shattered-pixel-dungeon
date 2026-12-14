# 고룡의 둥지 문구 (한/영). 실행하면 messages 파일에 넣음
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys

MSG = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
KO, EN = {}, {}
def p(k, ko, en): KO[k] = ko; EN[k] = en

R = 'levels.routes.'
p(R + 'halls_dragon_ruins', '고룡의 둥지', 'Ancient Dragon\'s Nest')
p(R + 'halls_dragon_ruins_desc', '흰 대리석과 금으로 지은 고대 신전 깊은 곳, 거대한 비늘이 깔린 둥지에서 뜨거운 숨결이 불어옵니다. 갇혀 있던 고대의 신이 이곳에 잠든 고룡의 꿈을 손아귀에 넣었다고 합니다.\n\n용암 수로가 길을 가르고, 검은 촉수가 뒤덮은 바닥에서는 상처가 아물지 않습니다.',
  'Deep within an ancient temple of white marble and gold, hot breath rises from a nest paved with enormous scales. They say the imprisoned old god has seized the dreams of the ancient dragon sleeping here.\n\nLava channels split the paths, and wounds will not close on floors smothered by black tendrils.')

L = 'levels.dragonruinslevel.'
p(L + 'lava_name', '용암 수로', 'lava channel')
p(L + 'lava_desc', '금빛으로 끓어오르는 용암이 돌 수로를 따라 흐릅니다. 걸어 들어갈 수는 없지만, 밀려 떨어지면 크게 데고 불이 붙습니다. 날아다니는 것들은 그 위를 지나갑니다.',
  'Lava boils golden along a stone channel. You cannot walk into it, but anyone shoved in is badly burned and set alight. Flying creatures pass over it.')
p(L + 'lava_block', '끓어오르는 용암 수로다. 들어갈 수 없다.', 'A boiling lava channel. You can\'t go in there.')
p(L + 'lava_burn', '용암에 빠졌다! 온몸이 타오르며 가장자리로 겨우 기어 나왔다.', 'You fall into the lava! You crawl out at the edge, ablaze.')
p(L + 'lava_kill', '용암 속에서 타 버렸다...', 'You burned away in the lava...')
p(L + 'water_name', '맑은 성수 샘', 'clear sacred spring')
p(L + 'water_desc', '신전 바닥 틈에서 솟는 차갑고 맑은 샘입니다. 물 밑에 가라앉은 금박이 이따금 반짝입니다.', 'A cold, clear spring welling up through the temple floor. Sunken gold leaf glints beneath the surface now and then.')
p(L + 'grass_name', '금빛 이끼', 'gold moss')
p(L + 'high_grass_name', '잿더미', 'ash heap')
p(L + 'high_grass_desc', '용의 숨결에 타고 남은 흰 재가 수북이 쌓였습니다. 시야를 가리고, 불이 붙으면 활활 탑니다.', 'Piles of white ash left by dragon breath. They block sight and blaze up when lit.')
p(L + 'statue_name', '기둥', 'pillar')
p(L + 'statue_desc', '용의 뼈를 깎아 세운 흰 기둥입니다. 금으로 맹약의 문양이 새겨져 있습니다.', 'A white pillar carved from dragon bone, inlaid with the gold sigil of a pact.')
p(L + 'wall_deco_name', '금빛 룬 벽', 'gold rune wall')
p(L + 'wall_deco_desc', '흰 대리석 벽에 금으로 새긴 룬이 희미하게 빛납니다. 이차원의 성소에서 본 것과 같은 글자입니다.', 'Gold runes engraved in the white marble glimmer faintly. The same script you saw in the otherworldly sanctuary.')
p(L + 'floor_desc', '용의 비늘처럼 엇갈려 깔린 흰 돌바닥입니다.', 'A white stone floor laid in overlapping rows like dragon scales.')
p(L + 'corrupt_name', '요그의 타락', 'Yog\'s corruption')
p(L + 'corrupt_desc', '검보라 촉수가 바닥을 뒤덮고 꿈틀거립니다. 이 위에 서 있는 동안은 누구든 자연 회복과 치유가 멈춥니다.',
  'Black-violet tendrils smother the floor and writhe. While standing on it, no one regenerates or heals.')
p(L + 'mural_name', '벽화', 'mural')
MURALS = [
    ('흰 대리석 위에 금선으로 그린 벽화입니다. 왕관을 쓴 사람들이 거대한 용 앞에 무릎을 꿇고 있습니다. 용은 고개를 숙여 그들을 내려다봅니다.',
     'A mural drawn in gold lines on white marble. Crowned figures kneel before an enormous dragon, which bows its head to look down at them.'),
    ('왕과 고룡이 서로 손과 발톱을 맞대고 있습니다. 둘 사이에 검 한 자루가 빛납니다. 아래에 "맹약"이라는 글자가 새겨져 있습니다.',
     'A king and the ancient dragon press hand to claw. A single sword shines between them. Below is carved the word "Pact".'),
    ('고대인들이 고룡과 함께 신전을 짓고 있습니다. 용은 숨결로 돌을 녹이고, 사람들은 그 위에 금을 입힙니다.',
     'The ancients build the temple alongside the dragon. It melts stone with its breath while people gild it with gold.'),
    ('고룡이 몸을 둥글게 말고 깊은 잠에 들었습니다. 둘레에 알 둥지가 그려져 있고, 사람들은 등불을 들고 조용히 물러납니다.',
     'The ancient dragon curls up in deep sleep. Egg nests surround it, and people withdraw quietly, lanterns in hand.'),
    ('사람들이 잠든 고룡의 둥지 위로 신전의 문을 닫고 있습니다. 문에는 금빛 룬 원이 새겨져 있습니다.',
     'People close the temple doors over the sleeping dragon\'s nest. A circle of gold runes is carved on the doors.'),
    ('왕의 검이 빛기둥 속에 봉인되어 먼 곳으로 옮겨집니다. 글귀: "왕이 될 자가 올 때까지."',
     'The king\'s sword is sealed within a pillar of light and carried far away. The inscription: "Until one worthy of the crown arrives."'),
    ('위쪽에 드워프들이 그려져 있습니다. 그들은 거대한 눈을 가진 무언가를 땅속 깊이 가두고 있습니다.',
     'Dwarves are drawn at the top. They are sealing something with a great eye deep underground.'),
    ('땅속에 갇힌 눈에서 검은 실 같은 것이 아래로, 더 아래로 뻗어 내려옵니다. 실은 신전의 문틈으로 스며듭니다.',
     'Black threads stretch down and further down from the imprisoned eye, seeping in through the temple\'s doors.'),
    ('잠든 고룡의 꿈속으로 검은 실이 파고듭니다. 고룡의 눈꺼풀이 떨리고 있습니다. 그림 일부가 검게 긁혀 지워져 있습니다.',
     'The black threads burrow into the sleeping dragon\'s dreams. Its eyelids tremble. Part of the mural has been scratched out in black.'),
    ('고룡의 이마에 낯선 눈이 박혀 있습니다. 금선은 여기서 끊기고, 그 뒤는 검은 촉수 그림으로 덧칠되어 있습니다.',
     'A strange eye is lodged in the dragon\'s brow. The gold lines break off here; the rest is painted over with black tendrils.'),
    ('고룡이 괴로워하며 몸부림칩니다. 그 아래에서 용을 숭배하던 무녀들이 이마의 눈을 향해 절하고 있습니다.',
     'The dragon writhes in torment. Below, its priestesses bow not to the dragon but to the eye in its brow.'),
    ('마지막 벽화는 비어 있습니다. 금선으로 테두리만 그려져 있고, 한가운데에 검을 든 작은 사람 하나가 서 있습니다.',
     'The final mural is empty, framed in gold. In its center stands a single small figure holding a sword.'),
]
for i, (ko, en) in enumerate(MURALS): p(L + 'mural_%d' % i, ko, en)
p('levels.dragonruinslevel$lavaburn.name', '용암', 'lava')
p('levels.dragonruinslevel$lavaburn.rankings_desc', '용암에 타 죽음', 'Burned in lava')

M = 'actors.mobs.dragonnestmobs$'
p(M + 'dragonpriestess.name', '용 숭배 무녀', 'dragon priestess')
p(M + 'dragonpriestess.desc', '금실 장식을 단 흰 예복의 무녀입니다. 한때는 고룡을 섬겼지만, 지금은 고룡 이마의 낯선 눈에게 노래를 바칩니다.\n\n노래로 적을 홀리고, 짧게 순간이동해 다가옵니다. 떠난 자리에는 불씨가 남습니다.',
  'A priestess in white vestments trimmed with gold thread. She once served the ancient dragon; now she sings to the strange eye in its brow.\n\nShe charms foes with her song and closes in with short blinks, leaving embers where she stood.')
p(M + 'wyvern.name', '와이번', 'wyvern')
p(M + 'wyvern.desc', '흰 비늘에 금빛 날개막을 가진 작은 비룡입니다. 둥지 위를 맴돌며 침입자를 노립니다.\n\n가까이(3칸 안 직선)에 적이 있으면 숨을 들이마셔 불이 지나갈 칸을 드러낸 뒤, 다음 순간 그 칸들에 불을 뿜습니다. 표시된 칸을 벗어나면 피할 수 있습니다.',
  'A small drake with white scales and golden wing membranes. It circles above the nest, hunting intruders.\n\nWhen a foe is close (within 3 cells in a straight line), it inhales, revealing the cells its fire will sweep, then breathes flame on them. Step out of the marked cells to dodge.')
p(M + 'wyvern.inhale', '와이번이 숨을 깊이 들이마신다!', 'The wyvern takes a deep breath!')
p(M + 'wyvern.breath_kill', '와이번의 불 숨결에 타 버렸다...', 'You were burned away by the wyvern\'s breath...')
p(M + 'wyvern$breath.name', '와이번의 불 숨결', 'wyvern breath')
p(M + 'wyvern$breath.rankings_desc', '와이번의 불 숨결에 타 죽음', 'Burned by wyvern breath')
p(M + 'dragonkinhunter.name', '용인 사냥꾼', 'dragonkin hunter')
p(M + 'dragonkinhunter.desc', '흰 비늘 위에 금 가면을 쓴 용인 사냥꾼입니다. 둥지를 지키며 멀리서 불화살을 날립니다.\n\n가까이 붙으면 물러나며 거리를 벌립니다. 불화살에 맞으면 잠시 불이 붙습니다.',
  'A dragonkin hunter with white scales and a golden mask. It guards the nest, loosing fire arrows from afar.\n\nIt backs away when you close in. Its arrows can set you briefly ablaze.')
p(M + 'whelp.name', '새끼 비룡', 'drake whelp')
p(M + 'whelp.desc', '알 둥지에서 막 깨어난 새끼 비룡입니다. 작지만 사납고, 먹잇감을 보면 높이 뛰어올라 덮칩니다.',
  'A drake whelp freshly hatched from an egg nest. Small but vicious, it leaps high to pounce on prey.')
p(M + 'eggnest.name', '알 둥지', 'egg nest')
p(M + 'eggnest.desc', '금빛 무늬가 새겨진 흰 알들이 지푸라기 둥지에 놓여 있습니다. 때때로 새끼 비룡이 알을 깨고 나옵니다.\n\n불에 닿으면 알이 데워져 오히려 더 빨리 깨어납니다.',
  'White eggs patterned with gold rest in a straw nest. Every so often a drake whelp breaks free.\n\nFire warms the eggs and makes them hatch even faster.')
p(M + 'eggnest.on_death', '알 둥지가 부서졌다!', 'The egg nest is destroyed!')
p(M + 'bonedragon.name', '용골 망령', 'bone dragon wraith')
p(M + 'bonedragon.desc', '살이 다 떨어져 뼈만 남은 용이 붉은 넋불을 눈에 품고 일어섰습니다. 몸집이 커서 머리와 꼬리가 두 칸을 차지합니다.\n\n걸음은 느리지만 뼈가 단단해 웬만한 공격은 튕겨 냅니다. 꼬리를 쳐도 몸통이 함께 다칩니다.',
  'A dragon stripped to bare bone rises, red soul-fire in its eyes. It is so large that its head and tail take up two tiles.\n\nIt moves slowly, but its bones are hard enough to turn aside most blows. Striking the tail wounds the whole body.')
p(M + 'bonetail.name', '용골 망령의 꼬리', 'bone dragon wraith\'s tail')
p(M + 'bonetail.desc', '용골 망령의 등뼈에 이어진 꼬리입니다. 여기에 입힌 피해는 몸통으로 그대로 이어집니다.\n\n머리에서 떨어져 꼬리 곁에만 서 있으면, 칼날 같은 꼬리 끝으로 후려칩니다.',
  'The tail joined to the bone dragon wraith\'s spine. Damage dealt here carries straight through to the body.\n\nStand beside the tail but away from the head, and it will lash you with its bladed tip.')

if __name__ == '__main__':
    for pre, f in (('levels.', 'levels/levels'), ('actors.', 'actors/actors')):
        set_keys(MSG + f + '_ko.properties', {k: v for k, v in KO.items() if k.startswith(pre)})
        set_keys(MSG + f + '.properties', {k: v for k, v in EN.items() if k.startswith(pre)})
    print(len(KO))
