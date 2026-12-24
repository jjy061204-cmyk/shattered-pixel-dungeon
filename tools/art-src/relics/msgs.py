# 요그제바 전리품·새 합성(12-25) 문구 한/영.   python3 msgs.py
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from setprops import set_keys
M = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'messages') + '/'
def load(p): return dict(l.rstrip('\n').split('=', 1) for l in open(M + p, encoding='utf-8') if '=' in l and not l.startswith('#'))
KO, EN = load('items/items_ko.properties'), load('items/items.properties')
ko, en = {}, {}
def both(k, a, b): ko[k] = a; en[k] = b
def made(k, e): return ('연금술 솥에서 ' + k + '을 합성해 만들 수 있습니다.', 'This item can be synthesized in an alchemy pot from ' + e + '.')

# ── 전리품 ──
Q = 'items.quest.'
both(Q + 'lightdarkshard.name', '빛과 어둠의 파편', 'shard of light and dark')
both(Q + 'lightdarkshard.desc', '요그제바의 눈부신 주먹과 어두운 주먹이 함께 부서지며 한 덩어리로 굳은 파편입니다. 반쪽은 똑바로 볼 수 없을 만큼 밝고, 반쪽은 빛을 삼켜 버릴 만큼 검습니다.\n\n연금술 솥에서 _굴절광의 마법 막대_, _붕괴의 마법 막대_, 또는 _그 두 막대 모두_와 합성해 새로운 마법 막대를 만들 수 있습니다.',
     'The bright fist and the dark fist of Yog-Dzewa shattered together and hardened into one shard. One half is too bright to look at, and the other is black enough to swallow light.\n\nIt can be synthesized in an alchemy pot with a _wand of prismatic light_, a _wand of disintegration_, or _both of them at once_ to make a new wand.')
both(Q + 'earthcore.name', '대지의 핵', 'earth core')
both(Q + 'earthcore.desc', '요그제바가 땅속 깊은 곳에서 품고 있던 대지의 심장입니다. 갈라진 바위 사이로 녹은 빛이 맥박처럼 밝아졌다 어두워집니다.\n\n연금술 솥에서 _대지의 마법 막대_나 _재성장의 마법 막대_와 합성해 새로운 마법 막대를 만들 수 있습니다.',
     'The heart of the earth, held by Yog-Dzewa in the deepest dark. Molten light brightens and dims like a pulse between its cracked rocks.\n\nIt can be synthesized in an alchemy pot with a _wand of living earth_ or a _wand of regrowth_ to make a new wand.')
both(Q + 'abyssroot.name', '깊은 암흑의 뿌리', 'root of the deep dark')
both(Q + 'abyssroot.desc', '요그제바의 몸을 이 세계에 붙들어 매던 뿌리입니다. 잘려 나간 뒤에도 무언가를 움켜쥐려는 듯 천천히 뒤틀립니다.\n\n연금술 솥에서 _4티어 장비_와 합성해 5티어 _침식된 장비_로 만들거나, _타락의 마법 막대_와 합성해 새로운 마법 막대를 만들 수 있습니다.',
     'One of the roots that bound the body of Yog-Dzewa to this world. Even cut away it twists slowly, as if trying to grasp something.\n\nIt can be synthesized in an alchemy pot with any _tier-4 equipment_ to make a tier-5 piece of _eroded equipment_, or with a _wand of corruption_ to make a new wand.')
both(Q + 'abyssroot.discover_hint', '25층의 요그제바가 반드시 떨어트립니다.', 'This item is always dropped by Yog-Dzewa on floor 25.')
for k in ('lightdarkshard', 'earthcore'): both(Q + k + '.discover_hint', '25층의 요그제바가 떨어트릴 수 있습니다.', 'This item can be dropped by Yog-Dzewa on floor 25.')

