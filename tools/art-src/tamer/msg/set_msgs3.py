import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
P = 'actors.mobs.tamerpartner.'
NAMES = {
 'marksman': ('명사수', 'Marksman'), 'barrage': ('집중 사격', 'Barrage'), 'shield': ('보호막 두르기', 'Barrier'),
 'vuln_shot': ('약점 사격', 'Weak Spot'), 'mend': ('돌보기', 'Mend'), 'snare': ('옭아매기', 'Snare'), 'hex_aura': ('저주 기운', 'Hex Aura'),
 'rat_gnaw': ('갉아 물기', 'Gnaw'), 'rat_scurry': ('잽싼 발', 'Scurry'), 'rat_tenacity': ('끈질긴 생명력', 'Tenacity'),
 'snake_venom': ('독니', 'Venom Fang'), 'snake_coil': ('똬리 틀기', 'Coil'), 'snake_strike': ('기습 물기', 'Snap Strike'),
 'gnoll_spear': ('창 찌르기', 'Spear Thrust'), 'gnoll_yell': ('놀의 함성', 'Gnoll Yell'), 'gnoll_hide': ('질긴 가죽', 'Tough Hide'),
 'crab_shell': ('단단한 껍데기', 'Hard Shell'), 'crab_pinch': ('집게 조이기', 'Pinch'), 'crab_sidestep': ('옆걸음', 'Sidestep'),
 'slime_gel': ('말랑한 몸', 'Gel Body'), 'slime_spray': ('점액 뿌리기', 'Slime Spray'), 'slime_reform': ('재생 점액', 'Reform'),
 'skel_shards': ('뼛조각 폭발', 'Bone Shards'), 'skel_undying': ('불사의 뼈', 'Undying Bones'), 'skel_crush': ('뼈 부수기', 'Bone Crush'),
 'thief_nimble': ('날랜 손발', 'Nimble'), 'thief_feint': ('눈속임', 'Feint'), 'thief_stab': ('등 찌르기', 'Backstab'),
 'dm100_power': ('출력 강화', 'Overcharge'), 'dm100_surge': ('과전류', 'Surge'), 'dm100_circuit': ('방어 회로', 'Shield Circuit'),
 'guard_chain': ('쇠사슬', 'Chain'), 'guard_stance': ('경비 자세', 'Guard Stance'), 'guard_press': ('제압', 'Suppress'),
 'bat_leech': ('흡혈', 'Leech'), 'bat_wings': ('날갯짓', 'Flutter'), 'bat_sonic': ('초음파', 'Sonic Screech'),
 'brute_rage': ('분노', 'Rage'), 'brute_stomp': ('짓밟기', 'Stomp'), 'brute_muscle': ('우람한 근육', 'Brawn'),
 'shaman_focus': ('주술 집중', 'Spell Focus'), 'shaman_curse': ('저주', 'Curse'), 'shaman_veil': ('주술 장막', 'Veil'),
 'spin_web': ('거미줄', 'Web'), 'spin_venom': ('맹독', 'Deadly Venom'), 'spin_ambush': ('매복', 'Ambush'),
 'dm200_plate': ('강화 장갑판', 'Plating'), 'dm200_gas': ('독가스', 'Toxic Vent'), 'dm200_ram': ('들이받기', 'Ram'),
 'elem_burst': ('원소 폭발', 'Elemental Burst'), 'elem_armor': ('원소 장막', 'Elemental Ward'), 'elem_spark': ('원소 일격', 'Elemental Strike'),
 'monk_flurry': ('연속 권', 'Flurry of Fists'), 'monk_parry': ('흘려 막기', 'Parry'), 'monk_meditate': ('명상', 'Meditate'),
 'warlock_hex': ('저주 걸기', 'Hex Bolt'), 'warlock_siphon': ('생명 빼앗기', 'Siphon'), 'warlock_shroud': ('어둠 장막', 'Shroud'),
 'golem_pull': ('끌어당기기', 'Drag In'), 'golem_stone': ('돌 몸', 'Stone Body'), 'golem_slam': ('내리찍기', 'Slam'),
 'succ_charm': ('유혹', 'Allure'), 'succ_blink': ('순간 이동', 'Blink'), 'succ_drain': ('정기 흡수', 'Essence Drain'),
 'eye_pierce': ('꿰뚫는 시선', 'Piercing Gaze'), 'eye_dread': ('공포의 눈빛', 'Dread Stare'), 'eye_gaze': ('응시', 'Focused Gaze'),
 'scorp_sting': ('독침', 'Stinger'), 'scorp_carapace': ('갑각', 'Carapace'), 'scorp_snipe': ('저격', 'Snipe'),
 'rip_leap': ('도약', 'Leap'), 'rip_tear': ('찢어발기기', 'Rend'), 'rip_fury': ('악마의 분노', 'Demon Fury'),
 'scout_step': ('정찰 걸음', 'Scout Step'), 'scout_ambush': ('기습', 'Ambush Strike'), 'scout_chase': ('추격', 'Chase'),
 'jav_practice': ('투창 연습', 'Javelin Drill'), 'jav_pierce': ('관통 창', 'Piercing Javelin'), 'jav_distance': ('거리 두기', 'Keep Distance'),
 'scrap_armor': ('고철 갑옷', 'Scrap Armor'), 'scrap_swing': ('고철 휘두르기', 'Scrap Swing'), 'scrap_hide': ('녹슨 가죽', 'Rusty Hide'),
 'cent_formation': ('방진', 'Formation'), 'cent_order': ('돌격 명령', 'Charge Order'), 'cent_warcry': ('함성', 'War Cry'),
 'knight_shield': ('방패 벽', 'Shield Wall'), 'knight_charge': ('기사의 돌격', "Knight's Charge"), 'knight_blade': ('검술', 'Swordplay'),
 'bride_leech': ('피의 갈증', 'Blood Thirst'), 'bride_charm': ('매혹의 눈길', 'Enthrall'), 'bride_veil': ('밤의 장막', 'Night Veil'),
 'gen_m_smash': ('강타', 'Smash'), 'gen_m_grit': ('투지', 'Grit'), 'gen_m_tough': ('맷집', 'Toughness'),
 'gen_r_aim': ('조준', 'Aim'), 'gen_r_harass': ('견제', 'Harass'), 'gen_r_guard': ('방어막', 'Ward'),
 'gen_s_confuse': ('혼란', 'Confuse'), 'gen_s_mend': ('자가 치유', 'Self Mend'), 'gen_s_dodge': ('피하기', 'Dodge'),
}
KO = {P + 'skill_' + k: v[0] for k, v in NAMES.items()}
EN = {P + 'skill_' + k: v[1] for k, v in NAMES.items()}

