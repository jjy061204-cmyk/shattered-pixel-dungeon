# 사냥꾼의 세 번째 전직 투척수 (12-25) 문구 한/영
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from setprops import set_keys
M = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'messages') + '/'
S, T, B, W = "actors.hero.herosubclass.", "actors.hero.talent.", "actors.buffs.throwerbelt.", "windows.wndthrowbelt."
ko_a = {
 S+"thrower": "투척수",
 S+"thrower_short_desc": "_투척수_는 무기·갑옷·마법 막대 같은 물건을 _투척 슬롯_ 세 칸에 등록해, 활 공격력의 _2배_로 때리는 투척 무기처럼 던집니다.",
 S+"thrower_desc": "투척수에게는 손에 잡히는 모든 것이 투척 무기입니다. 오른쪽 아래의 _투척 슬롯 버튼_이나 아이템 창에서 아이템을 _세 종류_까지 등록할 수 있습니다.\n\n- 등록할 수 있는 것: _무기, 갑옷, 앙크, 마법 막대, 반지, 유물, 신비한 바늘, 횃불_\n- 등록한 아이템은 투척 무기로 취급되어 퀵슬롯에도 넣을 수 있고, 맞은 적에게 _활 공격력의 2배_로 피해를 줍니다. 던진 자리에 떨어지며 닳지 않습니다.\n- 등록해도 가방에 그대로 남아 있으므로 원래 쓰임대로도 쓸 수 있습니다.\n\n또한 투척 무기가 아닌 다른 물건을 던져 적을 맞히면 _활 피해의 절반_을 더합니다. 물약은 _종류에 맞는 속성 피해_로 더합니다.",
 T+"returning_grip.title": "되돌려 잡기",
 T+"returning_grip.desc": "_+1:_ 투척 슬롯에 등록한 아이템이 적을 맞히면 _25%_ 확률로 투척수의 손으로 돌아옵니다.\n\n_+2:_ _50%_ 확률.\n\n_+3:_ _75%_ 확률.",
 T+"hefty_throw.title": "묵직한 투척",
 T+"hefty_throw.desc": "_+1:_ 투척 슬롯에 등록한 아이템은 확인된 강화 수치 1마다 피해가 _3%_ 늘어납니다.\n\n_+2:_ _6%_.\n\n_+3:_ _9%_.",
 T+"anything_flies.title": "뭐든지 투척",
 T+"anything_flies.desc": "_+1:_ 투척 무기가 아닌 다른 물건을 던질 때 더하는 피해가 활 피해의 _50%_에서 _75%_로 오릅니다.\n\n_+2:_ _100%_.\n\n_+3:_ _125%_.",
 B+"name": "투척 슬롯", B+"action_name": "투척 슬롯",
 B+"desc": "투척 슬롯에 등록한 아이템을 투척 무기로 던질 수 있습니다.",
 B+"registered": "%s: 투척 슬롯에 등록했습니다.",
 B+"removed": "%s: 투척 슬롯에서 뺐습니다.",
 B+"full": "투척 슬롯 %d칸이 모두 찼습니다. 먼저 하나를 빼야 합니다.",
}
en_a = {
 S+"thrower": "thrower",
 S+"thrower_short_desc": "The _Thrower_ registers things like weapons, armor and wands in three _throwing slots_, then hurls them like thrown weapons that hit for _double_ her bow's damage.",
 S+"thrower_desc": "To the Thrower, anything within reach is a thrown weapon. Up to _three kinds_ of item can be registered, from the _throwing slot button_ at the bottom right or from an item's window.\n\n- What can be registered: _weapons, armor, ankhs, wands, rings, artifacts, arcane styli and torches_\n- Registered items count as thrown weapons. They can be quickslotted, and they hit for _double the bow's damage_. They land where they were thrown and never wear out.\n- Registered items stay in the backpack, so they can still be used normally.\n\nHitting an enemy with anything else that is not a thrown weapon adds _half of the bow's damage_. Potions add it as _elemental damage that matches the potion_.",
 T+"returning_grip.title": "returning grip",
 T+"returning_grip.desc": "_+1:_ Items in the throwing slots have a _25%_ chance to return to the Thrower's hand when they hit an enemy.\n\n_+2:_ _50%_ chance.\n\n_+3:_ _75%_ chance.",
 T+"hefty_throw.title": "hefty throw",
 T+"hefty_throw.desc": "_+1:_ Items in the throwing slots deal _3%_ more damage per known upgrade level.\n\n_+2:_ _6%_.\n\n_+3:_ _9%_.",
 T+"anything_flies.title": "anything flies",
 T+"anything_flies.desc": "_+1:_ The damage added when throwing other items that are not thrown weapons rises from _50%_ to _75%_ of the bow's damage.\n\n_+2:_ _100%_.\n\n_+3:_ _125%_.",
 B+"name": "throwing slots", B+"action_name": "throwing slots",
 B+"desc": "Items registered in the throwing slots can be hurled as thrown weapons.",
 B+"registered": "%s: added to the throwing slots.",
 B+"removed": "%s: removed from the throwing slots.",
 B+"full": "All %d throwing slots are full. Remove one first.",
}
ko_i = {"items.item.ac_belt": "투척 등록", "items.item.ac_belt_off": "등록 해제"}
en_i = {"items.item.ac_belt": "REGISTER", "items.item.ac_belt_off": "UNREGISTER"}
ko_w = {
 W+"title": "투척 슬롯", W+"empty": "빈 슬롯", W+"tap_empty": "눌러서 등록",
 W+"ready": "눌러서 던지기", W+"worn": "장착 중 · 눌러서 던지기", W+"away": "지금 가지고 있지 않음",
 W+"off": "등록 해제", W+"pick": "투척 슬롯에 넣을 아이템",
 W+"info": "등록한 아이템: _%1$d~%2$d_ 피해 (활의 2배)\n그 밖의 물건: _+%3$d~%4$d_ 피해",
}
en_w = {
 W+"title": "throwing slots", W+"empty": "Empty slot", W+"tap_empty": "Tap to add an item",
 W+"ready": "Tap to throw", W+"worn": "Equipped, tap to throw", W+"away": "Not carried right now",
 W+"off": "Remove", W+"pick": "Choose an item to add",
 W+"info": "Registered items: _%1$d-%2$d_ damage (2x bow)\nOther items: _+%3$d-%4$d_ damage",
}
# ── 전직마다 변형된 활 ──
Q, E = "items.weapon.spiritbow.", "actors.buffs.bullseye."
ko_a.update({E+"name": "표적지", E+"desc": "표적의 활에 맞아 몸에 과녁이 새겨졌습니다. 어디로 움직여도 겨누기 쉬워집니다.\n\n회피율이 _%1$d%%_ 줄어듭니다.\n\n남은 턴: %2$s."})
en_a.update({E+"name": "bullseye", E+"desc": "A bullseye from the marking bow is stamped on this target, making it easy to aim at however it moves.\n\nEvasion is reduced by _%1$d%%_.\n\nTurns remaining: %2$s."})
ko_i.update({
 Q+"sniper_name": "저격의 활", Q+"warden_name": "생명의 활", Q+"thrower_name": "표적의 활",
 Q+"sniper_desc": "저격수의 손에서 잿빛으로 굳어 버린 영혼의 활입니다. 회색 나무 활대는 조금도 흔들리지 않고, 시위는 급소를 찾은 순간에만 조용히 울립니다.",
 Q+"warden_desc": "숲지기의 손에서 다시 싹을 틔운 영혼의 활입니다. 자잘한 꽃과 덩굴이 활대를 감고 자라며, 풀잎 스치는 소리가 나면 시위가 저절로 가벼워집니다.",
 Q+"thrower_desc": "투척수의 손에서 과녁을 단 영혼의 활입니다. 이 활에 맞은 상대에게는 표적지가 새겨져, 그다음에 날아오는 것이 무엇이든 피하기 어려워집니다.",
 Q+"sniper_effect": "이 활의 화살은 _%d%%_ 확률로 _치명타_가 되어 피해가 2배가 됩니다. 확률은 영웅 레벨마다 1%%씩 오릅니다.",
 Q+"warden_effect": "이 활의 화살은 드물게(각각 _%1$d%%_) 적을 3턴 동안 _속박_하거나 둘레에 _풀을 자라나게_ 합니다. 풀 위에 서 있으면 공격 속도가 _%2$d%%_ 빨라집니다.",
 Q+"thrower_effect": "이 활에 맞은 적은 _표적지_가 새겨져 %2$d턴 동안 회피율이 _%1$d%%_ 줄어듭니다. 힘의 10%%만큼(지금 _+%3$s_) 피해가 더해집니다.",
 Q+"crit": "치명타!",
})
en_i.update({
 Q+"sniper_name": "ashwood bow", Q+"warden_name": "living bow", Q+"thrower_name": "marking bow",
 Q+"sniper_desc": "The spirit bow, turned hard and grey in the Sniper's hands. Its ashen limbs never tremble, and the string hums only when it finds a weak point.",
 Q+"warden_desc": "The spirit bow, sprouting again in the Warden's hands. Small flowers and vines grow around its limbs, and the string feels lighter wherever grass rustles.",
 Q+"thrower_desc": "The spirit bow, bearing a target in the Thrower's hands. Whoever it hits is stamped with a bullseye, and whatever flies at them next is hard to dodge.",
 Q+"sniper_effect": "Arrows from this bow have a _%d%%_ chance to _critically hit_ for double damage. The chance rises by 1%% per hero level.",
 Q+"warden_effect": "Arrows from this bow rarely (_%1$d%%_ each) _root_ an enemy for 3 turns or make _grass grow_ around it. Standing on grass makes this bow _%2$d%%_ faster.",
 Q+"thrower_effect": "Enemies hit by this bow are stamped with a _bullseye_, losing _%1$d%%_ evasion for %2$d turns. Its damage is increased by 10%% of your strength (now _+%3$s_).",
 Q+"crit": "Critical!",
})
# 개발자 상자의 활 분류
ko_i["items.devchest.bows"] = "영혼의 활"; en_i["items.devchest.bows"] = "spirit bows"
# 변형(선택)과 30레벨 진화
ko_i.update({
 Q+"changed": "영혼의 활이 %s로 변했습니다!", Q+"evolved": "영혼의 활이 %s으로 진화했습니다!",
 Q+"ac_transform": "변형", Q+"ac_evolve": "진화",
 Q+"power_hint": "영혼의 활에 새로운 힘이 깃든 것 같습니다. (활 아이템 창의 변형 단추)",
 Q+"evolve_hint": "오래 함께한 영혼의 활이 눈부시게 빛납니다. 이제 진화할 수 있을 것 같습니다! (활 아이템 창의 진화 단추)",
 Q+"power_info": "_활에 새로운 힘이 깃든 것 같습니다._ 원한다면 _%s_로 변형할 수 있습니다.",
 Q+"power_later": "변형하지 않은 채 30레벨이 되면 다른 모습으로 진화합니다.",
 Q+"evolve_info": "_활이 눈부시게 빛나고 있습니다._ 이제 _%s_으로 진화할 수 있습니다.",
 Q+"transform_ask": "%s\n\n한 번 변형하면 _되돌릴 수 없고_, 30레벨에 _영혼의 마법궁_으로 진화할 수도 없게 됩니다. 활을 변형할까요?",
 Q+"evolve_ask": "%s\n\n진화하면 되돌릴 수 없습니다. 마법부여와 개조는 그대로 남습니다. 활을 진화시킬까요?",
 Q+"transform_yes": "변형한다", Q+"evolve_yes": "진화시킨다", Q+"transform_no": "그대로 둔다",
 Q+"arcane_name": "영혼의 마법궁",
 Q+"arcane_desc": "끝까지 모습을 바꾸지 않고 주인과 함께 싸운 영혼의 활이 마침내 눈을 뜬 모습입니다. 별빛을 품은 활대 한가운데에서 푸른 핵이 숨 쉬고, 시위를 당기면 빛으로 된 화살이 스스로 맺힙니다.",
 Q+"arcane_effect": "이 활의 화살은 _줄지어 선 적을 모두 꿰뚫고_, _%1$d%%_ 확률로 _치명타_가 되어 피해가 2배가 됩니다. 영웅 레벨이 5 높은 것처럼 강하며, 힘의 15%%만큼(지금 _+%2$s_) 피해가 더해집니다.",
})
en_i.update({
 Q+"changed": "The spirit bow has become the %s!", Q+"evolved": "The spirit bow has evolved into the %s!",
 Q+"ac_transform": "TRANSFORM", Q+"ac_evolve": "EVOLVE",
 Q+"power_hint": "A new power seems to dwell in your spirit bow. (Use the transform button in the bow's item window)",
 Q+"evolve_hint": "Your long-time companion, the spirit bow, shines brilliantly. It seems ready to evolve! (Use the evolve button in the bow's item window)",
 Q+"power_info": "_A new power seems to dwell in this bow._ If you wish, it can be transformed into the _%s_.",
 Q+"power_later": "If it is left as it is until level 30, it will evolve into something else.",
 Q+"evolve_info": "_The bow is shining brilliantly._ It can now evolve into the _%s_.",
 Q+"transform_ask": "%s\n\nThis _cannot be undone_, and the bow will no longer be able to evolve into the _arcane spirit bow_ at level 30. Transform the bow?",
 Q+"evolve_ask": "%s\n\nThis cannot be undone. Enchantments and augments are kept. Evolve the bow?",
 Q+"transform_yes": "Transform it", Q+"evolve_yes": "Evolve it", Q+"transform_no": "Leave it",
 Q+"arcane_name": "arcane spirit bow",
 Q+"arcane_desc": "The spirit bow, awakened at last after fighting beside its owner without ever changing its shape. A blue core breathes at the center of its starlit limbs, and an arrow of light forms by itself when the string is drawn.",
 Q+"arcane_effect": "Arrows from this bow _pierce every enemy in a line_ and have a _%1$d%%_ chance to _critically hit_ for double damage. The bow is as strong as if its owner were 5 levels higher, and its damage is increased by 15%% of your strength (now _+%2$s_).",
})
# 전직 설명 끝에 활 이야기를 한 문단 (원작 번역 문장은 그대로 두고 맨 뒤에만 덧붙임, 몇 번 돌려도 한 번만)
def append( path, key, mark, text ):
    for l in open( path, encoding='utf-8' ).read().split( '\n' ):
        if l.startswith( key + '=' ):
            v = l.split( '=', 1 )[1].split( '\\n\\n' )
            if mark in v[-1]: v = v[:-1]
            set_keys( path, {key: '\\n\\n'.join( v ) + '\n\n' + text} )
            return
    raise KeyError( key )