# ── 침식된 장비 ── (능력 설명은 바탕 무기의 글에서 이름만 바꿈)
W = 'items.weapon.melee.'
DESC = dict(
    longsword=('날 한가운데의 홈을 따라 검은 뿌리가 파고들어, 붉은 맥이 자루에서 칼끝까지 뜁니다.', 'Black root has burrowed along the groove of this blade, and a red vein beats from grip to point.'),
    battleaxe=('도끼날이 뿌리에 삼켜져 검게 물들었습니다. 내려칠 때마다 날 속의 붉은 맥이 벌어집니다.', 'Root has swallowed the axe head and stained it black. The red veins inside it gape with every blow.'),
    flail=('가시 돋은 추가 뿌리에 얽혀 살아 있는 심장처럼 고동칩니다.', 'The spiked head is tangled in root, and beats like a living heart.'),
    runicblade=('룬이 있던 자리마다 뿌리가 박혀, 푸르던 글자가 핏빛으로 타오릅니다.', 'Root has settled wherever there was a rune, and letters that were once blue now burn the color of blood.'),
    assassinsblade=('흑요석 물결마다 붉은 맥이 스며든 칼입니다. 어둠 속에서는 날보다 맥이 먼저 보입니다.', 'Red veins have seeped into every ripple of this obsidian blade. In the dark, the veins are seen before the edge.'),
    crossbow=('시위가 팽팽하게 당겨진 핏줄로 바뀌었습니다. 쏜 다트마다 어둠이 묻어 나갑니다.', 'The string has become a taut vein. A trace of the dark clings to every dart it looses.'),
    katana=('가느다란 뿌리가 칼등을 타고 올라 날끝에서 붉게 맺혔습니다.', 'A slender root climbs the spine of this blade and gathers, red, at its point.'),
    crescentblade=('초승달 날의 안쪽이 뿌리에 파먹혀 붉게 드러났습니다. 크게 휘두르면 어둠이 자락처럼 따라옵니다.', 'Root has eaten into the inside of the crescent and left it red and bare. A wide swing drags darkness behind it like a hem.'),
    pyeongon=('고리가 있던 자리를 뿌리가 대신 잇고 있습니다. 휘두르지 않아도 짧은 몽둥이가 저 혼자 까딱거립니다.', 'Root has taken the place of the ring that joined the two rods. The short one twitches by itself, even when no one swings it.'))
for k, (a, b) in DESC.items():
    n, m = KO[W + k + '.name'], EN[W + k + '.name']; key = W + 'eroded' + k + '.'
    both(key + 'name', '침식된 ' + n, 'eroded ' + m); both(key + 'desc', a, b)
    for t in ('typical_ability_desc', 'ability_desc'):
        x, y = KO[W + k + '.' + t].replace('\\n', '\n'), EN[W + k + '.' + t].replace('\\n', '\n'); assert x.startswith(n), x
        ko[key + t] = '침식된 ' + x; en[key + t] = re.sub(r"\b(?:an?|her) (?=" + re.escape(m) + ')', lambda q: 'her eroded ' if q[0].startswith('her') else 'an eroded ', y, count=1); assert 'eroded' in en[key + t], y
    art = 'an ' if m[0] in 'aeiou' else 'a '; j = {'도': '도와', '철퇴': '철퇴와', '쇠뇌': '쇠뇌와', '전투 도끼': '전투 도끼와', '언월도': '언월도와'}.get(n, n + '과')
    both(key + 'discover_hint', *made(j + ' 깊은 암흑의 뿌리', art + m + ' and a root of the deep dark')); ko[key + 'discover_hint'] = ko[key + 'discover_hint'].replace('뿌리을', '뿌리를')
R = 'items.armor.erodedscalearmor.'
both(R + 'name', '침식된 미늘 갑옷', 'eroded scale armor')
both(R + 'desc', '미늘마다 검은 뿌리가 엮여 들어가 갑옷 전체가 한 덩어리로 굳었습니다. 가슴 한가운데의 붉은 맥은 때린 이를 향해 뿌리를 뻗습니다.', 'Black root has woven through every scale and set the whole suit into a single mass. The red vein at its breast reaches out for whoever strikes it.')
both(R + 'discover_hint', *made('미늘 갑옷과 깊은 암흑의 뿌리', 'scale armor and a root of the deep dark')); ko[R + 'discover_hint'] = ko[R + 'discover_hint'].replace('뿌리을', '뿌리를')

