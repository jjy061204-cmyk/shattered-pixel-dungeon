# 동양풍 무기·합성(12-25) 문구 한/영.   python3 msgs.py
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from setprops import set_keys
M = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'messages') + '/'
W = 'items.weapon.melee.'
ko, en = {}, {}
def wep(key, name, desc, art, stats, abil, hint, typical=True):
    """name·desc·art(고유 효과 한 문장)·stats(앞에 붙는 특성, None이면 art만)·abil(이름, 설명 — {T}는 '일반적으로 ')·hint 모두 (한, 영)"""
    for d, i in ((ko, 0), (en, 1)):
        d[W + key + '.name'] = name[i]; d[W + key + '.desc'] = desc[i]; d[W + key + '.stats_desc'] = (stats[i] + '\n' if stats else '') + art[i]; d[W + key + '.art_desc'] = art[i]
        d[W + key + '.ability_name'] = abil[i][0]; t = ('일반적으로 ', 'typically ')[i]
        d[W + key + '.typical_ability_desc'] = abil[i][1].replace('{T}', t); d[W + key + '.ability_desc'] = abil[i][1].replace('{T}', ''); d[W + key + '.discover_hint'] = hint[i]
FOUND = ('다른 무기처럼 던전 곳곳에서 발견될 수 있습니다.', 'This weapon can be found throughout the dungeon, like any other.')
def lunge(k, e): return (('돌진', k + ' 지닌 결투자는 1칸 거리의 적에게 _돌진_할 수 있습니다. 돌진하면 적에게 이동함과 동시에 {T}_%1$d-%2$d_의 피해를 주며 반드시 명중합니다.'),
                         ('lunge', 'The Duelist can _lunge_ with ' + e + ' at an enemy 1 tile away. This moves toward the enemy, {T}deals _%1$d-%2$d damage_, and is guaranteed to hit.'))
def made(k, e): return ('연금술 솥에서 ' + k + '을 합성해 만들 수 있습니다.', 'This item can be synthesized in an alchemy pot from ' + e + '.')

wep('bamboosword', ('죽도', 'bamboo sword'),
    ('대나무 네 쪽을 가죽으로 묶은 수련용 검입니다. 날은 없지만, 몸에 익은 박자대로 내려치면 투구 위로도 머리가 울립니다.', 'A practice sword of four bamboo slats bound in leather. It has no edge, but a strike in proper rhythm rings a skull even through a helmet.'),
    ('_세 번째로 맞히는 공격마다_ 머리치기가 되어 50% 더 큰 피해를 줍니다.', '_Every third hit_ is a clean head strike that deals 50% more damage.'), None, lunge('죽도를', 'a bamboo sword'), FOUND)
wep('ironfan', ('철선', 'iron fan'),
    ('쇠로 살을 댄 접부채입니다. 접으면 짧은 쇠몽둥이, 펼치면 작은 방패가 되고, 크게 부치면 사람이 밀려날 만큼 거센 바람이 입니다.', 'A folding fan with ribs of iron. Folded it is a short club, opened it is a small shield, and a broad sweep raises wind enough to shove a man back.'),
    ('맞힌 적을 _25% 확률로_ 1칸 밀어냅니다.', 'Hits have a _25% chance_ to push the enemy back 1 tile.'),
    ('이 무기는 0-2의 피해를 막을 수 있습니다.', 'This weapon blocks 0-2 damage.'),
    (('돌개바람', '철선을 지닌 결투자는 _돌개바람_을 일으킬 수 있습니다. 맞닿은 모든 적에게 {T}_%1$d-%2$d_의 피해를 주고 3칸 밀쳐 내며, 반드시 명중합니다.'),
     ('whirlwind', 'The Duelist can raise a _whirlwind_ with an iron fan. This {T}deals _%1$d-%2$d damage_ to all adjacent enemies, knocks them back 3 tiles, and is guaranteed to hit.')), FOUND)
wep('hwando', ('환도', 'hwando'),
    ('허리에 차기 좋게 살짝 휜 외날 칼입니다. 칼집에서 뽑으며 그대로 베는 첫 칼이 가장 매섭습니다.', 'A slightly curved, single-edged sabre worn at the hip. The first cut, drawn straight from the sheath, is the keenest.'),
    ('3턴 동안 적을 베지 않으면 칼이 칼집으로 돌아가고, 다음 공격은 _발도_가 되어 50% 더 큰 피해를 줍니다.', 'After 3 turns without landing a hit the blade returns to its sheath, and the next hit is a _quick draw_ that deals 50% more damage.'), None, lunge('환도를', 'a hwando'), FOUND)