TPL = {
 'stat_acc': ('명중이 %1$d+레벨/%2$d만큼 늘어납니다.', 'Accuracy +%1$d, plus 1 per %2$d levels.'),
 'stat_eva': ('회피가 %1$d+레벨/%2$d만큼 늘어납니다.', 'Evasion +%1$d, plus 1 per %2$d levels.'),
 'stat_dr': ('방어력이 %1$d+레벨/%2$d만큼 늘어납니다.', 'Armor +%1$d, plus 1 per %2$d levels.'),
 'stat_hp': ('최대 체력이 %d%% 늘어납니다.', 'Max health +%d%%.'),
 'on_hit': ('공격이 %1$d%% 확률로 적에게 %3$d턴 동안 _%2$s_ 상태를 겁니다.', 'Attacks have a %1$d%% chance to inflict _%2$s_ for %3$d turns.'),
 'on_hit_lvl': ('공격이 %1$d%% 확률로 적에게 _%2$s_ 상태를 겁니다. 동료의 레벨이 높을수록 강해집니다.', 'Attacks have a %1$d%% chance to inflict _%2$s_, stronger at higher levels.'),
 'hit_heal': ('공격으로 준 피해의 %d%%만큼 체력을 되찾습니다.', 'Heals for %d%% of damage dealt.'),
 'hit_extra': ('공격이 %1$d%% 확률로 급소를 찔러 피해가 %2$d%% 늘어납니다.', 'Attacks have a %1$d%% chance to deal %2$d%% more damage.'),
 'low_hp_dmg': ('체력이 절반 아래면 공격력이 %d%% 늘어납니다.', 'Below half health, damage +%d%%.'),
 'reflect': ('근접 공격을 받으면 받은 피해의 %d%%를 되돌려 줍니다.', 'Reflects %d%% of melee damage taken.'),
 'dmg_reduce': ('받는 피해가 %d%% 줄어듭니다.', 'Takes %d%% less damage.'),
 'knock': ('%2$d턴마다 다음 근접 공격의 피해가 %1$d%% 늘고 적을 1칸 밀쳐 냅니다.', 'Every %2$d turns, the next melee attack deals %1$d%% more damage and knocks the enemy back.'),
 'pulse_debuff': ('싸우는 중 %1$d칸 안의 적을 모두 %3$d턴 동안 _%2$s_ 상태로 만듭니다. (%4$d턴마다)', 'In combat, inflicts _%2$s_ on all enemies within %1$d tiles for %3$d turns. (every %4$d turns)'),
 'pulse_debuff_lvl': ('싸우는 중 %1$d칸 안의 적에게 모두 _%2$s_ 상태를 겁니다. (%3$d턴마다)', 'In combat, inflicts _%2$s_ on all enemies within %1$d tiles. (every %3$d turns)'),
 'pulse_damage': ('곁에 있는 적을 모두 쳐서 레벨에 따른 피해의 %1$d%%를 줍니다. (%2$d턴마다)', 'Strikes all adjacent enemies for %1$d%% of level-based damage. (every %2$d turns)'),
 'pulse_damage_buff': ('곁에 있는 적을 모두 쳐서 레벨에 따른 피해의 %1$d%%를 주고 _%3$s_ 상태를 겁니다. (%2$d턴마다)', 'Strikes all adjacent enemies for %1$d%% of level-based damage and inflicts _%3$s_. (every %2$d turns)'),
 'dash': ('2~%1$d칸 떨어진 적에게 곧장 달려들어 피해의 %2$d%%로 들이받습니다. (%3$d턴마다)', 'Rushes an enemy 2-%1$d tiles away, hitting for %2$d%% damage. (every %3$d turns)'),
 'heal_self': ('체력이 %1$d%% 아래로 떨어지면 최대 체력의 %2$d%%를 되찾습니다. (%3$d턴마다)', 'Below %1$d%% health, heals %2$d%% of max health. (every %3$d turns)'),
 'heal_ally': ('3칸 안에서 테이머나 자신이 다치면 둘 다 최대 체력의 %1$d%%만큼 치료합니다. (%2$d턴마다)', 'When it or the tamer is hurt within 3 tiles, heals both for %1$d%% of max health. (every %2$d turns)'),
 'barrier': ('싸우는 중 최대 체력의 %1$d%%만큼 보호막을 두릅니다. (%2$d턴마다)', 'In combat, gains a barrier worth %1$d%% of max health. (every %2$d turns)'),
 'blink': ('2~%1$d칸 떨어진 적의 곁으로 순간 이동합니다. (%2$d턴마다)', 'Teleports next to an enemy 2-%1$d tiles away. (every %2$d turns)'),
 'pull': ('2~%1$d칸 떨어진 적을 끌어당기고 2턴 동안 불구로 만듭니다. (%2$d턴마다)', 'Pulls in an enemy 2-%1$d tiles away and cripples it for 2 turns. (every %2$d turns)'),
 'regen': ('%d턴마다 체력을 조금씩 되찾습니다.', 'Regenerates a little health every %d turns.'),
 'ranged_bonus': ('%2$d칸 이상 떨어진 적에게 주는 피해가 %1$d%% 늘어납니다.', 'Deals %1$d%% more damage to enemies %2$d or more tiles away.'),
 'ranged_bonus_any': ('떨어진 적에게 주는 원거리 피해가 %1$d%% 늘어납니다.', 'Ranged damage to distant enemies +%1$d%%.'),
 'barrage': ('%1$d턴마다 다음 원거리 공격의 피해가 %2$d%% 늘어납니다.', 'Every %1$d turns, the next ranged attack deals %2$d%% more damage.'),
}
for k, v in TPL.items():
    KO[P + 'tpl_' + k] = v[0]; EN[P + 'tpl_' + k] = v[1]