# ── 마법 막대 여섯 ──
def wand(key, name, staff, desc, stats, bmage, blast, hint):
    k = 'items.wands.wandof' + key + '.'
    for f, v in (('name', name), ('staff_name', staff), ('desc', desc), ('stats_desc', stats), ('bmage_desc', bmage), ('eleblast_desc', blast), ('discover_hint', hint)): both(k + f, *v)
def hint(k, e): a, b = made(k, e); return a.replace('편을', '편을').replace('핵을', '핵을').replace('뿌리을', '뿌리를'), b
wand('prism', ('프리즘의 마법 막대', 'wand of prisms'), ('프리즘의 지팡이', 'staff of prisms'),
    ('맑은 막대가 비틀리며 유리꽃처럼 벌어졌습니다. 두 꽃잎 사이에 떠 있는 결정을 지난 빛은 하나로 나오는 법이 없습니다.', 'This clear wand has twisted and opened like a flower of glass. No light that passes the crystal floating between its petals comes out as one.'),
    ('이 막대는 _%1$d-%2$d의 피해_와 실명을 주고, 던전의 어둠을 밝히며 숨겨진 지역과 함정을 드러내는 광선을 발사합니다. 적에게 맞은 빛은 _둘 이상으로 갈라져_ 5칸 안의 다른 적들에게 절반의 피해와 같은 효과를 줍니다. 악마와 언데드는 추가 피해를 입습니다.',
     'This wand shoots a ray that deals _%1$d-%2$d damage_, can blind, and lights up the dungeon, revealing hidden areas and traps. Light that strikes an enemy _splits into two or more rays_, hitting other enemies within 5 tiles for half damage and the same effects. Demonic and undead foes take bonus damage.'),
    ('_전투 마법사_가 프리즘의 지팡이로 적을 공격하면, 대상에게 지팡이 강화 수치에 비례한 양의 불구 효과를 부여합니다.', 'When _the Battlemage_ strikes an enemy with a staff of prisms, they will be crippled for a duration that scales with staff level.'),
    ('프리즘의 지팡이의 원소 폭발은 67%의 피해를 입히며, 폭발 범위 내의 모든 지형을 밝히고, 적들을 5턴간 실명시킵니다.', 'An elemental blast with a staff of prisms deals 67% damage, reveals all terrain in the blast, and blinds enemies for 5 turns.'),
    hint('굴절광의 마법 막대와 빛과 어둠의 파편', 'a wand of prismatic light and a shard of light and dark'))
wand('destruction', ('파괴의 마법 막대', 'wand of destruction'), ('파괴의 지팡이', 'staff of destruction'),
    ('흑요석 막대가 갈고리처럼 크게 휘어, 그 끝이 제 힘을 이기지 못하고 부스러지고 있습니다. 힘을 놓아주는 순간, 앞에 있던 것은 남지 않습니다.', 'This obsidian wand has bent into a great crook, and its tip is crumbling under its own power. Once it lets go, nothing in front of it remains.'),
    ('이 막대는 모든 장애물을 관통하는 굵은 광선을 발사해 _%1$d-%2$d의 피해_를 입히며, 적과 지형을 관통할수록 더 강력해집니다. _광선 바로 옆 칸의 적_도 절반의 피해를 받고, 휘말린 적은 모두 4턴 동안 _취약_해집니다.',
     'This wand shoots a broad beam that pierces any obstacle and deals _%1$d-%2$d damage_, plus bonus damage for each enemy and wall it penetrates. _Enemies right beside the beam_ take half damage, and everyone caught in it is made _vulnerable_ for 4 turns.'),
    ('_전투 마법사_가 파괴의 지팡이를 휘두를 때, 도달의 마법 무기로 공격한 것처럼 공격 범위가 증가합니다.', 'When wielded by _the Battlemage_, a staff of destruction has increased attack range, as if it had a projecting enchantment.'),
    ('파괴의 지팡이의 원소 폭발은 100%의 피해를 입히며 벽을 관통합니다.', 'An elemental blast with a staff of destruction deals 100% damage and pierces through walls.'),
    hint('붕괴의 마법 막대와 빛과 어둠의 파편', 'a wand of disintegration and a shard of light and dark'))