wep('windfirewheels', ('풍화륜', 'wind and fire wheels'),
    ('불꽃 모양 날이 돋은 쇠고리 한 쌍입니다. 안쪽 손잡이를 쥐고 몸을 돌리며 베면, 한쪽이 지나간 자리를 다른 쪽이 바람처럼 뒤따릅니다.', 'A pair of iron rings edged with flame-shaped blades, held by a grip inside each ring. As the wielder turns, one wheel follows the other like wind after fire.'),
    ('맞힐 때 _50% 확률로_ 다른 손의 륜이 뒤따라 베어 절반의 피해를 한 번 더 줍니다.', 'Hits have a _50% chance_ for the other wheel to follow through and deal half of the damage again.'), None,
    (('연속 타격', '풍화륜을 지닌 결투자는 _연속 타격_을 사용할 수 있습니다. 이 공격은 반드시 명중하며, 최근에 투척 공격이나 근접 공격이 명중한 횟수당 {T}_+%d_의 추가 피해를 줍니다. 5턴(적 처치 시 15턴) 동안 공격을 하지 않으면 연속 타격이 초기화됩니다.'),
     ('combo strike', 'The Duelist can perform a _combo strike_ with wind and fire wheels. This attack is guaranteed to hit and {T}deals _+%d damage_ per recent thrown or melee hit. The combo resets after 5 turns without an attack, or 15 if an enemy was killed.')), FOUND)
wep('chainsickle', ('사슬낫', 'chain sickle'),
    ('낫자루 끝에 추를 단 긴 사슬을 맨 무기입니다. 사슬로 옭아 끌어당긴 뒤 낫으로 끝을 냅니다.', 'A sickle with a long weighted chain fixed to its handle. The chain snares and drags, and the sickle finishes the work.'),
    ('맞힌 적에게 _30% 확률로_ 출혈을 일으킵니다.', 'Hits have a _30% chance_ to cause bleeding.'),
    ('이 무기는 떨어진 적을 공격할 수 있습니다.', 'This weapon has extra reach.'),
    (('낚아채기', '사슬낫을 지닌 결투자는 4칸 이내의 적을 _낚아챌_ 수 있습니다. 사슬로 적을 바로 앞까지 끌어당긴 뒤 {T}_%1$d-%2$d_의 피해와 출혈을 주며, 반드시 명중합니다. 움직일 수 없는 적은 그 자리에서 벱니다.'),
     ('snare', 'The Duelist can _snare_ an enemy within 4 tiles with a chain sickle. This drags the enemy next to her, {T}deals _%1$d-%2$d damage_, causes bleeding, and is guaranteed to hit. Immovable enemies are struck where they stand.')), FOUND)
wep('crescentblade', ('언월도', 'crescent blade'),
    ('긴 자루에 초승달처럼 휜 넓은 날을 단 무기입니다. 한 번 크게 돌리면 둘러싼 적이 함께 물러섭니다.', 'A broad blade curved like a crescent moon on a long shaft. One wide turn drives back everyone around the wielder.'),
    ('맞닿은 적을 벨 때 _그 옆의 두 칸까지_ 함께 베어 절반의 피해를 줍니다.', 'Cutting an adjacent enemy also cuts _the two tiles beside it_ for half damage.'), None,
    (('회전 베기', '언월도를 지닌 결투자는 _회전 베기_를 사용할 수 있습니다. 맞닿은 모든 적에게 {T}_%1$d-%2$d_의 피해를 주며, 반드시 명중합니다.'),
     ('spinning cut', 'The Duelist can perform a _spinning cut_ with a crescent blade. This {T}deals _%1$d-%2$d damage_ to all adjacent enemies and is guaranteed to hit.')), FOUND)
