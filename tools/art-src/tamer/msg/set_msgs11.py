import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
def get(path, key):
    for line in open(path, encoding='utf-8'):
        if line.startswith(key + '='): return line[len(key)+1:].rstrip('\n')
KA, EA = M + 'actors/actors_ko.properties', M + 'actors/actors.properties'
KI, EI = M + 'items/items_ko.properties', M + 'items/items.properties'
KW, EW = M + 'windows/windows_ko.properties', M + 'windows/windows.properties'
P = 'actors.mobs.tamerpartner.'
TPL = {
 'summon': ('싸우는 중 %3$d턴마다 %4$s %1$d마리를 불러내 %2$d턴 동안 함께 싸웁니다.', 'In combat, every %3$d turns it calls %1$d %4$s to fight alongside it for %2$d turns.'),
 'counter': ('근접 공격을 받으면 %1$d%% 확률로 곧바로 받아쳐 피해의 %2$d%%를 줍니다.', 'When struck in melee, it has a %1$d%% chance to counter at once for %2$d%% damage.'),
 'execute': ('체력이 %1$d%% 이하인 적에게 주는 피해가 %2$d%% 늘어납니다.', 'Deals %2$d%% more damage to enemies at or below %1$d%% health.'),
 'chain': ('적을 맞히면 %1$d%% 확률로 3칸 안의 다른 적 둘에게 번져 피해의 %2$d%%를 줍니다.', 'Hits have a %1$d%% chance to arc to up to two other enemies within 3 tiles for %2$d%% damage.'),
 'double': ('공격이 %1$d%% 확률로 한 번 더 몰아쳐 피해가 %2$d%% 늘어납니다.', 'Attacks have a %1$d%% chance to strike again for %2$d%% more damage.'),
 'shed': ('체력이 %1$d%% 아래로 떨어지면 나쁜 상태를 모두 벗어 던지고 최대 체력의 %2$d%%를 되찾습니다. (%3$d턴마다)', 'Below %1$d%% health it sheds all negative effects and heals %2$d%% of max health. (every %3$d turns)'),
 'mark': ('적을 맞히면 %2$d턴 동안 표식을 남깁니다. 테이머가 표식이 남은 적을 치면 피해가 %1$d%% 늘어납니다.', 'Hits mark the enemy for %2$d turns. The tamer deals %1$d%% more damage to marked enemies.'),
 'kill_frenzy': ('적을 쓰러뜨릴 때마다 %2$d턴 동안 공격력이 %1$d%%씩 쌓입니다. (최대 3겹)', 'Each defeated enemy stacks +%1$d%% damage for %2$d turns. (up to 3 stacks)'),
 'devour': ('적을 쓰러뜨릴 때마다 최대 체력이 %1$d 영구히 오릅니다. (레벨×%2$d까지)', 'Each defeated enemy permanently raises its max health by %1$d. (up to level x%2$d)'),
 'last_stand': ('층마다 한 번, 쓰러질 만한 피해를 받으면 체력 1로 버티고 %d턴 동안 피해를 받지 않습니다.', 'Once per floor, a fatal blow leaves it at 1 health and it takes no damage for %d turns.'),
 'stealth_kill': ('적을 쓰러뜨리면 %d턴 동안 모습을 감춥니다.', 'Defeating an enemy turns it invisible for %d turns.'),
 'shield_tamer': ('싸우는 중 4칸 안의 테이머에게 테이머 최대 체력의 %1$d%%만큼 보호막을 씌웁니다. (%2$d턴마다)', 'In combat, it shields the tamer within 4 tiles for %1$d%% of her max health. (every %2$d turns)'),
 'haste_on_hit': ('피해를 받으면 %1$d턴 동안 이동 속도가 1.5배가 됩니다. (%2$d턴마다)', 'Taking damage makes it 1.5x faster for %1$d turns. (every %2$d turns)'),
 'spit': ('싸우는 중 2~%1$d칸 떨어진 적에게 던져 레벨에 따른 피해의 %2$d%%를 주고 _%4$s_ 상태를 겁니다. (%3$d턴마다)', 'In combat, it hurls a shot at an enemy 2-%1$d tiles away for %2$d%% level-based damage and inflicts _%4$s_. (every %3$d turns)'),
 'thorn_aura': ('싸우는 중 매 턴 곁의 적들이 피해(레벨의 %d%%)를 입습니다.', 'In combat, adjacent enemies take damage (%d%% of its level) every turn.'),
 'faint_burst': ('쓰러질 때 남은 힘을 터뜨려 곁의 적들에게 레벨에 따른 피해의 %d%%를 줍니다.', 'When it falls, it bursts and deals %d%% level-based damage to adjacent enemies.'),
 'kill_heal': ('적을 쓰러뜨리면 최대 체력의 %d%%를 되찾습니다.', 'Defeating an enemy heals %d%% of its max health.'),
 'cleave': ('근접 공격이 곁의 다른 적들에게도 피해의 %d%%를 줍니다.', 'Melee attacks also hit other adjacent enemies for %d%% damage.'),
 'ambush': ('자신을 노리지 않던 적에게 주는 피해가 %d%% 늘어납니다.', 'Deals %d%% more damage to enemies that are not targeting it.'),
 'steal': ('적을 맞히면 %d%% 확률로 금화를 훔쳐 떨어뜨립니다.', 'Hits have a %d%% chance to steal some gold.'),
}
SHORT = {
 'summon': ('동료를 불러냄', 'calls allies'), 'counter': ('%d%% 확률로 반격', '%d%% counterattack'),
 'execute': ('약한 적에게 피해 +%d%%', 'finishes weak foes'), 'chain': ('%d%% 확률로 번짐', '%d%% chance to arc'),
 'double': ('%d%% 확률로 한 번 더', '%d%% chance to strike again'), 'shed': ('위급할 때 허물 벗기', 'sheds when in danger'),
 'mark': ('테이머가 노릴 표식', 'marks foes for the tamer'), 'kill_frenzy': ('쓰러뜨릴수록 강해짐 +%d%%', '+%d%% per kill'),
 'devour': ('쓰러뜨릴수록 최대 체력 상승', 'grows on kills'), 'last_stand': ('층마다 한 번 버팀', 'survives once per floor'),
 'stealth_kill': ('쓰러뜨리면 모습을 감춤', 'vanishes on kills'), 'shield_tamer': ('테이머에게 보호막', 'shields the tamer'),
 'haste_on_hit': ('맞으면 빨라짐', 'speeds up when hit'), 'spit': ('멀리 던지기', 'ranged throw'),
 'thorn_aura': ('곁의 적에게 매 턴 피해', 'damages adjacent foes'), 'faint_burst': ('쓰러질 때 폭발', 'bursts on falling'),
 'kill_heal': ('쓰러뜨리면 회복 %d%%', 'heals %d%% on kills'), 'cleave': ('곁의 적도 벰 %d%%', 'cleaves %d%%'),
 'ambush': ('기습 피해 +%d%%', '+%d%% ambush damage'), 'steal': ('%d%% 확률로 금화', '%d%% gold steal'),
}
KO, EN = {}, {}
for k, (ko, en) in TPL.items():
    KO[P + 'tpl_' + k] = ko; EN[P + 'tpl_' + k] = en
