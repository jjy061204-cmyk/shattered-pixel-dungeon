# 낡은 도서관 · 외계 기술 테마 (12-08 밤): 배너·테마 이름, 장비 16종(도박사판·마스터판) 한/영
import sys; sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
G = "items.gacha.gacha."
ko = {G+"banner_library": "낡은 도서관", G+"banner_alien": "외계 기술", G+"mbanner_library": "이차원 도서관", G+"mbanner_alien": "외계 함선",
      G+"theme_library": "낡은 도서관", G+"theme_alien": "외계 기술", G+"mtheme_library": "이차원 도서관", G+"mtheme_alien": "외계 함선",
      G+"tag_library": "픽업", G+"tag_alien": "픽업"}
en = {G+"banner_library": "Old Library", G+"banner_alien": "Alien Tech", G+"mbanner_library": "Otherworld Library", G+"mbanner_alien": "Alien Mothership",
      G+"theme_library": "Old Library", G+"theme_alien": "Alien Tech", G+"mtheme_library": "Otherworld Library", G+"mtheme_alien": "Alien Mothership",
      G+"tag_library": "Pickup", G+"tag_alien": "Pickup"}
F4K = "_4성 뽑기에서만 나오는 특수 장비입니다._"; F5K = "_5성 뽑기에서만 나오는 전용 장비입니다._"
F4E = "_A 4-star special found only in draws._"; F5E = "_A 5-star exclusive found only in draws._"
MF = {4: ("_마스터의 4성 뽑기에서만 나오는 장비입니다._", "_Found only in the Master's 4-star draws._"),
      5: ("_마스터의 5성 뽑기에서만 나오는 장비입니다._", "_Found only in the Master's 5-star draws._")}
