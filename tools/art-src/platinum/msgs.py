# 하이 롤러 슬롯머신 · 운명의 룰렛(갑옷 기술) · 도박사 전용 상점 · 황금 몹 문구 (한/영). 실행: python3 msgs.py
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'

KO_A = {
 # 전직
 'actors.hero.herosubclass.high_roller': '하이 롤러',
 'actors.hero.herosubclass.high_roller_short_desc': '_하이 롤러_는 가진 _금화_를 걸고 _슬롯머신_을 돌려 _플래티넘 칩_을 얻고, 그 칩으로 _도박사 전용 상점_의 특별한 물건을 삽니다.',
 'actors.hero.herosubclass.high_roller_desc': '하이 롤러는 언제든 오른쪽 아래 _슬롯 버튼_으로 _세 줄 슬롯머신_을 돌릴 수 있습니다. 판돈(금화 50·100·250·500)을 걸고 레버를 당기면 1턴이 지나고, 세 릴의 그림에 따라 판돈 10금화당 _플래티넘 칩_ 몇 개를 받습니다. 셋이 같으면 크게(체리 5배 ~ 플래티넘 100배), 둘이 같거나 체리가 있으면 조금 받고, 아무것도 맞지 않으면 꽝입니다.\n\n플래티넘 칩은 금화처럼 따로 모이며, 슬롯머신 창의 _플래티넘 상점_에서만 씁니다. 상점에는 원작에 없는 물건만 있습니다: 특수 효과 _영약_, 원하는 효과를 고르는 _1회용 아르카나 카드_, 근접 무기에 3개까지 붙이는 _부착물_ 7종, _미니 앙크_, 해로운 효과를 막는 _부적_.\n\n전직하면 기념으로 플래티넘 칩 20개를 받습니다.',
 'actors.hero.talent.golden_touch.title': '황금 손',
 'actors.hero.talent.golden_touch.desc': '_+1:_ 하이 롤러가 줍는 금화가 _15%_ 늘어납니다.\n\n_+2:_ _30%_.\n\n_+3:_ _45%_.',
 'actors.hero.talent.bounty.title': '현상금',
 'actors.hero.talent.bounty.desc': '_+1:_ 하이 롤러가 적을 쓰러뜨리면 _15%_ 확률로 그 자리에 금화(층에 비례)가 떨어집니다.\n\n_+2:_ _30%_ 확률.\n\n_+3:_ _45%_ 확률.',
 'actors.hero.talent.cashback.title': '캐시백',
 'actors.hero.talent.cashback.desc': '_+1:_ 슬롯머신이 꽝이면 건 금화의 _15%_를 돌려받습니다.\n\n_+2:_ _30%_.\n\n_+3:_ _45%_.',
 # 갑옷 기술
 'actors.hero.abilities.gambler.fateroulette.name': '운명의 룰렛',
 'actors.hero.abilities.gambler.fateroulette.short_desc': '도박사는 _운명의 룰렛_을 돌려 무작위 _전투 버프_를 받습니다. 나쁜 칸은 없습니다.',
 'actors.hero.abilities.gambler.fateroulette.desc': '도박사가 커다란 룰렛판을 돌립니다. 판이 멈춘 칸의 버프를 20턴 동안 받습니다.\n\n_맹공_ 피해 +30% · _질풍_ 공격 속도 +50% · _철벽_ 최대 체력 25% 보호막 · _정조준_ 명중 +50% · _그림자 걸음_ 회피 +50% · _급소_ 25% 확률로 피해 2배 · _흡혈_ 준 피해의 20% 회복\n\n좁은 금빛 _잭팟_ 칸(5%)에 멈추면 서로 다른 버프 _세 가지_를 한꺼번에 받습니다.',
 'actors.hero.talent.loaded_wheel.title': '기운 바퀴',
 'actors.hero.talent.loaded_wheel.desc': '_+1:_ 운명의 룰렛이 잭팟에 멈출 확률이 _9%_가 됩니다(원래 5%).\n\n_+2:_ _13%_.\n\n_+3:_ _17%_.\n\n_+4:_ _21%_.',
 'actors.hero.talent.double_down.title': '더블 다운',
 'actors.hero.talent.double_down.desc': '_+1:_ 운명의 룰렛 버프의 지속 시간과 철벽 보호막이 _25%_ 늘어납니다.\n\n_+2:_ _50%_.\n\n_+3:_ _75%_.\n\n_+4:_ _100%_.',
 'actors.hero.talent.let_it_ride.title': '렛 잇 라이드',
 'actors.hero.talent.let_it_ride.desc': '_+1:_ 운명의 룰렛 버프가 걸린 동안 적을 쓰러뜨릴 때마다 걸린 룰렛 버프가 모두 _1턴_ 늘어납니다.\n\n_+2:_ _2턴_.\n\n_+3:_ _3턴_.\n\n_+4:_ _4턴_.',
 'actors.buffs.roulettespins.name': '룰렛',
 'actors.buffs.roulettespins.desc': '운명의 룰렛.',
 # 슬롯머신
 'actors.buffs.highrollerslots.name': '슬롯머신',
 'actors.buffs.highrollerslots.desc': '하이 롤러의 슬롯머신입니다. 오른쪽 아래 슬롯 버튼으로 엽니다.\n\n플래티넘 칩: _%d_',
 'actors.buffs.highrollerslots.welcome': '전직 기념으로 플래티넘 칩 %d개를 받았습니다! 오른쪽 아래 슬롯 버튼을 눌러 보세요.',
 'actors.buffs.highrollerslots.action_name': '슬롯',
 'actors.buffs.highrollerslots.sym_cherry': '체리',
 'actors.buffs.highrollerslots.sym_bell': '종',
 'actors.buffs.highrollerslots.sym_bar': '바',
 'actors.buffs.highrollerslots.sym_clover': '클로버',
 'actors.buffs.highrollerslots.sym_seven': '7',
 'actors.buffs.highrollerslots.sym_platinum': '플래티넘',
 # 황금 몹
 'actors.buffs.goldenenemy.name': '황금 개체',
 'actors.buffs.goldenenemy.desc': '온몸이 금빛으로 빛나는 아주 드문 적입니다. 받는 피해가 절반이고 명중·회피가 조금 높으며, 영웅을 보면 달아납니다(구석에 몰리면 맞서 싸움).\n\n쓰러뜨리면 많은 금화와 경험치, 그리고 좋은 물건 하나(+2~3 무기·갑옷, 도박사 5성 장비, 유물 가운데 하나)를 떨어뜨립니다.',
 'actors.buffs.goldenenemy.slain': '황금 개체를 쓰러뜨렸습니다! 금화와 보물이 쏟아집니다.',
}
EN_A = {
 'actors.hero.herosubclass.high_roller': 'high roller',
 'actors.hero.herosubclass.high_roller_short_desc': 'The _High Roller_ bets _gold_ on a _slot machine_ to win _platinum chips_, spent at the _gambler-only shop_ on special goods.',
 'actors.hero.herosubclass.high_roller_desc': 'The High Roller can open a _three-reel slot machine_ at any time with the _slots button_ at the bottom right. Pick a bet (50, 100, 250 or 500 gold) and pull the lever: it takes 1 turn, and you win _platinum chips_ per 10 gold bet depending on the reels. Three of a kind pays big (cherries 5x up to platinum 100x), pairs and cherries pay a little, and anything else loses.\n\nPlatinum chips are kept separately like gold and can only be spent at the _platinum shop_ in the slot machine window. It sells only things the original game does not have: special _tonics_, _single-use arcana cards_ that let you pick the effect, 7 kinds of _charms_ that attach to melee weapons (up to 3 each), _mini ankhs_ and _talismans_ that block harmful effects.\n\nBecoming a High Roller grants 20 platinum chips.',
 'actors.hero.talent.golden_touch.title': 'Golden Touch',
 'actors.hero.talent.golden_touch.desc': '_+1:_ Gold picked up by the High Roller is increased by _15%_.\n\n_+2:_ _30%_.\n\n_+3:_ _45%_.',
 'actors.hero.talent.bounty.title': 'Bounty',
 'actors.hero.talent.bounty.desc': '_+1:_ Enemies defeated by the High Roller have a _15%_ chance to drop gold (scaling with depth).\n\n_+2:_ _30%_ chance.\n\n_+3:_ _45%_ chance.',
 'actors.hero.talent.cashback.title': 'Cashback',
 'actors.hero.talent.cashback.desc': '_+1:_ A losing slot spin refunds _15%_ of the bet.\n\n_+2:_ _30%_.\n\n_+3:_ _45%_.',
 'actors.hero.abilities.gambler.fateroulette.name': 'Fate Roulette',
 'actors.hero.abilities.gambler.fateroulette.short_desc': 'The Gambler spins the _Fate Roulette_ for a random _combat buff_. There are no bad sectors.',
 'actors.hero.abilities.gambler.fateroulette.desc': 'The Gambler spins a great roulette wheel and gains the buff of the sector it stops on for 20 turns.\n\n_Onslaught_ +30% damage · _Gale_ +50% attack speed · _Bulwark_ shield of 25% max HP · _True Aim_ +50% accuracy · _Shadow Step_ +50% evasion · _Weak Spot_ 25% chance for double damage · _Leech_ heal 20% of damage dealt\n\nStopping on the narrow golden _Jackpot_ (5%) grants _three_ different buffs at once.',
 'actors.hero.talent.loaded_wheel.title': 'Loaded Wheel',
 'actors.hero.talent.loaded_wheel.desc': '_+1:_ The Fate Roulette lands on the Jackpot _9%_ of the time (normally 5%).\n\n_+2:_ _13%_.\n\n_+3:_ _17%_.\n\n_+4:_ _21%_.',
 'actors.hero.talent.double_down.title': 'Double Down',
 'actors.hero.talent.double_down.desc': '_+1:_ Fate Roulette buffs last _25%_ longer and the Bulwark shield is _25%_ stronger.\n\n_+2:_ _50%_.\n\n_+3:_ _75%_.\n\n_+4:_ _100%_.',
 'actors.hero.talent.let_it_ride.title': 'Let It Ride',
 'actors.hero.talent.let_it_ride.desc': '_+1:_ Each enemy defeated while a Fate Roulette buff is active extends all roulette buffs by _1 turn_.\n\n_+2:_ _2 turns_.\n\n_+3:_ _3 turns_.\n\n_+4:_ _4 turns_.',
 'actors.buffs.roulettespins.name': 'Roulette',
 'actors.buffs.roulettespins.desc': 'Fate Roulette.',
 'actors.buffs.highrollerslots.name': 'Slot Machine',
 'actors.buffs.highrollerslots.desc': 'The High Roller\'s slot machine. Open it with the slots button at the bottom right.\n\nPlatinum chips: _%d_',
 'actors.buffs.highrollerslots.welcome': 'You receive %d platinum chips to celebrate your new path! Try the slots button at the bottom right.',
 'actors.buffs.highrollerslots.action_name': 'Slots',
 'actors.buffs.highrollerslots.sym_cherry': 'Cherry',
 'actors.buffs.highrollerslots.sym_bell': 'Bell',
 'actors.buffs.highrollerslots.sym_bar': 'BAR',
 'actors.buffs.highrollerslots.sym_clover': 'Clover',
 'actors.buffs.highrollerslots.sym_seven': '7',
 'actors.buffs.highrollerslots.sym_platinum': 'Platinum',
 'actors.buffs.goldenenemy.name': 'Golden specimen',
 'actors.buffs.goldenenemy.desc': 'A very rare enemy glowing with gold. It takes half damage, has slightly higher accuracy and evasion, and flees when it sees you (fighting back when cornered).\n\nWhen defeated it drops lots of gold and experience, plus one good item (a +2-3 weapon or armor, a gambler 5-star item, or an artifact).',
 'actors.buffs.goldenenemy.slain': 'You defeated a golden specimen! Gold and treasure spill out.',
}

