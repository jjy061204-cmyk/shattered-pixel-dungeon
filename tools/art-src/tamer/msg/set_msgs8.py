import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
def get(path, key):
    for line in open(path, encoding='utf-8'):
        if line.startswith(key + '='): return line[len(key)+1:].rstrip('\n')

# ── 로그 문구의 _강조_ 표시 없애기 (게임 로그는 강조를 그리지 않고 밑줄이 그대로 보임)
P = 'actors.mobs.tamerpartner.'; C = 'items.tamingcapsule.'
set_keys(M + 'actors/actors_ko.properties', {P + 'new_skill': '%1$s이(가) 이제 「%2$s」 기술을 배울 수 있다.'})
set_keys(M + 'actors/actors.properties', {P + 'new_skill': '%1$s can now learn "%2$s".'})
set_keys(M + 'items/items_ko.properties', {
 C + 'learned': '%1$s이(가) 「%2$s」 기술을 배웠다!',
 C + 'has_exclusive': '%1$s은(는) 「%2$s」 전용 기술을 지니고 있다.',
 C + 'has_golden': '%1$s은(는) 이미 「%2$s」 기술을 알고 있다!',
})
set_keys(M + 'items/items.properties', {
 C + 'learned': '%1$s learned "%2$s"!',
 C + 'has_exclusive': '%1$s knows the exclusive skill "%2$s".',
 C + 'has_golden': '%1$s already knows "%2$s"!',
})