wand('lightanddark', ('빛과 어둠의 마법 막대', 'wand of light and dark'), ('빛과 어둠의 지팡이', 'staff of light and dark'),
    ('맑은 가지와 흑요석 가지가 서로를 감고 올라가다 끝에서 갈라섰습니다. 그 사이에 뜬 구슬은 빛과 어둠을 번갈아 머금습니다.', 'A clear branch and an obsidian branch climb around each other and part ways at the tip. The bead floating between them holds light and dark by turns.'),
    ('이 막대는 모든 장애물을 관통하는 _빛_과 _어둠_의 광선을 번갈아 발사해 _%1$d-%2$d의 피해_를 입힙니다. 적과 지형을 관통할수록 더 강력해집니다.\n\n_빛_은 앞을 밝히고 적을 실명시키며, 마지막으로 꿰뚫은 적에게서 둘로 갈라져 절반의 피해를 줍니다. _어둠_은 바로 옆 칸의 적에게도 절반의 피해를 주고, 휘말린 적을 취약하게 합니다.\n\n10턴 안에 _반대되는 힘_에 맞은 적에게서는 두 힘이 맞부딪혀 절반의 피해를 더 줍니다.',
     'This wand alternates between beams of _light_ and _dark_ that pierce any obstacle and deal _%1$d-%2$d damage_, plus bonus damage for each enemy and wall they penetrate.\n\n_Light_ illuminates the way, blinds enemies, and splits into two rays of half damage from the last enemy it pierces. _Dark_ also deals half damage to enemies right beside the beam, and makes everyone caught in it vulnerable.\n\nWhen an enemy is hit by _the opposite power_ within 10 turns, the two collide and deal half damage again.'),
    ('_전투 마법사_가 빛과 어둠의 지팡이를 휘두를 때, 도달의 마법 무기로 공격한 것처럼 공격 범위가 증가합니다.', 'When wielded by _the Battlemage_, a staff of light and dark has increased attack range, as if it had a projecting enchantment.'),
    ('빛과 어둠의 지팡이의 원소 폭발은 100%의 피해를 입히며 벽을 관통합니다.', 'An elemental blast with a staff of light and dark deals 100% damage and pierces through walls.'),
    hint('굴절광의 마법 막대, 붕괴의 마법 막대, 빛과 어둠의 파편', 'a wand of prismatic light, a wand of disintegration, and a shard of light and dark'))
L = 'items.wands.wandoflightanddark'
both(L + '.next_light', '다음 광선은 _빛_입니다.', 'The next beam will be _light_.'); both(L + '.next_dark', '다음 광선은 _어둠_입니다.', 'The next beam will be _dark_.')
both(L + '$mark.name_light', '빛의 자국', 'mark of light'); both(L + '$mark.name_dark', '어둠의 자국', 'mark of dark')
both(L + '$mark.desc_light', '빛에 꿰뚫린 자리가 아직 타오르고 있습니다. 빛과 어둠의 마법 막대의 _어둠_에 맞으면 두 힘이 맞부딪혀 피해를 더 받습니다.\n\n남은 턴: %s', 'The wound left by the light still burns. If struck by the _dark_ of a wand of light and dark, the two powers will collide and deal extra damage.\n\nTurns remaining: %s.')
both(L + '$mark.desc_dark', '어둠에 삼켜진 자리가 아직 식지 않았습니다. 빛과 어둠의 마법 막대의 _빛_에 맞으면 두 힘이 맞부딪혀 피해를 더 받습니다.\n\n남은 턴: %s', 'The wound left by the dark still gapes. If struck by the _light_ of a wand of light and dark, the two powers will collide and deal extra damage.\n\nTurns remaining: %s.')
wand('earthcore', ('대지의 마법 막대', 'wand of living earth'), ('대지의 지팡이', 'staff of living earth'),
    ('_대지의 핵_을 품은 대지의 마법 막대입니다. 자루 끝에서 깎인 돌들이 서로 닿지 않은 채 노란 씨돌을 둘러싸고 떠 있습니다. 귀를 대면 땅속 깊은 곳이 구르는 소리가 납니다.', 'A wand of living earth that holds an _earth core_. At its tip, hewn stones float around a yellow seed stone without ever touching. Held to the ear, it sounds like the deep earth turning over.'),
    ('이 마법 막대는 적에게 바위를 날려 _%1$d-%2$d의 피해_를 줍니다. 맞은 자리에서 _지진_이 일어나 맞닿은 적들에게도 절반의 피해를 주고, 휘말린 적은 모두 3턴 동안 불구가 됩니다.\n\n날아간 암석은 사용자를 감싸 피해를 막는 장갑이 되며, 충분히 모이면 다음에 막대를 쓸 때 더 크고 강한 _대지의 수호자_가 됩니다.',
     'This wand hurls rock at enemies, dealing _%1$d-%2$d damage_. An _earthquake_ breaks out where it lands, dealing half damage to adjacent enemies and crippling everyone caught in it for 3 turns.\n\nThe rocks then re-form around the user as armor. If enough armor is built, it will form into a larger and stronger _earthen guardian_ when the wand is next zapped.'),
    ('_전투 마법사_가 대지의 지팡이로 적을 공격하면, 입힌 피해량의 일부가 암석 장갑으로 전환되어 돌아옵니다.', 'When _the Battlemage_ strikes an enemy with a staff of living earth, some of the damage dealt is returned as rock armor.'),
    ('대지의 지팡이의 원소 폭발은 50%의 피해를 입히며, 적중한 적 수에 비례해 활성화된 수호자를 회복시킵니다.', 'An elemental blast with a staff of living earth deals 50% damage, and heals an active guardian for each enemy hit.'),
    hint('대지의 마법 막대와 대지의 핵', 'a wand of living earth and an earth core'))