wep('horsecleaver', ('참마도', 'horse cleaver'),
    ('달려드는 말을 기수째 벤다는 거대한 외날 칼입니다. 아직 성한 적을 단칼에 꺾는 데 이만한 것이 없습니다.', 'An enormous single-edged sword said to cut down a charging horse, rider and all. Nothing breaks an unhurt enemy quite like it.'),
    ('_체력이 절반 이상 남은 적_에게 30% 더 큰 피해를 줍니다.', 'Deals 30% more damage to _enemies with at least half of their health_.'), None,
    (('일도양단', '참마도를 지닌 결투자는 _일도양단_을 사용할 수 있습니다. 적을 기습했다면 {T}_%1$d-%2$d_의 피해를 주고, 5턴 동안 멍해짐 상태로 만들어 정확성과 회피를 50%% 낮춥니다. 반드시 명중하지만, 기습이 아니라면 평소의 피해만 줍니다.'),
     ('cleaving blow', 'The Duelist can perform a _cleaving blow_ with a horse cleaver. This {T}deals _%1$d-%2$d damage_ if it surprises the enemy, and dazes them for 5 turns which reduces accuracy and evasion by 50%%. It always hits, but deals regular damage if it does not surprise the enemy.')), FOUND)
wep('skyhalberd', ('방천화극', 'sky halberd'),
    ('창끝 양옆에 초승달 날을 붙인 긴 무기입니다. 찌르고, 베고, 걸어 당기는 일을 한 자루로 해냅니다.', 'A long weapon with crescent blades on either side of its spearhead. A single shaft that thrusts, cuts and hooks.'),
    ('_떨어진 적_을 찌를 때 방어력의 절반을 무시합니다.', 'Thrusts at _enemies that are not adjacent_ ignore half of their armor.'),
    ('이 무기는 떨어진 적을 공격할 수 있습니다.', 'This weapon has extra reach.'),
    (('찌르기', '방천화극을 지닌 결투자는 공격 범위 안의 맞닿지 않은 적에게 _찌르기_를 사용할 수 있습니다. 이 공격은 {T}_%1$d-%2$d_의 피해를 주고, 적을 뒤로 밀쳐 내며, 반드시 명중합니다.'),
     ('spike', 'The Duelist can _spike_ an enemy that is in range but not adjacent with a sky halberd. This {T}deals _%1$d-%2$d damage_, knocks the enemy back, and is guaranteed to hit.')), FOUND)

# 조선 무기 (3~5티어)
wep('dangpa', ('당파', 'dangpa'),
    ('흔히 삼지창이라 부르는 조선 군영의 창입니다. 가운데 날로 찌르고, 양옆으로 벌어진 가지로는 상대의 무기를 걸어 비틀거나 말 탄 이를 끌어내립니다.', 'The three-pronged spear of the Joseon garrisons. The long center blade thrusts, while the tines on either side catch and wrench away weapons, or drag riders from the saddle.'),
    ('맞힐 때 _30% 확률로_ 가지로 적의 무기를 걸어 3턴 동안 약화시킵니다.', 'Hits have a _30% chance_ to catch the enemy\'s weapon between the tines, weakening it for 3 turns.'), None,
    (('걸어 누르기', '당파를 지닌 결투자는 적을 가지 사이에 _걸어 누를_ 수 있습니다. 이 공격은 {T}_%1$d-%2$d_의 피해를 주고, 적을 3턴 동안 속박하고 6턴 동안 약화시키며, 반드시 명중합니다.'),
     ('pin', 'The Duelist can _pin_ an enemy between the tines of a dangpa. This {T}deals _%1$d-%2$d damage_, roots the enemy for 3 turns, weakens it for 6 turns, and is guaranteed to hit.')), FOUND)
wep('pyeongon', ('편곤', 'pyeongon'),
    ('붉게 옻칠한 긴 자루 끝에 짧은 쇠몽둥이를 고리로 이은 무기입니다. 곡식을 떨던 도리깨를 닮았지만, 조선 기병은 칼보다 이것을 믿고 적진으로 달렸습니다.', 'A short iron-bound rod linked by a ring to a long shaft of red lacquer. It looks like a flail for threshing grain, yet the horsemen of Joseon trusted it over the sword when they charged.'),
    ('맞힐 때 _25% 확률로_ 짧은 몽둥이가 투구를 넘어 머리를 때려, 3턴 동안 멍해짐 상태로 만듭니다.', 'Hits have a _25% chance_ for the short rod to whip over the enemy\'s guard and strike its head, dazing it for 3 turns.'),
    ('이 무기는 적 방어력의 25%를 무시합니다.', 'This weapon ignores 25% of enemy armor.'),
    (('도리깨질', '편곤을 지닌 결투자는 _도리깨질_을 사용할 수 있습니다. 이 공격은 방어력을 완전히 무시하고 {T}_%1$d-%2$d_의 피해를 주며, 적을 5턴 동안 멍해짐 상태로 만들어 정확성과 회피를 50%% 낮춥니다. 반드시 명중합니다.'),
     ('thresh', 'The Duelist can _thresh_ an enemy with a pyeongon. This ignores armor completely, {T}deals _%1$d-%2$d damage_, dazes the enemy for 5 turns which reduces accuracy and evasion by 50%%, and is guaranteed to hit.')), FOUND)