for k, (ko, en) in SHORT.items():
    KO[P + 'tplshort_' + k] = ko; EN[P + 'tplshort_' + k] = en
KO.update({
 P + 'hunted_name': '표식', P + 'hunted_desc': '테이머의 동료가 이 적에게 표식을 남겼습니다.\\n\\n테이머가 이 적을 칠 때 피해가 %1$d%% 늘어납니다.\\n\\n남은 턴: %2$s.',
 P + 'frenzy_name': '광란', P + 'frenzy_desc': '적을 쓰러뜨릴 때마다 공격력이 쌓입니다.\\n\\n공격력 +%1$d%%, 남은 턴: %2$d.',
 P + 'steadfast_name': '버티기', P + 'steadfast_desc': '쓰러질 뻔한 순간을 버텨 냈습니다. 잠시 동안 피해를 받지 않습니다.\\n\\n남은 턴: %s.',
 P + 'fx_signature': '필살 공격!',
 'actors.mobs.giantslime.name': '거대 슬라임',
 'actors.mobs.giantslime.desc': '테이머의 손에서 자라난 슬라임이 몸집을 몇 배로 불린 모습입니다. 느릿하지만 묵직하고, 슬라임답게 큰 피해를 흘려 받아 냅니다. 몸속에 짙은 핵이 일렁입니다.',
 'actors.buffs.commandorders.action_name': '지휘',
 'actors.hero.herosubclass.commander': '지휘관',
 'actors.hero.herosubclass.commander_short_desc': '_지휘관_은 나와 있는 동료에게 _필살 공격_과 _기술·이동·방어 지시_를 내립니다.',
 'actors.hero.herosubclass.commander_desc': '지휘관은 화면의 _지휘 버튼_으로 나와 있는 동료에게 직접 지시합니다. 지시에는 _지휘력_(최대 3, 25턴마다 1 회복)을 씁니다.\\n\\n- _필살 공격_(지휘력 2): 동료가 그 자리에서 공격력의 2.5배로 내려치거나 힘을 모아 쏩니다. 붙어 있으면 적을 밀쳐 냅니다.\\n- _기술 지시_(지휘력 1): 동료의 기술 하나를 재사용 대기와 상관없이 바로 쓰게 합니다.\\n- _공격 지시_: 고른 적만 끝까지 노리고, 그 적에게 주는 피해가 20% 늘어납니다.\\n- _이동 지시_: 고른 자리로 가서 그곳을 지키며, 닿는 적만 칩니다.\\n- _방어 지시_: 테이머 곁을 떠나지 않고, 닿는 적만 칩니다.\\n- _자유 행동_: 지시를 거둡니다.',
})
EN.update({
 P + 'hunted_name': 'Marked', P + 'hunted_desc': "The tamer's partner has marked this enemy.\\n\\nThe tamer deals %1$d%% more damage to it.\\n\\nTurns remaining: %2$s.",
 P + 'frenzy_name': 'Frenzy', P + 'frenzy_desc': 'Each defeated enemy stacks more damage.\\n\\nDamage +%1$d%%, turns remaining: %2$d.',
 P + 'steadfast_name': 'Steadfast', P + 'steadfast_desc': 'It held on through a fatal blow and takes no damage for a short while.\\n\\nTurns remaining: %s.',
 P + 'fx_signature': 'Signature strike!',
 'actors.mobs.giantslime.name': 'giant slime',
 'actors.mobs.giantslime.desc': "A slime raised by a tamer has swollen to many times its size. Slow but heavy, it still shrugs off big hits like any slime, a dark core churning inside it.",
 'actors.buffs.commandorders.action_name': 'Command',
 'actors.hero.herosubclass.commander': 'Commander',
 'actors.hero.herosubclass.commander_short_desc': 'The _Commander_ gives her partner _signature strikes_ and _skill, move and guard orders_.',
 'actors.hero.herosubclass.commander_desc': "The Commander directs the partner that is out using the _command button_. Orders spend _command points_ (max 3, 1 every 25 turns).\\n\\n- _Signature strike_ (2): the partner strikes or fires for 2.5x damage, knocking adjacent enemies back.\\n- _Skill order_ (1): the partner uses one of its skills immediately, ignoring cooldown.\\n- _Attack order_: it hunts the chosen enemy and deals 20% more damage to it.\\n- _Move order_: it goes to the chosen spot and holds it, hitting only enemies in reach.\\n- _Guard order_: it stays beside the tamer, hitting only enemies in reach.\\n- _Free_: cancels orders.",
})
T = 'actors.hero.talent.'
TK = {
 'signature_drill': ('필살 훈련', '_+1:_ 지휘관의 필살 공격 피해가 _20%_ 늘어납니다.\\n\\n_+2:_ 피해 _40%_.\\n\\n_+3:_ 피해 _60%_.',
                     'Signature Drill', "_+1:_ The Commander's signature strike deals _20%_ more damage.\\n\\n_+2:_ _40%_.\\n\\n_+3:_ _60%_."),
 'quick_command': ('재빠른 호령', '_+1:_ 지휘력이 _25%_ 더 빨리 찹니다.\\n\\n_+2:_ _50%_ 더 빨리.\\n\\n_+3:_ _75%_ 더 빨리.',
                   'Quick Command', '_+1:_ Command points recover _25%_ faster.\\n\\n_+2:_ _50%_ faster.\\n\\n_+3:_ _75%_ faster.'),
 'steady_guard': ('굳건한 방진', '_+1:_ 방어 지시 중인 동료가 받는 피해가 _10%_ 줄고, 그 동료가 곁에 있으면 테이머가 받는 피해도 _5%_ 줄어듭니다.\\n\\n_+2:_ 동료 _20%_, 테이머 _10%_.\\n\\n_+3:_ 동료 _30%_, 테이머 _15%_.',
                  'Steady Guard', '_+1:_ A partner under a guard order takes _10%_ less damage, and the tamer takes _5%_ less while it is adjacent.\\n\\n_+2:_ _20%_ and _10%_.\\n\\n_+3:_ _30%_ and _15%_.'),
}
for k, (kt, kd, et, ed) in TK.items():
    KO[T + k + '.title'] = kt; KO[T + k + '.desc'] = kd; EN[T + k + '.title'] = et; EN[T + k + '.desc'] = ed