G = 'items.wands.wandofearthcore$coreguardian.'
both(G + 'name', '대지의 수호자', 'earthen guardian')
both(G + 'desc', '대지의 핵을 품은 마법 막대에서 날아간 암석이 뭉쳐 일어선 수호자입니다. 틈마다 녹은 빛이 흐르고, 보통의 수호자보다 훨씬 단단하고 세게 때립니다. 주변의 적을 공격해 자신에게 묶어 두며, 위협이 사라지면 당신을 감싸는 장갑으로 돌아옵니다.', 'The rocks from your wand and its earth core have risen as a guardian. Molten light runs through its cracks, and it is far tougher and hits far harder than an ordinary one. It will attack nearby enemies and hold their attention, then re-form around you when the threat is gone.')
wand('worldtree', ('세계수의 마법 막대', 'wand of the world tree'), ('세계수의 지팡이', 'staff of the world tree'),
    ('대지의 핵을 품은 가지가 황금 씨앗을 감싸고 잎을 틔웠습니다. 쥐고 있으면 뿌리가 손가락 사이로 자라려 합니다.', 'A branch that holds the earth core has curled around a golden seed and put out leaves. Held too long, its roots try to grow between your fingers.'),
    ('이 막대는 방사형으로 재성장 에너지를 발사해 잔디와 뿌리, 희귀 식물을 자라게 하고, _묶인 적을 덩굴로 찔러 %2$d-%3$d의 피해_를 줍니다. 다음에 발사할 때 _충전량을 %1$d 소모_하며, 더 소모할수록 범위와 효과가 증가합니다.\n\n충전량을 2 이상 소모하면 _세계수의 새싹_이 돋아 둘레의 영웅과 동료를 3턴마다 최대 체력의 2%%만큼 치유합니다.',
     'This wand blasts regrowth energy outward in a cone, causing grass, roots, and rare plants to spring to life, and _pierces the enemies it binds for %2$d-%3$d damage_. Its next zap will consume _%1$d charges_. The more charges it uses, the larger and stronger the effect.\n\nIf it uses 2 or more charges, a _world sapling_ sprouts, healing you and your allies nearby for 2%% of max health every 3 turns.'),
    ('_전투 마법사_가 자신이나 적이 풀 위에 있을 때 세계수의 지팡이로 적을 공격하면, 피해량에 비례한 자연의 치유 효과를 얻습니다.', 'When _the Battlemage_ strikes an enemy with a staff of the world tree, and either are standing on grass, he will gain herbal healing in proportion with the damage dealt.'),
    ('세계수의 지팡이의 원소 폭발은 적을 속박시키고 폭발 범위 내에 무작위로 풀이 자라게 합니다.', 'An elemental blast with a staff of the world tree roots enemies and grows grass randomly over the blasts area.'),
    hint('재성장의 마법 막대와 대지의 핵', 'a wand of regrowth and an earth core'))
