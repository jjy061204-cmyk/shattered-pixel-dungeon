# 어나더 마스터: 망가진 카드덱 · 마스터 특성 문구 (12-08 밤)
import sys; sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
T = "actors.hero.talent."
ko_a = {
 T+"gilded_feast.title": "황금 만찬", T+"gilded_feast.desc": "_+1:_ 음식을 먹으면 행운 칩을 _1개_ 얻습니다.\n\n_+2:_ 칩 _2개_.",
 T+"house_eye.title": "하우스의 눈", T+"house_eye.desc": "_+1:_ 뽑기에서 3성이 나올 때마다 _12.5%_ 확률로 칩 1개를 돌려받습니다.\n\n_+2:_ _25%_.",
 T+"cracked_arcana.title": "금 간 아르카나", T+"cracked_arcana.desc": "_+1:_ 망가진 카드덱의 효과(피해·상태 이상 지속 시간)가 도박사의 카드덱의 _50%_에서 _65%_로 오릅니다.\n\n_+2:_ _80%_.",
 T+"cold_counter.title": "냉정한 응수", T+"cold_counter.desc": "_+1:_ 피해를 받으면, 다음 공격이 맞을 때 _2 + 층/5_의 _황금 속성 피해_를 더합니다.\n\n_+2:_ _4 + 층/5_.",
 T+"otherworld_resonance.title": "이계의 공명", T+"otherworld_resonance.desc": "_+1:_ 마스터가 뽑은 4·5성 장비의 확률로 터지는 효과가 _10%_ 더 잘 터집니다.\n\n_+2:_ _20%_.",
 T+"chip_interest.title": "칩 이자", T+"chip_interest.desc": "_+1:_ 새 층에 처음 내려가면 가진 칩의 _5%_(적어도 1개)를 이자로 받습니다.\n\n_+2:_ _10%_(적어도 2개).",
 T+"reshuffle.title": "다시 섞기", T+"reshuffle.desc": "_+1:_ 망가진 카드덱의 최대 충전이 _1칸_ 늘어납니다.\n\n_+2:_ _2칸_.",
 T+"winners_grace.title": "승자의 여유", T+"winners_grace.desc": "_+1:_ 뽑기에서 4성 이상이 나올 때마다 최대 체력의 _5%_를 회복합니다.\n\n_+2:_ _10%_.",
 T+"breakthrough_art.title": "돌파의 비결", T+"breakthrough_art.desc": "_+1:_ 마스터가 뽑은 장비는 돌파 단계마다 피해(갑옷은 방어력)가 _2%_ 더 오릅니다(단계당 5% → 7%).\n\n_+2:_ _4%_ (단계당 9%).",
 T+"defy_fate.title": "운명 거부", T+"defy_fate.desc": "_+1:_ 층마다 한 번, 쓰러질 피해를 받아도 체력 _1_로 버티고 최대 체력의 _10%_만큼 보호막을 얻습니다.\n\n_+2:_ 보호막 _20%_.\n\n_+3:_ 보호막 _30%_.",
 T+"house_master.title": "하우스 마스터", T+"house_master.desc": "_+1:_ 6성 확률이 _0.05%p_ 오르고, 5성 천장이 _10회_ 줄어듭니다.\n\n_+2:_ _0.1%p_, _20회_.\n\n_+3:_ _0.15%p_, _30회_.",
 "actors.hero.mastertalents.chips": "+%d 칩",
 "actors.hero.mastertalents.refund": "하우스의 눈: 칩 %d개를 돌려받았습니다.",
 "actors.hero.mastertalents.interest": "칩 이자: 칩 %d개를 받았습니다.",
 "actors.hero.mastertalents.defy": "운명 거부!",
 "actors.hero.mastertalents.defy_log": "마스터는 운명이 정한 죽음을 거부했습니다!",
 "actors.hero.mastertalents$counter.name": "냉정한 응수",
 "actors.hero.mastertalents$counter.desc": "피해를 받고도 표정 하나 바뀌지 않았습니다. 다음 공격이 맞으면 황금 속성 피해가 더해집니다.",
}
en_a = {
 T+"gilded_feast.title": "gilded feast", T+"gilded_feast.desc": "_+1:_ Eating food grants _1_ lucky chip.\n\n_+2:_ _2_ chips.",
 T+"house_eye.title": "house's eye", T+"house_eye.desc": "_+1:_ Each 3-star draw has a _12.5%_ chance to refund 1 chip.\n\n_+2:_ _25%_.",
 T+"cracked_arcana.title": "cracked arcana", T+"cracked_arcana.desc": "_+1:_ The broken deck's effects (damage and status durations) rise from _50%_ to _65%_ of the gambler's deck.\n\n_+2:_ _80%_.",
 T+"cold_counter.title": "cold counter", T+"cold_counter.desc": "_+1:_ After taking damage, your next attack that hits adds _2 + depth/5_ _gold elemental damage_.\n\n_+2:_ _4 + depth/5_.",
 T+"otherworld_resonance.title": "otherworld resonance", T+"otherworld_resonance.desc": "_+1:_ Chance-based effects of the Master's 4- and 5-star gear trigger _10%_ more often.\n\n_+2:_ _20%_.",
 T+"chip_interest.title": "chip interest", T+"chip_interest.desc": "_+1:_ The first time you reach a new floor, gain _5%_ of your chips (at least 1) as interest.\n\n_+2:_ _10%_ (at least 2).",
 T+"reshuffle.title": "reshuffle", T+"reshuffle.desc": "_+1:_ The broken deck holds _1_ more charge.\n\n_+2:_ _2_ more.",
 T+"winners_grace.title": "winner's grace", T+"winners_grace.desc": "_+1:_ Each 4-star or better draw heals you for _5%_ of your max HP.\n\n_+2:_ _10%_.",
 T+"breakthrough_art.title": "breakthrough art", T+"breakthrough_art.desc": "_+1:_ Each limit break stage of the Master's gear adds _2%_ more damage (armor: blocking), from 5% to 7% per stage.\n\n_+2:_ _4%_ (9% per stage).",
 T+"defy_fate.title": "defy fate", T+"defy_fate.desc": "_+1:_ Once per floor, a lethal blow leaves you at _1_ HP and grants a shield of _10%_ of your max HP.\n\n_+2:_ _20%_ shield.\n\n_+3:_ _30%_ shield.",
 T+"house_master.title": "house master", T+"house_master.desc": "_+1:_ 6-star odds rise by _0.05%p_ and the 5-star pity drops by _10_ draws.\n\n_+2:_ _0.1%p_, _20_ draws.\n\n_+3:_ _0.15%p_, _30_ draws.",
 "actors.hero.mastertalents.chips": "+%d chips",
 "actors.hero.mastertalents.refund": "House's eye: %d chips refunded.",
 "actors.hero.mastertalents.interest": "Chip interest: you gained %d chips.",
 "actors.hero.mastertalents.defy": "Fate defied!",
 "actors.hero.mastertalents.defy_log": "The Master refused the death that fate decreed!",
 "actors.hero.mastertalents$counter.name": "Cold counter",
 "actors.hero.mastertalents$counter.desc": "You took a hit without flinching. Your next attack that hits adds gold elemental damage.",
}
B = "items.brokendeck."
ko_i = {
 B+"name": "망가진 카드덱",
 B+"desc": "금이 가고 귀퉁이가 찢겨 나간 카드덱입니다. 빛이 바랜 뒷면에 희미한 글씨가 남아 있습니다.\n\n_\"마스터는 오래전 운명을 져버렸다.\"_\n\n카드를 한 장 뽑아 적에게 던집니다. 메이저 아르카나의 힘이 아직 남아 있지만 예전의 _절반_뿐이고, _자기 자신에게는 쓸 수 없습니다_. 유물이 아닌 특수 아이템이라 장착할 필요가 없고, 강화되지도 않습니다.",
 B+"stats": "효과는 도박사의 카드덱의 _%1$d%%_입니다. 충전 _%2$d칸_, _%3$d턴_마다 1칸씩 다시 찹니다.",
 B+"ac_draw": "던지기", B+"prompt": "카드를 던질 곳을 고르세요",
 B+"no_charge": "덱에 남은 카드가 없습니다.",
 B+"no_self": "찢어진 카드는 마스터를 위해 움직이지 않습니다.",
}
en_i = {
 B+"name": "broken deck",
 B+"desc": "A cracked deck with a torn corner. Faint writing remains on its faded back.\n\n_\"The Master abandoned fate long ago.\"_\n\nDraw a card and throw it at an enemy. The power of the major arcana lingers, but only _half_ as strong as before, and it _cannot be used on yourself_. It is a special item rather than a relic: it needs no equipping and cannot be upgraded.",
 B+"stats": "Its effects are _%1$d%%_ of the gambler's deck. It holds _%2$d_ charges and regains 1 every _%3$d turns_.",
 B+"ac_draw": "THROW", B+"prompt": "Choose where to throw the card",
 B+"no_charge": "There are no cards left in the deck.",
 B+"no_self": "The torn cards will not move for the Master.",
}
set_keys(M + 'actors/actors_ko.properties', ko_a); set_keys(M + 'actors/actors.properties', en_a)
set_keys(M + 'items/items_ko.properties', ko_i); set_keys(M + 'items/items.properties', en_i)
set_keys(M + 'misc/misc_ko.properties', {"anothermode.gambler_short": "옌더의 부적을 손에 넣은 도박사는 판 전체를 쥐는 _마스터_가 되었습니다. 처음부터 _뽑기_를 지니고, 쓰러뜨린 적 _한 마리마다 칩 1개_를 얻습니다. 대신 확률이 낮고(5성 0.5%), 아주 드물게 _6성_(0.1%)이 나옵니다. 운명을 져버린 마스터의 손에는 _망가진 카드덱_만 남았습니다."})
set_keys(M + 'misc/misc.properties', {"anothermode.gambler_short": "Having claimed the Amulet of Yendor, the Gambler has become a _Master_ who holds the whole table. The Master starts with _lucky draws_ and earns _1 chip for every enemy_ defeated, but the odds are lower (5-star 0.5%) and a rare _6-star_ (0.1%) can appear. Having abandoned fate, the Master holds only a _broken deck_."})
print('ok')