def item(cls, ko_name, ko_desc, en_name, en_desc, extra_ko=None, extra_en=None):
    k = 'items.platinum.' + cls.lower()
    KO_I[k + '.name'] = ko_name; KO_I[k + '.desc'] = ko_desc
    EN_I[k + '.name'] = en_name; EN_I[k + '.desc'] = en_desc
    for d, ex in ((KO_I, extra_ko), (EN_I, extra_en)):
        for kk, v in (ex or {}).items(): d[k + '.' + kk] = v

KO_I, EN_I = {}, {}
KO_I['items.platinum.platinumtonic.ac_drink'] = '마시기'; EN_I['items.platinum.platinumtonic.ac_drink'] = 'DRINK'
item('ReversalTonic', '역전의 영약', '마시면 잃은 체력의 _절반_을 곧바로 회복하고, _10턴_ 동안 받는 피해가 _25%_ 줄어듭니다. 체력이 적을수록 쓸모 있습니다.',
     'tonic of reversal', 'Drinking this instantly restores _half of your missing HP_ and reduces damage taken by _25%_ for _10 turns_. The lower your health, the better.',
     {'buff_name': '역전', 'buff_desc': '받는 피해가 25% 줄어듭니다.\n\n남은 턴: %s'}, {'buff_name': 'Reversal', 'buff_desc': 'Damage taken is reduced by 25%.\n\nTurns remaining: %s'})