# key, star, kind(m 근접 stats / d 설명에 효과), 이름·설명·효과 (한), (영), 마스터 이름·설명·효과 (한), (영), 상태 글자 {키: (한, 영)}
T = [
("items.weapon.melee.quilldagger", 4, "m",
 ("깃펜 단검", "낡은 도서관의 사서가 쓰던 커다란 깃펜에 칼날을 단 단검입니다. 펜촉에는 마르지 않는 잉크가 맺혀 있습니다.", "칠 때마다 _30%_ 확률로 잉크가 번져 적이 _3턴 동안 저주_에 걸립니다(명중·회피 하락)."),
 ("Quill Dagger", "A dagger made from the giant quill of the old library's keeper. Its nib still holds ink that never dries.", "Each hit has a _30%_ chance to spill ink, _hexing_ the target for _3 turns_ (lower accuracy and evasion)."),
 ("거꾸로 쓴 깃펜", "이차원 도서관의 책들은 모두 거꾸로 쓰여 있습니다. 이 깃펜으로 쓴 글은 읽는 이의 힘을 빼앗습니다.", "칠 때마다 _30%_ 확률로 적이 _4턴 동안 약해집니다_."),
 ("Backwards Quill", "Every book in the otherworld library is written backwards. Words written with this quill sap the reader's strength.", "Each hit has a _30%_ chance to _weaken_ the target for _4 turns_."),
 {"ink": ("잉크!", "Ink!")}),
("items.weapon.melee.tomemace", 4, "m",
 ("고서 철퇴", "쇠사슬에 매단 두꺼운 고서입니다. 사서들은 떠드는 손님을 이것으로 조용히 시켰다고 합니다.", "칠 때마다 _20%_ 확률로 적이 _3턴 동안 어지러워집니다_."),
 ("Tome Flail", "A thick old tome hung from an iron chain. Librarians are said to have silenced noisy patrons with it.", "Each hit has a _20%_ chance to _daze_ the target for _3 turns_."),
 ("끝없는 장의 철퇴", "넘겨도 넘겨도 끝나지 않는 책을 매단 철퇴입니다. 네 번째 장마다 읽는 이의 정신이 아득해집니다.", "_네 번째_ 공격마다 반드시 적이 _3턴 동안 어지러워집니다_."),
 ("Endless Chapter Flail", "A flail bearing a book whose pages never end. Every fourth page leaves its reader reeling.", "Every _fourth_ attack always _dazes_ the target for _3 turns_."),
 {"thud": ("쿵!", "Thud!")}),
("items.armor.librarianrobe", 4, "d",
 ("사서의 로브", "금실로 수놓은 짙은 남색 로브입니다. 가슴의 작은 책 장식이 주문서의 힘을 붙잡아 둡니다.", "_주문서를 읽으면_ _5 + 강화 수치의 2배_만큼 보호막을 얻습니다."),
 ("Librarian's Robe", "A deep blue robe embroidered with gold thread. The little book on its chest catches the power of scrolls.", "_Reading a scroll_ grants a shield of _5 + twice its upgrade level_."),
 ("이계 사서의 로브", "이차원 도서관을 지키는 사서의 로브입니다. 읽은 글이 상처를 꿰매어 줍니다.", "_주문서를 읽으면_ 최대 체력의 _6%_ 를 회복합니다."),
 ("Otherworld Librarian's Robe", "The robe of the keeper of the otherworld library. Words read aloud stitch its wearer's wounds.", "_Reading a scroll_ heals _6%_ of your max HP."),
 {}),
("items.weapon.melee.forbiddengrimoire", 5, "m",
 ("금지된 마도서", "쇠 장정과 사슬로 봉인된 마도서입니다. 휘두를 때마다 봉인 틈으로 금지된 주문이 새어 나옵니다.", "칠 때마다 _20%_ 확률로 금지된 주문이 새어 나와 _불_, _냉기_, _피해 +50%_ 중 하나가 일어납니다."),
 ("Forbidden Grimoire", "A grimoire sealed in iron binding and chains. Forbidden spells leak through the seal with every swing.", "Each hit has a _20%_ chance to leak a forbidden spell: _fire_, _frost_, or _+50% damage_."),
 ("이계의 금서", "이차원 도서관의 가장 깊은 서가에 꽂혀 있던 책입니다. 펼친 자의 적을 저주합니다.", "칠 때마다 _20%_ 확률로 피해가 _1.25배_가 되고 적이 _약화·느려짐·저주_ 중 하나에 _4턴_ 걸립니다."),
 ("Otherworld Codex", "A book from the deepest shelf of the otherworld library. It curses the enemies of whoever opens it.", "Each hit has a _20%_ chance to deal _1.25x_ damage and inflict _weakness, slow, or hex_ for _4 turns_."),
 {"spell": ("금지된 주문!", "Forbidden spell!")}),
("items.weapon.melee.candlestaff", 5, "m",
 ("촛대 지팡이", "서고를 밝히던 금 촛대를 지팡이 끝에 단 것입니다. 촛불은 바람에도 꺼지지 않습니다.", "칠 때마다 둘레가 밝아져 _10턴 동안 빛_을 얻고, _20%_ 확률로 적에게 _불_이 붙습니다."),
 ("Candelabra Staff", "A golden candelabra from the archives mounted on a staff. Its candles never go out, even in the wind.", "Each hit grants _light_ for _10 turns_ and has a _20%_ chance to set the target _on fire_."),
 ("꺼진 별빛 촛대", "이차원 도서관의 촛불은 빛 대신 어둠을 뿜습니다. 그 어둠이 적의 눈을 덮습니다.", "칠 때마다 _10턴 동안 빛_을 얻고, _20%_ 확률로 적이 _2턴 동안 눈이 멉니다_."),
 ("Snuffed Starlight Candelabra", "In the otherworld library, candles shed darkness instead of light. That darkness covers the enemy's eyes.", "Each hit grants _light_ for _10 turns_ and has a _20%_ chance to _blind_ the target for _2 turns_."),
 {}),
("items.weapon.melee.bookmarkrapier", 5, "m",
 ("책갈피 레이피어", "날밑에 붉은 책갈피 끈을 매단 레이피어입니다. 끝낸 이야기의 자리를 기억합니다.", "적을 쓰러뜨리면 _책갈피_를 꽂아, _5턴_ 안의 다음 공격 피해가 _2배_가 됩니다."),
 ("Bookmark Rapier", "A rapier with a red bookmark ribbon tied to its guard. It remembers where the last story ended.", "Killing an enemy places a _bookmark_: your next attack within _5 turns_ deals _double_ damage."),
 ("첫 장의 레이피어", "어느 이야기든 첫 장부터 읽는 레이피어입니다. 아직 다치지 않은 적을 가장 깊이 벱니다."), 
 None, None, {"continue": ("이어서!", "Continued!")}),
("items.armor.archiveplate", 5, "d",
 ("봉인된 서고 갑옷", "금서를 가둔 서고의 쇠문을 녹여 만든 판금입니다. 가슴의 자물쇠는 아직 잠겨 있습니다.", "맞을 때 _20%_ 확률로 공격한 적이 _2턴 동안 속박_됩니다."),
 ("Sealed Archive Plate", "Plate forged from the iron doors of a sealed archive. The lock on its chest is still shut.", "When hit, it has a _20%_ chance to _root_ the attacker for _2 turns_."),
 ("풀린 봉인의 갑옷", "이차원 도서관에서는 자물쇠가 이미 풀려 있습니다. 새어 나온 힘이 공격한 자를 굳힙니다.", "맞을 때 _20%_ 확률로 공격한 적이 _1턴 동안 마비_됩니다(보스 제외)."),
 ("Unsealed Archive Plate", "In the otherworld library, the lock has already been opened. The power leaking out freezes attackers in place.", "When hit, it has a _20%_ chance to _paralyze_ the attacker for _1 turn_ (not bosses)."),
 {"seal": ("봉인!", "Sealed!")}),
("items.weapon.missiles.runebookmark", 5, "d",
 ("룬 책갈피", "룬을 새긴 단단한 양피지 책갈피입니다. 두 장이 한 벌이고, 던지면 칼날처럼 박힙니다.", "맞히면 _25%_ 확률로 룬이 터져 _둘레 적들_에게 피해의 _절반_을 줍니다."),
 ("Rune Bookmark", "Hardened parchment bookmarks carved with runes. They come in pairs and bite like blades when thrown.", "Hits have a _25%_ chance to detonate the rune, dealing _half_ the damage to _nearby enemies_."),
 ("두 번 읽는 책갈피", "같은 줄을 두 번 읽게 만드는 이차원 도서관의 책갈피입니다."),
 None, None, {"rune": ("룬 폭발!", "Rune burst!")}),
("items.weapon.melee.plasmacutter", 4, "m",
 ("플라스마 커터", "외계 유적에서 나온 공구입니다. 손잡이를 쥐면 날 자리에 하늘빛 플라스마가 솟습니다.", "칠 때마다 _25%_ 확률로 적을 녹여 _불_이 붙습니다."),
 ("Plasma Cutter", "A tool recovered from alien ruins. Grip the handle and a cyan plasma blade bursts out.", "Each hit has a _25%_ chance to melt the target, setting it _on fire_."),
 ("극저온 커터", "외계 함선의 기관실에서 쓰던 커터입니다. 날 대신 모든 것을 얼리는 냉기가 흐릅니다.", "칠 때마다 _25%_ 확률로 적이 _4턴 동안 냉기_에 휩싸입니다."),
 ("Cryo Cutter", "A cutter from the engine room of the alien mothership. Instead of a blade, it carries a cold that freezes everything.", "Each hit has a _25%_ chance to _chill_ the target for _4 turns_."),
 {"melt": ("용융!", "Melt!")}),
("items.weapon.missiles.gravitydisc", 4, "d",
 ("반중력 원반", "가운데서 초록 빛이 도는 은빛 원반입니다. 세 개가 한 벌이고, 맞은 것을 밀어냅니다.", "맞힌 적을 _2칸_ 밀어냅니다."),
 ("Anti-gravity Disc", "Silver discs with a glowing green core. They come in sets of three and push away whatever they hit.", "Pushes the target back _2 tiles_."),
 ("인력 원반", "외계 함선의 원반은 밀어내지 않고 끌어당깁니다."),
 None, None, {}),
("items.armor.energysuit", 4, "d",
 ("에너지 장갑복", "매끈한 외계 합금 위로 하늘빛 에너지가 흐르는 갑옷입니다.", "맞을 때 _25%_ 확률로 에너지 막이 펼쳐져 피해를 _3 + 강화 수치_만큼 줄입니다."),
 ("Energy Suit", "Sleek alien alloy with cyan energy running across its surface.", "When hit, it has a _25%_ chance to raise an energy screen, reducing damage by _3 + its upgrade level_."),
 ("반사 장갑복", "외계 함선 승무원의 장갑복입니다. 받은 충격을 그대로 되돌려 보냅니다.", "맞을 때 _25%_ 확률로 공격한 적에게 _3 + 강화 수치_의 피해를 되돌립니다."),
 ("Reflector Suit", "The suit of an alien mothership crewman. It sends impacts straight back.", "When hit, it has a _25%_ chance to deal _3 + its upgrade level_ damage back to the attacker."),
 {"shield": ("에너지 막!", "Energy screen!")}),
("items.weapon.melee.photonblade", 5, "m",
 ("광자 검", "빛을 가둔 손잡이입니다. 스위치를 누르면 자홍빛 광자가 칼날 모양으로 굳습니다.", "칠 때마다 _20%_ 확률로 빛이 꿰뚫고 나가 _바로 뒤의 적_도 피해의 _절반_을 받습니다."),
 ("Photon Blade", "A hilt that holds light. Press the switch and magenta photons harden into the shape of a blade.", "Each hit has a _20%_ chance to pierce through, dealing _half_ damage to the enemy _directly behind_ the target."),
 ("분광 검", "외계 함선의 광자 검은 빛을 여러 갈래로 나눕니다."),
 None, None, {"pierce": ("관통!", "Pierce!")}),
("items.weapon.melee.gravityhammer", 5, "m",
 ("중력 망치", "작은 중력 구슬을 박은 묵직한 망치입니다. 내리친 자리로 둘레가 빨려 듭니다.", "느리게 칩니다. 칠 때마다 _25%_ 확률로 중력이 무너져 _대상 둘레의 적들_이 피해의 _절반_을 받습니다."),
 ("Gravity Hammer", "A heavy hammer set with a tiny gravity core. Everything nearby is drawn into the spot it strikes.", "Attacks slowly. Each hit has a _25%_ chance to collapse gravity, dealing _half_ damage to _enemies around the target_."),
 ("압착 망치", "외계 함선의 중력 망치는 맞은 자를 땅에 짓눌러 둡니다.", "느리게 칩니다. 칠 때마다 _25%_ 확률로 적이 _3턴 동안 불구_가 되고 _3턴 동안 느려집니다_."),
 ("Crusher Hammer", "The mothership's gravity hammer pins whatever it hits to the ground.", "Attacks slowly. Each hit has a _25%_ chance to _cripple_ and _slow_ the target for _3 turns_."),
 {"collapse": ("중력 붕괴!", "Collapse!")}),
("items.armor.nanoarmor", 5, "d",
 ("나노 갑옷", "육각 판 사이로 초록 나노 기계가 흐르는 갑옷입니다. 상처를 스스로 메웁니다.", "맞을 때 _20%_ 확률로 최대 체력의 _5%_ 를 회복합니다."),
 ("Nano Armor", "Armor with green nanomachines flowing between hexagonal plates. It mends wounds on its own.", "When hit, it has a _20%_ chance to heal _5%_ of your max HP."),
 ("나노 방벽", "외계 함선의 나노 기계는 상처를 메우는 대신 앞을 막아섭니다.", "맞을 때 _20%_ 확률로 최대 체력의 _5%_ 만큼 보호막을 얻습니다."),
 ("Nano Barrier", "The mothership's nanomachines don't mend wounds; they stand in the way.", "When hit, it has a _20%_ chance to grant a shield of _5%_ of your max HP."),
 {}),
("items.weapon.melee.quantumspear", 5, "m",
 ("양자 창", "창끝이 여러 조각으로 갈라져 떠 있는 창입니다. 찔린 것은 어딘가 다른 곳에 있게 됩니다.", "두 칸까지 닿고 느리게 찌릅니다. 칠 때마다 _15%_ 확률로 적이 _무작위 곳으로 날아갑니다_(보스 제외)."),
 ("Quantum Spear", "A spear whose head floats split into many shards. Whatever it pierces ends up somewhere else.", "Reaches _2 tiles_ and attacks slowly. Each hit has a _15%_ chance to _teleport_ the target to a random spot (not bosses)."),
 ("위상 중첩 창", "외계 함선의 창은 적을 날려 보내지 않고, 두 곳에서 동시에 찌릅니다.", "두 칸까지 닿고 느리게 찌릅니다. 칠 때마다 _15%_ 확률로 피해가 _2배_가 됩니다."),
 ("Superposition Spear", "The mothership's spear doesn't send enemies away; it strikes from two places at once.", "Reaches _2 tiles_ and attacks slowly. Each hit has a _15%_ chance to deal _double_ damage."),
 {"phase": ("위상 전이!", "Phase shift!")}),
("items.weapon.missiles.plasmagrenade", 5, "d",
 ("플라스마 수류탄", "초록 빛 띠를 두른 둥근 외계 폭탄입니다. 두 개가 한 벌입니다.", "맞히면 터져 _둘레 적들_에게 피해의 _절반_을 줍니다."),
 ("Plasma Grenade", "Round alien bombs ringed with green light. They come in pairs.", "Explodes on hit, dealing _half_ the damage to _nearby enemies_."),
 ("초신성 수류탄", "외계 함선의 수류탄은 훨씬 넓게 터집니다.", "맞히면 터져 _2칸 안의 적들_에게 피해의 _35%_ 를 줍니다."),
 ("Supernova Grenade", "The mothership's grenades burst much wider.", "Explodes on hit, dealing _35%_ of the damage to _enemies within 2 tiles_."),
 {}),
]
# 비어 있는 마스터 효과·영문 채우기
FILL = {
 "items.weapon.melee.bookmarkrapier": ("다친 데 없는 적을 칠 때 피해가 _1.75배_입니다.", ("First-Page Rapier", "A rapier that reads every story from the first page. It cuts deepest into enemies not yet wounded.", "Deals _1.75x_ damage to enemies at _full health_.")),
 "items.weapon.missiles.runebookmark": ("맞히면 _25%_ 확률로 같은 줄을 두 번 읽어 피해가 _1.5배_가 됩니다.", ("Twice-Read Bookmark", "Otherworld bookmarks that make you read the same line twice.", "Hits have a _25%_ chance to deal _1.5x_ damage.")),
 "items.weapon.missiles.gravitydisc": ("두 칸 이상 떨어진 적을 맞히면 _1칸 끌어옵니다_.", ("Attractor Disc", "The mothership's discs don't push; they pull.", "Hitting an enemy 2+ tiles away _pulls it 1 tile closer_.")),
 "items.weapon.melee.photonblade": ("칠 때마다 _20%_ 확률로 빛이 갈라져 _대상 둘레의 적들_이 피해의 _40%_ 를 받습니다.", ("Spectral Blade", "The mothership's photon blade splits its light many ways.", "Each hit has a _20%_ chance to split, dealing _40%_ damage to _enemies around the target_.")),
}
for key, star, kind, k, e, mk, me, mfill, st in [(t[0], t[1], t[2], t[3], t[4], t[5], t[6], t[7] if len(t) > 8 else None, t[-1]) for t in T]:
    kn, kd, kfx = k; enn, ed, efx = e
    fk, fe = (F4K, F4E) if star == 4 else (F5K, F5E)
    ko[key + ".name"] = kn; en[key + ".name"] = enn
    if kind == "m":
        ko[key + ".desc"] = kd + "\n\n" + fk; en[key + ".desc"] = ed + "\n\n" + fe
        ko[key + ".stats_desc"] = kfx; en[key + ".stats_desc"] = efx
    else:
        ko[key + ".desc"] = kd + "\n\n" + kfx + "\n\n" + fk; en[key + ".desc"] = ed + "\n\n" + efx + "\n\n" + fe
    # 마스터판
    if len(mk) == 3:
        mkn, mkd, mkfx = mk
    else:
        mkn, mkd = mk; mkfx = FILL[key][0]
    if me is not None:
        men, med, mefx = me
    else:
        men, med, mefx = FILL[key][1]
    mfk, mfe = MF[star]
    ko[key + ".master_name"] = mkn; en[key + ".master_name"] = men
    if kind == "m":
        ko[key + ".master_desc"] = mkd + "\n\n" + mfk; en[key + ".master_desc"] = med + "\n\n" + mfe
        ko[key + ".master_stats"] = mkfx; en[key + ".master_stats"] = mefx
    else:
        ko[key + ".master_desc"] = mkd + "\n\n" + mkfx + "\n\n" + mfk; en[key + ".master_desc"] = med + "\n\n" + mefx + "\n\n" + mfe
    for sk, (a, b) in st.items():
        ko[key + "." + sk] = a; en[key + "." + sk] = b
