import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
P = 'actors.mobs.tamerpartner.'
SHORT = {
 'tackle': ('6턴마다 강타 + 1칸 밀쳐 냄', 'every 6 turns: heavy hit + knockback'),
 'harden': ('방어력 상승', 'more armor'),
 'agility': ('회피 상승', 'more evasion'),
 'focus': ('명중 상승', 'more accuracy'),
 'fang': ('30% 확률로 출혈', '30% chance to bleed'),
 'howl': ('둘레의 적을 약하게', 'weakens nearby enemies'),
 'recover': ('위급할 때 크게 회복', 'big heal when in danger'),
 'charge': ('먼 적에게 달려들어 들이받음', 'rushes at distant enemies'),
 'thorns': ('근접 피해 일부를 되돌림', 'reflects melee damage'),
 'drain': ('준 피해로 체력 회복', 'heals from damage dealt'),
 'frenzy': ('체력 절반 아래면 공격력 상승', 'stronger below half health'),
 'quake': ('곁의 적을 치고 마비', 'hits and stuns adjacent foes'),
}
KO = {P + 'skill_' + k + '_short': v[0] for k, v in SHORT.items()}
EN = {P + 'skill_' + k + '_short': v[1] for k, v in SHORT.items()}
KO.update({P + 'remnant_golden': '쓰러진 %s이(가) 금빛 기운을 남겼다! 잡으면 레벨이 더 높고 기술 하나를 이미 알고 있다.',
           P + 'info_head': '_테이머의 동료 · Lv.%1$d_ (경험치 %2$s)', P + 'info_skills': '기술: %s'})
EN.update({P + 'remnant_golden': 'The defeated %s left a golden aura! If caught it will be higher level and already know a skill.',
           P + 'info_head': "_Tamer's partner, Lv.%1$d_ (exp %2$s)", P + 'info_skills': 'Skills: %s'})
