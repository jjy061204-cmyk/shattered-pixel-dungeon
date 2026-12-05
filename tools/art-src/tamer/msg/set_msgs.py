import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
SK = {
 'tackle': ('몸통 박치기', '6턴마다 다음 근접 공격의 피해가 60% 늘고 적을 1칸 밀쳐 냅니다.', 'Tackle', 'Every 6 turns, the next melee hit deals 60% more damage and knocks the enemy back 1 tile.'),
 'harden': ('단단해지기', '방어력이 2+레벨/4만큼 늘어납니다.', 'Harden', 'Armor increases by 2 + level/4.'),
 'agility': ('날쌘 몸놀림', '회피가 3+레벨/3만큼 늘어납니다.', 'Agility', 'Evasion increases by 3 + level/3.'),
 'focus': ('집중', '명중이 3+레벨/3만큼 늘어납니다.', 'Focus', 'Accuracy increases by 3 + level/3.'),
 'fang': ('날카로운 이빨', '근접 공격이 30% 확률로 적에게 출혈을 일으킵니다.', 'Sharp Fang', 'Melee hits have a 30% chance to make the enemy bleed.'),
 'howl': ('위협의 포효', '싸우는 중 3칸 안의 적을 모두 6턴 동안 약하게 만듭니다. (20턴마다)', 'Howl', 'While fighting, weakens every enemy within 3 tiles for 6 turns. (Every 20 turns)'),
 'recover': ('숨 고르기', '체력이 40% 아래로 떨어지면 최대 체력의 35%를 되찾습니다. (30턴마다)', 'Recover', 'When health falls below 40%, restores 35% of max health. (Every 30 turns)'),
 'charge': ('돌진', '2~4칸 떨어진 적에게 곧장 달려들어 들이받습니다. (12턴마다)', 'Charge', 'Rushes at an enemy 2-4 tiles away and rams it. (Every 12 turns)'),
 'thorns': ('가시 갑피', '근접 공격을 받으면 받은 피해의 25%를 되돌려 줍니다.', 'Thorns', 'Returns 25% of melee damage taken to the attacker.'),
 'drain': ('생명 흡수', '근접 공격으로 준 피해의 15%만큼 체력을 되찾습니다.', 'Drain', 'Heals for 15% of melee damage dealt.'),
 'frenzy': ('광폭화', '체력이 절반 아래면 공격력이 35% 늘어납니다.', 'Frenzy', 'Deals 35% more damage while below half health.'),
 'quake': ('대지 울리기', '곁에 있는 적을 모두 치고 1턴 동안 마비시킵니다. (18턴마다)', 'Quake', 'Strikes every adjacent enemy and paralyzes them for 1 turn. (Every 18 turns)'),
 'blood_fang': ('피의 송곳니', '알비노 쥐의 전용 기술. 근접 공격이 언제나 출혈을 일으키고, 준 피해의 25%만큼 체력을 되찾습니다.', 'Blood Fang', 'Albino rat only. Melee hits always cause bleeding and heal for 25% of damage dealt.'),
 'iron_hide': ('강철 가죽', '갑옷 두른 브루트·소라게의 전용 기술. 방어력이 2+레벨/3만큼 늘고 받는 근접 피해가 15% 줄어듭니다.', 'Iron Hide', 'Armored brute and hermit crab only. Armor increases by 2 + level/3 and melee damage taken is reduced by 15%.'),
 'acid_body': ('산성 체액', '부식성 슬라임·산성 전갈의 전용 기술. 근접 공격이 적을 산성 점액으로 덮고, 자신을 친 적도 산성 점액에 젖습니다.', 'Acid Body', 'Caustic slime and acidic scorpio only. Melee hits cover enemies in caustic ooze, and enemies that strike it are oozed too.'),
 'shadow_hand': ('그림자 손', '산적의 전용 기술. 회피가 늘고, 근접 공격이 30% 확률로 적의 눈을 멀게 하고 발을 묶습니다.', 'Shadow Hand', 'Bandit only. Evasion increases, and melee hits have a 30% chance to blind and cripple.'),
 'exile_will': ('추방자의 결의', '추방된 놀의 전용 기술. 2턴마다 체력을 조금씩 되찾습니다.', "Exile's Will", 'Gnoll exile only. Regenerates a little health every 2 turns.'),
 'flurry': ('연타', '노련한 수도승의 전용 기술. 근접 공격이 35% 확률로 한 번 더 몰아쳐 피해가 60% 늘어납니다.', 'Flurry', 'Senior monk only. Melee hits have a 35% chance to strike again for 60% more damage.'),
 'corrode': ('부식 사출', 'DM-201의 전용 기술. 근접 공격이 적을 부식시킵니다.', 'Corrosive Spray', 'DM-201 only. Melee hits corrode the enemy.'),
 'chaos_touch': ('혼돈의 손길', '혼돈의 정령의 전용 기술. 근접 공격이 1/3 확률로 적을 불태우거나, 얼리거나, 번개로 피해를 키웁니다.', 'Chaos Touch', 'Chaos elemental only. Melee hits have a 1/3 chance to burn, chill, or shock for extra damage.'),
 'blood_kiss': ('피의 입맞춤', '흡혈귀 신부의 전용 기술. 근접 공격으로 준 피해의 10%만큼 테이머의 체력을 채웁니다.', 'Blood Kiss', "Vampire bride only. Heals the tamer for 10% of melee damage dealt."),
 'command': ('지휘', '놀 백부장의 전용 기술. 공격력이 15% 늘고, 3칸 안에 있는 테이머의 공격력도 10% 늘어납니다.', 'Command', 'Gnoll centurion only. Deals 15% more damage, and the tamer within 3 tiles deals 10% more damage.'),
 'champion': ('챔피언의 기운', '챔피언 몬스터를 잡으면 지니는 전용 기술. 잡을 때 지니고 있던 챔피언의 힘을 그대로 지닙니다.', "Champion's Aura", 'Granted by capturing a champion. Keeps the champion power it had when captured.'),
}
KO = {}; EN = {}
P = 'actors.mobs.tamerpartner.'
for k, (kn, kd, en, ed) in SK.items():
    KO[P + 'skill_' + k] = kn; KO[P + 'skill_' + k + '_desc'] = kd
    EN[P + 'skill_' + k] = en; EN[P + 'skill_' + k + '_desc'] = ed