X = 'actors.buffs.explorertools.'
TOOLD = {
 'salve': ('최대 체력의 %d%%를 바로 되찾습니다.', 'Instantly heals %d%% of max health.'),
 'tonic': ('10턴 동안 매 턴 최대 체력의 %s%%를 되찾습니다.', 'Heals %s%% of max health every turn for 10 turns.'),
 'whetstone': ('다음 공격 2번의 피해가 %d%% 늘어납니다.', 'The next 2 attacks deal %d%% more damage.'),
 'sprint': ('10턴 동안 이동 속도가 %s배가 됩니다.', 'Movement speed x%s for 10 turns.'),
 'ward': ('15턴 동안 받는 마법 피해가 %d%% 줄어듭니다.', 'Magic damage taken is reduced by %d%% for 15 turns.'),
 'tape': ('20턴 동안 최대 체력의 %d%%만큼 보호막을 두릅니다.', 'Grants a barrier worth %d%% of max health for 20 turns.'),
 'eyedrop': ('12턴 동안 명중이 %1$d%%, 회피가 %2$d%% 늘어납니다.', 'Accuracy +%1$d%% and evasion +%2$d%% for 12 turns.'),
 'candy': ('나쁜 상태를 모두 풀고 최대 체력의 %d%%를 되찾습니다.', 'Cures all negative effects and heals %d%% of max health.'),
}
for k, (ko, en) in TOOLD.items():
    KO[X + 'tool_' + k + '_desc'] = ko; EN[X + 'tool_' + k + '_desc'] = en