S = 'items.wands.wandofworldtree$sapling.'
both(S + 'name', '세계수의 새싹', 'world sapling')
both(S + 'desc', '황금 씨앗에서 돋아난 작은 세계수입니다. 둘레의 영웅과 동료를 3턴마다 최대 체력의 2%만큼 치유하고, 식물의 효과를 북돋웁니다. 시간이 지나면 힘을 다해 시듭니다.', 'A small world tree sprouted from a golden seed. It heals you and your allies nearby for 2% of max health every 3 turns, and enhances plants. It withers once its strength is spent.')
both(S + 'wand_info', '이 새싹은 세계수의 마법 막대 _+%1$d_로 만들어졌습니다. 효과 범위 내에 있는 모든 식물은 캐릭터 밑에 자라날 경우 _즉시 발동_합니다. 또한 식물들은 _%2$d%%_ 확률로 다시 씨앗을 떨어뜨릴 것이며, 특수 다트는 _내구도 소모가 %3$d%%만큼 감소_합니다.', EN['items.wands.wandofregrowth$lotus.wand_info'].replace('This lotus', 'This sapling').replace('wand of regrowth', 'wand of the world tree'))
wand('abyss', ('나락의 마법 막대', 'wand of the abyss'), ('나락의 지팡이', 'staff of the abyss'),
    ('막대 끝의 해골이 검은 뿌리에 삼켜졌습니다. 텅 비어 있던 눈구멍에 이제 붉은 빛이 맺혀, 겨눈 곳을 함께 바라봅니다.', 'The skull at the tip of this wand has been swallowed by black root. Red light has gathered in its hollow eyes, and it looks where you aim.'),
    ('이 막대는 떨어진 자리에서 _둘레 8칸까지 폭발하는_ 나락의 에너지를 발사합니다. 피해는 주지 않지만, 휘말린 _모든 적_을 약화시키다가 끝내는 정신을 조종할 수 있게 합니다. 타락보다 힘이 더 세며, 버텨 낸 적은 _뿌리에 3턴 동안 묶입니다_.\n\n나락에 떨어진 적은 _절반의 빠르기로_ 체력을 잃어 더 오래 당신을 따릅니다.',
     'This wand releases abyssal energy that _explodes where it lands, reaching all 8 surrounding tiles_. It deals no damage, but debuffs _every enemy_ caught in it and eventually bends them to your will. It is stronger than corruption, and those who resist are _rooted for 3 turns_.\n\nEnemies fallen to the abyss lose health _at half speed_, and follow you for longer.'),
    ('_전투 마법사_가 나락의 지팡이로 적을 공격하면, 대상이 일정 확률로 광란에 빠집니다.', 'When _the Battlemage_ strikes an enemy with a staff of the abyss, the enemy has a chance to become amoked.'),
    ('나락의 지팡이의 원소 폭발은 범위 내의 모든 적을 5턴간 광란 상태로 만듭니다.', 'An elemental blast with a staff of the abyss inflicts enemies with 5 turns of amok.'),
    hint('타락의 마법 막대와 깊은 암흑의 뿌리', 'a wand of corruption and a root of the deep dark'))

Y = 'items.synthesis$'
both(Y + 'anytier4.name', '4티어 장비', 'tier-4 equipment')
both(Y + 'anytier4.desc', '저주받지 않은 4티어 근접 무기나 갑옷이면 됩니다.', 'Any uncursed tier-4 melee weapon or armor will do.')
both(Y + 'anyeroded.name', '침식된 장비', 'eroded equipment')
both(Y + 'anyeroded.desc', '바탕이 된 장비의 모습과 능력을 그대로 지닌 _5티어_ 장비가 됩니다. 때리거나 맞을 때 적에게 _침식_을 쌓아 공격을 약하게 하고, 다섯 겹이 되면 뿌리가 터져 추가 피해를 주고 묶습니다.', 'A _tier-5_ item that keeps the shape and ability of the equipment it was made from. It stacks _erosion_ on enemies as you strike them or are struck, weakening their attacks, and at the fifth layer the roots burst to deal extra damage and bind them.')