item('FortuneTonic', '행운의 영약', '마시면 _150턴_ 동안 쓰러뜨린 적이 금화(층에 비례)를 떨어뜨립니다.',
     'tonic of fortune', 'For _150 turns_ after drinking this, defeated enemies drop gold (scaling with depth).',
     {'buff_name': '행운', 'buff_desc': '쓰러뜨린 적이 금화를 떨어뜨립니다.\n\n남은 턴: %s'}, {'buff_name': 'Fortune', 'buff_desc': 'Defeated enemies drop gold.\n\nTurns remaining: %s'})
item('LastStandTonic', '배수진의 영약', '마시면 _15턴_ 동안 어떤 피해를 받아도 체력이 _1 밑으로 떨어지지 않습니다_. 그 사이에 위기를 벗어나야 합니다.',
     'tonic of last stand', 'For _15 turns_ after drinking this, no damage can bring your HP _below 1_. Use the time to escape.',
     {'buff_name': '배수진', 'buff_desc': '체력이 1 밑으로 떨어지지 않습니다.\n\n남은 턴: %s'}, {'buff_name': 'Last Stand', 'buff_desc': 'Your HP cannot drop below 1.\n\nTurns remaining: %s'})
item('FocusTonic', '필중의 영약', '마시면 _15턴_ 동안 모든 공격이 _반드시 맞습니다_.',
     'tonic of certainty', 'For _15 turns_ after drinking this, all of your attacks _always hit_.',
     {'buff_name': '필중', 'buff_desc': '모든 공격이 반드시 맞습니다.\n\n남은 턴: %s'}, {'buff_name': 'Certainty', 'buff_desc': 'All of your attacks always hit.\n\nTurns remaining: %s'})
item('ArcanaCard', '1회용 아르카나 카드', '메이저 아르카나 22장 가운데 _원하는 카드를 골라_ 한 번 쓰는 백지 카드입니다. 고른 카드를 적에게 던지거나 자신에게 씁니다(자신을 누르면 자신에게). 위력은 가진 도박사의 카드덱을 따르며, 덱의 충전은 쓰지 않습니다.',
     'single-use arcana card', 'A blank card that becomes _any one of the 22 major arcana_ you choose, used once. Throw it at an enemy or use it on yourself (tap yourself). Its power follows your gambler\'s deck if you have one, and it does not use the deck\'s charges.',
     {'ac_play': '쓰기', 'prompt': '%s: 던질 곳을 고르세요 (자신을 누르면 자신에게)', 'no_magic': '마법을 쓸 수 없습니다.'},
     {'ac_play': 'PLAY', 'prompt': '%s: choose a target (tap yourself to use it on yourself)', 'no_magic': 'You cannot use magic right now.'})
item('MiniAnkh', '미니 앙크', '손바닥만 한 작은 앙크입니다. 가방에 있으면 쓰러질 때 저절로 부서지며 _최대 체력 20%_로 되살려 줍니다. 원작 앙크보다 먼저 쓰이며, 물건을 잃지 않습니다.',
     'mini ankh', 'A palm-sized ankh. If it is in your bag when you would die, it shatters and revives you with _20% of your max HP_. It is used before a regular ankh, and you keep all your items.',
     {'revive': '미니 앙크가 부서지며 당신을 되살렸습니다!'}, {'revive': 'The mini ankh shatters and brings you back!'})
CH = 'items.platinum.weaponcharm.'
for k, v in {'ac_attach': '붙이기', 'ac_detach': '부착물 떼기', 'prompt': '부착물을 붙일 근접 무기를 고르세요', 'already': '이 무기에는 이미 같은 부착물이 붙어 있습니다.',
             'full': '부착물은 한 무기에 %d개까지 붙일 수 있습니다.', 'attached': '%1$s을(를) %2$s에 붙였습니다.', 'attached_up': '%1$s을(를) %2$s에 붙였습니다. 부착물이 가져온 강화 1이 무기로 옮겨졌습니다!',
             'detached': '%1$s을(를) %2$s에서 떼었습니다.', 'detached_up': '%1$s을(를) %2$s에서 떼었습니다. 부착물이 무기의 강화 1을 가져갑니다.',
             'detach_prompt': '뗄 부착물을 고르세요. 무기가 +1 이상이면 떼는 부착물이 강화 1을 가져갑니다.', 'cancel': '그만두기',
             'rules': '근접 무기 하나에 서로 다른 부착물을 _%d개_까지 붙일 수 있습니다. 떼어 낼 때 무기가 +1 이상이면 부착물이 강화 _1_을 가져가고(무기 -1), 그 부착물을 다른 무기에 붙이면 강화 1이 옮겨집니다.',
             'carrying': '이 부착물은 강화 _1_을 지니고 있습니다. 무기에 붙이면 무기가 +1 됩니다.', 'info_head': '부착물 (%1$d/%2$d):'}.items():
    KO_I[CH + k] = v
for k, v in {'ac_attach': 'ATTACH', 'ac_detach': 'DETACH CHARM', 'prompt': 'Choose a melee weapon to attach the charm to', 'already': 'This weapon already has that charm.',
             'full': 'A weapon can hold up to %d charms.', 'attached': 'You attach the %1$s to the %2$s.', 'attached_up': 'You attach the %1$s to the %2$s. The upgrade it carried moves to the weapon!',
             'detached': 'You detach the %1$s from the %2$s.', 'detached_up': 'You detach the %1$s from the %2$s. The charm takes one upgrade with it.',
             'detach_prompt': 'Choose a charm to detach. If the weapon is +1 or higher, the charm takes one upgrade with it.', 'cancel': 'Cancel',
             'rules': 'A melee weapon can hold up to _%d_ different charms. When detached from a weapon of +1 or higher, a charm takes _1_ upgrade with it (weapon -1), and attaching it to another weapon moves that upgrade over.',
             'carrying': 'This charm carries _1_ upgrade. Attaching it to a weapon makes the weapon +1.', 'info_head': 'Charms (%1$d/%2$d):'}.items():
    EN_I[CH + k] = v
