# 운명의 딜러 뽑기 2차: 5성 전용 장비 6종 추가, 장비 픽업 배너 2개 추가, 도감 전용 목록 — 한국어·영어
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'

def both(file, ko, en):
    set_keys(M + file + '_ko.properties', ko)
    set_keys(M + file + '.properties', en)

G = 'items.gacha.gacha.'
AS = 'items.weapon.melee.aceofspades.'
QH = 'items.weapon.melee.queenofhearts.'
DN = 'items.weapon.melee.doubleornothing.'
RS = 'items.weapon.melee.rouletteshield.'
LS = 'items.weapon.melee.luckyseven.'
PF = 'items.armor.pokerface.'
BL = 'items.armor.pokerface$bluff.'
FIVE = '\n\n_5성 뽑기에서만 나오는 전용 장비입니다._'
FIVE_EN = '\n\n_A 5-star exclusive found only in draws._'
both('items/items', {
 G+'banner_roulette': '황금 룰렛',
 G+'banner_lounge': 'VIP 라운지',
 G+'tag_roulette': '픽업',
 G+'tag_lounge': '픽업',
 AS+'name': '스페이드 에이스',
 AS+'desc': '스페이드 에이스를 새긴 검은 낫입니다. 도박사들 사이에서 이 카드는 죽음의 카드로 통합니다.' + FIVE,
 AS+'stats_desc': '이 무기로 쳐서 체력이 _25%_ 이하로 남은 적은 _30%_ 확률로 그 자리에서 쓰러집니다. 보스와 중간 보스에게는 통하지 않습니다. 대신 기본 최대 피해가 조금 낮습니다.',
 AS+'execute': '데스!',
 QH+'name': '하트 퀸',
 QH+'desc': '하트 여왕의 홀입니다. 끝에 박힌 붉은 하트가 맞은 적의 생명력을 빨아들여 주인에게 돌려줍니다.' + FIVE,
 QH+'stats_desc': '이 무기로 준 피해의 _15%_만큼 체력을 되찾습니다(적의 남은 체력을 넘는 몫은 셈하지 않음). 대신 기본 최대 피해가 조금 낮습니다.',
 DN+'name': '더블 오어 낫싱',
 DN+'desc': '양날에 커다란 금화가 박힌 큰 도끼입니다. 휘두를 때마다 금화가 뒤집히며 판돈을 정합니다.' + FIVE,
 DN+'stats_desc': '칠 때마다 동전을 던집니다. 앞면이면 피해가 _2배_, 뒷면이면 _절반_이 됩니다. 대신 기본 최대 피해가 조금 낮습니다.',
 DN+'win': '더블!',
 DN+'lose': '낫싱…',
 RS+'name': '룰렛',
 RS+'desc': '룰렛판을 통째로 떼어 금테를 두른 큰 방패입니다. 휘두르면 판이 돌아가며 공이 칸을 고릅니다.' + FIVE,
 RS+'stats_desc': '이 방패는 공격을 막아 내 방어력이 _%d_ 오릅니다. 칠 때마다 판이 돕니다: _빨강_(18/37)이면 적에게 불이 붙고, _검정_(18/37)이면 적이 4턴 동안 약해지며, _초록 0_(1/37)이면 피해가 _5배_가 됩니다.',
 RS+'typical_stats_desc': '이 방패는 공격을 막아 내 방어력이 보통 _%d_ 오릅니다. 칠 때마다 판이 돕니다: _빨강_(18/37)이면 적에게 불이 붙고, _검정_(18/37)이면 적이 4턴 동안 약해지며, _초록 0_(1/37)이면 피해가 _5배_가 됩니다.',
 RS+'green': '그린!',
 RS+'red': '레드!',
 RS+'black': '블랙!',
 LS+'name': '럭키 세븐',
 LS+'desc': '창날이 숫자 7 모양으로 휘어진 언월도입니다. 운이 좋은 날에는 한 번의 찌르기로 판을 끝냅니다.' + FIVE,
 LS+'stats_desc': '이 무기는 두 칸 떨어진 적까지 닿지만 휘두르는 속도가 느립니다. 칠 때마다 _7%_ 확률로 _럭키 세븐_: 피해가 _7배_가 됩니다(보스·중간 보스에게는 3배). 대신 기본 최대 피해가 조금 낮습니다.',
 LS+'lucky': '럭키 세븐!',
 PF+'name': '포커 페이스',
 PF+'desc': '속을 읽을 수 없는 하얀 가면을 가슴에 단 도박사의 외투입니다. 입은 사람의 움직임을 상대가 좀처럼 내다보지 못합니다.\n\n회피가 _20%_ 늘어납니다. 적의 공격을 피하면 _블러프_가 생겨 다음 공격의 피해가 _50%_ 늘어납니다(한 번, 겹치지 않음).' + FIVE,
 PF+'bluff': '블러프!',
 PF+'call': '콜!',
 BL+'name': '블러프',
 BL+'desc': '포커 페이스를 입고 적의 공격을 피해 냈습니다. 다음 공격의 피해가 50% 늘어납니다.',
}, {
 G+'banner_roulette': 'Golden Roulette',
 G+'banner_lounge': 'VIP Lounge',
 G+'tag_roulette': 'PICK-UP',
 G+'tag_lounge': 'PICK-UP',
 AS+'name': 'Ace of Spades',
 AS+'desc': 'A black scythe engraved with the ace of spades. Among gamblers, this card is known as the death card.' + FIVE_EN,
 AS+'stats_desc': 'An enemy left at _25%_ health or less by a hit from this weapon has a _30%_ chance to fall on the spot. This does not work on bosses or minibosses. In exchange, its base maximum damage is slightly lower.',
 AS+'execute': 'Death!',
 QH+'name': 'Queen of Hearts',
 QH+'desc': 'The scepter of the queen of hearts. The red heart at its tip drinks the life of whatever it strikes and returns it to its owner.' + FIVE_EN,
 QH+'stats_desc': 'You regain health equal to _15%_ of the damage this weapon deals (damage beyond the enemy\'s remaining health does not count). In exchange, its base maximum damage is slightly lower.',
 DN+'name': 'Double or Nothing',
 DN+'desc': 'A greataxe with a huge gold coin set into each blade. The coins flip with every swing to set the stakes.' + FIVE_EN,
 DN+'stats_desc': 'Every hit flips a coin. Heads deals _double_ damage; tails deals _half_. In exchange, its base maximum damage is slightly lower.',
 DN+'win': 'Double!',
 DN+'lose': 'Nothing...',
 RS+'name': 'Roulette',
 RS+'desc': 'A whole roulette wheel pried loose and rimmed with gold to make a great shield. When it swings, the wheel spins and the ball picks a pocket.' + FIVE_EN,
 RS+'stats_desc': 'This shield blocks attacks, granting _%d_ extra armor. Every hit spins the wheel: _red_ (18/37) sets the enemy on fire, _black_ (18/37) weakens it for 4 turns, and _green zero_ (1/37) deals _5x_ damage.',
 RS+'typical_stats_desc': 'This shield blocks attacks, typically granting _%d_ extra armor. Every hit spins the wheel: _red_ (18/37) sets the enemy on fire, _black_ (18/37) weakens it for 4 turns, and _green zero_ (1/37) deals _5x_ damage.',
 RS+'green': 'Green!',
 RS+'red': 'Red!',
 RS+'black': 'Black!',
 LS+'name': 'Lucky Seven',
 LS+'desc': 'A glaive whose blade curves into the shape of a seven. On a lucky day, a single thrust ends the game.' + FIVE_EN,
 LS+'stats_desc': 'This weapon reaches enemies 2 tiles away, but it is slow to swing. Every hit has a _7%_ chance to be a _lucky seven_, dealing _7x_ damage (3x against bosses and minibosses). In exchange, its base maximum damage is slightly lower.',
 LS+'lucky': 'Lucky seven!',
 PF+'name': 'Poker Face',
 PF+'desc': 'A gambler\'s coat with an unreadable white mask pinned to the chest. Foes can rarely tell what its wearer will do next.\n\nIt increases evasion by _20%_. Dodging an attack grants a _bluff_ that makes your next attack deal _50%_ more damage (once, does not stack).' + FIVE_EN,
 PF+'bluff': 'Bluff!',
 PF+'call': 'Call!',
 BL+'name': 'Bluff',
 BL+'desc': 'You dodged an attack while wearing the Poker Face. Your next attack deals 50% more damage.',
})

both('journal/journal', {
 'journal.catalog.gacha_four.title': '4성 특수 장비',
 'journal.catalog.gacha_five.title': '5성 전용 장비',
}, {
 'journal.catalog.gacha_four.title': '4-star special gear',
 'journal.catalog.gacha_five.title': '5-star exclusives',
})

both('windows/windows', {
 'windows.wndjournal$catalogtab.title_gacha': '도박사 뽑기 전용',
 'windows.wndjournal$catalogtab.gacha_note': '도박사의 전직 운명의 딜러가 행운 칩 뽑기로만 얻을 수 있는 장비입니다. 얻으면 목록에 그림과 설명이 채워집니다.',
}, {
 'windows.wndjournal$catalogtab.title_gacha': 'Gambler\'s Draws',
 'windows.wndjournal$catalogtab.gacha_note': 'Gear that only the Gambler\'s Fate Dealer subclass can obtain from lucky chip draws. Each entry fills in once obtained.',
})
print('messages2 done')