KO.update({
 P + 'level_up_short': 'Lv.%d!', P + 'level_up': '%1$s의 레벨이 %2$d로 올랐다!', P + 'can_learn': '테이밍 캡슐에서 새 기술을 가르칠 수 있다.',
 P + 'fx_recover': '숨 고르기', P + 'fx_howl': '포효!', P + 'fx_charge': '돌진!',
 P + 'bond_name': '테이머의 동료', P + 'bond_desc': '테이머가 테이밍 캡슐로 잡아 함께 싸우는 동료입니다. (레벨 %d)',
 P + 'fainted': '%s이(가) 쓰러져 테이밍 캡슐로 돌아갔다.',
 P + 'remnant': '쓰러진 %s의 기운이 남았다. 테이밍 캡슐을 던져 잡을 수 있다.',
 P + 'remnant_rare': '희귀한 %s의 기운이 남았다! 흩어지기 전에 테이밍 캡슐을 던지자.',
})
EN.update({
 P + 'level_up_short': 'Lv.%d!', P + 'level_up': '%1$s grew to level %2$d!', P + 'can_learn': 'You can teach a new skill from the taming capsule.',
 P + 'fx_recover': 'recover', P + 'fx_howl': 'howl!', P + 'fx_charge': 'charge!',
 P + 'bond_name': "Tamer's partner", P + 'bond_desc': 'A partner the tamer caught with the taming capsule. (level %d)',
 P + 'fainted': '%s fainted and returned to the taming capsule.',
 P + 'remnant': 'The defeated %s left a lingering aura. Throw the taming capsule to catch it.',
 P + 'remnant_rare': 'A rare %s left a lingering aura! Throw the taming capsule before it fades.',
})
H = 'actors.hero.heroclass.'
KO.update({
 H + 'tamer': '테이머',
 H + 'tamer_desc_short': '테이머는 마도구 _테이밍 캡슐_을 들고 시작합니다. 쓰러뜨린 적을 캡슐에 잡아 동료로 삼고, 함께 싸우며 키워 깊은 층의 몬스터와도 맞설 수 있게 합니다.',
 H + 'tamer_desc': '테이머는 마도구 _테이밍 캡슐_을 들고 시작합니다. 적을 쓰러뜨리면 그 자리에 잠깐 _쓰러진 기운_이 남는데, 캡슐을 던지면 그 몬스터를 잡을 수 있습니다. 처음에는 3마리까지 담고, 캡슐을 강화하면 더 담을 수 있습니다.\n\n잡은 몬스터는 _원래 모습과 고유한 능력을 그대로_ 지닌 채 한 번에 하나씩 나와 함께 싸웁니다. 지역마다 몬스터의 레벨이 다르며 _깊은 층일수록 레벨이 높습니다_. 동료는 적을 쓰러뜨릴 때 경험치를 얻어 레벨이 오르고, 오를 때마다 얻는 _훈련 점수_로 기술을 배웁니다. 희귀한 몬스터는 _전용 기술_을 지니고 있습니다.\n\n테이머 자신은 _장갑_을 끼고 싸웁니다. 동료가 쓰러져도 죽지 않고 캡슐로 돌아가 쉬며 체력을 되찾습니다. 전직·특성·갑옷 기술은 아직 전사의 것을 빌려 씁니다.\n\n테이머는 _정신 감지 물약_과 _자장가 주문서_를 감정한 상태로 시작합니다.',
 H + 'tamer_unlock': '테이머는 항상 해금되어 있습니다.',
})
EN.update({
 H + 'tamer': 'tamer',
 H + 'tamer_desc_short': 'The Tamer starts with the _taming capsule_. She catches defeated enemies in it, raising them as partners strong enough to face the deepest monsters.',
 H + 'tamer_desc': 'The Tamer starts with the _taming capsule_. A defeated enemy briefly leaves a _lingering aura_; throw the capsule at it to catch that monster. It holds 3 monsters at first, and more when upgraded.\n\nCaught monsters keep _their own looks and abilities_ and fight beside her one at a time. Monster levels differ by region, and _deeper floors have higher levels_. Partners gain experience from defeated enemies, and each level grants a _training point_ for learning skills. Rare monsters come with _exclusive skills_.\n\nThe Tamer herself fights with _gloves_. A partner that falls does not die; it returns to the capsule to rest and recover. Subclasses, talents and armor abilities are borrowed from the Warrior for now.\n\nThe Tamer starts with _potions of mind vision_ and _scrolls of lullaby_ identified.',
 H + 'tamer_unlock': 'The Tamer is always unlocked.',
})
set_keys(M + 'actors/actors_ko.properties', KO)
set_keys(M + 'actors/actors.properties', EN)