KO.update({
 X + 'tonic_desc': '약초 진액이 몸에 스며들어 상처가 아물고 있습니다.\\n\\n매 턴 최대 체력의 %1$s%%를 되찾습니다.\\n\\n남은 턴: %2$d.',
 X + 'whetstone_desc': '무기와 발톱이 날카롭게 섰습니다.\\n\\n다음 공격 %1$d번의 피해가 %2$d%% 늘어납니다. %3$d턴 뒤에는 무뎌집니다.',
 X + 'sprint_desc': '단맛이 다리에 힘을 불어넣습니다.\\n\\n이동 속도가 %1$s배가 됩니다.\\n\\n남은 턴: %2$s.',
 X + 'ward_desc': '부적이 마력을 흩어 냅니다.\\n\\n받는 마법 피해(완드·마법 탄·광선 등)가 %1$d%% 줄어듭니다.\\n\\n남은 턴: %2$s.',
 X + 'eyedrop_desc': '눈이 맑아져 적의 움직임이 또렷이 보입니다.\\n\\n명중이 %1$d%%, 회피가 %2$d%% 늘어납니다.\\n\\n남은 턴: %3$s.',
})
EN.update({
 X + 'tonic_desc': 'Herbal tonic is mending wounds.\\n\\nHeals %1$s%% of max health each turn.\\n\\nTurns remaining: %2$d.',
 X + 'whetstone_desc': 'Weapons and claws are freshly honed.\\n\\nThe next %1$d attacks deal %2$d%% more damage. It wears off in %3$d turns.',
 X + 'sprint_desc': 'The sugar rush puts spring in every step.\\n\\nMovement speed is x%1$s.\\n\\nTurns remaining: %2$s.',
 X + 'ward_desc': 'The charm scatters hostile magic.\\n\\nMagic damage taken (wands, magic bolts, beams and so on) is reduced by %1$d%%.\\n\\nTurns remaining: %2$s.',
 X + 'eyedrop_desc': 'Clear eyes see every movement.\\n\\nAccuracy +%1$d%%, evasion +%2$d%%.\\n\\nTurns remaining: %3$s.',
})
H = 'actors.hero.heroclass.tamer_desc'
ko = get(KA, H); en = get(EA, H)
ko = ko.replace('전직은 동료 여럿을 함께 꺼내는 _무리 지휘관_과 도구가방으로 아군을 돕는 _탐험가_ 중에서 고릅니다.', '처음부터 _탐험가의 도구가방_을 지녀, 가방에서 꺼낸 소모품을 아군에게 던져 돕습니다(위력은 레벨 6마다 조금씩 오름). 전직은 동료 여럿을 함께 꺼내는 _무리 지휘관_과 동료에게 직접 지시하는 _지휘관_ 중에서 고릅니다.')
en = en.replace('Her subclasses are the _Packmaster_, who keeps several partners out at once, and the _Explorer_, who supports allies with a toolbag.', "She carries the _explorer's toolbag_ from the start, throwing consumables to support allies (they grow a little stronger every 6 levels). Her subclasses are the _Packmaster_, who keeps several partners out at once, and the _Commander_, who gives her partner direct orders.")
KO[H] = ko; EN[H] = en
set_keys(KA, KO); set_keys(EA, EN)