H = 'actors.hero.heroclass.'
KO[H + 'tamer_desc'] = '테이머는 마도구 _테이밍 캡슐_을 들고 시작합니다. 적을 쓰러뜨리면 그 자리에 잠깐 _쓰러진 기운_이 남는데, 캡슐을 던지면 그 몬스터를 잡을 수 있습니다. 캡슐은 처음에 3마리까지 담고, _테이머 레벨 7·13·19_에 한 칸씩 늘어 최대 6마리를 담으며, 레벨이 오를수록 동료도 강해집니다.\\n\\n잡은 몬스터는 _원래 모습과 고유한 능력을 그대로_ 지닌 채 한 번에 하나씩 나와 함께 싸웁니다. 지역마다 몬스터의 레벨이 다르며 _깊은 층일수록 레벨이 높습니다_. 누가 쓰러뜨리든 적이 쓰러지면 동료가 경험치를 얻고, _레벨이 높은 적일수록 많이_ 얻습니다. 레벨이 오를 때마다 얻는 _훈련 점수_로 기술을 배우며, 희귀한 몬스터는 _전용 기술_을 지니고 있습니다.\\n\\n테이머 자신은 _장갑_을 끼고 싸웁니다. 동료가 쓰러져도 죽지 않고 캡슐로 돌아가 쉬며 체력을 되찾습니다. 특성으로 포획 능력과 동료를 강하게 할 수 있습니다. 전직과 갑옷 기술은 아직 전사의 것을 빌려 씁니다.\\n\\n테이머는 _정신 감지 물약_과 _자장가 주문서_를 감정한 상태로 시작합니다.'
EN[H + 'tamer_desc'] = 'The Tamer starts with the _taming capsule_. A defeated enemy briefly leaves a _lingering aura_; throw the capsule at it to catch that monster. The capsule holds 3 monsters at first and gains a slot at _tamer levels 7, 13 and 19_ (up to 6), and partners grow stronger as she levels.\\n\\nCaught monsters keep _their own looks and abilities_ and fight beside her one at a time. Monster levels differ by region, and _deeper floors have higher levels_. Whoever lands the killing blow, the partner gains experience, _more for higher level enemies_. Each level grants a _training point_ for learning skills, and rare monsters come with _exclusive skills_.\\n\\nThe Tamer herself fights with _gloves_. A partner that falls does not die; it returns to the capsule to rest. Talents improve capturing and partners. Subclasses and armor abilities are borrowed from the Warrior for now.\\n\\nThe Tamer starts with _potions of mind vision_ and _scrolls of lullaby_ identified.'
T = 'actors.hero.talent.'
TAL = {
 'tamers_meal': ('나눠 먹는 도시락', '_+1:_ 음식을 먹으면 나와 있는 동료가 최대 체력의 _20%_를 되찾습니다. 나와 있는 동료가 없으면 캡슐 안의 동료 모두가 되찾습니다.\\n\\n_+2:_ 되찾는 체력이 _35%_로 늘어납니다.',
                 "Shared Lunch", '_+1:_ Eating food restores _20%_ of the active partner\'s max health. If no partner is out, every partner in the capsule recovers instead.\\n\\n_+2:_ Restores _35%_ instead.'),
 'capture_sense': ('포획 감각', '_+1:_ 쓰러진 기운이 _3턴_ 더 오래 남고, 희귀 몬스터를 잡을 확률이 _80%_로 오릅니다.\\n\\n_+2:_ 기운이 _6턴_ 더 오래 남고, 확률이 _95%_로 오릅니다.',
                   'Capture Sense', '_+1:_ Lingering auras last _3 turns_ longer and rare monsters are caught _80%_ of the time.\\n\\n_+2:_ Auras last _6 turns_ longer and the chance rises to _95%_.'),
 'pack_tactics': ('협공', '_+1:_ 테이머가 근접 공격으로 친 적은 3턴 동안 표식이 남고, 동료가 그 적을 치면 피해가 _15%_ 늘어납니다.\\n\\n_+2:_ 늘어나는 피해가 _30%_가 됩니다.',
                  'Pack Tactics', '_+1:_ Enemies the tamer hits in melee are marked for 3 turns, and the partner deals _15%_ more damage to them.\\n\\n_+2:_ The bonus becomes _30%_.'),
 'bond_guard': ('곁을 지키는 유대', '_+1:_ 테이머와 동료가 2칸 안에 있으면 둘 다 받는 피해가 _8%_ 줄어듭니다.\\n\\n_+2:_ 줄어드는 피해가 _15%_가 됩니다.',
                'Guarding Bond', '_+1:_ While the tamer and partner are within 2 tiles, both take _8%_ less damage.\\n\\n_+2:_ Damage is reduced by _15%_ instead.'),
 'shared_growth': ('함께 크기', '_+1:_ 캡슐 안에서 쉬는 동료도 적을 쓰러뜨릴 때 경험치의 _25%_를 얻습니다.\\n\\n_+2:_ _50%_를 얻습니다.',
                   'Growing Together', '_+1:_ Partners resting in the capsule also gain _25%_ of the experience.\\n\\n_+2:_ They gain _50%_.'),
 'drill_master': ('훈련 교관', '_+1:_ 몬스터를 잡을 때 훈련 점수를 _1점_ 더 얻습니다.\\n\\n_+2:_ 잡을 때 _2점_ 더 얻고, 동료가 짝수 레벨에 오를 때마다 훈련 점수를 _1점_ 더 얻습니다.',
                  'Drill Master', '_+1:_ Caught monsters start with _1_ extra training point.\\n\\n_+2:_ They start with _2_ extra, and partners gain _1_ extra point at every even level.'),
 'hardy_partners': ('강인한 동료', '_+1:_ 동료의 최대 체력이 _10%_ 늘어납니다.\\n\\n_+2:_ 최대 체력이 _20%_ 늘어납니다.',
                    'Hardy Partners', '_+1:_ Partners have _10%_ more max health.\\n\\n_+2:_ Partners have _20%_ more max health.'),
 'quick_rest': ('빠른 휴식', '_+1:_ 캡슐 안의 동료가 _1.5배_ 빨리 회복하고, 체력이 _35%_만 되어도 다시 나올 수 있습니다.\\n\\n_+2:_ _2배_ 빨리 회복하고, 체력 _25%_면 나올 수 있습니다.',
                'Quick Rest', '_+1:_ Partners in the capsule recover _1.5x_ faster and can come out at _35%_ health.\\n\\n_+2:_ They recover _2x_ faster and can come out at _25%_ health.'),
 'weakened_capture': ('약해진 적 포획', '_+1:_ 체력이 _15%_ 이하로 떨어진 살아 있는 적에게도 캡슐을 던져 바로 잡을 수 있습니다. (보스는 안 됨)\\n\\n_+2:_ 체력 _25%_ 이하면 잡을 수 있습니다.',
                      'Weakened Capture', '_+1:_ The capsule can catch living enemies at _15%_ health or less. (Not bosses)\\n\\n_+2:_ Works at _25%_ health or less.'),
 'wild_power': ('야성 해방', '_+1:_ 동료의 공격력이 _7%_, 명중이 _2_ 늘어납니다.\\n\\n_+2:_ 공격력 _14%_, 명중 _4_.\\n\\n_+3:_ 공격력 _21%_, 명중 _6_.',
                'Wild Power', '_+1:_ Partners deal _7%_ more damage and gain _2_ accuracy.\\n\\n_+2:_ _14%_ damage, _4_ accuracy.\\n\\n_+3:_ _21%_ damage, _6_ accuracy.'),
 'rare_hunter': ('희귀 사냥꾼', '_+1:_ 쓰러뜨린 적이 _2%_ 확률로 _금빛 기운_을 남깁니다. 금빛 기운에서 잡은 몬스터는 레벨이 _2_ 높고, 가르칠 수 있는 기술 하나를 이미 알고 있습니다.\\n\\n_+2:_ 확률 _4%_.\\n\\n_+3:_ 확률 _6%_.',
                 'Rare Hunter', '_+1:_ Defeated enemies have a _2%_ chance to leave a _golden aura_. Monsters caught from it are _2_ levels higher and already know a teachable skill.\\n\\n_+2:_ _4%_ chance.\\n\\n_+3:_ _6%_ chance.'),
}
for k, (kt, kd, et, ed) in TAL.items():
    KO[T + k + '.title'] = kt; KO[T + k + '.desc'] = kd
    EN[T + k + '.title'] = et; EN[T + k + '.desc'] = ed