I = 'items.tamingcapsule.'
IKO = {
 I + 'name': '테이밍 캡슐',
 I + 'desc': '테이머의 마도구. 쓰러뜨린 적이 남긴 _쓰러진 기운_에 던지면 그 몬스터를 잡아 담습니다. 쓰러진 기운은 몇 턴 뒤 흩어지고, 희귀한 몬스터는 빠져나갈 수도 있습니다.\n\n잡은 몬스터는 한 번에 하나씩 꺼내 함께 싸웁니다. 캡슐 안의 동료는 쉬면서 체력을 되찾고, 체력이 절반 이상이면 다시 나올 수 있습니다.\n\n지금 _%1$d마리_까지 담을 수 있고, 동료의 체력과 공격력이 _%2$d%%_ 늘어나 있습니다. 강화하면 담을 수 있는 수(최대 6마리)와 동료의 능력치가 늘어납니다.',
 I + 'ac_capture': '포획', I + 'ac_partners': '동료',
 I + 'full': '캡슐이 가득 찼다. (최대 %d마리) 동료를 놓아주거나 캡슐을 강화하자.',
 I + 'no_remnant': '잡을 수 있는 쓰러진 기운이 보이지 않는다.',
 I + 'no_remnant_there': '그곳에는 쓰러진 기운이 없다.',
 I + 'blocked': '그곳까지 캡슐을 던질 수 없다.',
 I + 'capture_prompt': '캡슐을 던질 쓰러진 기운을 고르세요',
 I + 'escaped': '몬스터가 캡슐에서 빠져나와 흩어졌다...',
 I + 'caught': '%1$s을(를) 잡았다! (Lv.%2$d)',
 I + 'caught_rare': '희귀한 %1$s을(를) 잡았다! (Lv.%2$d)',
 I + 'has_exclusive': '%1$s은(는) 전용 기술 _%2$s_을(를) 지니고 있다.',
 I + 'too_tired': '%s은(는) 아직 쉬어야 한다. (체력 절반 이상이면 나올 수 있음)',
 I + 'no_room': '꺼낼 자리가 없다.',
 I + 'recalled': '%s을(를) 캡슐로 들여보냈다.',
 I + 'summoned': '가라, %s!',
 I + 'released': '%s을(를) 놓아주었다.',
 I + 'learned': '%1$s이(가) _%2$s_을(를) 배웠다!',
 I + 'list_head': '동료:',
 I + 'list_line': '%1$s Lv.%2$d (체력 %3$d/%4$d)',
}
IEN = {
 I + 'name': 'taming capsule',
 I + 'desc': "The tamer's magic tool. Throw it at the _lingering aura_ a defeated enemy leaves behind to catch that monster. Auras fade after a few turns, and rare monsters may break free.\n\nCaught monsters come out one at a time to fight beside you. Partners resting in the capsule recover health, and can come out again at half health or more.\n\nIt currently holds _%1$d monsters_, and partners have _%2$d%%_ more health and damage. Upgrading it raises its capacity (up to 6) and partner stats.",
 I + 'ac_capture': 'CAPTURE', I + 'ac_partners': 'PARTNERS',
 I + 'full': 'The capsule is full. (%d monsters) Release a partner or upgrade the capsule.',
 I + 'no_remnant': 'No lingering aura is in sight.',
 I + 'no_remnant_there': 'There is no lingering aura there.',
 I + 'blocked': "You can't throw the capsule there.",
 I + 'capture_prompt': 'Choose a lingering aura to throw the capsule at',
 I + 'escaped': 'The monster broke free and faded away...',
 I + 'caught': 'Caught %1$s! (Lv.%2$d)',
 I + 'caught_rare': 'Caught a rare %1$s! (Lv.%2$d)',
 I + 'has_exclusive': '%1$s knows the exclusive skill _%2$s_.',
 I + 'too_tired': '%s still needs rest. (It can come out at half health)',
 I + 'no_room': 'There is no room to call it out.',
 I + 'recalled': '%s returned to the capsule.',
 I + 'summoned': 'Go, %s!',
 I + 'released': 'You released %s.',
 I + 'learned': '%1$s learned _%2$s_!',
 I + 'list_head': 'Partners:',
 I + 'list_line': '%1$s Lv.%2$d (HP %3$d/%4$d)',
}
set_keys(M + 'items/items_ko.properties', IKO)
set_keys(M + 'items/items.properties', IEN)