wep('fourtigersword', ('사인검', 'four tiger sword'),
    ('범의 해, 범의 달, 범의 날, 범의 시가 겹치는 때에만 벼릴 수 있다는 조선 왕실의 검입니다. 검신에 금으로 새긴 별자리가 박혀 있어, 삿된 것은 그 빛을 똑바로 보지 못한다고 합니다.', 'A sword of the Joseon royal house, forged only when the year, month, day and hour of the tiger fall together. Constellations are inlaid in gold along its blade, and it is said that no evil thing can look straight at their light.'),
    ('_네 번째로 맞히는 공격마다_ 네 범의 기운이 깨어나 50% 더 큰 피해를 주고, 사용자의 해로운 효과 하나를 없앱니다. _언데드와 악마_에게는 피해가 두 배가 됩니다.', '_Every fourth hit_ wakes the spirit of the four tigers, dealing 50% more damage and removing one harmful effect from the wielder. Against _undead and demons_ the damage is doubled instead.'), None,
    (('범의 일격', '사인검을 지닌 결투자는 네 범의 기운을 한꺼번에 깨워 _범의 일격_을 날릴 수 있습니다. 이 공격은 {T}_%1$d-%2$d_의 피해를 주고 반드시 명중하며, 곧바로 _네 번째 공격_으로 칩니다.'),
     ('tiger strike', 'The Duelist can wake all four tigers at once for a _tiger strike_ with a four tiger sword. This attack {T}deals _%1$d-%2$d damage_, is guaranteed to hit, and always counts as the _fourth hit_.')), FOUND)

wep('ancientrunesword', ('고대 룬 대검', 'ancient rune greatsword'),
    ('룬 검에 골렘의 심장을 박아 넣자, 잠들어 있던 고대의 룬이 날을 따라 하나씩 깨어났습니다. 심장은 이제 칼자루 위에서 천천히 고동칩니다.', 'When the golem heart was set into the runic blade, ancient runes woke one by one along its edge. The heart now beats slowly above the grip.'),
    ('_네 번째로 맞히는 공격마다_ 룬 파동이 터져 50%% 더 큰 피해를 주고, 대상과 맞닿은 적에게도 그 절반의 피해를 주며, 사용자에게 _%d의 보호막_을 줍니다.', '_Every fourth hit_ releases a rune wave that deals 50%% more damage, half of that to enemies next to the target, and grants the wielder _%d shielding_.'),
    ('이 무기는 강화의 효율이 더 높습니다.', 'This weapon benefits more from upgrades.'),
    (('룬 베기', '고대 룬 대검을 가진 결투자는 _룬 베기_를 사용할 수 있습니다. 이 공격은 반드시 명중하며 무기에 부여된 마법의 성능을 {T}_+%d%%_만큼 증가시킵니다.'),
     ('runic slash', 'The Duelist can perform a _runic slash_ with an ancient rune greatsword. This attack is guaranteed to hit and {T}boosts the power of the weapon\'s enchantment by _+%d%%_.')), made('룬 검과 골렘의 심장', 'a runic blade and a golem heart'))
wep('hauntedkatana', ('귀신들린 장도', 'haunted longblade'),
    ('저주받은 쇳조각을 녹여 벼린 긴 칼입니다. 칼을 휘두르면 한 박자 늦게, 보이지 않는 누군가가 같은 자리를 다시 벱니다.', 'A long blade reforged with cursed metal. When it is swung, someone unseen cuts the same place again, a moment too late.'),
    ('맞힐 때 _25% 확률로_ 칼에 깃든 귀신이 따라 베어, 방어력을 무시하는 절반의 피해를 주고 5턴 동안 주술을 겁니다.', 'Hits have a _25% chance_ for the spirit within to cut again, dealing half damage that ignores armor and hexing the enemy for 5 turns.'),
    ('이 무기는 0-5의 피해를 막을 수 있습니다.', 'This weapon blocks 0-5 damage.'), lunge('귀신들린 장도를', 'a haunted longblade'), made('도와 저주받은 쇳조각', 'a katana and a shard of cursed metal'))