ko["items.weapon.melee.bookmarkrapier$bookmark.name"] = "책갈피"
ko["items.weapon.melee.bookmarkrapier$bookmark.desc"] = "이야기를 끝낸 자리에 책갈피를 꽂았습니다. 다음 공격의 피해가 2배가 됩니다.\n\n남은 턴: %s."
en["items.weapon.melee.bookmarkrapier$bookmark.name"] = "Bookmark"
en["items.weapon.melee.bookmarkrapier$bookmark.desc"] = "You marked where the last story ended. Your next attack deals double damage.\n\nTurns remaining: %s."
P = "items.gacha.parallelgear."
for kk, (a, b) in {"reverse_ink": ("거꾸로 쓴 글!", "Backwards!"), "chapter": ("다음 장!", "Next chapter!"), "forbidden": ("금서!", "Forbidden!"),
                   "snuffed": ("어둠!", "Darkness!"), "first_page": ("첫 장!", "First page!"), "reread": ("다시 읽기!", "Reread!"),
                   "cryo": ("극저온!", "Cryo!"), "prism": ("분광!", "Spectrum!"), "crush": ("압착!", "Crush!"),
                   "superpose": ("위상 중첩!", "Superposed!"), "unseal": ("풀린 봉인!", "Unsealed!"), "reflect": ("반사!", "Reflect!")}.items():
    ko[P + kk] = a; en[P + kk] = b