SH = {
 'stat_acc': ('명중 상승', 'more accuracy'), 'stat_eva': ('회피 상승', 'more evasion'), 'stat_dr': ('방어력 상승', 'more armor'),
 'stat_hp': ('최대 체력 +%d%%', 'max health +%d%%'),
 'on_hit': ('%1$d%% 확률로 %2$s', '%1$d%% chance: %2$s'),
 'hit_heal': ('준 피해의 %d%% 회복', 'heals %d%% of damage dealt'),
 'hit_extra': ('%1$d%% 확률로 피해 +%2$d%%', '%1$d%% chance: +%2$d%% damage'),
 'low_hp_dmg': ('체력 절반 아래면 공격력 +%d%%', '+%d%% damage below half health'),
 'reflect': ('근접 피해 %d%% 반사', 'reflects %d%% melee damage'),
 'dmg_reduce': ('받는 피해 -%d%%', '-%d%% damage taken'),
 'knock': ('%d턴마다 강타 + 밀쳐 냄', 'heavy hit + knockback every %d turns'),
 'pulse_debuff': ('%1$d칸 안의 적에게 %2$s', '%2$s on enemies within %1$d'),
 'pulse_damage': ('곁의 적을 모두 침', 'hits all adjacent enemies'),
 'dash': ('먼 적에게 돌진', 'rushes distant enemies'),
 'heal_self': ('위급할 때 크게 회복', 'big heal when in danger'),
 'heal_ally': ('테이머와 함께 회복', 'heals itself and the tamer'),
 'barrier': ('싸울 때 보호막', 'barrier in combat'),
 'blink': ('적 곁으로 순간 이동', 'teleports to enemies'),
 'pull': ('먼 적을 끌어옴', 'pulls distant enemies'),
 'regen': ('%d턴마다 체력 회복', 'regenerates every %d turns'),
 'ranged_bonus': ('원거리 피해 +%d%%', '+%d%% ranged damage'),
 'barrage': ('%d턴마다 강한 원거리 공격', 'strong ranged shot every %d turns'),
}
for k, v in SH.items():
    KO[P + 'tplshort_' + k] = v[0]; EN[P + 'tplshort_' + k] = v[1]