B = 'actors.buffs.erosion.'
bk, be = {}, {}
for k, a, b in (('name', '침식', 'Eroded'),
    ('desc', '깊은 암흑의 뿌리가 몸속으로 파고들고 있습니다.\n\n지금 _%1$d겹_ 쌓여 공격으로 주는 피해가 %2$d%% 줄었습니다. 다섯 겹째가 쌓이면 뿌리가 터져 추가 피해를 입고 2턴 동안 묶입니다.\n\n남은 턴: %3$d', 'Roots of the deep dark are burrowing into this body.\n\nThere are now _%1$d layers_, reducing damage dealt by attacks by %2$d%%. At the fifth layer the roots will burst, dealing extra damage and rooting it for 2 turns.\n\nTurns remaining: %3$d.'),
    ('weapon', '맞힐 때마다 적에게 _침식_을 한 겹 쌓습니다(8턴). 침식된 적은 한 겹마다 공격 피해가 4% 줄고, _다섯 겹째_에 뿌리가 터져 그 공격 피해의 60%를 더 받고 2턴 동안 묶입니다.', 'Each hit adds a layer of _erosion_ (8 turns). An eroded enemy deals 4% less attack damage per layer, and at the _fifth layer_ the roots burst, dealing 60% of that hit\'s damage again and rooting it for 2 turns.'),
    ('armor', '맞닿은 적이 때릴 때마다 그 적에게 _침식_을 한 겹 쌓습니다(8턴). 침식된 적은 한 겹마다 공격 피해가 4% 줄고, _다섯 겹째_에 뿌리가 터져 자신이 준 피해의 60%를 받고 2턴 동안 묶입니다. 영웅 갑옷으로 옮겨도 이 효과는 이어집니다.', 'Each time an adjacent enemy strikes you, it gains a layer of _erosion_ (8 turns). An eroded enemy deals 4% less attack damage per layer, and at the _fifth layer_ the roots burst, dealing 60% of its own hit back to it and rooting it for 2 turns. This effect is kept when transferred to heroic armor.')): bk[B + k] = a; be[B + k] = b
if __name__ == '__main__':
    set_keys(M + 'items/items_ko.properties', ko); set_keys(M + 'items/items.properties', en); set_keys(M + 'actors/actors_ko.properties', bk); set_keys(M + 'actors/actors.properties', be)
    G = 'journal.document.alchemy_guide.synthesis.'
    set_keys(M + 'journal/journal_ko.properties', {G + 'body': '_보스가 남긴 소재_와 장비를 합쳐 새로운 장비를 만듭니다. 한 번에 _연금술 에너지 10_과 _금화 500_이 듭니다.\n\n바탕이 되는 장비는 저주받지 않은 것이어야 하고, 무기와 갑옷은 벗어서 가방에 넣어 두어야 합니다. 강화 수치와 부여된 마법, 증강은 새 장비로 그대로 이어집니다. 마법 막대 둘을 합치면 더 강화된 쪽을 따르고, 다른 쪽 강화의 절반이 더해집니다. 합성한 장비는 변환의 주문서로 바꿀 수 없습니다.'})
    set_keys(M + 'journal/journal.properties', {G + 'body': '_Materials left behind by bosses_ can be combined with equipment to make something new. Each synthesis costs _10 alchemical energy_ and _500 gold_.\n\nThe equipment must not be cursed, and weapons and armor must be unequipped and in your bag. Upgrades, enchantments and augments all carry over to the new item. When two wands are combined, the more upgraded one is followed and half of the other\'s upgrades are added. Synthesized equipment cannot be transmuted.'})
    for d in (ko, en, bk, be):
        for k, v in d.items():
            if '%' in v and '%1$' not in v and '%%' not in v and '%d' not in v and '%s' not in v: pass
    print(len(ko), set(ko) ^ set(en))
