import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
def get(path, key):
    for line in open(path, encoding='utf-8'):
        if line.startswith(key + '='): return line[len(key)+1:].rstrip('\n')
def sub(path, key, old, new, mark):
    v = get(path, key); assert v is not None, key
    if mark in v: return v
    assert old in v, (key, old); return v.replace(old, new)

KO_I = M + 'items/items_ko.properties'; EN_I = M + 'items/items.properties'
KO_A = M + 'actors/actors_ko.properties'; EN_A = M + 'actors/actors.properties'
KO_W = M + 'windows/windows_ko.properties'; EN_W = M + 'windows/windows.properties'
E = 'items.weapon.melee.etherclay.'
set_keys(KO_I, {
 E + 'needs_str': '(힘 %d 필요)',
 E + 'too_weak': '이 모양을 빚으려면 힘이 %d 필요하다.',
 E + 'str_rule': '다만 그 무기 모양을 빚으려면 _원작 무기와 같은 힘_이 필요합니다(5티어는 18). 점토의 강화 수치, 숙련의 물약, 가벼운 형상 특성만큼 줄어들고, 1티어 모양은 언제나 빚을 수 있습니다.',
 E + 'tier_up': '에테르 점토가 한층 짙게 응집했다! 이제 힘이 닿는 한 %d티어 무기 모양까지 빚을 수 있다.',
 'items.tamingcapsule.desc': sub(KO_I, 'items.tamingcapsule.desc', '희귀한 몬스터는 빠져나갈 수도 있습니다.', '희귀한 몬스터와 챔피언 몬스터는 빠져나갈 수도 있습니다(65%). 잡은 동료의 레벨은 테이머 레벨 +2를 넘지 않습니다.', '챔피언 몬스터'),
 'items.potions.potionofexperience.partner_cap': '%1$s은(는) 이미 레벨 상한(Lv.%2$d)이다. 테이머의 레벨이 올라야 더 자랄 수 있다.',
})
set_keys(EN_I, {
 E + 'needs_str': '(needs %d str)',
 E + 'too_weak': 'You need %d strength to shape this form.',
 E + 'str_rule': 'However, shaping a weapon form needs _the same strength as the original weapon_ (18 for tier 5), reduced by the clay\'s upgrades, a potion of mastery and the Light Form talent. Tier 1 forms can always be shaped.',
 E + 'tier_up': 'The ether clay condenses further! As long as you are strong enough, it can now take the shape of tier %d weapons.',
 'items.tamingcapsule.desc': sub(EN_I, 'items.tamingcapsule.desc', 'rare monsters may break free.', 'rare and champion monsters may break free (65%). A caught partner never exceeds the tamer\'s level +2.', 'champion monsters'),
 'items.potions.potionofexperience.partner_cap': "%1$s is already at its level cap (Lv.%2$d). The tamer must level up first.",
})
P = 'actors.mobs.tamerpartner.'
H = 'actors.hero.heroclass.'
set_keys(KO_A, {
 P + 'level_capped': '%1$s은(는) 레벨 상한(Lv.%2$d, 테이머 레벨 +2)에 다다랐다. 테이머의 레벨이 오르면 모아 둔 경험치로 이어서 자란다.',
 P + 'remnant_champ': '챔피언 %s의 기운이 남았다! 희귀한 몬스터처럼 빠져나갈 수 있다.',
 H + 'tamer_desc': sub(KO_A, H + 'tamer_desc', '_레벨이 높은 적일수록 많이_ 얻습니다.', '_레벨이 높은 적일수록 많이_ 얻습니다. 동료의 레벨은 _테이머 레벨 +2_를 넘지 못합니다.', '테이머 레벨 +2'),
 H + 'magic_knight_desc': sub(KO_A, H + 'magic_knight_desc', '최대 _5티어_까지 자랍니다.', '최대 _5티어_까지 자랍니다. 다만 그 티어의 무기 모양을 빚으려면 _원작 무기와 같은 힘_이 필요합니다(5티어는 18).', '원작 무기와 같은 힘'),
})
set_keys(EN_A, {
 P + 'level_capped': '%1$s has reached its level cap (Lv.%2$d, the tamer\'s level +2). It will keep growing from stored experience when the tamer levels up.',
 P + 'remnant_champ': 'A champion %s left its aura behind! Like rare monsters, it may break free.',
 H + 'tamer_desc': sub(EN_A, H + 'tamer_desc', '_more for higher level enemies_.', '_more for higher level enemies_. A partner can never exceed _the tamer\'s level +2_.', "tamer's level +2"),
 H + 'magic_knight_desc': sub(EN_A, H + 'magic_knight_desc', 'up to _tier 5_.', 'up to _tier 5_. Shaping a form of that tier still needs _the same strength as the original weapon_ (18 for tier 5).', 'same strength as the original weapon'),
})
set_keys(KO_W, {'windows.wndtamer.capped': '(상한)'})
set_keys(EN_W, {'windows.wndtamer.capped': '(cap)'})
print('done')
