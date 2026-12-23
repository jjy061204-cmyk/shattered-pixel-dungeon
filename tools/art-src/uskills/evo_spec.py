# 진화형 41종(12-23) 고유 기술 5개씩 = 205개. summon_spec.SUMMONS 뒤에 붙음 (gen_summon.py)
#  한 줄 = 틀[:상태이상] 그림글자 한국어/영어. 수치는 PRESET × 별 배율 — 기존 2~4성 기술과 같은 범위
P = {  # 이름: (Tpl, a, b, 재사용)
 'HIT.Chill': ('ON_HIT', .3, 3, 0), 'HIT.Burning': ('ON_HIT', .21, 0, 0), 'HIT.Bleeding': ('ON_HIT', .28, 0, 0), 'HIT.Poison': ('ON_HIT', .3, 0, 0), 'HIT.Cripple': ('ON_HIT', .27, 3, 0), 'HIT.Weakness': ('ON_HIT', .28, 3, 0),
 'HIT.Blindness': ('ON_HIT', .25, 2, 0), 'HIT.Vertigo': ('ON_HIT', .2, 2, 0), 'HIT.Paralysis': ('ON_HIT', .1, 1, 0), 'HIT.Roots': ('ON_HIT', .2, 2, 0), 'HIT.Terror': ('ON_HIT', .14, 3, 0), 'HIT.Hex': ('ON_HIT', .22, 4, 0), 'HIT.Ooze': ('ON_HIT', .2, 0, 0),
 'KNOCK': ('KNOCK', .35, 0, 7), 'DRED': ('DMG_REDUCE', .11, 0, 0), 'REGEN': ('REGEN', 3, 0, 0), 'BLAST': ('PULSE_DAMAGE', 1, .68, 21), 'WAVE': ('PULSE_DEBUFF', 2, 3, 27), 'DASH': ('DASH', 4, 1.08, 14), 'EVA': ('STAT_EVA', 4, 3, 0),
 'DR': ('STAT_DR', 4, 3, 0), 'HP': ('STAT_HP', .14, 0, 0), 'ACC': ('STAT_ACC', 4, 2, 0), 'SPIT': ('SPIT', 5, .66, 7), 'MEND': ('HEAL_SELF', .4, .21, 38), 'HEAL': ('HEAL_ALLY', .11, 0, 24), 'WARD': ('BARRIER', .14, 0, 32), 'GUARD': ('SHIELD_TAMER', .1, 0, 31),
 'RANGE': ('RANGED_BONUS', .17, 2, 0), 'VOLLEY': ('BARRAGE', 1.33, 0, 12), 'CLEAVE': ('CLEAVE', .33, 0, 0), 'DOUBLE': ('DOUBLE', .17, .42, 0), 'COUNTER': ('COUNTER', .22, .5, 0), 'EXEC': ('EXECUTE', .3, .35, 0), 'AMBUSH': ('AMBUSH', .3, 0, 0),
 'KHEAL': ('KILL_HEAL', .1, 0, 0), 'FRENZY': ('KILL_FRENZY', .085, 9, 0), 'RAGE': ('LOW_HP_DMG', .23, 0, 0), 'REFLECT': ('REFLECT', .12, 0, 0), 'THORN': ('THORN_AURA', .2, 0, 0), 'TAUNT': ('TAUNT', 4, 0, 15), 'PREY': ('BONUS_VS', .2, 0, 0),
 'CHAIN': ('CHAIN', .24, .35, 0), 'EXTRA': ('HIT_EXTRA', .3, .33, 0), 'DRAIN': ('HIT_HEAL', .09, 0, 0), 'MOLT': ('SHED', .35, .21, 40), 'HIDE': ('STEALTH_KILL', 0, 3, 0), 'LAST': ('LAST_STAND', 0, 2, 0), 'BURST': ('FAINT_BURST', 1.1, 0, 0),
 'HASTE': ('HASTE_ON_HIT', 0, 3, 12), 'DEVOUR': ('DEVOUR', 1, 2, 0), 'STEAL': ('STEAL', .15, 0, 0)}