set_keys(M + 'items/items_ko.properties', ko); set_keys(M + 'items/items.properties', en)
set_keys(M + 'actors/actors_ko.properties', {"actors.buffs.luckychips.banners_changed": "뽑기 테마 배너가 바뀌었습니다: %s"})
set_keys(M + 'actors/actors.properties', {"actors.buffs.luckychips.banners_changed": "The themed draw banners have changed: %s"})
set_keys(M + 'windows/windows_ko.properties', {"windows.wndgachainfo.rule_theme": "이 배너의 5성은 모두 _%1$s 테마_의 전용 장비이고, 4성 특수 장비도 이 테마의 것입니다. 5성이 나오면 _50%%_ 확률로 픽업 _%2$s_이고, 놓치면 같은 테마의 다른 장비가 나오며 _다음 5성은 픽업이 확정_됩니다. 픽업은 _층마다_ 다음 장비로 바뀝니다. 테마 배너 셋은 _보스를 쓰러뜨릴 때마다_ 다섯 테마 가운데 무작위로 바뀝니다."})
set_keys(M + 'windows/windows.properties', {"windows.wndgachainfo.rule_theme": "This banner's 5-stars are all exclusives of the _%1$s theme_, and its 4-star specials come from that theme too. A 5-star has a _50%%_ chance to be the pickup, _%2$s_; if it isn't, you get another item from the same theme and _your next 5-star is guaranteed to be the pickup_. The pickup changes _every floor_. The three themed banners change to a random set of the five themes _whenever you defeat a boss_."})
print('ok', len(ko))