CHARMS = [
 ('WhetstoneCharm', '숫돌 조각', '주는 피해 +12%', '날을 늘 벼려 두는 작은 숫돌 조각입니다.', 'whetstone shard', '+12% damage', 'A small whetstone shard that keeps the edge honed.'),
 ('FeatherCharm', '행운의 깃털', '명중 +25%', '끝이 금빛으로 물든 하얀 깃털입니다. 칼끝이 저절로 빈틈을 찾아갑니다.', 'lucky feather', '+25% accuracy', 'A white feather with a golden tip. The blade finds openings on its own.'),
 ('RibbonCharm', '처형인의 리본', '체력 30% 이하인 적에게 피해 +35%', '검붉은 리본입니다. 쓰러지기 직전의 적에게 더 매섭게 파고듭니다.', 'executioner\'s ribbon', '+35% damage to enemies at or below 30% HP', 'A blood-red ribbon that bites harder into enemies on the brink.'),
 ('ChipCharm', '칩 펜던트', '맞힐 때 15% 확률로 금화(2+층)', '플래티넘 칩을 깎아 만든 펜던트입니다. 맞힐 때마다 짤랑 소리가 납니다.', 'chip pendant', '15% chance on hit to gain gold (2 + depth)', 'A pendant cut from a platinum chip. It jingles with every hit.'),
 ('BellCharm', '서리 방울', '맞힐 때 15% 확률로 적 2턴 느려짐', '차가운 소리를 내는 얼음빛 방울입니다.', 'frost bell', '15% chance on hit to slow the enemy for 2 turns', 'An icy bell with a chilling chime.'),
 ('KnotCharm', '피의 매듭', '적을 쓰러뜨리는 공격이면 체력 회복(2+층/3)', '피처럼 붉은 끈으로 묶은 매듭입니다.', 'blood knot', 'killing blows restore HP (2 + depth/3)', 'A knot tied from blood-red cord.'),
 ('FangCharm', '사냥꾼의 송곳니', '기습(알아채지 못한 적) 피해 +50%', '끈에 꿴 커다란 송곳니입니다. 사냥감이 눈치채기 전에 끝냅니다.', 'hunter\'s fang', '+50% damage on surprise attacks', 'A large fang on a cord. End the hunt before the prey notices.'),
]
for cls, kn, ke, kd, en, ee, ed in CHARMS:
    item(cls, kn, kd + '\n\n효과: _' + ke + '_', en, ed + '\n\nEffect: _' + ee + '_', {'effect': ke}, {'effect': ee})
TL = 'items.platinum.talisman.'
for k, v in {'triggered': '%s이(가) 타오르며 해로운 기운을 막았습니다!', 'ward_name': '부적의 잔불',
             'ward_desc': '타 버린 부적의 잔불이 같은 해로운 기운을 계속 막아 줍니다: %1$s\n\n남은 턴: %2$d',
             'kind_fire': '불타기', 'kind_poison': '중독', 'kind_paralysis': '마비', 'kind_frost': '얼어붙음·냉기', 'kind_shock': '번개 피해'}.items():
    KO_I[TL + k] = v
for k, v in {'triggered': 'The %s flares up and wards off the harm!', 'ward_name': 'Talisman embers',
             'ward_desc': 'The embers of a burnt talisman keep warding off the same harm: %1$s\n\nTurns remaining: %2$d',
             'kind_fire': 'burning', 'kind_poison': 'poison', 'kind_paralysis': 'paralysis', 'kind_frost': 'frost and chill', 'kind_shock': 'lightning damage'}.items():
    EN_I[TL + k] = v
TALIS = [
 ('FireTalisman', '화염 부적', '불타기', 'fire talisman', 'burning'),
 ('PoisonTalisman', '해독 부적', '중독', 'antidote talisman', 'poison'),
 ('ParalysisTalisman', '각성 부적', '마비', 'awakening talisman', 'paralysis'),
 ('FrostTalisman', '서리 부적', '얼어붙음·냉기', 'frost talisman', 'freezing and chill'),
 ('ShockTalisman', '피뢰 부적', '번개 피해(전기·번개 마법 막대·번개 함정 등)', 'lightning talisman', 'lightning damage (electricity, wands of lightning, shocking traps and more)'),
]
for cls, kn, kk, en, ek in TALIS:
    item(cls, kn, '가방에 넣어 두면 _' + kk + '_을(를) 받는 순간 저절로 타 없어지며 막아 줍니다. 그 뒤 _10턴_ 동안은 같은 것을 계속 막습니다.',
         en, 'While in your bag, it burns up the moment you would suffer _' + ek + '_ and prevents it, then keeps warding off the same harm for _10 turns_.')

