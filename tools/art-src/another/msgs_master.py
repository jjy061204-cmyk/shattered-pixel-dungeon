# 어나더 마스터 장비 문구 (한/영). 실행: python3 tools/art-src/another/msgs_master.py (저장소 맨 위에서)
#  - 4·5성 30종: 이름(master_name) · 설정 설명(master_desc) · 효과(근접 무기는 master_stats, 그 밖에는 master_desc 안)
#  - 배너 셋: 엔드리스 카지노 · 적뢰의 성 · 고대 기술 공방
import sys
sys.path.insert(0, 'tools/art-src/tools')
from setprops import set_keys

M = 'core/src/main/assets/messages/'
FT_KO = {4: "_마스터의 4성 뽑기에서만 나오는 장비입니다._", 5: "_마스터의 5성 뽑기에서만 나오는 장비입니다._"}
FT_EN = {4: "_Found only in the Master's 4-star draws._", 5: "_Found only in the Master's 5-star draws._"}

# key, tier, kind(m = 근접 무기: 효과는 master_stats / d = 효과도 설명 안), 한 이름, 한 설정, 한 효과, 영 이름, 영 설정, 영 효과
T = [
# ── 엔드리스 카지노 ──
("items.weapon.melee.dicemace", 4, "m", "스네이크 아이즈",
 "닫히는 날이 없는 엔드리스 카지노의 경비들이 쓰는 철퇴입니다. 그곳에서는 가장 낮은 눈이 가장 무겁게 떨어집니다.",
 "굴린 주사위가 _1_이면 피해가 _3배_, _2_면 _1.5배_가 됩니다.",
 "Snake Eyes", "A mace carried by the guards of the Endless Casino, which never closes. There, the lowest roll lands the hardest.",
 "A roll of _1_ deals _3x_ damage; a _2_ deals _1.5x_."),
("items.weapon.melee.dealersrake", 4, "m", "역류의 갈퀴",
 "엔드리스 카지노의 딜러는 칩이 아니라 손님을 테이블로 끌어당깁니다. 한번 앉은 손님은 쉽게 일어나지 못합니다.",
 "두 칸까지 닿습니다. 두 칸 떨어진 적을 맞히면 _1칸 끌어옵니다_. 들고 있으면 처치를 칩 계산에 _두 배_로 셉니다.",
 "Undertow Rake", "The dealers of the Endless Casino rake in guests, not chips. Once seated, few ever get up again.",
 "Reaches _2 tiles_. Hitting an enemy 2 tiles away _pulls it 1 tile closer_. While held, kills count _double_ toward lucky chips."),
("items.armor.chipmail", 4, "d", "거울칩 갑옷",
 "끝없는 홀의 불빛을 되비추는 거울 칩을 엮은 갑옷입니다. 날아든 공격의 일부를 칩 속에 맡아 둡니다.",
 "맞을 때 _25%_ 확률로 피해가 _절반_이 되고, 막은 만큼 _보호막_이 생깁니다.",
 "Mirror-Chip Mail", "Armor woven from mirrored chips that reflect the lights of the endless halls. It holds part of each blow in deposit.",
 "When hit, it has a _25%_ chance to _halve_ the damage and turn the blocked half into a _shield_."),
("items.weapon.melee.jackpothammer", 5, "m", "역 잭팟",
 "엔드리스 카지노 가장 깊은 홀의 슬롯머신을 떼어 만든 망치입니다. 릴이 거꾸로 돌고, 셋이 맞는 날에는 홀이 통째로 무너졌다고 합니다.",
 "칠 때마다 릴 세 개가 돕니다. _셋이 모두 다르면_ 피해가 _1.4배_, _셋이 같으면_(1/36) 피해가 _3배_가 되고 맞은 적 둘레의 다른 적도 모두 같은 피해를 받습니다.",
 "Reverse Jackpot", "A hammer torn from a slot machine in the deepest hall of the Endless Casino. Its reels spin backwards; the day they matched, the whole hall caved in.",
 "Each hit spins three reels. _All different_ deals _1.4x_ damage; _three of a kind_ (1/36) deals _3x_ and hits every other enemy around the target for the same amount."),
("items.weapon.melee.royalflush", 5, "m", "퍼스트 플러시",
 "엔드리스 카지노의 수석 딜러가 첫 패를 돌리기 전에 승부를 끝내던 장검입니다.",
 "새로운 적을 _처음 맞힐 때_ 피해가 _2.5배_입니다(바로 전에 친 적과 다르면 다시 처음으로 셈).",
 "First Flush", "The longsword of the Endless Casino's head dealer, who ended every game before the first card was dealt.",
 "The _first hit_ on a new enemy deals _2.5x_ damage (switching targets counts as new)."),
("items.armor.highrollersuit", 5, "d", "되돌림 연미복",
 "엔드리스 카지노의 지배인이 입던 연미복입니다. 그에게 건 판돈은 언제나 두 배가 되어 돌아왔습니다.",
 "맞을 때 _20%_ 확률로 피해를 _절반_만 받고, 공격한 적은 _원래 피해를 그대로_ 받습니다.",
 "Rebound Tailcoat", "The tailcoat of the Endless Casino's manager. Every bet placed against him came back doubled.",
 "When hit, it has a _20%_ chance to take only _half_ the damage while the attacker takes the _full original damage_."),
("items.weapon.melee.aceofspades", 5, "m", "오프닝 에이스",
 "판의 끝이 아니라 시작에 내려놓는 에이스입니다. 엔드리스 카지노에서는 첫 수로 판을 정합니다.",
 "체력이 _75% 이상_ 남은 적을 칠 때 _30%_ 확률로 피해가 _2.5배_가 됩니다(보스에게도).",
 "Opening Ace", "An ace laid down at the start of the game, not the end. In the Endless Casino, the first move decides everything.",
 "Against enemies at _75% health or more_, hits have a _30%_ chance to deal _2.5x_ damage (bosses included)."),
("items.weapon.melee.queenofhearts", 5, "m", "수호의 하트 퀸",
 "엔드리스 카지노의 손님을 지키던 여왕의 홀입니다. 빼앗은 피를 제 몸이 아니라 방패로 바꿉니다.",
 "준 피해의 _15%_ 만큼 _보호막_을 얻습니다.",
 "Warden Queen of Hearts", "The scepter of the queen who guarded the Endless Casino's guests. It turns what it takes into a shield rather than blood.",
 "Gain a _shield_ equal to _15%_ of the damage dealt."),
("items.weapon.melee.doubleornothing", 5, "m", "올 오어 낫싱",
 "엔드리스 카지노에서 두 배는 판돈 축에도 못 듭니다. 모든 것을 걸거나, 아무것도 걸지 않거나.",
 "칠 때마다 _20%_ 확률로 피해가 _4배_, 아니면 _0.75배_가 됩니다.",
 "All or Nothing", "In the Endless Casino, double barely counts as a bet. Everything, or nothing.",
 "Each hit has a _20%_ chance to deal _4x_ damage; otherwise it deals _0.75x_."),
("items.weapon.melee.rouletteshield", 5, "m", "축복의 룰렛",
 "엔드리스 카지노의 하우스가 단골에게만 내주는 룰렛 방패입니다. 판이 어디에 서든 주인에게 이롭습니다.",
 "이 방패는 공격을 막아 내 방어력이 _%d_ 오릅니다. 칠 때마다 판이 돕니다: _빨강_(18/37)이면 최대 체력의 _4%%_ 회복, _검정_(18/37)이면 _보호막_, _초록 0_(1/37)이면 피해 _3배_와 적 _2턴 마비_(보스 제외).",
 "Blessing Roulette", "A roulette shield the Endless Casino gives only to its regulars. Wherever the wheel stops, it favors its owner.",
 "This shield blocks attacks, granting _%d_ extra armor. Every hit spins the wheel: _red_ (18/37) heals _4%%_ of your max HP, _black_ (18/37) grants a _shield_, _green zero_ (1/37) deals _3x_ damage and _paralyzes_ the enemy for 2 turns (not bosses)."),
("items.weapon.melee.luckyseven", 5, "m", "세븐 카운트",
 "엔드리스 카지노의 사냥꾼들은 운을 믿지 않습니다. 일곱을 셀 뿐입니다.",
 "두 칸까지 닿습니다. _일곱 번째_ 공격마다 반드시 피해가 _4배_(보스는 2배)가 됩니다.",
 "Seven Count", "The hunters of the Endless Casino do not trust luck. They simply count to seven.",
 "Reaches _2 tiles_. Every _seventh_ attack always deals _4x_ damage (2x against bosses)."),
("items.armor.pokerface", 5, "d", "흔들림 없는 철가면",
 "엔드리스 카지노의 딜러들이 근무 중에 쓰는 가면 외투입니다. 칼에 맞아도 표정 하나 바뀌지 않습니다.",
 "회피가 _20%_ 늘어납니다. _공격을 맞으면_ 블러프가 생겨 다음 공격의 피해가 _50%_ 늘어납니다(한 번, 겹치지 않음).",
 "Unshaken Iron Mask", "The masked coat dealers of the Endless Casino wear on duty. Even a blade cannot change their expression.",
 "Evasion is increased by _20%_. _Getting hit_ grants a bluff that increases your next attack's damage by _50%_ (once, does not stack)."),
# ── 적뢰의 성 ──
("items.weapon.melee.tempestbow", 4, "m", "역풍 장궁",
 "붉은 번개가 그치지 않는 적뢰의 성 성벽에서 쓰던 장궁입니다. 그 성의 바람은 늘 성 쪽으로 붑니다.",
 "손에 들고 있으면 _쏘기_로 화살을 날립니다. 화살은 떨어지지 않고 영웅의 힘이 남으면 더 아픕니다. 두 칸 이상 떨어진 적을 맞히면 _25%_ 확률로 역풍이 불어 적을 _1칸 끌어옵니다_. 활대로 직접 치면 약합니다.",
 "Headwind Longbow", "A longbow from the walls of the Red-Thunder Castle, where the red lightning never stops. The wind there always blows toward the castle.",
 "While held, you can _shoot_ arrows with it. Arrows are never used up and benefit from excess strength. Arrows that hit an enemy 2+ tiles away have a _25%_ chance to raise a headwind that _pulls it 1 tile closer_. Striking with the bow itself is weak."),
("items.weapon.missiles.ravenblade", 4, "d", "까마귀 부리 투척검",
 "적뢰의 성 첨탑에 사는 붉은 눈 까마귀의 부리로 벼린 투척검입니다. 세 자루가 한 벌입니다.",
 "맞히면 _30%_ 확률로 적이 _2턴 동안 눈이 멉니다_.",
 "Raven-Beak Blades", "Throwing blades forged from the beaks of the red-eyed ravens that roost on the spires of the Red-Thunder Castle. They come in sets of three.",
 "Hits have a _30%_ chance to _blind_ the target for _2 turns_."),
("items.armor.ravenmail", 4, "d", "새벽 깃 갑옷",
 "적뢰의 성에 새벽이 오면 까마귀들은 해를 향해 날아오릅니다. 그 깃으로 짠 갑옷은 기운이 넘칠 때 가장 가볍습니다.",
 "체력이 _절반보다 많으면_ 회피가 _25%_ 늘어납니다.",
 "Dawn Feather Mail", "When dawn reaches the Red-Thunder Castle, its ravens fly toward the sun. Armor woven from their feathers is lightest when you are strong.",
 "While above _half health_, evasion is increased by _25%_."),
("items.weapon.melee.stormlordblade", 5, "m", "적뢰 군주의 대검",
 "적뢰의 성을 다스리는 군주의 대검입니다. 검이 부르는 벼락은 붉고, 맞은 자를 그 자리에 못 박습니다.",
 "칠 때마다 _20%_ 확률로 _붉은 벼락_이 떨어져 피해가 _50%_ 늘고 적이 _1턴_ 마비됩니다(보스·중간 보스 제외). 번개는 다른 적에게 튀지 않습니다.",
 "Red-Thunder Lord's Greatsword", "The greatsword of the lord of the Red-Thunder Castle. The lightning it calls is red, and it nails its victim in place.",
 "Each hit has a _20%_ chance to call _red lightning_, adding _50%_ damage and _paralyzing_ the target for _1 turn_ (not bosses or minibosses). It does not chain."),
("items.weapon.melee.duskhalberd", 5, "m", "여명의 할버드",
 "적뢰의 성 근위대가 밤새 성문을 지킨 뒤 새벽을 맞던 할버드입니다. 쓰러뜨린 적의 수만큼 몸이 가벼워집니다.",
 "두 칸까지 닿습니다. 적을 쓰러뜨리면 최대 체력의 _10%_ 를 _회복_합니다.",
 "Dawn Halberd", "The halberd of the Red-Thunder Castle's guard, who watched the gate all night and greeted the dawn. Each fallen foe lightens the body.",
 "Reaches _2 tiles_. Killing an enemy _heals_ you for _10%_ of your max HP."),
("items.armor.stormplate", 5, "d", "적뢰 판금",
 "붉은 번개를 두른 적뢰의 성 군주의 판금입니다. 다가오는 자 모두에게 벼락이 떨어집니다.",
 "맞을 때 _20%_ 확률로 둘레의 _모든 적_에게 붉은 벼락이 떨어집니다(원래 벼락 피해의 절반).",
 "Red-Thunder Plate", "The plate of the Red-Thunder Castle's lord, wreathed in red lightning. All who draw near are struck.",
 "When hit, it has a _20%_ chance to strike _every adjacent enemy_ with red lightning (half the usual bolt damage)."),
("items.weapon.missiles.thunderjavelin", 5, "d", "적뢰 연쇄 투창",
 "적뢰의 성 번개탑에서 벼린 투창입니다. 두 자루가 한 벌이고, 맞은 자리에서 붉은 번개가 옆으로 번집니다.",
 "맞히면 _25%_ 확률로 번개가 튀어 _3칸_ 안의 다른 적 하나도 _같은 피해_를 받습니다.",
 "Red Chain-Thunder Javelin", "Javelins forged in the lightning tower of the Red-Thunder Castle. They come in pairs, and red lightning spreads sideways from each strike.",
 "Hits have a _25%_ chance to arc to another enemy within _3 tiles_, dealing the _same damage_."),
("items.weapon.melee.stormaegis", 5, "m", "적뢰 방벽",
 "적뢰의 성 성문을 본떠 만든 큰 방패입니다. 번개를 밖으로 쏘지 않고 방패 안쪽에 둘러 주인을 감쌉니다.",
 "들고 있으면 방어가 _%d_ 오릅니다. 방패로 치면 _25%%_ 확률로 _보호막_을 얻습니다.",
 "Red-Thunder Aegis", "A great shield modeled on the gate of the Red-Thunder Castle. It wraps its lightning inward around its bearer instead of striking out.",
 "While held, it grants _%d_ extra armor. Bashing with it has a _25%%_ chance to grant you a _shield_."),
("items.weapon.melee.shadestiletto", 5, "m", "백주의 송곳",
 "번개가 그치지 않아 밤이 오지 않는 적뢰의 성에서는 숨을 그림자가 없습니다. 이 송곳은 눈을 마주친 적을 위해 벼려졌습니다.",
 "적이 _영웅을 알아채고 있을 때_ 피해가 _1.35배_입니다(기습은 보통 피해).",
 "Broad-Daylight Stiletto", "In the Red-Thunder Castle the lightning never stops, so night never falls and there are no shadows to hide in. This stiletto was made for foes who see you coming.",
 "Deals _1.35x_ damage to enemies that are _aware of you_ (surprise attacks deal normal damage)."),
# ── 고대 기술 공방 ──
("items.weapon.melee.pistonhammer", 4, "m", "고대 증기 망치",
 "사라진 문명의 공방 폐허에서 나온 망치입니다. 녹청 슨 실린더 속에서 아직도 룬이 압력을 만들어 냅니다.",
 "칠 때마다 압력이 오르고, _세 번째_ 공격마다 증기를 뿜어 _영웅 둘레의 다른 적 모두_가 같은 피해를 받습니다.",
 "Ancient Steam Hammer", "A hammer recovered from the ruins of a vanished civilization's workshop. Runes still build pressure inside its verdigris cylinders.",
 "Each hit builds pressure; every _third_ attack vents steam, dealing the same damage to _every other enemy around you_."),
("items.weapon.melee.gearsaw", 4, "m", "고대 톱니검",
 "고대 기술 공방의 공작 기계에서 떼어 낸 톱니검입니다. 톱니가 엇물리며 상대를 붙잡습니다.",
 "칠 때마다 _30%_ 확률로 적이 _3턴 동안 불구_가 됩니다.",
 "Ancient Gear Saw", "A saw blade pried from a machine tool in the Ancient Workshop. Its interlocking gears snag and hold.",
 "Each hit has a _30%_ chance to _cripple_ the target for _3 turns_."),
("items.armor.rivetarmor", 4, "d", "은 리벳 방벽 갑옷",
 "고대 기술 공방의 수호병들이 입던 갑옷입니다. 은 리벳 하나하나에 방벽 룬이 새겨져 있습니다.",
 "맞을 때 _25%_ 확률로 _보호막_을 얻습니다.",
 "Silver Rivet Armor", "Armor worn by the guardians of the Ancient Workshop. A barrier rune is carved into every silver rivet.",
 "When hit, it has a _25%_ chance to grant you a _shield_."),
("items.weapon.melee.engineblade", 5, "m", "재점화 엔진 대검",
 "고대 기술 공방의 룬 엔진을 품은 대검입니다. 새로운 상대를 만날 때마다 엔진이 다시 불을 붙입니다.",
 "_바로 전과 다른 적_을 칠 때마다 피해가 _1.3배_입니다.",
 "Reignition Engine Blade", "A greatsword housing a rune engine from the Ancient Workshop. The engine reignites each time it meets a new opponent.",
 "Deals _1.3x_ damage whenever it hits _a different enemy than last time_."),
("items.weapon.melee.pistongauntlet", 5, "m", "더블 피스톤 건틀릿",
 "고대 기술 공방에서 바위를 깨던 두 겹 피스톤 건틀릿입니다.",
 "매우 빠르게 칩니다. 칠 때마다 _20%_ 확률로 피해가 _2배_가 됩니다.",
 "Double Piston Gauntlet", "A double-pistoned gauntlet once used to split stone in the Ancient Workshop.",
 "Attacks very quickly. Each hit has a _20%_ chance to deal _double_ damage."),
("items.armor.clockworkarmor", 5, "d", "역행 태엽 갑옷",
 "시간을 다루던 고대 장인의 태엽 갑옷입니다. 바늘이 거꾸로 돌며 다가오는 자의 시간을 늦춥니다.",
 "맞을 때 _20%_ 확률로 공격한 적이 _3턴 동안 느려집니다_.",
 "Counterclock Armor", "The clockwork armor of an ancient artisan who worked with time itself. Its hands turn backwards, slowing those who approach.",
 "When hit, it has a _20%_ chance to _slow_ the attacker for _3 turns_."),
("items.weapon.melee.furnaceaxe", 5, "m", "푸른 용광로 도끼",
 "고대 기술 공방의 차가운 용광로에서 나온 도끼입니다. 그 용광로는 쇠를 녹이는 대신 얼려서 벼렸습니다.",
 "칠 때마다 _30%_ 확률로 적이 _4턴 동안 냉기_에 휩싸입니다.",
 "Blue Furnace Axe", "An axe from the Ancient Workshop's cold furnace, which forged metal by freezing it rather than melting it.",
 "Each hit has a _30%_ chance to _chill_ the target for _4 turns_."),
("items.weapon.melee.pressurelance", 5, "m", "역압 랜스",
 "고대 기술 공방의 수호병이 좁은 회랑에서 쓰던 랜스입니다. 압력을 앞이 아니라 뒤로 뿜어 가까운 적을 꿰뚫습니다.",
 "두 칸까지 닿습니다. _붙어 있는 적_을 칠 때 피해가 _1.5배_입니다.",
 "Backpressure Lance", "A lance the Ancient Workshop's guardians used in narrow corridors. It vents its pressure backwards to pierce foes up close.",
 "Reaches _2 tiles_. Deals _1.5x_ damage to _adjacent_ enemies."),
]