wep('dragonslayer', ('용살검', 'dragon slayer'),
    ('고룡의 뿔을 갈아 날에 먹인 검입니다. 용을 벨 수 있는 것은 용의 것뿐이라는 옛말이 맞았습니다.', 'A sword with the horn of the great dragon worked into its edge. The old saying was right: only what belongs to a dragon can cut one.'),
    ('_보스와 강화 개체_에게 20%, _용_에게 40% 더 큰 피해를 주며, 적 방어력의 15%를 무시합니다.', 'Deals 20% more damage to _bosses and champions_ and 40% more to _dragons_, and ignores 15% of enemy armor.'), None,
    (('가르기', '용살검을 가진 결투자는 _가르기_를 사용할 수 있습니다. 이 공격은 {T}_%1$d-%2$d_의 피해를 입히며 반드시 명중합니다. 가르기로 적을 처치할 경우 턴을 소모하지 않고, 다음 5턴 이내에 충전량 소모 없이 가르기를 한 번 더 사용할 수 있게 됩니다.'),
     ('cleave', 'The Duelist can _cleave_ with a dragon slayer. This attack {T}deals _%1$d-%2$d damage_ and is guaranteed to hit. If cleave kills an enemy it takes no time, and can be used again for free within 5 turns.')), made('장검과 용의 뿔', 'a longsword and a dragon horn'))
wep('greatdragonblade', ('고룡대도', 'great dragon blade'),
    ('특대검을 고룡의 뿔로 다시 벼린 거대한 칼입니다. 칼등에는 용의 비늘이 돋고, 날은 식을 줄 모르고 달아올라 있습니다.', 'A greatsword reforged with the horn of the great dragon. Scales have grown along its spine, and its edge glows and never cools.'),
    ('맞닿은 적을 벨 때 _그 옆의 두 칸까지_ 휩쓸어 절반의 피해를 주고, _세 번째로 맞히는 공격마다_ 벤 적 모두를 용의 불길로 태웁니다.', 'Cutting an adjacent enemy also sweeps _the two tiles beside it_ for half damage, and _every third hit_ sets everyone struck ablaze.'), None,
    (('가르기', '고룡대도를 가진 결투자는 _가르기_를 사용할 수 있습니다. 이 공격은 {T}_%1$d-%2$d_의 피해를 입히며 반드시 명중합니다. 가르기로 적을 처치할 경우 턴을 소모하지 않고, 다음 5턴 이내에 충전량 소모 없이 가르기를 한 번 더 사용할 수 있게 됩니다.'),
     ('cleave', 'The Duelist can _cleave_ with a great dragon blade. This attack {T}deals _%1$d-%2$d damage_ and is guaranteed to hit. If cleave kills an enemy it takes no time, and can be used again for free within 5 turns.')), made('특대검과 용의 뿔', 'a greatsword and a dragon horn'))
for d in (ko, en):
    for k in ('ancientrunesword', 'hauntedkatana', 'dragonslayer', 'greatdragonblade'): d.pop(W + k + '.art_desc')      # 점토 모양으로는 빚을 수 없음

D = 'items.wands.dragonbreathstaff.'
ko.update({D + 'name': '용 숨결의 지팡이', D + 'staff_name': '용 숨결의 지팡이',
    D + 'desc': '화염 폭발의 마법 막대에 고룡의 뿔을 둘러 깎은 지팡이입니다. 벌린 용의 턱 사이에서 꺼지지 않는 불씨가 숨 쉬듯 밝아졌다 어두워집니다.',
    D + 'stats_desc': '화염 폭발보다 _더 멀리, 더 넓게, 더 뜨겁게_ 용의 숨결을 뿜습니다. 다음 공격은 _충전량을 %1$d_ 소모하고 _%2$d-%3$d 피해_를 입힙니다. 충전량을 더 소모할수록 효과가 강력해집니다.',
    D + 'bmage_desc': '_전투 마법사_가 적을 용 숨결의 지팡이로 공격하면, 공격한 적 주변에 있는 모든 불을 소모하고 적들에게 피해를 주는 폭발을 발생시킬 확률이 있습니다! 이 확률은 공격한 적의 근처에 있는 불의 양에 따라 증가합니다.',
    D + 'eleblast_desc': '용 숨결의 지팡이의 원소 폭발은 100%의 피해를 입히고 문을 열며, 적과 지형에 불을 붙입니다.', D + 'discover_hint': made('화염 폭발의 마법 막대와 용의 뿔', '')[0]})