KO_W = {
 'windows.wndroulette.title': '운명의 룰렛',
 'windows.wndroulette.skip': '건너뛰기',
 'windows.wndroulette.close': '닫기',
 'windows.wndslots.title': '하이 롤러의 슬롯머신',
 'windows.wndslots.info': '금화 %1$d · 플래티넘 칩 %2$d',
 'windows.wndslots.pull': '레버 당기기 (금화 %d)',
 'windows.wndslots.table': '배당표',
 'windows.wndslots.shop': '플래티넘 상점',
 'windows.wndslots.win': '%1$s\n플래티넘 칩 +%2$d',
 'windows.wndslots.lose': '%s\n꽝...',
 'windows.wndslots.lose_cashback': '%1$s\n꽝... 캐시백 금화 +%2$d',
 'windows.wndslots.table_head': '_배당표_ (건 금화 %d당 칩 1개에 곱함, 가운데 줄)',
 'windows.wndslots.table_triple': '%1$s 셋: _%2$s배_',
 'windows.wndslots.table_cherry2': '체리 둘: _%s배_',
 'windows.wndslots.table_pair': '그 밖의 둘: _%s배_',
 'windows.wndslots.table_cherry1': '체리 하나: _%s배_',
 'windows.wndplatinumshop.title': '플래티넘 상점',
 'windows.wndplatinumshop.have': '플래티넘 칩 %1$d개 (금화 %2$d)',
 'windows.wndplatinumshop.row': '%1$s — 칩 %2$d',
 'windows.wndplatinumshop.group_tonic': '특수 영약',
 'windows.wndplatinumshop.group_card': '아르카나 카드',
 'windows.wndplatinumshop.group_charm': '무기 부착물',
 'windows.wndplatinumshop.group_ankh': '미니 앙크',
 'windows.wndplatinumshop.group_talisman': '부적',
 'windows.wndplatinumshop.price': '값: 플래티넘 칩 _%1$d개_ (가진 칩 %2$d개)',
 'windows.wndplatinumshop.buy': '사기 (칩 %d)',
 'windows.wndplatinumshop.no_chips': '칩이 모자랍니다',
 'windows.wndplatinumshop.back': '돌아가기',
 'windows.wndplatinumshop.bought': '%1$s을(를) 샀습니다 (플래티넘 칩 -%2$d).',
 'windows.wndarcanapick.title': '쓸 아르카나 카드',
 'windows.wndarcanapick.card_desc': '_적에게:_ %1$s\n\n_자신에게:_ %2$s',
 'windows.wndarcanapick.use': '이 카드로 쓰기',
 'windows.wndarcanapick.back': '다른 카드 보기',
}
EN_W = {
 'windows.wndroulette.title': 'Fate Roulette',
 'windows.wndroulette.skip': 'Skip',
 'windows.wndroulette.close': 'Close',
 'windows.wndslots.title': 'High Roller\'s Slots',
 'windows.wndslots.info': 'Gold %1$d · Platinum chips %2$d',
 'windows.wndslots.pull': 'Pull the lever (%d gold)',
 'windows.wndslots.table': 'Payouts',
 'windows.wndslots.shop': 'Platinum shop',
 'windows.wndslots.win': '%1$s\nPlatinum chips +%2$d',
 'windows.wndslots.lose': '%s\nNo luck...',
 'windows.wndslots.lose_cashback': '%1$s\nNo luck... cashback +%2$d gold',
 'windows.wndslots.table_head': '_Payouts_ (multiplied by 1 chip per %d gold bet, middle row)',
 'windows.wndslots.table_triple': 'Three %1$s: _%2$sx_',
 'windows.wndslots.table_cherry2': 'Two cherries: _%sx_',
 'windows.wndslots.table_pair': 'Any other pair: _%sx_',
 'windows.wndslots.table_cherry1': 'One cherry: _%sx_',
 'windows.wndplatinumshop.title': 'Platinum Shop',
 'windows.wndplatinumshop.have': '%1$d platinum chips (%2$d gold)',
 'windows.wndplatinumshop.row': '%1$s — %2$d chips',
 'windows.wndplatinumshop.group_tonic': 'Special tonics',
 'windows.wndplatinumshop.group_card': 'Arcana cards',
 'windows.wndplatinumshop.group_charm': 'Weapon charms',
 'windows.wndplatinumshop.group_ankh': 'Mini ankh',
 'windows.wndplatinumshop.group_talisman': 'Talismans',
 'windows.wndplatinumshop.price': 'Price: _%1$d_ platinum chips (you have %2$d)',
 'windows.wndplatinumshop.buy': 'Buy (%d chips)',
 'windows.wndplatinumshop.no_chips': 'Not enough chips',
 'windows.wndplatinumshop.back': 'Back',
 'windows.wndplatinumshop.bought': 'You bought the %1$s (-%2$d platinum chips).',
 'windows.wndarcanapick.title': 'Choose an arcana',
 'windows.wndarcanapick.card_desc': '_On an enemy:_ %1$s\n\n_On yourself:_ %2$s',
 'windows.wndarcanapick.use': 'Use this card',
 'windows.wndarcanapick.back': 'Look at others',
}

# ---- 12-20 상점 새 창 ----
SHOP_KO = {
 'title': '래빗 홀', 'keeper': '플래티넘 라운지 · 주인 바니',
 'greet_0': '어서 오세요~ 오늘도 한 판 크게 이기셨나요?', 'greet_1': '칩만 있으면 뭐든 드릴게요. 금화는 안 받아요!', 'greet_2': '천천히 둘러보세요. 고르시면 아래에서 사실 수 있어요.',
 'thanks_0': '좋은 선택이에요! 행운을 빌게요~', 'thanks_1': '감사합니다~ 또 오세요!', 'thanks_2': '그거 제가 제일 아끼던 거예요. 소중히 써 주세요!',
 'poor': '칩이 조금 모자라요... 슬롯머신에서 한 판 더 어때요?',
 'count': '%1$s · %2$d종', 'owned': '보유 %d', 'buy': '사기', 'no_chips': '칩 부족',
 'cat_all': '전체', 'cat_tonic': '특수 영약', 'cat_card': '아르카나 카드', 'cat_charm': '무기 부착물', 'cat_ankh': '미니 앙크', 'cat_talisman': '부적',
 'tag_tonic': '영약 · 마시면 곧바로', 'tag_card': '카드 · 1회용', 'tag_charm': '부착물 · 근접 무기에 붙임', 'tag_ankh': '가방에 두면 저절로', 'tag_talisman': '부적 · 가방에 두면 저절로',
 'bought': '%1$s을(를) 샀습니다 (플래티넘 칩 -%2$d).',
}
SHOP_EN = {
 'title': 'Rabbit Hole', 'keeper': 'Platinum Lounge · owner Bunny',
 'greet_0': 'Welcome~ Did you win big again today?', 'greet_1': 'Chips only, sweetie. I don\'t take gold!', 'greet_2': 'Take your time. Pick something and buy it below.',
 'thanks_0': 'Great choice! Good luck out there~', 'thanks_1': 'Thank you~ Come again!', 'thanks_2': 'That one was my favorite. Take good care of it!',
 'poor': 'You\'re a little short on chips... One more spin at the slots?',
 'count': '%1$s · %2$d', 'owned': 'Owned %d', 'buy': 'Buy', 'no_chips': 'Short',
 'cat_all': 'All', 'cat_tonic': 'Tonics', 'cat_card': 'Arcana cards', 'cat_charm': 'Weapon charms', 'cat_ankh': 'Mini ankh', 'cat_talisman': 'Talismans',
 'tag_tonic': 'Tonic · instant on drinking', 'tag_card': 'Card · single use', 'tag_charm': 'Charm · attaches to a melee weapon', 'tag_ankh': 'Works from your bag', 'tag_talisman': 'Talisman · works from your bag',
 'bought': 'You bought the %1$s (-%2$d platinum chips).',
}
SHORT = {
 'reversaltonic': ('잃은 체력의 절반을 회복하고 10턴 동안 받는 피해 -25%.', 'Restores half of your missing HP; -25% damage taken for 10 turns.'),
 'fortunetonic': ('150턴 동안 쓰러뜨린 적이 금화를 떨어뜨림.', 'Defeated enemies drop gold for 150 turns.'),
 'laststandtonic': ('15턴 동안 체력이 1 밑으로 떨어지지 않음.', 'Your HP cannot drop below 1 for 15 turns.'),
 'focustonic': ('15턴 동안 모든 공격이 반드시 맞음.', 'All of your attacks hit for 15 turns.'),
 'arcanacard': ('메이저 아르카나 22장 중 원하는 카드 한 장을 골라 씀.', 'Use any one of the 22 major arcana, your choice.'),
 'whetstonecharm': ('붙인 무기의 피해 +12%.', 'The weapon deals +12% damage.'),
 'feathercharm': ('붙인 무기의 명중 +25%.', 'The weapon gains +25% accuracy.'),
 'ribboncharm': ('체력 30% 이하인 적에게 피해 +35%.', '+35% damage to enemies at or below 30% HP.'),
 'chipcharm': ('맞힐 때 15% 확률로 금화(2+층).', '15% chance on hit to gain gold (2 + depth).'),
 'bellcharm': ('맞힐 때 15% 확률로 적 2턴 느려짐.', '15% chance on hit to slow the enemy for 2 turns.'),
 'knotcharm': ('적을 쓰러뜨리는 일격이면 체력 회복(2+층/3).', 'Killing blows restore HP (2 + depth/3).'),
 'fangcharm': ('알아채지 못한 적을 칠 때 피해 +50%.', '+50% damage on surprise attacks.'),
 'miniankh': ('쓰러지면 부서지며 최대 체력 20%로 되살림. 물건은 그대로.', 'Shatters to revive you at 20% HP. You keep your items.'),
 'firetalisman': ('불타기를 한 번 막고, 10턴 동안 계속 막음.', 'Blocks burning once, then for 10 more turns.'),
 'poisontalisman': ('중독을 한 번 막고, 10턴 동안 계속 막음.', 'Blocks poison once, then for 10 more turns.'),
 'paralysistalisman': ('마비를 한 번 막고, 10턴 동안 계속 막음.', 'Blocks paralysis once, then for 10 more turns.'),
 'frosttalisman': ('얼어붙음·냉기를 한 번 막고, 10턴 동안 계속 막음.', 'Blocks freezing and chill once, then for 10 more turns.'),
 'shocktalisman': ('번개 피해를 한 번 막고, 10턴 동안 계속 막음.', 'Blocks lightning damage once, then for 10 more turns.'),
}
for k, v in SHOP_KO.items(): KO_W['windows.wndplatinumshop.' + k] = v
for k, v in SHOP_EN.items(): EN_W['windows.wndplatinumshop.' + k] = v
for k, (ko, en) in SHORT.items():
    KO_I['items.platinum.' + k + '.short'] = ko
    EN_I['items.platinum.' + k + '.short'] = en