ko, en = {}, {}
for key, tier, kind, kn, kf, ke, enn, ef, ee in T:
    ko[key + ".master_name"] = kn; en[key + ".master_name"] = enn
    if kind == 'm':
        ko[key + ".master_desc"] = kf + "\n\n" + FT_KO[tier]; en[key + ".master_desc"] = ef + "\n\n" + FT_EN[tier]
        ko[key + ".master_stats"] = ke; en[key + ".master_stats"] = ee
    else:
        ko[key + ".master_desc"] = kf + "\n\n" + ke + "\n\n" + FT_KO[tier]; en[key + ".master_desc"] = ef + "\n\n" + ee + "\n\n" + FT_EN[tier]

X = "items.artifacts.clockworkexoskeleton."
ko[X + "master_name"] = "은빛 태엽 외골격"; en[X + "master_name"] = "Silver Clockwork Exoskeleton"
ko[X + "master_desc"] = "고대 기술 공방의 장인들이 은과 룬으로 다시 짠 외골격입니다. 열을 룬 회로로 흘려보내 덜 오래 돌지만 결코 달아오르지 않습니다.\n\n가동하면 충전 1칸당 _%d턴_ 동안 움직이고 싸워도 시간이 흐르지 않습니다. _적을 공격해도 풀리지 않습니다._ 여러 칸을 한 번에 써도 _과열되지 않습니다_.\n\n_마스터의 5성 뽑기에서만 나오는 유물입니다._"
en[X + "master_desc"] = "An exoskeleton rebuilt from silver and runes by the artisans of the Ancient Workshop. It sheds its heat through rune circuits, so it runs shorter but never overheats.\n\nActivating it lets you move and fight without time passing for _%d turns_ per charge. _Attacking does not end it._ Spending several charges at once _never overheats_ it.\n\n_Found only in the Master's 5-star draws._"
ko[X + "master_note"] = "_마스터의 유물:_ 충전 칸이 _1칸_ 더 많고, 태엽이 _25%_ 더 빨리 감깁니다."
en[X + "master_note"] = "_Master's relic:_ has _1_ extra charge slot and winds _25%_ faster."
ko["items.item.master_note"] = "_마스터의 장비:_ 피해(갑옷과 방패는 방어력)가 _20%_ 높고, 확률로 터지는 효과가 _1.25배_ 잘 터집니다."
en["items.item.master_note"] = "_Master's gear:_ deals _20%_ more damage (armor and shields block 20% more), and chance-based effects trigger _1.25x_ as often."