# ── 전직
S = 'actors.hero.herosubclass.'
KO = {
 S + 'packmaster': '무리 지휘관',
 S + 'packmaster_short_desc': '_무리 지휘관_은 캡슐 속 동료를 한 번에 _둘_ 꺼내 함께 싸웁니다.',
 S + 'packmaster_desc': '무리 지휘관은 캡슐 속 동료를 한 번에 _둘_ 꺼내 둘 수 있습니다. 꺼내 둘 수 있는 수가 차 있을 때 새 동료를 꺼내면 먼저 나와 있던 동료가 캡슐로 돌아갑니다. 적이 쓰러지면 나와 있는 동료 _모두_가 경험치를 얻습니다.\\n\\n전용 특성으로 꺼내 둘 수 있는 수를 늘리고, 무리 지어 싸우는 동료를 강하게 합니다.',
 S + 'explorer': '탐험가',
 S + 'explorer_short_desc': '_탐험가_는 동료 하나와 다니며 _탐험가의 도구가방_에서 꺼낸 소모품으로 아군을 돕습니다.',
 S + 'explorer_desc': '탐험가는 전직하는 즉시 _탐험가의 도구가방_을 받습니다. 가방에는 _충전 5칸_이 있고 시간이 지나면 다시 찹니다.\\n\\n한 칸을 쓸 때마다 가방에서 _무작위 전용 소모품_을 꺼내 동료나 자신에게 던집니다. 소모품은 체력 회복, 다음 공격 강화, 이동 속도 증가, 받는 마법 피해 감소, 보호막, 명중·회피 증가, 나쁜 상태 해제 중 하나의 효과를 냅니다.\\n\\n전용 특성으로 가방의 충전을 늘리고 더 빨리 채웁니다.',
}
EN = {
 S + 'packmaster': 'Packmaster',
 S + 'packmaster_short_desc': 'The _Packmaster_ can keep _two_ partners out of the capsule at once.',
 S + 'packmaster_desc': 'The Packmaster can keep _two_ partners out at once. Summoning another while at the limit sends the earliest partner back into the capsule. Every partner that is out gains experience when an enemy falls.\\n\\nHer talents raise the number of partners she can keep out and empower partners fighting as a pack.',
 S + 'explorer': 'Explorer',
 S + 'explorer_short_desc': "The _Explorer_ travels with one partner and supports allies with the _explorer's toolbag_.",
 S + 'explorer_desc': "The Explorer immediately receives the _explorer's toolbag_. It holds _5 charges_ that refill over time.\\n\\nEach charge pulls a _random special consumable_ from the bag and throws it at a partner or herself. Consumables heal, empower the next attack, increase speed, reduce magic damage taken, grant a barrier, sharpen accuracy and evasion, or cure negative effects.\\n\\nHer talents increase the bag's charges and make it refill faster.",
}
# ── 특성
T = 'actors.hero.talent.'
TK = {
 'larger_pack': ('큰 무리', '_+1:_ 무리 지휘관이 한 번에 꺼내 둘 수 있는 동료가 _3마리_가 됩니다.\\n\\n_+2:_ 한 번에 꺼내 둘 수 있는 동료가 _4마리_가 됩니다.',
                 'Larger Pack', '_+1:_ The Packmaster can keep _3 partners_ out at once.\\n\\n_+2:_ She can keep _4 partners_ out at once.'),
 'pack_hunt': ('무리 사냥', '_+1:_ 동료가 적을 칠 때 그 적의 2칸 안에 다른 동료가 있으면 피해가 _10%_ 늘어납니다.\\n\\n_+2:_ 피해 _20%_.\\n\\n_+3:_ 피해 _30%_.',
               'Pack Hunt', '_+1:_ When a partner attacks an enemy that another partner is within 2 tiles of, it deals _10%_ more damage.\\n\\n_+2:_ _20%_ more damage.\\n\\n_+3:_ _30%_ more damage.'),
 'pack_morale': ('무리의 사기', '_+1:_ 동료가 적을 쓰러뜨리면 나와 있는 다른 동료들이 최대 체력의 _4%_를 되찾습니다.\\n\\n_+2:_ 최대 체력의 _8%_.\\n\\n_+3:_ 최대 체력의 _12%_.',
                 'Pack Morale', '_+1:_ When a partner defeats an enemy, the other partners that are out heal _4%_ of their max health.\\n\\n_+2:_ _8%_ of max health.\\n\\n_+3:_ _12%_ of max health.'),
 'bigger_bag': ('넉넉한 가방', '_+1:_ 탐험가의 도구가방 충전이 _6칸_이 됩니다.\\n\\n_+2:_ 충전 _7칸_.\\n\\n_+3:_ 충전 _8칸_.',
                'Bigger Bag', "_+1:_ The explorer's toolbag holds _6 charges_.\\n\\n_+2:_ _7 charges_.\\n\\n_+3:_ _8 charges_."),
 'quick_refill': ('빠른 보충', '_+1:_ 탐험가의 도구가방이 _25%_ 더 빨리 충전됩니다.\\n\\n_+2:_ _50%_ 더 빨리.\\n\\n_+3:_ _75%_ 더 빨리.',
                  'Quick Refill', "_+1:_ The explorer's toolbag recharges _25%_ faster.\\n\\n_+2:_ _50%_ faster.\\n\\n_+3:_ _75%_ faster."),
 'double_dip': ('덤으로 하나 더', '_+1:_ 도구가방을 쓸 때 _12%_ 확률로 다른 도구 하나가 더 발동합니다.\\n\\n_+2:_ _24%_ 확률.\\n\\n_+3:_ _36%_ 확률.',
                'Double Dip', '_+1:_ Using the toolbag has a _12%_ chance to trigger a second, different tool.\\n\\n_+2:_ _24%_ chance.\\n\\n_+3:_ _36%_ chance.'),
}
for k, (kt, kd, et, ed) in TK.items():
    KO[T + k + '.title'] = kt; KO[T + k + '.desc'] = kd
    EN[T + k + '.title'] = et; EN[T + k + '.desc'] = ed