KO_W['windows.wndslots.ready'] = '판돈을 고르고 레버를 당기세요'
KO_W['windows.wndslots.spinning'] = '릴이 돌아갑니다...'
EN_W['windows.wndslots.ready'] = 'Pick a bet and pull the lever'
EN_W['windows.wndslots.spinning'] = 'The reels are spinning...'
set_keys(M + 'actors/actors_ko.properties', KO_A)
set_keys(M + 'actors/actors.properties', EN_A)
set_keys(M + 'items/items_ko.properties', KO_I)
set_keys(M + 'items/items.properties', EN_I)
set_keys(M + 'windows/windows_ko.properties', KO_W)
set_keys(M + 'windows/windows.properties', EN_W)
print('ok', len(KO_A), len(KO_I), len(KO_W))

# ---- 12-20 바니 대사 늘림 (말풍선에 3줄 안쪽으로 짧게) ----
LINES_KO = {
 'keeper_name': '바니',
 'greet': ['어서 오세요~ 래빗 홀이에요!', '오늘도 한 판 크게 이기셨나요?', '칩만 있으면 뭐든 드릴게요. 금화는 사양이에요!',
           '천천히 둘러보세요. 고르면 아래에서 살 수 있어요.', '어머, 또 오셨네요? 단골 대우 해 드릴게요~', '던전 깊은 곳까지 배달은 안 돼요. 여기서 사 가세요!',
           '오늘의 추천은... 비밀이에요. 직접 골라 보세요.', '반가워요! 귀가 쫑긋하네요, 손님 냄새에.', '살아서 오셨네요. 다행이에요, 정말로.',
           '토끼는 운이 좋대요. 저랑 거래하면 운이 옮을지도?', '조용히 들어오셨네요. 도박사다운 걸음이에요.', '플래티넘 라운지에 잘 오셨어요, 하이 롤러님.'],
 'rich': ['와, 칩이 두둑하시네요! 오늘은 큰손이시네요.', '그만큼 따셨으면 앙크 하나쯤은 어때요?', '칩 냄새가 진동하네요~ 마음껏 고르세요!',
          '부자 손님은 언제나 환영이에요. 특히 오늘은요!', '그 칩, 전부 슬롯에서? 대단하신데요!', '오늘 같은 날엔 부착물 세 개 다 채우셔도 돼요.'],
 'thanks': ['좋은 선택이에요! 행운을 빌게요~', '감사합니다~ 또 오세요!', '그거 제가 제일 아끼던 거예요. 소중히 써 주세요!',
            '포장은 생략할게요. 바로 쓰실 거죠?', '거래 성립! 귀가 저절로 흔들리네요.', '그걸로 꼭 살아 돌아오셔야 해요.',
            '칩 잘 받았어요. 슬롯머신이 또 기다려요~', '탁월한 안목이세요. 딜러로서 인정할게요.', '하나 더 사시면... 아뇨, 강요는 안 해요. 아마도요.',
            '고마워요! 다음엔 더 좋은 걸 들여 놓을게요.'],
 'poor': ['칩이 조금 모자라요... 슬롯머신에서 한 판 더 어때요?', '외상은 안 돼요. 토끼도 먹고살아야 하거든요.', '구경은 공짜예요! 칩은 나중에 가져오세요~',
          '금화를 칩으로 바꾸려면 레버를 당기셔야죠!', '조금만 더 모으면 살 수 있어요. 힘내요!', '그 칩으론 부적 하나가 딱이에요.'],
 'idle': ['귀 만지지 마세요! ...조금은 괜찮아요.', '이 카운터, 사실 제가 직접 닦아요.', '오른쪽 주머니 자루요? 영업 비밀이에요.',
          '등불은 꺼지면 안 돼요. 손님이 길을 잃거든요.', '저는 뽑기보다 슬롯이 좋아요. 손맛이 있잖아요.', '토끼 귀는 장식 아니에요. 다 들려요~',
          '가끔 칩이 자꾸 사라져요. 고양이 짓일까요?', '요그제바요? 그 손님은 출입 금지예요.', '영약은 흔들지 마세요. 거품이 나요!',
          '미니 앙크는 정말 작아요. 그래도 효과는 커요.', '부적은 종이라 불에 약... 아니, 불을 막아 줘요!', '하이 롤러는 손이 떨리면 안 된대요. 어때요?',
          '저도 예전엔 모험가였어요. 무릎에 화살을... 농담이에요.', '오늘 매상이요? 손님이 오셨으니 대박이죠!', '심심하면 저 보고 계셔도 돼요. 공짜예요.',
          '레버는 세게 당긴다고 잘 나오는 게 아니에요~'],
 'cat_say': {'all': '전부 다 보여 드릴게요. 천천히 고르세요.', 'tonic': '마시면 바로 듣는 영약이에요. 원작... 아니, 평범한 물약과는 달라요.',
             'card': '원하는 아르카나를 딱 한 번! 도박사님 전용이에요.', 'charm': '근접 무기에 세 개까지 붙여요. 강화도 옮겨 가요!',
             'ankh': '최후의 보험이에요. 가방에 하나쯤은 꼭이요.', 'talisman': '가방에 넣어 두면 알아서 타올라 지켜 줘요.'},
 'item': {'reversaltonic': '숨이 넘어갈 때 마시면 역전! 체력이 적을수록 좋아요.', 'fortunetonic': '마시고 나면 적이 금화를 흘려요. 슬롯 밑천으로 딱!',
          'laststandtonic': '15턴 동안 절대 안 쓰러져요. 그 사이에 도망치세요!', 'focustonic': '15턴 동안 백발백중. 보스전에 좋아요.',
          'arcanacard': '22장 중 하나를 골라 쓰는 백지 카드예요. 덱 충전은 안 써요.', 'whetstonecharm': '날을 늘 세워 주는 숫돌 조각. 피해가 조금 늘어요.',
          'feathercharm': '빈틈을 찾아가는 깃털이에요. 명중이 올라가요.', 'ribboncharm': '쓰러지기 직전의 적에게 더 아프게 들어가요.',
          'chipcharm': '맞힐 때마다 짤랑~ 가끔 금화가 들어와요.', 'bellcharm': '차가운 방울 소리에 적이 느려져요.',
          'knotcharm': '마무리 일격마다 체력이 조금 돌아와요.', 'fangcharm': '알아채기 전에 끝내는 사냥꾼의 송곳니예요.',
          'miniankh': '작아도 앙크예요! 쓰러지면 한 번 일으켜 줘요.', 'firetalisman': '불에 붙는 순간 대신 타 줘요. 용 둥지 가실 땐 필수!',
          'poisontalisman': '독이 몸에 퍼지기 전에 막아 줘요.', 'paralysistalisman': '몸이 굳는 순간을 막아 줘요. 마비는 정말 위험하거든요.',
          'frosttalisman': '얼어붙는 걸 막아 줘요. 손님 귀가 얼면 안 되니까요.', 'shocktalisman': '번개를 한 번 받아 내요. 찌릿한 건 제 귀만으로 충분해요.'},
}
LINES_EN = {
 'keeper_name': 'Bunny',
 'greet': ['Welcome to the Rabbit Hole~!', 'Did you win big again today?', 'Chips only, sweetie. No gold, please!',
           'Take your time. Pick something and buy it below.', 'Oh, you again? Regulars get the good smile~', "I don't deliver to the depths. Shop here!",
           "Today's pick is... a secret. Choose for yourself.", 'Hi! My ears perked up the moment you walked in.', "You made it back alive. I'm glad, really.",
           'Rabbits are lucky, they say. Maybe it rubs off?', 'You came in so quietly. Very gambler-like.', 'Welcome to the Platinum Lounge, high roller.'],
 'rich': ['Wow, look at all those chips! Big spender today.', 'With that many chips, how about an ankh?', 'I can smell the chips from here~ Go wild!',
          'Rich customers are always welcome. Especially today!', 'All of that from the slots? Impressive!', 'Today you could fill all three charm slots.'],
 'thanks': ['Great choice! Good luck out there~', 'Thank you~ Come again!', 'That one was my favorite. Take good care of it!',
            "I'll skip the gift wrap. You'll use it right away, right?", 'Deal! My ears are wiggling on their own.', 'Make sure you come back alive with that.',
            'Chips received. The slots are waiting for you~', 'You have a good eye. I approve, as a dealer.', "One more? No pressure. Probably.",
            "Thanks! I'll stock something even better next time."],
 'poor': ["You're a little short... One more spin at the slots?", 'No credit, sorry. Rabbits need to eat too.', 'Looking is free! Bring chips later~',
          'Pull the lever to turn gold into chips!', "Just a bit more and you'll have it. Hang in there!", 'Those chips are just right for a talisman.'],
 'idle': ["Don't touch the ears! ...A little is fine.", 'I polish this counter myself, you know.', "The sack on the right? Trade secret.",
          "The lantern must never go out. Customers get lost.", 'I like slots better than draws. You can feel the pull.', "These ears aren't decoration. I hear everything~",
          'Chips keep disappearing. Is it the cat?', "Yog-Dzewa? That customer is banned.", "Don't shake the tonics. They foam!",
          'The mini ankh is tiny, but it works big.', 'Talismans are paper, but they stop fire. Funny, right?', "A high roller's hand mustn't shake. How's yours?",
          'I used to be an adventurer like you... just kidding.', "Today's sales? You came in, so it's a great day!", "You can keep looking at me if you're bored. It's free.",
          "Pulling the lever harder doesn't help~"],
 'cat_say': {'all': "I'll show you everything. Take your time.", 'tonic': 'Tonics work the moment you drink them. Not your usual potions.',
             'card': 'Any arcana you want, once! Gamblers only.', 'charm': 'Up to three per melee weapon. They carry upgrades too!',
             'ankh': 'Your last insurance. Always keep one in the bag.', 'talisman': 'Keep them in your bag and they burn up to protect you.'},
 'item': {'reversaltonic': 'Drink it when you\'re on the brink. The lower your HP, the better.', 'fortunetonic': 'Enemies drop gold afterwards. Perfect slot money!',
          'laststandtonic': "You can't go down for 15 turns. Run while you can!", 'focustonic': 'Every hit lands for 15 turns. Great for bosses.',
          'arcanacard': 'A blank card that becomes any of 22 arcana. No deck charge used.', 'whetstonecharm': 'Keeps the edge honed. A bit more damage.',
          'feathercharm': 'This feather finds openings. Better accuracy.', 'ribboncharm': 'Bites harder into enemies on the brink.',
          'chipcharm': 'Jingle~ Sometimes gold comes in on a hit.', 'bellcharm': 'Its cold chime slows enemies down.',
          'knotcharm': 'Every finishing blow gives a little HP back.', 'fangcharm': "A hunter's fang. End it before they notice.",
          'miniankh': "Small, but still an ankh! It lifts you up once.", 'firetalisman': 'Burns in your place. A must for the dragon nest!',
          'poisontalisman': 'Stops poison before it spreads.', 'paralysistalisman': 'Stops you from freezing up. Paralysis is deadly.',
          'frosttalisman': "Keeps you from freezing. Can't have your ears freeze!", 'shocktalisman': "Takes one lightning hit. My ears are zappy enough."},
}
def _flat(L, D):
    for k, v in L.items():
        if isinstance(v, list):
            for i, line in enumerate(v): D['windows.wndplatinumshop.%s_%d' % (k, i)] = line
        elif isinstance(v, dict):
            for kk, line in v.items(): D['windows.wndplatinumshop.%s_%s' % (k, kk)] = line
        else:
            D['windows.wndplatinumshop.' + k] = v