KO.update({
 P + 'kind_melee': '근접형', P + 'kind_ranged': '원거리형', P + 'kind_special': '특수형',
 P + 'info_head': '_테이머의 동료 · %3$s · Lv.%1$d_ (경험치 %2$s)',
 P + 'level_gain': '능력치 변화: 체력 +%1$d, 공격 +%2$d%%, 명중 +%3$d, 회피 +%4$d, 방어 +%5$d',
 P + 'new_skill': '%1$s이(가) 이제 _%2$s_ 기술을 배울 수 있다.',
 P + 'new_slot': '기술 칸이 %d칸으로 늘었다!',
 P + 'fx_skill': '%s!', P + 'fx_mend': '돌보기', P + 'fx_barrier': '보호막',
})
EN.update({
 P + 'kind_melee': 'Melee', P + 'kind_ranged': 'Ranged', P + 'kind_special': 'Special',
 P + 'info_head': "_Tamer's partner, %3$s, Lv.%1$d_ (exp %2$s)",
 P + 'level_gain': 'Stats: HP +%1$d, damage +%2$d%%, accuracy +%3$d, evasion +%4$d, armor +%5$d',
 P + 'new_skill': '%1$s can now learn _%2$s_.',
 P + 'new_slot': 'Skill slots increased to %d!',
 P + 'fx_skill': '%s!', P + 'fx_mend': 'Mend', P + 'fx_barrier': 'Barrier',
})

H = 'actors.hero.heroclass.'
KO[H + 'tamer_desc'] = '테이머는 마도구 _테이밍 캡슐_을 들고 시작합니다. 적을 쓰러뜨리면 그 자리에 잠깐 _쓰러진 기운_이 남는데, 캡슐을 던지면 그 몬스터를 잡을 수 있습니다. 캡슐은 처음에 3마리까지 담고, _테이머 레벨 7·13·19_에 한 칸씩 늘어 최대 6마리를 담으며, 레벨이 오를수록 동료도 강해집니다.\\n\\n잡은 몬스터는 _원래 모습과 고유한 능력을 그대로_ 지닌 채 한 번에 하나씩 나와 함께 싸웁니다. 동료는 _근접형·원거리형·특수형_으로 나뉘어 유형마다 배우는 기술과 레벨당 크는 능력치가 다르고, 몬스터마다 _고유 기술 3개_를 배울 수 있습니다. 지역마다 몬스터의 레벨이 다르며 _깊은 층일수록 레벨이 높습니다_. 누가 쓰러뜨리든 적이 쓰러지면 동료가 경험치를 얻고, _레벨이 높은 적일수록 많이_ 얻습니다. _경험의 물약_을 동료에게 던지면 레벨이 2 오릅니다. 희귀한 몬스터는 _전용 기술_을 지니고 있습니다.\\n\\n테이머 자신은 _장갑_을 끼고 싸웁니다. 동료가 쓰러져도 죽지 않고 캡슐로 돌아가 쉬며 체력을 되찾습니다. 특성으로 포획 능력과 동료를 강하게 할 수 있습니다. 전직과 갑옷 기술은 아직 전사의 것을 빌려 씁니다.\\n\\n테이머는 _정신 감지 물약_과 _자장가 주문서_를 감정한 상태로 시작합니다.'
EN[H + 'tamer_desc'] = 'The Tamer starts with the _taming capsule_. A defeated enemy briefly leaves a _lingering aura_; throw the capsule at it to catch that monster. The capsule holds 3 monsters at first and gains a slot at _tamer levels 7, 13 and 19_ (up to 6), and partners grow stronger as she levels.\\n\\nCaught monsters keep _their own looks and abilities_ and fight beside her one at a time. Partners are _melee, ranged or special_ types, each with its own skill pool and stat growth, and every monster can learn _3 unique skills_. Monster levels differ by region, and _deeper floors have higher levels_. Whoever lands the killing blow, the partner gains experience, _more for higher level enemies_. Throwing a _potion of experience_ at a partner raises it 2 levels. Rare monsters come with _exclusive skills_.\\n\\nThe Tamer herself fights with _gloves_. A partner that falls does not die; it returns to the capsule to rest. Talents improve capturing and partners. Subclasses and armor abilities are borrowed from the Warrior for now.\\n\\nThe Tamer starts with _potions of mind vision_ and _scrolls of lullaby_ identified.'