# ── 탐험가의 소모품과 효과
X = 'actors.buffs.explorertools.'
TOOLS = {
 'salve': ('응급 연고', '최대 체력의 30%를 바로 되찾습니다.', 'Field Salve', 'Instantly heals 30% of max health.'),
 'tonic': ('약초 진액', '10턴 동안 매 턴 최대 체력의 3%를 되찾습니다.', 'Herbal Tonic', 'Heals 3% of max health every turn for 10 turns.'),
 'whetstone': ('숫돌 가루', '다음 공격 2번의 피해가 50% 늘어납니다.', 'Whetstone Dust', 'The next 2 attacks deal 50% more damage.'),
 'sprint': ('질주 사탕', '10턴 동안 이동 속도가 1.5배가 됩니다.', 'Sprint Candy', 'Movement speed x1.5 for 10 turns.'),
 'ward': ('마력 차단 부적', '15턴 동안 받는 마법 피해가 40% 줄어듭니다.', 'Spellward Charm', 'Magic damage taken is reduced by 40% for 15 turns.'),
 'tape': ('강철 테이프', '20턴 동안 최대 체력의 25%만큼 보호막을 두릅니다.', 'Steel Tape', 'Grants a barrier worth 25% of max health for 20 turns.'),
 'eyedrop': ('집중 안약', '12턴 동안 명중이 30%, 회피가 20% 늘어납니다.', 'Focus Drops', 'Accuracy +30% and evasion +20% for 12 turns.'),
 'candy': ('용기 사탕', '나쁜 상태를 모두 풀고 최대 체력의 15%를 되찾습니다.', 'Courage Candy', 'Cures all negative effects and heals 15% of max health.'),
}
for k, (kn, kd, en_, ed) in TOOLS.items():
    KO[X + 'tool_' + k] = kn; KO[X + 'tool_' + k + '_desc'] = kd
    EN[X + 'tool_' + k] = en_; EN[X + 'tool_' + k + '_desc'] = ed
BUFFS = {
 'tonic': ('약초 진액', '약초 진액이 몸에 스며들어 상처가 아물고 있습니다.\\n\\n매 턴 최대 체력의 3%를 되찾습니다.\\n\\n남은 턴: %d.',
           'Herbal Tonic', 'Herbal tonic is mending wounds.\\n\\nHeals 3%% of max health each turn.\\n\\nTurns remaining: %d.'),
 'whetstone': ('숫돌 가루', '무기와 발톱이 날카롭게 섰습니다.\\n\\n다음 공격 %1$d번의 피해가 50%% 늘어납니다. %2$d턴 뒤에는 무뎌집니다.',
               'Whetstone Dust', 'Weapons and claws are freshly honed.\\n\\nThe next %1$d attacks deal 50%% more damage. It wears off in %2$d turns.'),
 'sprint': ('질주 사탕', '단맛이 다리에 힘을 불어넣습니다.\\n\\n이동 속도가 1.5배가 됩니다.\\n\\n남은 턴: %s.',
            'Sprint Candy', 'The sugar rush puts spring in every step.\\n\\nMovement speed is x1.5.\\n\\nTurns remaining: %s.'),
 'ward': ('마력 차단 부적', '부적이 마력을 흩어 냅니다.\\n\\n받는 마법 피해(완드·마법 탄·광선 등)가 40%% 줄어듭니다.\\n\\n남은 턴: %s.',
          'Spellward Charm', 'The charm scatters hostile magic.\\n\\nMagic damage taken (wands, magic bolts, beams and so on) is reduced by 40%%.\\n\\nTurns remaining: %s.'),
 'eyedrop': ('집중 안약', '눈이 맑아져 적의 움직임이 또렷이 보입니다.\\n\\n명중이 30%%, 회피가 20%% 늘어납니다.\\n\\n남은 턴: %s.',
             'Focus Drops', 'Clear eyes see every movement.\\n\\nAccuracy +30%%, evasion +20%%.\\n\\nTurns remaining: %s.'),
 'tape': ('강철 테이프', '강철 테이프로 몸을 단단히 감쌌습니다.\\n\\n보호막 %1$d이(가) 피해를 막습니다. 남은 턴: %2$d.',
          'Steel Tape', 'Wrapped tight in steel tape.\\n\\nA %1$d point barrier absorbs damage. Turns remaining: %2$d.'),
}
for k, (kn, kd, en_, ed) in BUFFS.items():
    KO[X + k + '_name'] = kn; KO[X + k + '_desc'] = kd
    EN[X + k + '_name'] = en_; EN[X + k + '_desc'] = ed

