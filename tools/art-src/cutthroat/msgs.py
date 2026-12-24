# 도적의 세 번째 전직 자객 (12-25) 문구 한/영.  python3 msgs.py
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from setprops import set_keys
M = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'messages') + '/'
F = dict(actors=({}, {}), items=({}, {}), windows=({}, {}))
def put(f, k, a, b): F[f][0][k] = a; F[f][1][k] = b

S, T, B = 'actors.hero.herosubclass.', 'actors.hero.talent.', 'actors.buffs.oilsheen.'
put('actors', S + 'cutthroat', '자객', 'cutthroat')
put('actors', S + 'cutthroat_short_desc', '_자객_은 _기름_을 짜내 씨앗과 섞어 근접 무기에 바릅니다. 바른 무기는 정해진 횟수만큼 맞힐 때마다 효과를 내고, _기습_이면 효과가 두 배가 됩니다.',
    'The _Cutthroat_ presses _oil_, mixes it with seeds, and coats his melee weapon. A coated weapon applies its effect for a set number of hits, and _surprise attacks_ double it.')
put('actors', S + 'cutthroat_desc', '자객은 싸움이 시작되기 전에 이미 칼날에 결과를 발라 둡니다. 전직하면 _기름 추출 세트_와 기름 조금, 씨앗 둘을 받습니다.\n\n- _짐승 기름_: 고기와 버터에서 짜냅니다. 되직해서 _15회_ 갑니다.\n- _식물 기름_: 씨앗과 열매에서 짜냅니다. _10회_로 짧지만 잘 스며들어 효과가 _1.5배_입니다.\n- 기름 한 번 분량에 _씨앗 하나_를 섞어 바릅니다. 효과는 그 씨앗으로 만든 다트와 비슷하고, 맞힐 때마다 납니다.\n- _구의 점액_은 기름 없이 그대로 발라 _50회_ 동안 적을 산성 점액으로 뒤덮습니다.\n- _기습 공격_으로 맞히면 효과가 _두 배_가 됩니다.\n\n쥐·게·박쥐·거미 같은 _짐승_을 쓰러뜨리면 25%로 기름을, 20%로 고기를 더 얻습니다. 높은 풀에서는 씨앗이 두 배로 잘 나오고, _상인_들이 기름을 세 번 분량씩 내놓습니다.',
    'The Cutthroat settles a fight on the edge of his blade before it begins. He is given an _oil extraction kit_, a little oil, and two seeds.\n\n- _Tallow_ is pressed from meat and butter. It is thick, and lasts for _15 hits_.\n- _Seed oil_ is pressed from seeds and berries. It lasts for only _10 hits_, but soaks in well and is _1.5x_ as strong.\n- Each measure of oil is mixed with _one seed_. The effect is similar to a dart tipped with that seed, and is applied on every hit.\n- _Blobs of goo_ need no oil, and cover enemies in caustic ooze for _50 hits_.\n- _Surprise attacks_ apply _double_ the effect.\n\n_Beasts_ such as rats, crabs, bats and spiders have a 25% chance to give tallow and a 20% chance to drop extra meat. Seeds turn up twice as often in tall grass, and _shopkeepers_ stock oil in sets of three.')
put('actors', T + 'clinging_blend.title', '끈끈한 배합', 'clinging blend')
put('actors', T + 'clinging_blend.desc', '_+1:_ 기름을 발라 맞힐 수 있는 횟수가 _30%_ 늘어납니다. (짐승 기름 20회, 식물 기름 13회)\n\n_+2:_ _60%_. (24회, 16회)\n\n_+3:_ _90%_. (29회, 19회)\n\n구의 점액은 늘어나지 않습니다.',
    '_+1:_ Oil coatings last for _30%_ more hits. (20 with tallow, 13 with seed oil)\n\n_+2:_ _60%_ more. (24 and 16)\n\n_+3:_ _90%_ more. (29 and 19)\n\nThis does not apply to blobs of goo.')
put('actors', T + 'layered_coat.title', '겹쳐 바르기', 'layered coat')
put('actors', T + 'layered_coat.desc', '_+1:_ 무기 하나에 서로 다른 _두 가지_를 겹쳐 바를 수 있습니다. 나중에 바른 것은 _50%_의 세기로 듣습니다.\n\n_+2:_ _75%_의 세기.\n\n_+3:_ _100%_의 세기.\n\n맞힐 때마다 두 가지 모두 한 번씩 닳습니다.',
    '_+1:_ Two _different_ coatings can be layered on one weapon. The later one works at _50%_ strength.\n\n_+2:_ _75%_ strength.\n\n_+3:_ _100%_ strength.\n\nEach hit uses up one charge of both.')
put('actors', T + 'open_wounds.title', '벌어진 상처', 'open wounds')
put('actors', T + 'open_wounds.desc', '_+1:_ 해로운 효과에 걸린 적에게 근접 무기로 주는 피해가 _6%_ 늘어납니다.\n\n_+2:_ _12%_.\n\n_+3:_ _18%_.',
    '_+1:_ Melee weapons deal _6%_ more damage to enemies suffering from a harmful effect.\n\n_+2:_ _12%_ more.\n\n_+3:_ _18%_ more.')