SCALE = {2: .92, 3: 1.0, 4: 1.06}
T = """
SLIME_HEAP 2 MELEE 7CD060 | KNOCK twoblobs 쌍 튀기기/Double Bounce | DRED bubbles 겹 젤리/Layered Jelly | EXTRA twoblobs 꼬마의 박치기/Little Headbutt | HP heartplus 푹신한 두께/Plush Bulk | MEND bubbles 서로 토닥이기/Mutual Comfort
HELM_SLIME 3 MELEE 90C880 | TAUNT helm 기사 흉내/Knight Act | DR plate 낡은 투구/Old Helm | COUNTER shield 투구로 받아치기/Helm Parry | WARD shieldwall 방패 젤리/Shield Jelly | DASH helm 투구 돌격/Helm Charge
SLIME_KING 4 MELEE 58D860 | GUARD shieldperson 왕의 보호/Royal Protection | DEVOUR bigmouth 통째로 삼키기/Swallow Whole | BLAST:Cripple quake2 왕의 몸통박치기/Royal Body Slam | DRED bubbles 거대한 젤리/Colossal Jelly | STEAL coin 보물 삼키기/Treasure Gulp
FROST_SLIME 2 MELEE 7CC4FF | HIT.Chill snow 서리 묻히기/Frost Smear | WAVE:Chill wave 서릿바람/Rime Wind | DR crystal 서리 껍질/Frost Crust | SPIT:Chill spikes 고드름 쏘기/Icicle Shot | PREY:Chill target 언 먹잇감/Chilled Prey
CRYSTAL_SLIME 3 MELEE 90D8FF | REFLECT crystal 빙정 갑주/Crystal Mail | HIT.Chill crystalplus 얼음 파편/Ice Shards | BLAST:Chill burst 수정 폭발/Crystal Burst | WARD prism 얼음 장막/Ice Veil | HIT.Roots crystal 얼음 발목/Frozen Ankles
GLACIER_SLIME 4 MELEE A8E0FF | BLAST:Chill quake2 빙하 붕괴/Glacier Collapse | DRED pillar 만년빙/Eternal Ice | WAVE:Roots snow 얼어붙은 대지/Frozen Ground | THORN crystalplus 한기 뿜기/Cold Aura | PREY:Chill skull 겨울의 심판/Winter's Judgement
FLAME_SLIME 2 MELEE FF7840 | HIT.Burning fistfire 불꽃 비비기/Flame Rub | RAGE angry 활활/Ablaze | SPIT:Burning drops 불똥 튀기기/Spark Spit | HASTE wind 달아오름/Heat Up | BURST skullburst 불꽃놀이/Firework
LAVA_SLIME 3 MELEE F06028 | DR stone 암석 껍질/Rock Crust | HIT.Burning drops 용암 방울/Lava Drip | THORN aura 열기 뿜기/Heat Haze | BLAST:Burning burst 껍질 터뜨리기/Crust Burst | MEND stonehand 다시 굳기/Reharden
VOLCANO_SLIME 4 MELEE FF5020 | BLAST:Burning quake2 대분화/Eruption | SPIT:Burning rock 화산탄/Lava Bomb | RAGE angry 끓는 분노/Boiling Rage | DRED pillar 화산암 갑주/Basalt Mail | BURST skullburst 마지막 분화/Last Eruption
SHADOW_SLIME 2 MELEE 8068B0 | HIT.Weakness darkeye 그림자 뿔/Shadow Horns | HIDE smoke 어둠에 스미기/Seep Into Dark | AMBUSH moon 어둠 속 박치기/Dark Pounce | WAVE:Blindness darkeye2 그림자 번지기/Spreading Shade | EVA smoke 흐릿한 몸/Blurred Body
VOID_SLIME 3 MELEE A070F0 | HIT.Hex hexstar 공허의 저주/Void Hex | DRAIN orb 별빛 흡수/Starlight Drain | EXTRA swirl 촉수 휘감기/Tendril Lash | WAVE:Weakness eye 외눈의 응시/One-Eyed Stare | WARD veil 공허 장막/Void Veil
ABYSS_SLIME 4 MELEE B050E0 | DEVOUR bigmouth 심연 삼키기/Abyssal Gulp | WAVE:Terror darkeye2 수많은 눈/Many Eyes | DRAIN teeth 끝없는 허기/Endless Hunger | CLEAVE swirl2 촉수 휩쓸기/Tentacle Sweep | EXEC mouth 심연의 끝/End of the Abyss
GOBLIN_WARLOCK 3 RANGED 80D860 | HIT.Burning fistfire 도깨비불/Wisp Fire | HIT.Hex skull 뼈 저주/Bone Hex | RANGE staff 해골 지팡이/Skull Staff | WAVE:Weakness music 저주의 북소리/Cursed Drums | HEAL heartplus 부족의 의술/Tribal Medicine
GOBLIN_KING 4 RANGED F0C040 | RANGE staff 왕의 홀/King's Scepter | VOLLEY burst 불덩이 세례/Fireball Barrage | WAVE:Terror shout 왕의 호통/King's Bellow | STEAL coin 세금 걷기/Tax Collection | KNOCK hammer 홀로 내려치기/Scepter Smash
ROCK_SPIRIT 2 MELEE C09A68 | HIT.Paralysis stonehand 바위 손/Rock Hand | DR stone 단단한 바위/Solid Rock | SPIT rock 돌 던지기/Stone Throw | GUARD shieldperson 바위 막이/Boulder Guard | BLAST:Cripple quake 땅 두드리기/Ground Pound
EARTH_SPIRIT 3 MELEE D8A050 | KNOCK bigfist 대지의 손바닥/Earthen Palm | WARD orb 호박 핵/Amber Core | WAVE:Roots quake 땅 붙잡기/Earthen Grasp | DRED stone 대지의 몸/Body of Earth | REGEN lotus 땅의 숨결/Earth's Breath
EARTH_LORD 4 MELEE FFB840 | BLAST:Paralysis quake2 지진/Earthquake | GUARD shieldwall 산맥의 가호/Mountain's Ward | CLEAVE bigfist 두 손 휩쓸기/Twin-Hand Sweep | THORN crystal 호박 맥동/Amber Pulse | LAST pillar 무너지지 않는 땅/Unbroken Ground
FLOWER_FAIRY 2 SPECIAL FF90C0 | HEAL rose 꽃향기/Floral Scent | WAVE:Vertigo lotus 꽃가루/Pollen | EVA feather 꽃잎 걸음/Petal Step | GUARD aura 꽃잎 방패/Petal Shield | HIT.Roots rose 덩굴 감기/Vine Wrap
FAIRY_PRINCESS 3 SPECIAL C0A8FF | HEAL twosparks 별빛 치유/Starlight Mend | GUARD aura 공주의 축복/Princess's Blessing | HIT.Blindness flash 별 가루/Star Dust | RANGE staff 별 지팡이/Star Wand | REGEN heartplus 맑은 마음/Pure Heart
FAIRY_QUEEN 4 SPECIAL FF9CE0 | HEAL rose 만개/Full Bloom | GUARD aura 여왕의 가호/Queen's Ward | WAVE:Charm heartarrow 여왕의 매혹/Queen's Allure | WARD veil 무지개 날개/Iridescent Wings | DOUBLE prism 꽃별 쌍빛/Twin Flower Stars
THUNDER_RABBIT 2 MELEE FFE050 | HIT.Paralysis bolt 찌릿 뿔/Shock Horn | DASH bolt 번개 돌진/Lightning Dash | EVA sonic 번쩍 피하기/Flash Dodge | CHAIN bolt 정전기/Static | HASTE wind 전기 질주/Electric Sprint
WAR_RABBIT 3 MELEE E8C8A0 | DASH horn 뿔창 돌격/Horn Lance | DOUBLE fists 연속 할퀴기/Rapid Claws | COUNTER boot 뒷발 반격/Hind-Leg Counter | DR plate 가죽 갑옷/Leather Armor | FRENZY angry 역전의 기세/Veteran's Fury
MOON_RABBIT 4 MELEE B8A8FF | DASH moon 달빛 도약/Moonlit Leap | DOUBLE horn 초승달 뿔/Crescent Horn | EVA moon 달그림자/Moon Shadow | HIT.Blindness flash 달빛 가루/Moon Dust | HIDE veil 밤하늘 망토/Night-Sky Cloak
MUSH_BRAWLER 2 MELEE E87848 | HIT.Poison fist 독 주먹/Poison Punch | DOUBLE fists 원투 펀치/One-Two | COUNTER fist 받아치기/Counterpunch | HP heartplus 맷집/Toughness | WAVE:Poison smoke 포자 날리기/Spore Puff
MUSH_KNIGHT 3 MELEE B070D8 | HIT.Poison spear 독 창/Venom Lance | TAUNT shield 방패 두드리기/Shield Bash Taunt | DR helm 갓 투구/Cap Helm | PREY:Poison target 독 찌르기/Toxic Thrust | WARD shieldwall 버섯 방패/Mushroom Shield
MUSH_LORD 4 MELEE E078C0 | WAVE:Poison smoke 포자 폭풍/Spore Storm | REGEN lotus 균사 그물/Mycelial Web | HIT.Roots chain 균사 얽기/Mycelium Snare | THORN drops 썩음의 기운/Aura of Rot | HEAL heartplus 숲의 순환/Cycle of the Forest
LANTERN_FLY 2 RANGED FFD050 | HIT.Blindness flash 등불 번쩍/Lantern Flash | RANGE orb 불빛 모으기/Focused Light | EVA wing 가벼운 날개/Light Wings | HEAL heartplus 따스한 등불/Warm Lantern | SPIT orb 빛방울/Light Drop
STAR_FLY 3 RANGED 90B0FF | RANGE twosparks 별빛 겨누기/Star Aim | VOLLEY twosparks 별똥별/Shooting Stars | HIT.Blindness flash 별빛 눈부심/Star Glare | WARD veil 별가루 장막/Stardust Veil | EVA wing 별길 날기/Star Path
AURORA_FLY 4 RANGED 70F0C0 | VOLLEY prism 오로라 빛줄기/Aurora Rays | WAVE:Blindness flash 한밤의 태양/Midnight Sun | CHAIN beam 빛의 굴절/Refracted Light | GUARD aura 오로라 장막/Aurora Curtain | RANGE orb 별무리 등불/Star-Cluster Lantern
KOBOLD_CAPTAIN 3 MELEE 6090D8 | CLEAVE spear2 미늘창 휘두르기/Halberd Swing | HIT.Bleeding barb 미늘 걸기/Barbed Hook | GUARD banner 대장의 명령/Captain's Order | FRENZY shout 돌격 신호/Signal to Charge | PREY:Bleeding bloodscent 상처 노리기/Seek the Wound
DRAGON_KOBOLD 4 MELEE F06038 | SPIT:Burning fistfire 용의 숨결/Dragon Breath | HIT.Bleeding claw 용의 발톱/Dragon Claw | DR plate 용의 비늘/Dragon Scales | DASH wing 날개 돌격/Winged Charge | RAGE angry 끓는 용혈/Boiling Dragonblood
SILVER_WOLF 3 MELEE C0D0F0 | HIT.Bleeding fangs 은빛 송곳니/Silver Fangs | WAVE:Terror moon 달 울음/Moon Howl | DASH claw 은빛 도약/Silver Leap | PREY:Bleeding bloodscent 우두머리의 사냥/Alpha's Hunt | HASTE wind 달밤의 질주/Moonlit Run
FENRIR 4 MELEE 80D8FF | HIT.Bleeding fangs 신을 문 이빨/God-Biting Fangs | WAVE:Terror shout 종말의 울음/Howl of the End | EXEC teeth 삼키는 턱/Devouring Jaws | HIT.Chill snow 서리 갈기/Frost Mane | LAST chain 끊어진 사슬/Broken Chain
IRON_TURTLE 3 MELEE A0A8C0 | REFLECT spikes 강철 가시/Steel Spikes | TAUNT shieldwall 버티고 서기/Hold the Line | DR plate 철갑 등딱지/Ironclad Shell | KNOCK ram 등딱지 밀기/Shell Shove | WARD shield 웅크리기/Withdraw
MOUNTAIN_TURTLE 4 MELEE 90B870 | GUARD pillar 산의 그늘/Mountain's Shade | THORN rock 낙석/Falling Rocks | DRED stone 산처럼/Like a Mountain | REGEN drops 맑은 폭포/Clear Waterfall | BLAST:Cripple quake2 산울림/Mountain Rumble
TREANT 3 MELEE 80B858 | HIT.Roots chain 뿌리 감기/Root Grip | REGEN lotus 햇볕 쬐기/Bask in Sunlight | TAUNT pillar 숲지기/Forest Warden | CLEAVE bigfist 가지 휘두르기/Branch Swing | HP heartplus 굵은 나이테/Thick Rings
ELDER_TREANT 4 MELEE 70A048 | WAVE:Roots quake 뿌리의 바다/Sea of Roots | HEAL lotus 숲의 품/Forest's Embrace | DRED stone 고목의 껍질/Ancient Bark | BLAST:Roots quake2 뿌리 솟구침/Root Upheaval | GUARD shieldperson 잎사귀 그늘/Canopy Shade
FROG_COMMANDER 3 MELEE 60C868 | DOUBLE sword 세검 연격/Rapier Flurry | DASH lance 도약 찌르기/Leaping Thrust | COUNTER shield 연잎 흘리기/Lily Parry | GUARD banner 기사단의 맹세/Knight's Oath | ACC aim 단장의 눈/Commander's Eye
FROG_KING 4 MELEE 58D060 | EXTRA spear2 왕의 혀/King's Tongue | WAVE:Vertigo megaphone 우렁찬 개골/Mighty Croak | BLAST:Cripple wave 풍덩/Big Splash | GUARD lotus 연꽃 홀의 은총/Lotus Grace | DOUBLE twojav 재빠른 혀/Quick Tongue
VENOM_COCKATRICE 3 MELEE B070D0 | HIT.Poison fangdrop 독 부리/Venom Beak | SPIT:Poison drops 독침 뱉기/Venom Spit | WAVE:Weakness eye 불길한 눈초리/Baleful Glare | EVA feather 독 깃 펼치기/Fan of Plumes | PREY:Poison target 쪼아 죽이기/Peck to Death
BASILISK 4 MELEE C060E0 | HIT.Paralysis stone 돌 굳히기/Petrify | WAVE:Paralysis eye 바실리스크의 눈/Basilisk's Gaze | HIT.Poison fangdrop 왕뱀의 독/Serpent King's Venom | KNOCK wind 용 날개 바람/Dragon Wing Gust | EXEC skull 석화 분쇄/Shatter Stone
"""
def mix(c, t, k): return tuple(int(c[i]*(1-k)+t[i]*k) for i in range(3))
def load():
    out = []
    for ln in T.strip().split('\n'):
        head, *sk = [x.strip() for x in ln.split(' | ')]; sp, tier, kind, col = head.split(); f = SCALE[int(tier)]
        c = tuple(int(col[i:i+2], 16) for i in (0, 2, 4)); L = []; assert len(sk) == 5, sp
        for i, s in enumerate(sk):
            key, gl, name = s.split(' ', 2); ko, en = name.split('/'); base, _, bf = key.partition(':'); bf = bf or (base.split('.')[1] if '.' in base else None)
            tpl, a, b, cd = P[base]
            if tpl == 'PULSE_DEBUFF' and bf in ('Paralysis', 'Terror', 'Charm', 'Roots'): b, cd = 2, 30
            if isinstance(a, float) and tpl != 'BARRAGE': a = round(a*f, 3)
            if isinstance(b, float): b = round(b*f, 3)
            r, g, bl = mix(c, (255, 255, 255) if i % 2 == 0 else (0, 0, 0), (0, .12, .28, .22, .5)[i])
            L.append(('SMS_%s_%d' % (sp, i+1), tpl, a, b, cd, bf, gl, (r << 16) | (g << 8) | bl, ko, en))
        out.append((sp, kind, L))
    return out
EVO = load()