G = "items.gacha.gacha."
ko.update({G + "mbanner_casino": "엔드리스 카지노", G + "mbanner_storm": "적뢰의 성", G + "mbanner_steam": "고대 기술 공방",
           G + "mtheme_casino": "엔드리스 카지노", G + "mtheme_storm": "적뢰의 성", G + "mtheme_steam": "고대 기술 공방"})
en.update({G + "mbanner_casino": "Endless Casino", G + "mbanner_storm": "Red-Thunder Castle", G + "mbanner_steam": "Ancient Workshop",
           G + "mtheme_casino": "Endless Casino", G + "mtheme_storm": "Red-Thunder Castle", G + "mtheme_steam": "Ancient Workshop"})

set_keys(M + 'items/items_ko.properties', ko); set_keys(M + 'items/items.properties', en)
set_keys(M + 'windows/windows_ko.properties', {
    "windows.wndgachainfo.five_master": "마스터의 4성 특수 장비와 5성 장비는 모두 _마스터 전용 장비_입니다. 엔드리스 카지노·적뢰의 성·고대 기술 공방에서 온 것으로, 그림·이름이 다르고 _도박사의 것과 다른 효과_를 지닙니다. 피해(갑옷과 방패는 방어력)도 _20%_ 높습니다. 4성에는 마스터 전용 투척 무기 셋과 행운의 마법 막대도 섞여 나옵니다. 같은 장비가 또 나오면 가방에서 _돌파_로 합쳐 최대 5단계까지 강하게 만들 수 있습니다.",
})
set_keys(M + 'windows/windows.properties', {
    "windows.wndgachainfo.five_master": "All of the Master's 4-star special gear and 5-star gear is _Master-exclusive_: it comes from the Endless Casino, the Red-Thunder Castle and the Ancient Workshop, with its own art, names and _effects different from the Gambler's_. It also deals _20%_ more damage (armor and shields block 20% more). The Master's 4-stars also include three exclusive throwing weapons and the wand of fortune. Duplicates can be merged from your bag with _Limit Break_, up to 5 stages.",
})
print('ok', len(T))