W = 'windows.wndtamer.'
WKO = {
 W + 'empty': '아직 잡은 몬스터가 없습니다. 적을 쓰러뜨린 뒤 남는 쓰러진 기운에 캡슐을 던지세요.',
 W + 'pick': '동료를 고르면 능력치와 기술을 보고, 꺼내거나 기술을 가르칠 수 있습니다.',
 W + 'row': '%1$s Lv.%2$d (%3$d/%4$d)',
 W + 'out': '· 나와 있음', W + 'resting': '· 쉬는 중',
 W + 'capture': '쓰러진 기운에 캡슐 던지기',
 W + 'lv': 'Lv.%d',
 W + 'stats': '체력: _%1$d/%2$d_\n공격력: _%3$d~%4$d_\n명중: _%5$d_   회피: _%6$d_   방어: _0~%7$d_\n경험치: _%8$s_   훈련 점수: _%9$d_',
 W + 'skills_head': '기술 (%1$d/%2$d칸)',
 W + 'no_skills': '아직 배운 기술이 없습니다.',
 W + 'recall': '캡슐로 들여보내기', W + 'summon': '꺼내기', W + 'teach': '기술 가르치기', W + 'release': '놓아주기',
 W + 'release_confirm': '%s을(를) 놓아주면 다시 돌아오지 않습니다. 정말 놓아줄까요?',
 W + 'release_yes': '놓아주기', W + 'release_no': '그만두기',
 W + 'skill_row': '%1$s (Lv.%2$d · %3$d점)', W + 'skill_known': '%1$s (배움)',
 W + 'teach_title': '%s에게 기술 가르치기',
 W + 'teach_desc': '훈련 점수 _%1$d점_ · 기술 칸 %2$d/%3$d\n레벨이 오를 때마다 훈련 점수를 1점 얻고, 레벨 10·20에 기술 칸이 하나씩 늘어납니다.',
 W + 'skill_need': '필요: 레벨 %1$d 이상, 훈련 점수 %2$d점',
 W + 'forget': '%s 잊기',
 W + 'replace_desc': '기술 칸이 가득 찼습니다. %s이(가) 잊을 기술을 고르세요.',
}
WEN = {
 W + 'empty': 'No monsters caught yet. Defeat an enemy, then throw the capsule at the lingering aura it leaves.',
 W + 'pick': 'Choose a partner to see its stats and skills, call it out, or teach it skills.',
 W + 'row': '%1$s Lv.%2$d (%3$d/%4$d)',
 W + 'out': '- out', W + 'resting': '- resting',
 W + 'capture': 'Throw the capsule at an aura',
 W + 'lv': 'Lv.%d',
 W + 'stats': 'Health: _%1$d/%2$d_\nDamage: _%3$d-%4$d_\nAccuracy: _%5$d_   Evasion: _%6$d_   Armor: _0-%7$d_\nExp: _%8$s_   Training points: _%9$d_',
 W + 'skills_head': 'Skills (%1$d/%2$d slots)',
 W + 'no_skills': 'No skills learned yet.',
 W + 'recall': 'Return to capsule', W + 'summon': 'Call out', W + 'teach': 'Teach skill', W + 'release': 'Release',
 W + 'release_confirm': 'If you release %s it will not come back. Release it?',
 W + 'release_yes': 'Release', W + 'release_no': 'Cancel',
 W + 'skill_row': '%1$s (Lv.%2$d, %3$d pt)', W + 'skill_known': '%1$s (known)',
 W + 'teach_title': 'Teach %s',
 W + 'teach_desc': 'Training points: _%1$d_, skill slots %2$d/%3$d\nEach level grants 1 training point, and levels 10 and 20 add a skill slot.',
 W + 'skill_need': 'Requires level %1$d and %2$d training points',
 W + 'forget': 'Forget %s',
 W + 'replace_desc': 'All skill slots are full. Choose a skill for %s to forget.',
}
set_keys(M + 'windows/windows_ko.properties', WKO)
set_keys(M + 'windows/windows.properties', WEN)
print('ok')