put('actors', B + 'name', '바른 기름', 'coated weapon')
put('actors', B + 'desc', '%1$s에 발라 두었습니다. 맞힐 때마다 효과를 내고 한 번씩 닳습니다.\n\n%2$s 기습이면 효과가 두 배입니다.\n\n남은 횟수: %3$d', 'Coated on: %1$s. Each hit applies the effect and uses up one charge.\n\n%2$s Surprise attacks double the effect.\n\nHits remaining: %3$d.')
put('actors', B + 'second', '겹쳐 바른 둘째 것이라 _%d%%_의 세기로 듣습니다.', 'As the second layer, it works at _%d%%_ strength.')

K = 'items.oilkit.'
put('items', K + 'name', '기름 추출 세트', 'oil extraction kit')
put('items', K + 'ac_coat', '바르기', 'COAT')
put('items', K + 'ac_press', '짜내기', 'PRESS')
put('items', K + 'desc', '나사로 눌러 짜는 작은 기름틀과 단지, 유리병, 베보자기를 한데 묶은 꾸러미입니다. 씨앗은 볶아 베보자기에 싸서 누르고, 고기는 약한 불에 천천히 녹여 기름을 거둡니다.\n\n칼을 쓰는 사람은 누구나 날이 슬지 않게 기름을 바르지만, 자객은 그 기름에 _씨앗_을 섞습니다. 기름이 씨앗의 힘을 날에 붙들어 두기 때문입니다.',
    'A bundle holding a small screw press, a clay pot, a glass bottle, and hemp cloth. Seeds are roasted, wrapped in the cloth and pressed, while meat is melted slowly over a low flame.\n\nAnyone who carries a blade oils it against rust, but a cutthroat mixes _seeds_ into that oil. It holds their power to the edge.')
put('items', K + 'stock', '짐승 기름 _%1$d_ · 식물 기름 _%2$d_ (한 가지에 %3$d까지)', 'Tallow _%1$d_, seed oil _%2$d_ (up to %3$d of each)')
put('items', K + 'not_cutthroat', '기름을 다루는 법을 모릅니다.', 'You do not know how to work with these oils.')
put('items', K + 'press_prompt', '기름을 짜낼 고기나 씨앗', 'Choose meat or a seed to press')
put('items', K + 'pressed_animal', '%1$s에서 짐승 기름을 %2$d만큼 짜냈습니다.', 'You render %2$d tallow from the %1$s.')
put('items', K + 'pressed_plant', '%1$s에서 식물 기름을 %2$d만큼 짜냈습니다.', 'You press %2$d seed oil from the %1$s.')
put('items', K + 'full_animal', '짐승 기름 단지가 가득 찼습니다. (%d)', 'The tallow pot is full. (%d)')
put('items', K + 'full_plant', '식물 기름 병이 가득 찼습니다. (%d)', 'The seed oil bottle is full. (%d)')
put('items', K + 'gained', '짐승 기름 +1', '+1 tallow')
put('items', K + 'coated', '%1$s에 %2$s을 발랐습니다.', 'You coat your %1$s with %2$s.')
put('items', K + 'no_weapon', '근접 무기를 들고 있어야 합니다.', 'You need a melee weapon in hand.')
put('items', K + 'no_animal', '짐승 기름이 없습니다.', 'You have no tallow.')
put('items', K + 'no_plant', '식물 기름이 없습니다.', 'You have no seed oil.')
put('items', K + 'no_source', '섞을 것이 없습니다.', 'You have nothing to mix in.')

L = 'items.oilflask'
put('items', L + '$animal.name', '짐승 기름', 'tallow')
put('items', L + '$animal.desc', '상인이 단지에 담아 파는 짐승 기름입니다. 되직해서 칼날에 오래 붙어 있습니다.', 'Tallow sold by the pot. It is thick, and clings to a blade for a long time.')
put('items', L + '$plant.name', '식물 기름', 'seed oil')
put('items', L + '$plant.desc', '상인이 유리병에 담아 파는 식물 기름입니다. 맑고 묽어서 섞은 것의 힘이 날에 깊이 배어듭니다.', 'Seed oil sold by the bottle. It is clear and thin, and carries what is mixed into it deep into the edge.')
put('items', L + '.how', '_%d번_ 바를 분량입니다. 사거나 주우면 _기름 추출 세트_에 바로 담깁니다.', 'Enough for _%d coatings_. It goes straight into your _oil extraction kit_ when bought or picked up.')
put('items', L + '.ac_pour', '담기', 'POUR')
put('items', L + '.poured', '%1$s을 기름 추출 세트에 담았습니다. (+%2$d)', 'You pour the %1$s into your oil extraction kit. (+%2$d)')