set_keys(M + 'actors/actors_ko.properties', KO)
set_keys(M + 'actors/actors.properties', EN)

W = 'windows.wndtamer.'
set_keys(M + 'windows/windows_ko.properties', {
 W + 'kind_melee': '근접형', W + 'kind_ranged': '원거리형', W + 'kind_special': '특수형',
 W + 'kshort_melee': '근접', W + 'kshort_ranged': '원거리', W + 'kshort_special': '특수',
 W + 'growth_melee': '레벨당 체력 +1.5%, 5레벨마다 방어 +1',
 W + 'growth_ranged': '레벨당 공격력 +1.5%, 4레벨마다 명중 +1',
 W + 'growth_special': '레벨당 체력·공격력 +0.8%, 4레벨마다 회피 +1',
 W + 'tab_unique': '고유 기술', W + 'tab_melee': '근접 기술', W + 'tab_ranged': '원거리 기술', W + 'tab_special': '특수 기술',
 W + 'unique_tag': '이 몬스터만의 고유 기술',
 W + 'teach_desc': '훈련 점수 _%1$d점_ · 기술 칸 %2$d/%3$d · 지금 _Lv.%4$d_\\n고유 기술은 레벨 5·12·20에, 유형 기술은 저마다 정해진 레벨에 배웁니다. 기술 칸은 처음 2칸이고 레벨 8·15·22에 하나씩 늘어납니다.',
})
set_keys(M + 'windows/windows.properties', {
 W + 'kind_melee': 'Melee', W + 'kind_ranged': 'Ranged', W + 'kind_special': 'Special',
 W + 'kshort_melee': 'Melee', W + 'kshort_ranged': 'Ranged', W + 'kshort_special': 'Special',
 W + 'growth_melee': 'Per level: HP +1.5%, armor +1 every 5 levels',
 W + 'growth_ranged': 'Per level: damage +1.5%, accuracy +1 every 4 levels',
 W + 'growth_special': 'Per level: HP and damage +0.8%, evasion +1 every 4 levels',
 W + 'tab_unique': 'Unique', W + 'tab_melee': 'Melee skills', W + 'tab_ranged': 'Ranged skills', W + 'tab_special': 'Special skills',
 W + 'unique_tag': 'Unique to this monster',
 W + 'teach_desc': 'Training points: _%1$d_ | Skill slots %2$d/%3$d | Now _Lv.%4$d_\\nUnique skills unlock at levels 5, 12 and 20; type skills each have their own level. You start with 2 skill slots and gain one at levels 8, 15 and 22.',
})
I = 'items.potions.potionofexperience.'
set_keys(M + 'items/items_ko.properties', {
 I + 'partner': '%s에게 경험의 물약이 쏟아졌다! 레벨이 2 오른다.',
 I + 'partner_max': '%s은(는) 이미 최고 레벨이다.',
 I + 'desc_tamer': '테이머의 동료에게 던지면 그 동료의 레벨이 2 오릅니다.',
})
set_keys(M + 'items/items.properties', {
 I + 'partner': 'The potion of experience splashes over %s! It gains 2 levels.',
 I + 'partner_max': '%s is already at max level.',
 I + 'desc_tamer': "Throw it at the Tamer's partner to raise its level by 2.",
})
print('done')
