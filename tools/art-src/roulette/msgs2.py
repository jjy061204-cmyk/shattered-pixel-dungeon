# 운명의 룰렛 개편 문구 (12-20 밤): 금화·행운 버프·혼돈·연금술 에너지·속임수·칩·기적·잭팟 — 한/영
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools'))
from setprops import set_keys

M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/actors/'
R = 'actors.buffs.roulettespins.'
T = 'actors.hero.talent.'
F = 'actors.hero.abilities.gambler.fateroulette.'

ko = {
    R + 's_gold': '금화', R + 's_boon': '행운 버프', R + 's_chaos': '혼돈', R + 's_energy': '연금술 에너지',
    R + 's_trick': '속임수', R + 's_chips': '칩', R + 's_miracle': '기적', R + 's_jackpot': '잭팟',
    R + 'e_gold': '금화를 얻음', R + 'e_boon': '일곱 버프 가운데 하나를 20턴', R + 'e_chaos': '저주받은 마법 막대 같은 무작위 효과(이로운 쪽만)',
    R + 'e_energy': '연금술 에너지를 얻음', R + 'e_trick': '카지노 속임수 하나', R + 'e_chips': '행운 칩 또는 플래티넘 칩',
    R + 'e_miracle': '마법 막대의 드문 효과', R + 'e_jackpot': '금화·에너지·칩·버프·무작위 효과를 한꺼번에',
    R + 'jackpot': '잭팟! 모든 칸의 보상이 한꺼번에 쏟아집니다!',
    R + 'encore': '판이 한 번 더 덜컹! 효과가 한 번 더 터집니다!',
    R + 'r_gold': '금화 %d', R + 'r_energy': '연금술 에너지 %d',
    R + 'r_platinum': '플래티넘 칩 %d개', R + 'r_platinum_status': '칩 +%d', R + 'r_lucky': '행운 칩 %d개',
    R + 'r_nochips': '아직 칩이 없어 금화 %d로 받습니다',
    # 혼돈·기적: 저주받은 마법 막대 효과 이름 (창을 닫으면 터짐)
    R + 'w_burnandfreeze': '불과 얼음', R + 'w_spawnregrowth': '새싹 폭발', R + 'w_randomteleport': '공간 비틀기',
    R + 'w_randomgas': '독안개', R + 'w_randomareaeffect': '마력 파동', R + 'w_bubbles': '비눗방울',
    R + 'w_selfooze': '산성 점액', R + 'w_randomplant': '식물 피우기', R + 'w_healthtransfer': '생명 빼앗기',
    R + 'w_explosion': '마법 폭탄', R + 'w_lightningbolt': '연쇄 번개', R + 'w_geyser': '물기둥',
    R + 'w_summonsheep': '양 떼 소환', R + 'w_levitate': '공중 부양', R + 'w_alarm': '결투장',
    R + 'w_sheeppolymorph': '양으로 바꾸기', R + 'w_curseequipment': '저주의 낙인', R + 'w_interfloorteleport': '순간이동',
    R + 'w_summonmonsters': '거울 분신', R + 'w_fireball': '화염구', R + 'w_coneofcolors': '무지갯빛 부채꼴',
    R + 'w_massinvuln': '모두에게 무적', R + 'w_petrify': '석화', R + 'w_forestfire': '숲의 축복',
    R + 'w_spawngoldenmimic': '황금 미믹 친구', R + 'w_supernova': '초신성', R + 'w_sinkhole': '싱크홀',
    R + 'w_gravitychaos': '중력 혼돈',
    # 속임수 (창을 닫으면 터짐)
    R + 't_coin_rain': '동전 비 — 보이는 적 모두에게 금화가 쏟아짐',
    R + 't_card_storm': '카드 폭풍 — 3칸 안 적을 카드 칼날로 베고 출혈',
    R + 't_house_rule': '하우스 룰 — 보이는 적이 6턴 동안 공격하지 못함',
    R + 't_gild': '황금 석화 — 가장 가까운 적을 6턴 동안 굳힘',
    R + 't_dice_hex': '주사위 저주 — 적마다 나쁜 상태 하나',
    R + 't_shuffle': '카드 섞기 — 보이는 적을 층 어딘가로 흩어 버림',
    R + 't_fireworks': '잭팟 폭죽 — 가장 가까운 적 둘레에서 폭죽이 터짐',
    R + 'tf_coin_rain': '하늘에서 금화가 쏟아져 적들을 때립니다!',
    R + 'tf_card_storm': '카드가 칼날처럼 휘몰아칩니다!',
    R + 'tf_house_rule': '하우스 룰: 딜러에게 손대지 마세요.',
    R + 'tf_gild': '적이 금빛으로 굳어 버립니다!',
    R + 'tf_dice_hex': '보이지 않는 주사위가 적들의 운명을 굴립니다.',
    R + 'tf_shuffle': '판이 뒤섞이듯 적들이 흩어집니다!',
    R + 'tf_fireworks': '펑! 잭팟 폭죽이 터집니다!',
    R + 't_empty': '보이는 적이 없어 동전만 쏟아집니다.',
    T + 'double_down.desc': '_+1:_ 운명의 룰렛 보상(금화·연금술 에너지·칩·버프 지속 시간·보호막·속임수의 피해와 지속)이 _25%_ 늘어납니다.\n\n_+2:_ _50%_.\n\n_+3:_ _75%_.\n\n_+4:_ _100%_.',
    T + 'let_it_ride.desc': '_+1:_ 운명의 룰렛의 혼돈·속임수·기적 효과가 _10%_ 확률로 한 번 더 터지고, 룰렛 버프가 걸린 동안 적을 쓰러뜨릴 때마다 걸린 룰렛 버프가 모두 _1턴_ 늘어납니다.\n\n_+2:_ _20%_, _2턴_.\n\n_+3:_ _30%_, _3턴_.\n\n_+4:_ _40%_, _4턴_.',
    F + 'short_desc': '도박사는 _운명의 룰렛_을 돌려 금화·연금술 에너지·칩을 얻거나 _예측할 수 없는 효과_를 터뜨립니다',
    F + 'desc': '도박사가 커다란 룰렛판을 돌립니다. 판이 멈춘 칸에 따라:\n\n_금화_ 금화 (25 + 층마다 12) · _연금술 에너지_ 에너지 (3 + 층/3) · _칩_ 하이 롤러는 플래티넘 칩 (3 + 층/4), 뽑기를 가진 도박사는 행운 칩 (1 + 층/10), 그 밖에는 금화 · _행운 버프_ 맹공·질풍·철벽·정조준·그림자 걸음·급소·흡혈 가운데 하나를 20턴\n\n_혼돈_ 저주받은 마법 막대처럼 무작위 효과가 터지되, 영웅에게 이로운 쪽만(가장 가까운 보이는 적을 향함) · _기적_ 마법 막대의 드문 효과(화염구·무지갯빛 부채꼴·석화·양으로 바꾸기·초신성 등) · _속임수_ 카지노 속임수 하나(동전 비·카드 폭풍·하우스 룰·황금 석화·주사위 저주·카드 섞기·잭팟 폭죽)\n\n혼돈·기적·속임수는 룰렛 창을 닫는 순간 터집니다. 좁은 금빛 _잭팟_ 칸(5%)에 멈추면 금화·에너지·칩(1.5배)과 버프, 무작위 효과 하나를 한꺼번에 받습니다.',
}
en = {
    R + 's_gold': 'Gold', R + 's_boon': 'Lucky Boon', R + 's_chaos': 'Chaos', R + 's_energy': 'Alchemy Energy',
    R + 's_trick': 'Trick', R + 's_chips': 'Chips', R + 's_miracle': 'Miracle', R + 's_jackpot': 'Jackpot',
    R + 'e_gold': 'gain gold', R + 'e_boon': 'one of seven buffs for 20 turns', R + 'e_chaos': 'a random cursed-wand effect (beneficial side only)',
    R + 'e_energy': 'gain alchemy energy', R + 'e_trick': 'one casino trick', R + 'e_chips': 'lucky chips or platinum chips',
    R + 'e_miracle': 'a rare wand effect', R + 'e_jackpot': 'gold, energy, chips, a buff and a random effect at once',
    R + 'jackpot': 'Jackpot! Every reward on the wheel pours out at once!',
    R + 'encore': 'The wheel jolts again! The effect fires once more!',
    R + 'r_gold': '%d gold', R + 'r_energy': '%d alchemy energy',
    R + 'r_platinum': '%d platinum chips', R + 'r_platinum_status': '+%d chips', R + 'r_lucky': '%d lucky chips',
    R + 'r_nochips': 'No chips yet, so you get %d gold instead',
    R + 'w_burnandfreeze': 'Fire and Ice', R + 'w_spawnregrowth': 'Sprout Burst', R + 'w_randomteleport': 'Space Twist',
    R + 'w_randomgas': 'Foul Mist', R + 'w_randomareaeffect': 'Mana Wave', R + 'w_bubbles': 'Bubbles',
    R + 'w_selfooze': 'Caustic Ooze', R + 'w_randomplant': 'Bloom', R + 'w_healthtransfer': 'Life Steal',
    R + 'w_explosion': 'Magic Bomb', R + 'w_lightningbolt': 'Chain Lightning', R + 'w_geyser': 'Geyser',
    R + 'w_summonsheep': 'Sheep Swarm', R + 'w_levitate': 'Levitation', R + 'w_alarm': 'Arena',
    R + 'w_sheeppolymorph': 'Sheepify', R + 'w_curseequipment': 'Hex Brand', R + 'w_interfloorteleport': 'Teleport',
    R + 'w_summonmonsters': 'Mirror Images', R + 'w_fireball': 'Fireball', R + 'w_coneofcolors': 'Prismatic Cone',
    R + 'w_massinvuln': 'Invulnerability for All', R + 'w_petrify': 'Petrify', R + 'w_forestfire': 'Forest Blessing',
    R + 'w_spawngoldenmimic': 'Golden Mimic Friend', R + 'w_supernova': 'Supernova', R + 'w_sinkhole': 'Sinkhole',
    R + 'w_gravitychaos': 'Gravity Chaos',
    R + 't_coin_rain': 'Coin Rain - gold pours on every visible foe',
    R + 't_card_storm': 'Card Storm - card blades cut and bleed foes within 3 tiles',
    R + 't_house_rule': 'House Rule - visible foes can\'t attack for 6 turns',
    R + 't_gild': 'Golden Stasis - freezes the nearest foe for 6 turns',
    R + 't_dice_hex': 'Dice Hex - one bad status for each foe',
    R + 't_shuffle': 'Shuffle - scatters visible foes across the floor',
    R + 't_fireworks': 'Jackpot Fireworks - fireworks burst around the nearest foe',
    R + 'tf_coin_rain': 'Gold rains from above and pelts your foes!',
    R + 'tf_card_storm': 'Cards whirl like blades!',
    R + 'tf_house_rule': 'House rule: hands off the dealer.',
    R + 'tf_gild': 'Your foe freezes into gold!',
    R + 'tf_dice_hex': 'Invisible dice roll your foes\' fates.',
    R + 'tf_shuffle': 'Your foes scatter like a shuffled deck!',
    R + 'tf_fireworks': 'Bang! Jackpot fireworks!',
    R + 't_empty': 'No foes in sight, so only coins pour out.',
    T + 'double_down.desc': '_+1:_ Fate Roulette rewards (gold, alchemy energy, chips, buff duration, shields, and trick damage and duration) are increased by _25%_.\n\n_+2:_ _50%_.\n\n_+3:_ _75%_.\n\n_+4:_ _100%_.',
    T + 'let_it_ride.desc': '_+1:_ Fate Roulette\'s chaos, trick and miracle effects have a _10%_ chance to fire again, and while roulette buffs are active, each kill extends them all by _1 turn_.\n\n_+2:_ _20%_, _2 turns_.\n\n_+3:_ _30%_, _3 turns_.\n\n_+4:_ _40%_, _4 turns_.',
    F + 'short_desc': 'The Gambler spins the _Fate Roulette_ to win gold, alchemy energy and chips, or to unleash _unpredictable effects_',
    F + 'desc': 'The Gambler spins a huge roulette wheel. Depending on where it stops:\n\n_Gold_ gold (25 + 12 per floor) · _Alchemy Energy_ energy (3 + floor/3) · _Chips_ platinum chips for the High Roller (3 + floor/4), lucky chips for gamblers with the gacha (1 + floor/10), gold otherwise · _Lucky Boon_ one of Power, Swift, Guard, Focus, Shadowstep, Crit or Leech for 20 turns\n\n_Chaos_ a random effect like a cursed wand, but only the side that helps you (aimed at the nearest visible foe) · _Miracle_ a rare wand effect (fireball, prismatic cone, petrify, sheepify, supernova and more) · _Trick_ one casino trick (coin rain, card storm, house rule, golden stasis, dice hex, shuffle, jackpot fireworks)\n\nChaos, miracle and trick effects fire the moment you close the roulette window. Landing on the narrow golden _Jackpot_ (5%) grants gold, energy and chips (x1.5), a buff and a random effect all at once.',
}

if __name__ == '__main__':
    assert set(ko) == set(en)
    set_keys(M + 'actors_ko.properties', ko)
    set_keys(M + 'actors.properties', en)
    print('ok')