I = 'items.explorertoolbag.'
set_keys(KI, {
 I + 'desc': '탐험가가 온갖 쓸모 있는 물건을 챙겨 넣은 가죽 가방. 충전 한 칸을 쓸 때마다 무엇이 나올지 모르는 전용 소모품을 꺼내 동료나 자신에게 던집니다. 아군에게만 던질 수 있습니다.\\n\\n충전은 최대 _%1$d칸_이고, 약 %2$d턴마다 한 칸씩 다시 찹니다. 지금 소모품의 위력은 _%3$d%%_이며, 테이머 레벨 6마다 10%%씩 올라 30레벨에 100%%가 됩니다.\\n\\n가방에서 나올 수 있는 것:',
 'items.tamingcapsule.evolved': '%1$s이(가) %2$s(으)로 진화했다!',
})
set_keys(EI, {
 I + 'desc': "A leather bag stuffed with all sorts of handy things. Each charge pulls out a random special consumable to throw at a partner or yourself. It can only be thrown at allies.\\n\\nIt holds up to _%1$d charges_ and regains one about every %2$d turns. Consumables currently work at _%3$d%%_ strength, rising by 10%% every 6 tamer levels to 100%% at level 30.\\n\\nWhat may come out of the bag:",
 'items.tamingcapsule.evolved': '%1$s evolved into %2$s!',
})
W = 'windows.wndtamer.'
C = 'windows.wndcommand.'
set_keys(KW, {
 W + 'evolve': '진화: %s', W + 'evolve_lv': '진화: %1$s (Lv%2$d)', W + 'evolve_yes': '진화한다',
 W + 'evolve_confirm': '%1$s을(를) %2$s(으)로 진화시킬까요? 레벨·경험치·기술·훈련 점수는 그대로 이어지고, 능력치가 진화한 모습에 맞게 바뀝니다. 되돌릴 수 없습니다.',
 C + 'title': '지휘', C + 'points': '지휘력 _%1$d/%2$d_', C + 'no_partner': '나와 있는 동료가 없다.',
 C + 'partner': '지시할 동료: _%1$s_ (지금: %2$s)',
 C + 'order_none': '자유 행동', C + 'order_hold': '자리 지키기', C + 'order_guarding': '테이머 지키기', C + 'order_focus': '공격 지시 중',
 C + 'signature': '필살 공격 (지휘력 %d)', C + 'skill': '기술 지시 (지휘력 %d)', C + 'attack': '공격 지시', C + 'move': '이동 지시',
 C + 'guard': '방어 지시', C + 'free': '자유 행동',
 C + 'hint': '필살 공격과 기술 지시는 1턴이 걸리고, 나머지 지시는 바로 내립니다.',
 C + 'no_target': '공격할 적이 보이지 않는다.', C + 'not_enemy': '적을 골라야 한다.', C + 'cant_go': '그곳으로는 보낼 수 없다.',
 C + 'prompt_attack': '노릴 적을 고르세요', C + 'prompt_move': '보낼 자리를 고르세요',
 C + 'said_attack': '공격!', C + 'said_move': '이동!', C + 'said_guard': '방어!', C + 'said_free': '자유!',
 C + 'said_attack_log': '%s에게 공격을 지시했다.', C + 'said_move_log': '%s에게 이동을 지시했다.',
 C + 'said_guard_log': '%s에게 테이머를 지키도록 지시했다.', C + 'said_free_log': '%s에게 내린 지시를 거뒀다.',
 C + 'skill_title': '기술 지시', C + 'skill_desc': '%s에게 쓰게 할 기술을 고르세요. 재사용 대기와 상관없이 바로 씁니다.',
 C + 'cooling': '(대기 %d)', C + 'skill_fail': '지금은 「%s」 기술을 쓸 수 없다.',
})
set_keys(EW, {
 W + 'evolve': 'Evolve: %s', W + 'evolve_lv': 'Evolve: %1$s (Lv%2$d)', W + 'evolve_yes': 'Evolve',
 W + 'evolve_confirm': 'Evolve %1$s into %2$s? Level, experience, skills and training points carry over, and its stats change to fit the new form. This cannot be undone.',
 C + 'title': 'Command', C + 'points': 'Command points _%1$d/%2$d_', C + 'no_partner': 'No partner is out.',
 C + 'partner': 'Partner: _%1$s_ (now: %2$s)',
 C + 'order_none': 'free', C + 'order_hold': 'holding a spot', C + 'order_guarding': 'guarding the tamer', C + 'order_focus': 'attacking a target',
 C + 'signature': 'Signature strike (%d)', C + 'skill': 'Skill order (%d)', C + 'attack': 'Attack order', C + 'move': 'Move order',
 C + 'guard': 'Guard order', C + 'free': 'Free',
 C + 'hint': 'Signature strikes and skill orders take a turn; other orders are instant.',
 C + 'no_target': 'No enemy in sight to strike.', C + 'not_enemy': 'Choose an enemy.', C + 'cant_go': 'The partner cannot be sent there.',
 C + 'prompt_attack': 'Choose an enemy to target', C + 'prompt_move': 'Choose a spot to send it to',
 C + 'said_attack': 'Attack!', C + 'said_move': 'Move!', C + 'said_guard': 'Guard!', C + 'said_free': 'At ease!',
 C + 'said_attack_log': 'You ordered %s to attack.', C + 'said_move_log': 'You ordered %s to move.',
 C + 'said_guard_log': 'You ordered %s to guard you.', C + 'said_free_log': 'You released %s from orders.',
 C + 'skill_title': 'Skill order', C + 'skill_desc': 'Choose a skill for %s to use right now, ignoring cooldown.',
 C + 'cooling': '(cd %d)', C + 'skill_fail': '"%s" cannot be used right now.',
})
print('done')