set_keys(M + 'actors/actors_ko.properties', KO)
set_keys(M + 'actors/actors.properties', EN)

I = 'items.tamingcapsule.'
IKO = {
 I + 'desc': '테이머의 마도구. 쓰러뜨린 적이 남긴 _쓰러진 기운_에 던지면 그 몬스터를 잡아 담습니다. 쓰러진 기운은 몇 턴 뒤 흩어지고, 희귀한 몬스터는 빠져나갈 수도 있습니다.\\n\\n잡은 몬스터는 한 번에 하나씩 꺼내 함께 싸웁니다. 캡슐 안의 동료는 쉬면서 체력을 되찾고, 체력이 절반 이상이면 다시 나올 수 있습니다.\\n\\n테이머의 레벨이 오를수록 강해집니다. 지금 _%1$d마리_까지 담을 수 있고(레벨 7·13·19에 한 칸씩, 최대 6), 동료의 체력과 공격력이 _%2$d%%_ 늘어나 있습니다.',
 I + 'more_slots': '테이밍 캡슐이 강해졌다! 이제 %d마리까지 담을 수 있다.',
 I + 'no_target': '잡을 수 있는 쓰러진 기운이나 약해진 적이 보이지 않는다.',
 I + 'not_weak': '아직 너무 기운이 넘쳐 잡을 수 없다.',
 I + 'broke_free': '%s이(가) 캡슐을 튕겨 냈다!',
 I + 'has_golden': '%1$s은(는) 이미 _%2$s_을(를) 알고 있다!',
 I + 'capture_prompt': '캡슐을 던질 쓰러진 기운(또는 약해진 적)을 고르세요',
}
IEN = {
 I + 'desc': "The tamer's magic tool. Throw it at the _lingering aura_ a defeated enemy leaves behind to catch that monster. Auras fade after a few turns, and rare monsters may break free.\\n\\nCaught monsters come out one at a time to fight beside you. Partners resting in the capsule recover health, and can come out again at half health or more.\\n\\nIt grows stronger as the tamer levels up. It currently holds _%1$d monsters_ (one more at levels 7, 13 and 19, up to 6), and partners have _%2$d%%_ more health and damage.",
 I + 'more_slots': 'The taming capsule grew stronger! It can now hold %d monsters.',
 I + 'no_target': 'No lingering aura or weakened enemy is in sight.',
 I + 'not_weak': 'It is still too lively to catch.',
 I + 'broke_free': '%s knocked the capsule away!',
 I + 'has_golden': '%1$s already knows _%2$s_!',
 I + 'capture_prompt': 'Choose a lingering aura (or weakened enemy) to throw the capsule at',
}
set_keys(M + 'items/items_ko.properties', IKO)
set_keys(M + 'items/items.properties', IEN)