KO, EN = M + 'actors/actors_ko.properties', M + 'actors/actors.properties'
append( KO, S+"sniper_desc", "저격의 활", "원한다면 영혼의 활을 _저격의 활_로 변형할 수 있습니다. 영웅 레벨에 비례하는 확률로 치명타를 냅니다." )
append( KO, S+"warden_desc", "생명의 활", "원한다면 영혼의 활을 _생명의 활_로 변형할 수 있습니다. 드물게 적을 속박하거나 풀을 자라나게 하고, 풀 위에서는 공격 속도가 조금 빨라집니다." )
ko_a[S+"thrower_desc"] += "\n\n원한다면 영혼의 활을 _표적의 활_로 변형할 수 있습니다. 맞은 적의 회피율을 낮추고 힘에 비례하는 피해를 조금 더합니다."
append( EN, S+"sniper_desc", "ashwood bow", "The Sniper may transform her spirit bow into an _ashwood bow_, which can critically hit with a chance that grows with hero level." )
append( EN, S+"warden_desc", "living bow", "The Warden may transform her spirit bow into a _living bow_, which rarely roots enemies or makes grass grow, and shoots slightly faster while standing on grass." )
en_a[S+"thrower_desc"] += "\n\nThe Thrower may transform her spirit bow into a _marking bow_, which lowers the evasion of enemies it hits and deals a little extra damage based on strength."
for d, f in ((ko_a, 'actors/actors_ko'), (en_a, 'actors/actors'), (ko_i, 'items/items_ko'), (en_i, 'items/items'), (ko_w, 'windows/windows_ko'), (en_w, 'windows/windows')):
    set_keys(M + f + '.properties', d)
print('ok')