# ── 테이머 설명
H = 'actors.hero.heroclass.tamer_desc'
ko = get(M + 'actors/actors_ko.properties', H); en = get(M + 'actors/actors.properties', H)
ko = ko.replace('전직과 갑옷 기술은 아직 전사의 것을 빌려 씁니다.', '전직은 동료 여럿을 함께 꺼내는 _무리 지휘관_과 도구가방으로 아군을 돕는 _탐험가_ 중에서 고릅니다. 갑옷 기술은 아직 전사의 것을 빌려 씁니다.')
en = en.replace('Subclasses and armor abilities are borrowed from the Warrior for now.', 'Her subclasses are the _Packmaster_, who keeps several partners out at once, and the _Explorer_, who supports allies with a toolbag. Armor abilities are borrowed from the Warrior for now.')
KO[H] = ko; EN[H] = en
set_keys(M + 'actors/actors_ko.properties', KO)
set_keys(M + 'actors/actors.properties', EN)

# ── 도구가방
I = 'items.explorertoolbag.'
set_keys(M + 'items/items_ko.properties', {
 I + 'name': '탐험가의 도구가방',
 I + 'ac_use': '꺼내 던진다',
 I + 'prompt': '도구를 던질 아군을 고르세요 (자신을 누르면 자신에게)',
 I + 'desc': '탐험가가 온갖 쓸모 있는 물건을 챙겨 넣은 가죽 가방. 충전 한 칸을 쓸 때마다 무엇이 나올지 모르는 전용 소모품을 꺼내 동료나 자신에게 던집니다. 아군에게만 던질 수 있습니다.\\n\\n충전은 최대 _%1$d칸_이고, 약 %2$d턴마다 한 칸씩 다시 찹니다.\\n\\n가방에서 나올 수 있는 것:',
 I + 'granted': '탐험가의 도구가방을 받았다!',
 I + 'no_charge': '도구가방이 비었다. 조금 기다려야 한다.',
 I + 'not_explorer': '탐험가만 이 가방을 제대로 쓸 수 있다.',
 I + 'only_ally': '도구는 아군에게만 던질 수 있다.',
 I + 'used': '「%1$s」을(를) %2$s에게 던졌다!',
 I + 'self': '자신',
 I + 'bonus': '덤으로 「%s」도 나왔다!',
 'items.explorertoolbag$parcel.name': '도구 꾸러미',
})
set_keys(M + 'items/items.properties', {
 I + 'name': "explorer's toolbag",
 I + 'ac_use': 'USE',
 I + 'prompt': 'Choose an ally to throw a tool at (tap yourself to use it on yourself)',
 I + 'desc': 'A leather bag stuffed with all sorts of handy things. Each charge pulls out a random special consumable to throw at a partner or yourself. It can only be thrown at allies.\\n\\nIt holds up to _%1$d charges_ and regains one about every %2$d turns.\\n\\nWhat may come out of the bag:',
 I + 'granted': "You received the explorer's toolbag!",
 I + 'no_charge': 'The toolbag is empty. You will need to wait a while.',
 I + 'not_explorer': 'Only an Explorer can make proper use of this bag.',
 I + 'only_ally': 'Tools can only be thrown at allies.',
 I + 'used': 'You threw "%1$s" at %2$s!',
 I + 'self': 'yourself',
 I + 'bonus': 'Bonus: "%s" came out too!',
 'items.explorertoolbag$parcel.name': 'tool parcel',
})
print('done')