en.update({D + 'name': 'staff of dragon breath', D + 'staff_name': 'staff of dragon breath',
    D + 'desc': 'A wand of fireblast wrapped and carved in the horn of the great dragon. An ember that never dies brightens and dims between the open jaws, as if breathing.',
    D + 'stats_desc': 'This staff breathes dragonfire _farther, wider and hotter_ than a wand of fireblast. Its next attack will consume _%1$d charges_ and deal _%2$d-%3$d damage._ The more charges it uses, the larger and stronger the effect.',
    D + 'bmage_desc': 'When _the Battlemage_ strikes an enemy with a staff of dragon breath, there is a chance for it to produce an explosion that damages enemies and consumes all nearby fire! This chance increases the more fire is adjacent to the enemy.',
    D + 'eleblast_desc': 'An elemental blast with a staff of dragon breath deals 100% damage, bursts open doors, and sets enemies and terrain on fire.', D + 'discover_hint': made('', 'a wand of fireblast and a dragon horn')[1]})
Q = 'items.quest.'
ko.update({Q + 'dragonhorn.name': '용의 뿔',
    Q + 'dragonhorn.desc': '쓰러진 붉은 고룡의 머리에서 부러져 나온 뿔입니다. 손에 쥐면 아직도 화로 곁에 선 것처럼 뜨겁습니다.\n\n연금술 솥에서 _장검_, _특대검_, _화염 폭발의 마법 막대_ 가운데 하나와 합성해 새로운 장비를 만들 수 있습니다. 뿔은 하나뿐이니 신중하게 고르십시오.',
    Q + 'dragonhorn.discover_hint': '25층의 붉은 고룡이 떨어트립니다.', Q + 'golemheart.discover_hint': '이 아이템은 특정한 적이 떨어트립니다.',
    Q + 'golemheart.synth': '_룬 검_과 함께 연금술 솥에 넣어 하나의 무기로 합성할 수도 있다. 심장에 남은 횟수는 상관없다.',
    Q + 'metalshard.synth': '_도_와 함께 연금술 솥에 넣어 하나의 무기로 합성할 수도 있습니다.'})
en.update({Q + 'dragonhorn.name': 'dragon horn',
    Q + 'dragonhorn.desc': 'A horn broken from the head of the fallen red dragon. Holding it still feels like standing beside a furnace.\n\nIt can be synthesized in an alchemy pot with a _longsword_, a _greatsword_ or a _wand of fireblast_ to make a new piece of equipment. There is only one horn, so choose carefully.',
    Q + 'dragonhorn.discover_hint': 'This item is dropped by the red dragon on floor 25.', Q + 'golemheart.discover_hint': 'This item is dropped by a particular enemy.',
    Q + 'golemheart.synth': 'It can also be placed in an alchemy pot with a _runic blade_ and synthesized into a single weapon, no matter how many uses it has left.',
    Q + 'metalshard.synth': 'It can also be placed in an alchemy pot with a _katana_ and synthesized into a single weapon.'})
if __name__ == '__main__':
    set_keys(M + 'items/items_ko.properties', ko); set_keys(M + 'items/items.properties', en)
    set_keys(M + 'scenes/scenes_ko.properties', {'scenes.alchemyscene.gold': '금화 %1$d\n(보유 %2$d)'}); set_keys(M + 'scenes/scenes.properties', {'scenes.alchemyscene.gold': '%1$d gold\n(have %2$d)'})
    G = 'journal.document.alchemy_guide.synthesis.'     # 본문은 ../relics/msgs.py
    set_keys(M + 'journal/journal_ko.properties', {G + 'title': '합성'})
    set_keys(M + 'journal/journal.properties', {G + 'title': 'Synthesis'})
    print(len(ko), len(en), set(ko) ^ set(en))