_K, _E = {}, {}
_flat(LINES_KO, _K); _flat(LINES_EN, _E)
set_keys(M + 'windows/windows_ko.properties', _K)
set_keys(M + 'windows/windows.properties', _E)
print('lines', len(_K))

# ---- 12-20 밤: 배수진의 영약·미니 앙크 제한, 말풍선 이름표 ----
_K2 = {
 'windows.wndplatinumshop.keeper_tag': '바니 · 래빗 홀',
 'windows.wndplatinumshop.sold_out': '품절', 'windows.wndplatinumshop.sold_tag': '품절',
 'windows.wndplatinumshop.limit_laststandtonic': '영약 · 층마다 1개만 팜',
 'windows.wndplatinumshop.limit_miniankh': '5층마다 1개 · 1개만 지님',
 'windows.wndplatinumshop.say_sold_laststandtonic': '배수진은 층마다 하나뿐이에요. 다음 층에서 또 봬요!',
 'windows.wndplatinumshop.say_sold_miniankh': '앙크는 귀해서 5층에 하나, 그리고 하나만 지닐 수 있어요.',
 'windows.wndplatinumshop.item_laststandtonic': '10턴 동안 안 쓰러져요. 대신 한동안 다시는 못 마셔요!',
 'windows.wndplatinumshop.item_miniankh': '한 번 일으켜 줘요. 같은 층에서 두 번은 안 돼요!',
}
_E2 = {
 'windows.wndplatinumshop.keeper_tag': 'Bunny · Rabbit Hole',
 'windows.wndplatinumshop.sold_out': 'Sold out', 'windows.wndplatinumshop.sold_tag': 'SOLD',
 'windows.wndplatinumshop.limit_laststandtonic': 'Tonic · one per floor',
 'windows.wndplatinumshop.limit_miniankh': 'One per 5 floors · carry one',
 'windows.wndplatinumshop.say_sold_laststandtonic': 'Only one Last Stand per floor. See you on the next one!',
 'windows.wndplatinumshop.say_sold_miniankh': 'Ankhs are rare. One per 5 floors, and you can only carry one.',
 'windows.wndplatinumshop.item_laststandtonic': "You can't go down for 10 turns. But you can't drink another for a while!",
 'windows.wndplatinumshop.item_miniankh': "It lifts you up once. Not twice on the same floor!",
}
_KI = {
 'items.platinum.laststandtonic.desc': '마시면 _10턴_ 동안 어떤 피해를 받아도 체력이 _1 밑으로 떨어지지 않습니다_. 그 사이에 위기를 벗어나야 합니다.\n\n마신 뒤 _200턴_ 동안은 _배수진의 반동_으로 다시 마실 수 없습니다. 플래티넘 상점에서도 _층마다 하나_만 팝니다.',
 'items.platinum.laststandtonic.short': '10턴 동안 체력이 1 밑으로 안 떨어짐. 200턴 동안 다시 못 마심.',
 'items.platinum.laststandtonic.backlash_name': '배수진의 반동',
 'items.platinum.laststandtonic.backlash_desc': '몸이 아직 배수진의 영약을 버티지 못합니다. 이 동안은 다시 마실 수 없습니다.\n\n남은 턴: %s',
 'items.platinum.laststandtonic.backlash_block': '배수진의 반동이 남아 있어 마실 수 없습니다. (%d턴)',
 'items.platinum.miniankh.desc': '손바닥만 한 작은 앙크입니다. 가방에 있으면 쓰러질 때 저절로 부서지며 _최대 체력 20%_로 되살려 줍니다. 원작 앙크보다 먼저 쓰이며, 물건을 잃지 않습니다.\n\n같은 층에서는 _한 번만_ 듣습니다. 플래티넘 상점에서는 _5층마다 하나_만 팔고, _하나만_ 지닐 수 있습니다.',
 'items.platinum.miniankh.short': '쓰러지면 20%로 되살림. 같은 층에서 한 번만, 하나만 지님.',
 'items.platinum.miniankh.spent_name': '이 층에서 쓴 미니 앙크',
 'items.platinum.miniankh.spent_desc': '이 층에서는 이미 미니 앙크가 부서졌습니다. 다음 층으로 내려가기 전까지는 다른 미니 앙크도 듣지 않습니다.',
}
_EI = {
 'items.platinum.laststandtonic.desc': 'For _10 turns_ after drinking this, no damage can bring your HP _below 1_. Use the time to escape.\n\nAfterwards, _Last Stand backlash_ prevents drinking another for _200 turns_. The platinum shop sells only _one per floor_.',
 'items.platinum.laststandtonic.short': 'HP cannot drop below 1 for 10 turns. 200-turn cooldown.',
 'items.platinum.laststandtonic.backlash_name': 'Last Stand backlash',
 'items.platinum.laststandtonic.backlash_desc': 'Your body cannot take another tonic of last stand yet. You cannot drink one until this wears off.\n\nTurns remaining: %s',
 'items.platinum.laststandtonic.backlash_block': 'The backlash of your last stand prevents you from drinking this. (%d turns)',
 'items.platinum.miniankh.desc': 'A palm-sized ankh. If it is in your bag when you would die, it shatters and revives you with _20% of your max HP_. It is used before a regular ankh, and you keep all your items.\n\nIt works only _once per floor_. The platinum shop sells _one per 5 floors_, and you can carry only _one_.',
 'items.platinum.miniankh.short': 'Revives you at 20% HP. Once per floor; carry only one.',
 'items.platinum.miniankh.spent_name': 'Mini ankh spent',
 'items.platinum.miniankh.spent_desc': 'A mini ankh already shattered on this floor. No other mini ankh will work until you go to another floor.',
}
set_keys(M + 'windows/windows_ko.properties', _K2)
set_keys(M + 'windows/windows.properties', _E2)
set_keys(M + 'items/items_ko.properties', _KI)
set_keys(M + 'items/items.properties', _EI)