W = 'windows.wndtamer.'
WKO = {
 W + 'capsule_info': '테이머 레벨이 오를수록 캡슐이 강해집니다. 지금 _%1$d칸_ · 동료 능력치 _+%2$d%%_',
 W + 'empty': '아직 잡은 몬스터가 없습니다. 적을 쓰러뜨린 뒤 남는 쓰러진 기운에 캡슐을 던지세요.',
 W + 'slot_empty': '빈 칸', W + 'capture': '캡슐 던지기',
 W + 'lv': 'Lv.%d', W + 'out': '동행 중', W + 'in': '캡슐 안', W + 'resting': '쉬는 중',
 W + 'hp': '체력 %1$d/%2$d', W + 'exp': '경험치 %1$d/%2$d', W + 'exp_max': '최고 레벨',
 W + 'stats': '공격력 _%1$d~%2$d_   명중 _%3$d_\\n회피 _%4$d_   방어 _0~%5$d_',
 W + 'skills_head': '기술 %1$d/%2$d칸 · 훈련 점수 %3$d', W + 'locked': 'Lv%d',
 W + 'skill_tip': '기술 아이콘을 누르면 설명이 나옵니다. 어두운 아이콘은 다시 쓸 때까지 기다리는 중입니다.',
 W + 'recall': '캡슐로 들여보내기', W + 'summon': '꺼내기', W + 'teach': '기술 가르치기', W + 'release': '놓아주기', W + 'back': '목록으로',
 W + 'teach_title': '%s에게 기술 가르치기',
 W + 'teach_desc': '훈련 점수 _%1$d점_ · 기술 칸 %2$d/%3$d · 지금 _Lv.%4$d_\\n레벨이 오를 때마다 훈련 점수를 1점 얻고, 레벨 10·20에 기술 칸이 하나씩 늘어납니다.',
 W + 'known': '배움', W + 'req': 'Lv.%1$d · %2$d점', W + 'learn': '배우기',
 W + 'skill_cd': '다시 쓰려면 _%d턴_ 남았습니다.', W + 'skill_ready': '지금 쓸 수 있습니다.',
}
WEN = {
 W + 'capsule_info': 'The capsule grows with tamer level. Now _%1$d slots_, partner stats _+%2$d%%_',
 W + 'empty': 'No monsters caught yet. Defeat an enemy, then throw the capsule at the lingering aura it leaves.',
 W + 'slot_empty': 'empty', W + 'capture': 'Throw capsule',
 W + 'lv': 'Lv.%d', W + 'out': 'with you', W + 'in': 'in capsule', W + 'resting': 'resting',
 W + 'hp': 'HP %1$d/%2$d', W + 'exp': 'Exp %1$d/%2$d', W + 'exp_max': 'Max level',
 W + 'stats': 'Damage _%1$d-%2$d_   Accuracy _%3$d_\\nEvasion _%4$d_   Armor _0-%5$d_',
 W + 'skills_head': 'Skills %1$d/%2$d, training points %3$d', W + 'locked': 'Lv%d',
 W + 'skill_tip': 'Tap a skill icon for details. Dim icons are recharging.',
 W + 'recall': 'Return to capsule', W + 'summon': 'Call out', W + 'teach': 'Teach skill', W + 'release': 'Release', W + 'back': 'Back to list',
 W + 'teach_title': 'Teach %s',
 W + 'teach_desc': 'Training points _%1$d_, skill slots %2$d/%3$d, now _Lv.%4$d_\\nEach level grants 1 training point, and levels 10 and 20 add a skill slot.',
 W + 'known': 'known', W + 'req': 'Lv.%1$d, %2$d pt', W + 'learn': 'Learn',
 W + 'skill_cd': '_%d turns_ until it can be used again.', W + 'skill_ready': 'Ready to use.',
}
set_keys(M + 'windows/windows_ko.properties', WKO)
set_keys(M + 'windows/windows.properties', WEN)
U = 'ui.partnerpane.'
set_keys(M + 'ui/ui_ko.properties', {U + 'lv': 'Lv.%d', U + 'hover': '테이머의 동료 (누르면 동료 창, 길게 누르면 캡슐)'})
set_keys(M + 'ui/ui.properties', {U + 'lv': 'Lv.%d', U + 'hover': "Tamer's partner (tap: partner, hold: capsule)"})
print('ok')
