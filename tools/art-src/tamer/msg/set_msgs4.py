import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
P = 'actors.mobs.tamerpartner.'
NAMES = {
 'gnoll_spear': ('사나운 일격', 'Savage Blow'), 'crab_regrow': ('집게 재생', 'Regrow Claw'),
 'slime_gel': ('탄력 있는 몸', 'Elastic Body'), 'slime_spray': ('끈적한 점액', 'Sticky Slime'),
 'skel_rattle': ('뼈 덜그럭', 'Bone Rattle'), 'guard_taunt': ('도발', 'Provoke'), 'guard_press': ('곤봉 내려치기', 'Baton Strike'),
 'bat_echo': ('반향 위치', 'Echolocation'), 'brute_menace': ('위압', 'Menace'), 'shaman_chant': ('주문 영창', 'Chant'),
 'spin_silk': ('거미줄 고치', 'Silk Cocoon'), 'spin_prey': ('먹잇감 사냥', 'Prey on the Weak'),
 'dm200_repair': ('자가 수리', 'Self Repair'), 'monk_pressure': ('혈 자리 찌르기', 'Pressure Point'), 'monk_iron': ('금강', 'Iron Body'),
 'golem_guard': ('수호의 거체', 'Guardian Bulk'), 'succ_adore': ('애정 공세', 'Adoration'), 'succ_dance': ('유혹의 춤', 'Alluring Dance'),
 'succ_veil': ('매혹의 베일', 'Veil of Charm'), 'rip_hunt': ('피 냄새', 'Blood Scent'), 'rip_hide': ('악마 가죽', 'Demon Hide'),
 'scrap_spikes': ('고철 가시', 'Scrap Spikes'), 'knight_valor': ('기사도', 'Valor'),
 'bride_grace': ('우아한 몸짓', 'Grace'), 'bride_adore': ('홀린 먹잇감', 'Enthralled Prey'),
 'statue_guard': ('파수꾼', 'Sentinel'), 'statue_stone': ('돌의 몸', 'Stone Form'), 'statue_smite': ('석상의 일격', 'Statue Smite'),
 'mimic_gulp': ('한입에 꿀꺽', 'Gulp'), 'mimic_lid': ('뚜껑 닫기', 'Shut Lid'), 'mimic_snap': ('기습 물기', 'Ambush Bite'),
 'wraith_chill': ('서늘한 손길', 'Chilling Touch'), 'wraith_wail': ('통곡', 'Wail'), 'wraith_siphon': ('영혼 흡수', 'Soul Siphon'),
 'pir_bite': ('물어뜯기', 'Tear'), 'pir_frenzy': ('피의 광란', 'Blood Frenzy'), 'pir_scales': ('단단한 비늘', 'Hard Scales'),
 'cg_shards': ('결정 파편', 'Crystal Shards'), 'cg_ward': ('수정 방벽', 'Crystal Bulwark'), 'cg_mirror': ('결정 반사', 'Crystal Mirror'),
 'cw_prism': ('프리즘', 'Prism'), 'cw_flash': ('섬광', 'Flash'), 'cw_glow': ('빛의 막', 'Glow Ward'),
 'gg_brace': ('버티기', 'Brace'), 'gg_thrust': ('창 꿰뚫기', 'Spear Thrust'), 'gg_shout': ('경비의 고함', 'Guard Shout'),
 'sap_tremor': ('땅 울림', 'Tremor'), 'sap_tough': ('광부의 체력', "Miner's Grit"), 'sap_pick': ('곡괭이질', 'Pickaxe'),
 'flurry': ('역습의 극의', 'Counter Stance'), 'corrode': ('파편 포격', 'Shrapnel Shot'), 'chaos_touch': ('혼돈의 장막', 'Chaos Veil'),
}
KO = {P + 'skill_' + k: v[0] for k, v in NAMES.items()}
EN = {P + 'skill_' + k: v[1] for k, v in NAMES.items()}
EXD = {
 'blood_fang': ('알비노 쥐의 전용 기술. 출혈 중인 적에게 주는 피해가 35% 늘고, 그 피해의 20%만큼 체력을 되찾습니다.',
                "The albino rat's exclusive skill. Deals 35% more damage to bleeding enemies and heals for 20% of that damage."),
 'iron_hide': ('갑옷 두른 브루트·소라게의 전용 기술. 싸우는 중 10턴마다 4턴 동안 둘레의 적이 이 동료를 노리게 하고, 근접 공격을 받으면 받은 피해의 20%를 되돌려 줍니다.',
               'Exclusive to armored brutes and hermit crabs. In combat, every 10 turns it draws nearby enemies to itself for 4 turns, and reflects 20% of melee damage taken.'),
 'acid_body': ('부식성 슬라임·산성 전갈의 전용 기술. 산성 점액이 묻은 적에게 주는 피해가 35% 늘고, 자신은 산성 점액에 물들지 않습니다.',
               'Exclusive to caustic slimes and acidic scorpios. Deals 35% more damage to enemies covered in caustic ooze, and is never oozed itself.'),
 'shadow_hand': ('산적의 전용 기술. 회피가 2+레벨/5만큼 늘고, 이 동료가 쓰러뜨린 적에게서 30% 확률로 금화를 훔쳐 옵니다.',
                 "The bandit's exclusive skill. Evasion +2 plus 1 per 5 levels, and enemies it defeats have a 30% chance to drop stolen gold."),
 'flurry': ('노련한 수도승의 전용 기술. 적의 공격을 피하면 다음 공격의 피해가 60% 늘어납니다.',
            "The senior monk's exclusive skill. After dodging an enemy attack, its next attack deals 60% more damage."),
 'corrode': ('DM-201의 전용 기술. 싸우는 중 10턴마다 6칸 안의 적에게 금속 파편을 쏘아 레벨에 따른 피해를 줍니다.',
             "DM-201's exclusive skill. In combat, every 10 turns it fires metal shrapnel at an enemy within 6 tiles for level-based damage."),
 'chaos_touch': ('혼돈의 정령의 전용 기술. 받는 피해를 20% 확률로 흘려보내 무효로 만듭니다.',
                 "The chaos elemental's exclusive skill. Has a 20% chance to deflect incoming damage entirely."),
}
for k, v in EXD.items():
    KO[P + 'skill_' + k + '_desc'] = v[0]; EN[P + 'skill_' + k + '_desc'] = v[1]
KO.update({
 P + 'tpl_taunt': '싸우는 중 %1$d턴 동안 둘레의 적이 이 동료만 노리게 합니다. (%2$d턴마다)',
 P + 'tpl_bonus_vs': '_%2$s_ 상태인 적에게 주는 피해가 %1$d%% 늘어납니다.',
 P + 'tplshort_taunt': '적의 공격을 끌어옴',
 P + 'tplshort_bonus_vs': '%2$s 상태인 적에게 피해 +%1$d%%',
 P + 'fx_counter': '역습!', P + 'fx_chaos': '흘려보냄!',
})
EN.update({
 P + 'tpl_taunt': 'In combat, makes nearby enemies target only this partner for %1$d turns. (every %2$d turns)',
 P + 'tpl_bonus_vs': 'Deals %1$d%% more damage to enemies affected by _%2$s_.',
 P + 'tplshort_taunt': 'draws enemy attacks',
 P + 'tplshort_bonus_vs': '+%1$d%% damage vs %2$s',
 P + 'fx_counter': 'Counter!', P + 'fx_chaos': 'Deflected!',
})
set_keys(M + 'actors/actors_ko.properties', KO)
set_keys(M + 'actors/actors.properties', EN)
I = 'items.tamingcapsule.'
print('done')