O = 'items.bladeoil.'
for k, a, b, c, d in (
    ('plain', '맨 기름', 'plain oil', '칼집에서 소리 없이 빠지고 매끄럽게 파고듭니다. 피해가 %s%% 늘어납니다.', 'Slides from the sheath in silence and cuts cleanly, dealing %s%% more damage.'),
    ('fire', '불꽃 기름', 'fire oil', '적을 %s턴 동안 불태웁니다.', 'Sets the enemy on fire for %s turns.'),
    ('frost', '서리 기름', 'frost oil', '적을 %s턴 동안 냉기로 느리게 합니다. 물 위에서는 더 오래갑니다.', 'Chills the enemy for %s turns, or longer if it stands in water.'),
    ('venom', '독 기름', 'venom oil', '적을 %s턴 동안 중독시킵니다.', 'Poisons the enemy for %s turns.'),
    ('shock', '번개 기름', 'shock oil', '번개가 튀어 %1$d~%2$d의 피해를 더 줍니다.', 'Sparks deal %1$d-%2$d extra damage.'),
    ('numb', '마비 기름', 'numbing oil', '%s%% 확률로 적을 2턴 동안 마비시킵니다. 이미 마비된 적에게는 듣지 않습니다.', 'Has a %s%% chance to paralyze the enemy for 2 turns, unless it is already paralyzed.'),
    ('blind', '실명 기름', 'blinding oil', '적을 %s턴 동안 실명시킵니다.', 'Blinds the enemy for %s turns.'),
    ('lame', '불구 기름', 'crippling oil', '적을 %1$s턴 동안 불구로 만들고, %2$s%% 확률로 자신이 3턴 동안 아드레날린을 얻습니다.', 'Cripples the enemy for %1$s turns, with a %2$s%% chance to give you adrenaline for 3 turns.'),
    ('vanish', '소실 기름', 'displacing oil', '%s%% 확률로 적을 먼 곳으로 순간이동시킵니다. 보스에게는 듣지 않습니다.', 'Has a %s%% chance to teleport the enemy away. Does not work on bosses.'),
    ('cleanse', '정화 기름', 'cleansing oil', '적의 이로운 효과를 모두 걷어 내고, %s%% 확률로 자신의 해로운 효과 하나를 씻습니다.', 'Strips beneficial effects from the enemy, with a %s%% chance to wash one harmful effect from you.'),
    ('holy', '성스러운 기름', 'holy oil', '언데드와 악마에게 %1$d~%2$d의 피해를 더 줍니다. 그 밖의 적을 맞히면 %3$s%% 확률로 자신이 4턴 동안 축복받습니다.', 'Deals %1$d-%2$d extra damage to undead and demons. Against others, has a %3$s%% chance to bless you for 4 turns.'),
    ('mend', '치유 기름', 'mending oil', '맞힐 때마다 자신의 체력을 %d 회복합니다.', 'Each hit restores %d of your health.'),
    ('rot', '부식 기름', 'corrosive oil', '적을 %s턴 동안 부식시킵니다. 부식 피해는 이어질수록 커집니다.', 'Corrodes the enemy for %s turns. Corrosion hurts more the longer it goes on.'),
    ('goo', '구의 점액', 'blob of goo', '기름 없이 그대로 바릅니다. 적을 %s턴 동안 산성 점액으로 뒤덮습니다. 물에 닿으면 씻겨 나갑니다.', 'Needs no oil. Covers the enemy in caustic ooze for %s turns, which washes off in water.')):
    put('items', O + k, a, b); put('items', O + k + '_desc', c, d)
put('items', O + 'worn_off', '무기에 바른 %s이 다 닳았습니다.', 'The %s on your weapon has worn off.')
put('items', O + 'on_weapon', '이 무기에는 _%1$s_이 발려 있습니다. (남은 횟수 %2$d)', 'This weapon is coated with _%1$s_. (%2$d hits left)')

W = 'windows.wndoilkit.'
put('windows', W + 'no_weapon', '들고 있는 근접 무기 없음', 'No melee weapon in hand')
put('windows', W + 'bare', '아무것도 바르지 않음', 'Nothing applied')
put('windows', W + 'coat', '%1$s · %2$d회 남음', '%1$s, %2$d hits left')
put('windows', W + 'animal', '짐승 기름', 'Tallow')
put('windows', W + 'plant', '식물 기름', 'Seed oil')
put('windows', W + 'animal_note', '%d회', '%d hits')
put('windows', W + 'plant_note', '%d회 · 효과 1.5배', '%d hits, 1.5x')
put('windows', W + 'hits', '%d회', '%d hits')
put('windows', W + 'surprise', '기습이면 두 배.', 'Doubled on surprise.')
put('windows', W + 'replace', '바르면 지금 발린 %1$s(%2$d회)은 지워집니다.', 'This will replace %1$s (%2$d hits).')
put('windows', W + 'do_coat', '바르기', 'Coat')
put('windows', W + 'do_press', '짜내기', 'Press')
if __name__ == '__main__':
    for f, (a, b) in F.items(): set_keys(M + f + '/' + f + '_ko.properties', a); set_keys(M + f + '/' + f + '.properties', b)
    print({f: len(a) for f, (a, b) in F.items()})
