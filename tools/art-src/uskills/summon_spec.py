# 소환사의 소환수 43종 고유 기술 명세 (종마다 5개, 배울 레벨 3·8·14·20·26)
# (enum, tpl, a, b, cd, buff, glyph, color, 한국어 이름, 영어 이름)
# 효과는 테이머 동료 기술의 효과 틀(TamerPartner.Tpl)을 그대로 씀 — 설명은 틀 + 수치로 자동으로 만들어짐.
# 종 이름은 SummonMob 클래스 이름을 대문자 밑줄로 (Species.SM_<이름>)

SUMMONS = [
 # ───── 1성
 ('SLIME', 'MELEE', [
  ('SMS_SLIME_BOUNCE', 'KNOCK', 0.3, 0, 6, None, 'twoblobs', 0x7CD060, '통통 튀기', 'Bounce'),
  ('SMS_SLIME_JELLY', 'DMG_REDUCE', 0.1, 0, 0, None, 'bubbles', 0x90E080, '말랑 젤리', 'Jelly Body'),
  ('SMS_SLIME_STICK', 'ON_HIT', 0.3, 2, 0, 'Cripple', 'drops', 0x60C050, '찐득 점액', 'Sticky Goo'),
  ('SMS_SLIME_REFORM', 'REGEN', 3, 0, 0, None, 'heartplus', 0xA0F080, '다시 뭉치기', 'Reform'),
  ('SMS_SLIME_SPLASH', 'PULSE_DAMAGE', 1, 0.6, 20, 'Cripple', 'wave', 0x50B040, '철퍽 퍼지기', 'Splat')]),
 ('BLUE_SLIME', 'MELEE', [
  ('SMS_BSLIME_CHILL', 'ON_HIT', 0.3, 3, 0, 'Chill', 'snow', 0x8AC8FF, '서늘한 몸', 'Cool Touch'),
  ('SMS_BSLIME_FROST', 'DMG_REDUCE', 0.1, 0, 0, None, 'crystal', 0xA8DCFF, '얼음막', 'Ice Film'),
  ('SMS_BSLIME_RIPPLE', 'PULSE_DEBUFF', 2, 3, 24, 'Chill', 'wave', 0x70B0F0, '냉기 물결', 'Frost Ripple'),
  ('SMS_BSLIME_DEW', 'HEAL_SELF', 0.4, 0.21, 36, None, 'drops', 0xC0E8FF, '이슬 머금기', 'Dewdrop'),
  ('SMS_BSLIME_SHELL', 'BARRIER', 0.14, 0, 32, None, 'shield', 0x5A96E0, '얼음 껍질', 'Ice Shell')]),
 ('RED_SLIME', 'MELEE', [
  ('SMS_RSLIME_EMBER', 'ON_HIT', 0.2, 0, 0, 'Burning', 'fistfire', 0xF07050, '불씨 옮기기', 'Ember Touch'),
  ('SMS_RSLIME_WARM', 'STAT_HP', 0.12, 0, 0, None, 'heartplus', 0xFF9A70, '따끈한 몸', 'Warm Body'),
  ('SMS_RSLIME_FLARE', 'PULSE_DAMAGE', 1, 0.6, 22, 'Burning', 'burst', 0xE04830, '불꽃 터뜨리기', 'Flare'),
  ('SMS_RSLIME_RAGE', 'LOW_HP_DMG', 0.2, 0, 0, None, 'angry', 0xFF6040, '끓어오름', 'Boil Over'),
  ('SMS_RSLIME_POP', 'FAINT_BURST', 1.1, 0, 0, None, 'skullburst', 0xFFB060, '펑 터지기', 'Pop')]),
 ('BLACK_SLIME', 'MELEE', [
  ('SMS_KSLIME_SHADE', 'ON_HIT', 0.3, 3, 0, 'Weakness', 'darkeye', 0x8070A8, '그림자 끈적임', 'Shade Goo'),
  ('SMS_KSLIME_GULP', 'DEVOUR', 1, 2, 0, None, 'mouth', 0x605080, '그림자 삼키기', 'Shadow Gulp'),
  ('SMS_KSLIME_DIM', 'STAT_EVA', 3, 3, 0, None, 'smoke', 0x9080B0, '어둠에 녹기', 'Melt Into Dark'),
  ('SMS_KSLIME_DREAD', 'PULSE_DEBUFF', 2, 3, 28, 'Blindness', 'darkeye2', 0x504070, '칠흑 장막', 'Pitch Veil'),
  ('SMS_KSLIME_SIPHON', 'HIT_HEAL', 0.09, 0, 0, None, 'blooddrop', 0xC04060, '빛 빨아들이기', 'Light Siphon')]),
 ('GOBLIN', 'MELEE', [
  ('SMS_GOB_STAB', 'HIT_EXTRA', 0.3, 0.3, 0, None, 'bonesword', 0xA8D070, '쑤시기', 'Jab'),
  ('SMS_GOB_FILCH', 'STEAL', 0.15, 0, 0, None, 'coin', 0xFFD040, '슬쩍하기', 'Filch'),
  ('SMS_GOB_DODGE', 'STAT_EVA', 3, 3, 0, None, 'feather', 0xC0E090, '잽싼 몸', 'Nimble'),
  ('SMS_GOB_GANG', 'BONUS_VS', 0.2, 0, 0, 'Cripple', 'target', 0x90C060, '절뚝이 노리기', 'Gang Up'),
  ('SMS_GOB_FLEE', 'STEALTH_KILL', 0, 3, 0, None, 'smoke', 0x708060, '줄행랑', 'Scamper')]),
 ('EARTH_WISP', 'MELEE', [
  ('SMS_EWISP_PEBBLE', 'SPIT', 4, 0.6, 8, None, 'rock', 0xC09A68, '자갈 튕기기', 'Pebble Flick'),
  ('SMS_EWISP_HARD', 'STAT_DR', 3, 3, 0, None, 'stone', 0xB08A58, '돌 껍질', 'Stone Skin'),
  ('SMS_EWISP_MOSS', 'REGEN', 4, 0, 0, None, 'lotus', 0x80B060, '이끼 돋기', 'Moss Growth'),
  ('SMS_EWISP_TREMOR', 'PULSE_DAMAGE', 1, 0.55, 22, 'Cripple', 'quake', 0xA07848, '작은 땅울림', 'Small Tremor'),
  ('SMS_EWISP_GUARD', 'SHIELD_TAMER', 0.09, 0, 35, None, 'shieldperson', 0xD0A878, '흙벽 세우기', 'Earth Wall')]),
 ('FAIRY', 'SPECIAL', [
  ('SMS_FAIRY_DUST', 'PULSE_DEBUFF', 2, 3, 26, 'Vertigo', 'twosparks', 0xFFF0A0, '요정 가루', 'Fairy Dust'),
  ('SMS_FAIRY_MEND', 'HEAL_ALLY', 0.1, 0, 24, None, 'heartplus', 0xA0F0A0, '꽃잎 치유', 'Petal Mend'),
  ('SMS_FAIRY_FLIT', 'STAT_EVA', 4, 3, 0, None, 'wing', 0xC0F0FF, '팔랑 날기', 'Flit'),
  ('SMS_FAIRY_BLESS', 'SHIELD_TAMER', 0.09, 0, 32, None, 'aura', 0xFFE0F0, '요정의 축복', 'Fairy Blessing'),
  ('SMS_FAIRY_PRANK', 'ON_HIT', 0.25, 2, 0, 'Blindness', 'flash', 0xF0D0FF, '반짝 장난', 'Glitter Prank')]),
 ('MUD_GOLEM', 'MELEE', [
  ('SMS_MUD_SQUELCH', 'ON_HIT', 0.3, 3, 0, 'Cripple', 'drops', 0xA07850, '질척 붙잡기', 'Squelch'),
  ('SMS_MUD_THICK', 'STAT_HP', 0.15, 0, 0, None, 'heartplus', 0x907048, '두꺼운 진흙', 'Thick Mud'),
  ('SMS_MUD_MIRE', 'PULSE_DEBUFF', 2, 3, 26, 'Roots', 'quake', 0x806040, '진창 만들기', 'Mire'),
  ('SMS_MUD_PATCH', 'HEAL_SELF', 0.4, 0.21, 38, None, 'stonehand', 0xB08860, '진흙 덧바르기', 'Mud Patch'),
  ('SMS_MUD_SLAM', 'KNOCK', 0.36, 0, 7, None, 'bigfist', 0x704E30, '진흙 주먹', 'Mud Slam')]),
 ('HORN_RABBIT', 'MELEE', [
  ('SMS_RAB_GORE', 'ON_HIT', 0.28, 0, 0, 'Bleeding', 'horn', 0xF0E0A0, '뿔 찌르기', 'Horn Gore'),
  ('SMS_RAB_HOP', 'DASH', 4, 1.04, 14, None, 'boot', 0xF8F0E8, '깡충 돌진', 'Hop Charge'),
  ('SMS_RAB_EARS', 'STAT_EVA', 4, 3, 0, None, 'sonic', 0xF0C0C8, '쫑긋 귀', 'Perked Ears'),
  ('SMS_RAB_KICK', 'KNOCK', 0.3, 0, 6, None, 'boot', 0xE8D8C8, '뒷발차기', 'Hind Kick'),
  ('SMS_RAB_RUSH', 'HASTE_ON_HIT', 0, 3, 12, None, 'wind', 0xFFF0D0, '토끼 질주', 'Rabbit Rush')]),
 ('MUSHLING', 'MELEE', [
  ('SMS_MUSH_SPORE', 'ON_HIT', 0.3, 0, 0, 'Poison', 'drops', 0xD05040, '독 포자', 'Toxic Spore'),
  ('SMS_MUSH_CAP', 'STAT_DR', 3, 3, 0, None, 'shield', 0xE07060, '단단한 갓', 'Hard Cap'),
  ('SMS_MUSH_CLOUD', 'PULSE_DEBUFF', 2, 0, 26, 'Poison', 'smoke', 0xB06050, '포자 구름', 'Spore Cloud'),
  ('SMS_MUSH_ROOT', 'REGEN', 4, 0, 0, None, 'lotus', 0xF0D8B0, '균사 뿌리', 'Mycelium'),
  ('SMS_MUSH_SLEEP', 'ON_HIT', 0.15, 1, 0, 'Paralysis', 'swirl', 0xF0A0A0, '잠 포자', 'Sleep Spore')]),
 ('FIREFLY', 'RANGED', [
  ('SMS_FLY_GLOW', 'RANGED_BONUS', 0.15, 2, 0, None, 'orb', 0xFFF080, '불빛 겨누기', 'Glow Aim'),
  ('SMS_FLY_DAZZLE', 'ON_HIT', 0.25, 2, 0, 'Blindness', 'flash', 0xFFFFC0, '눈부신 빛', 'Dazzle'),
  ('SMS_FLY_FLUTTER', 'STAT_EVA', 4, 3, 0, None, 'wing', 0xE0F0FF, '하늘하늘', 'Flutter'),
  ('SMS_FLY_SWARM', 'BARRAGE', 1.3, 0, 12, None, 'twosparks', 0xFFE060, '빛 무리', 'Light Swarm'),
  ('SMS_FLY_LANTERN', 'HEAL_ALLY', 0.08, 0, 26, None, 'heartplus', 0xFFD8A0, '등불 온기', 'Lantern Warmth')]),
 # ───── 2성
 ('STONE_GOLEM', 'MELEE', [
  ('SMS_SGOLEM_WALL', 'TAUNT', 4, 0, 15, None, 'pillar', 0xB0B4C0, '바위 벽', 'Rock Wall'),
  ('SMS_SGOLEM_PLATE', 'STAT_DR', 4, 3, 0, None, 'plate', 0xA0A4B0, '돌판 두르기', 'Stone Plates'),
  ('SMS_SGOLEM_SLAM', 'PULSE_DAMAGE', 1, 0.65, 20, 'Paralysis', 'quake2', 0x8890A0, '내려찍기', 'Slam'),
  ('SMS_SGOLEM_RUNE', 'BARRIER', 0.14, 0, 34, None, 'circuit', 0x70C8FF, '룬 빛', 'Rune Glow'),
  ('SMS_SGOLEM_GRIND', 'DMG_REDUCE', 0.1, 0, 0, None, 'stone', 0xC8CCD8, '굳은 몸', 'Set Stone')]),
 ('KOBOLD', 'MELEE', [
  ('SMS_KOB_SPEAR', 'ON_HIT', 0.28, 0, 0, 'Bleeding', 'spear', 0xE08050, '창끝 찌르기', 'Spear Tip'),
  ('SMS_KOB_PACK', 'BONUS_VS', 0.2, 0, 0, 'Bleeding', 'bloodscent', 0xD06040, '피 냄새', 'Blood Scent'),
  ('SMS_KOB_TRAP', 'ON_HIT', 0.2, 2, 0, 'Roots', 'chain', 0xB08060, '덫 놓기', 'Snare Trap'),
  ('SMS_KOB_SCALES', 'STAT_DR', 3, 3, 0, None, 'plate', 0xC07048, '비늘 갑옷', 'Scale Mail'),
  ('SMS_KOB_FRENZY', 'KILL_FRENZY', 0.08, 8, 0, None, 'angry', 0xF09060, '사냥 흥분', 'Hunt Frenzy')]),
 ('GOBLIN_SHAMAN', 'RANGED', [
  ('SMS_GSHA_FIRE', 'ON_HIT', 0.18, 0, 0, 'Burning', 'fistfire', 0xFF8040, '불꽃 저주', 'Fire Hex'),
  ('SMS_GSHA_TOTEM', 'RANGED_BONUS', 0.15, 2, 0, None, 'staff', 0xC8A060, '토템 집중', 'Totem Focus'),
  ('SMS_GSHA_CHANT', 'PULSE_DEBUFF', 2, 4, 28, 'Weakness', 'music', 0xB080D0, '맥 빠지는 주문', 'Draining Chant'),
  ('SMS_GSHA_TWIN', 'DOUBLE', 0.17, 0.42, 0, None, 'twosparks', 0xFFA060, '겹 불꽃', 'Twin Flame'),
  ('SMS_GSHA_WARD', 'BARRIER', 0.12, 0, 34, None, 'hexstar', 0x9060C0, '주술 결계', 'Hex Ward')]),
 ('GRAY_WOLF', 'MELEE', [
  ('SMS_WOLF_BITE', 'ON_HIT', 0.25, 0, 0, 'Bleeding', 'fangs', 0xC8C8D0, '물어뜯기', 'Maul'),
  ('SMS_WOLF_HOWL', 'PULSE_DEBUFF', 2, 3, 28, 'Terror', 'shout', 0xA0A0B0, '늑대 울음', 'Wolf Howl'),
  ('SMS_WOLF_POUNCE', 'DASH', 4, 1.08, 15, None, 'dive', 0xB8B8C8, '덮치기', 'Pounce'),
  ('SMS_WOLF_HUNT', 'MARK', 0.15, 6, 0, None, 'target', 0xE0E0E8, '사냥감 표시', 'Mark Prey'),
  ('SMS_WOLF_THROAT', 'EXECUTE', 0.3, 0.3, 0, None, 'teeth', 0x9090A0, '목덜미 물기', 'Throat Bite')]),
 ('SPIKE_TURTLE', 'MELEE', [
  ('SMS_TUR_SHELL', 'DMG_REDUCE', 0.12, 0, 0, None, 'shield', 0x90B060, '등딱지 숨기', 'Shell Up'),
  ('SMS_TUR_SPIKES', 'REFLECT', 0.15, 0, 0, None, 'spikes', 0xE8DCC0, '가시 세우기', 'Raise Spikes'),
  ('SMS_TUR_SNAP', 'ON_HIT', 0.2, 2, 0, 'Cripple', 'teeth', 0xA0C070, '꽉 물기', 'Snap'),
  ('SMS_TUR_SLOW', 'HEAL_SELF', 0.45, 0.2, 40, None, 'heartplus', 0x80A050, '느긋한 휴식', 'Slow Rest'),
  ('SMS_TUR_THORN', 'THORN_AURA', 0.2, 0, 0, None, 'scrapspike', 0xC0B080, '가시 둘레', 'Thorn Ring')]),
 ('SAPLING', 'MELEE', [
  ('SMS_SAP_ROOT', 'ON_HIT', 0.25, 2, 0, 'Roots', 'chain', 0x80B060, '뿌리 감기', 'Root Grab'),
  ('SMS_SAP_BARK', 'STAT_DR', 3, 3, 0, None, 'plate', 0x9A7048, '나무껍질', 'Bark Skin'),
  ('SMS_SAP_SUN', 'REGEN', 3, 0, 0, None, 'lotus', 0xC0E070, '햇볕 쬐기', 'Sunbathe'),
  ('SMS_SAP_BRANCH', 'CLEAVE', 0.3, 0, 0, None, 'wind', 0x70A050, '가지 휘두르기', 'Branch Sweep'),
  ('SMS_SAP_GROVE', 'PULSE_DEBUFF', 2, 3, 28, 'Roots', 'quake', 0x608840, '숲의 손길', 'Grove Grasp')]),
 ('FROG_KNIGHT', 'MELEE', [
  ('SMS_FROG_TONGUE', 'PULL', 3, 0, 14, None, 'lips', 0xF08090, '혀 낚아채기', 'Tongue Lash'),
  ('SMS_FROG_PAD', 'BARRIER', 0.12, 0, 32, None, 'shield', 0x70C070, '연잎 방패', 'Lily Shield'),
  ('SMS_FROG_LEAP', 'DASH', 4, 1.04, 15, None, 'dive', 0x90D080, '개구리 뜀', 'Frog Leap'),
  ('SMS_FROG_RIPOSTE', 'COUNTER', 0.21, 0.52, 0, None, 'crossswords', 0xB0E0A0, '기사의 응수', 'Knightly Riposte'),
  ('SMS_FROG_SLIME', 'ON_HIT', 0.25, 2, 0, 'Vertigo', 'drops', 0x60A060, '미끈 점액', 'Slick Mucus')]),
 ('COCKATRICE', 'MELEE', [
  ('SMS_COCK_PECK', 'ON_HIT', 0.15, 1, 0, 'Paralysis', 'finger', 0xF0D060, '석화 부리', 'Stone Beak'),
  ('SMS_COCK_GLARE', 'PULSE_DEBUFF', 2, 2, 28, 'Cripple', 'eye', 0x90D070, '굳히는 눈빛', 'Stiffening Glare'),
  ('SMS_COCK_TAIL', 'ON_HIT', 0.3, 0, 0, 'Poison', 'fangdrop', 0x70A080, '뱀 꼬리', 'Serpent Tail'),
  ('SMS_COCK_CROW', 'TAUNT', 3, 0, 18, None, 'megaphone', 0xE04030, '꼬끼오', 'Crow'),
  ('SMS_COCK_WING', 'KNOCK', 0.3, 0, 7, None, 'wing', 0xD0A060, '날개 치기', 'Wing Buffet')]),
 # ───── 3성
 ('LIZARDMAN', 'MELEE', [
  ('SMS_LIZ_REGEN', 'REGEN', 3, 0, 0, None, 'heartplus', 0x60C0A0, '도마뱀 재생', 'Lizard Regrowth'),
  ('SMS_LIZ_SLASH', 'CLEAVE', 0.3, 0, 0, None, 'sword', 0x80D0B0, '곡도 베기', 'Scimitar Arc'),
  ('SMS_LIZ_TAIL', 'KNOCK', 0.36, 0, 7, None, 'wave', 0x50A080, '꼬리 후리기', 'Tail Whip'),
  ('SMS_LIZ_SCALES', 'STAT_DR', 4, 3, 0, None, 'plate', 0x408870, '굳은 비늘', 'Hard Scales'),
  ('SMS_LIZ_SHED', 'SHED', 0.35, 0.21, 40, None, 'skin', 0xB0E0C0, '탈피', 'Molt')]),
 ('ROCK_GOLEM', 'MELEE', [
  ('SMS_RGOLEM_CRUSH', 'ON_HIT', 0.1, 1, 0, 'Paralysis', 'bigfist', 0xC08060, '바위 주먹', 'Boulder Fist'),
  ('SMS_RGOLEM_CRYSTAL', 'REFLECT', 0.12, 0, 0, None, 'crystal', 0xA088F0, '수정 박힌 몸', 'Crystal Studs'),
  ('SMS_RGOLEM_QUAKE', 'PULSE_DAMAGE', 1, 0.7, 20, 'Paralysis', 'quake2', 0xA06848, '대지 강타', 'Earth Smash'),
  ('SMS_RGOLEM_ANCHOR', 'DMG_REDUCE', 0.12, 0, 0, None, 'stone', 0x906050, '뿌리박기', 'Anchor'),
  ('SMS_RGOLEM_GUARD', 'TAUNT', 4, 0, 15, None, 'pillar', 0xD09878, '수호 자세', 'Guard Stance')]),
 ('MAGITECH', 'RANGED', [
  ('SMS_MAGI_ARC', 'CHAIN', 0.24, 0.35, 0, None, 'bolt', 0x80D0FF, '전격 아크', 'Arc'),
  ('SMS_MAGI_LENS', 'RANGED_BONUS', 0.18, 3, 0, None, 'crosshair', 0xA0E8FF, '조준 렌즈', 'Targeting Lens'),
  ('SMS_MAGI_SHIELD', 'BARRIER', 0.14, 0, 32, None, 'circuit', 0x60A0E0, '역장', 'Force Field'),
  ('SMS_MAGI_OVERLOAD', 'ON_HIT', 0.1, 1, 0, 'Paralysis', 'plug', 0xFFF080, '과부하', 'Overload'),
  ('SMS_MAGI_REPAIR', 'HEAL_SELF', 0.4, 0.21, 38, None, 'wrench', 0xD8B070, '자가 수리', 'Self Repair')]),
 ('ELF_ARCHER', 'RANGED', [
  ('SMS_ELF_EYE', 'RANGED_BONUS', 0.18, 3, 0, None, 'aim', 0xA0E090, '엘프의 눈', 'Elven Eye'),
  ('SMS_ELF_VOLLEY', 'BARRAGE', 1.35, 0, 12, None, 'arrows', 0x80C070, '연속 사격', 'Volley'),
  ('SMS_ELF_STEP', 'STAT_EVA', 4, 3, 0, None, 'feather', 0xC0F0B0, '바람 걸음', 'Wind Step'),
  ('SMS_ELF_PIN', 'ON_HIT', 0.24, 3, 0, 'Cripple', 'barb', 0x90B080, '발 묶는 화살', 'Pinning Arrow'),
  ('SMS_ELF_SONG', 'HEAL_ALLY', 0.08, 0, 26, None, 'note', 0xE0FFD0, '숲의 노래', 'Forest Song')]),
 ('ORC_WARRIOR', 'MELEE', [
  ('SMS_ORC_RAGE', 'LOW_HP_DMG', 0.24, 0, 0, None, 'angry', 0xE05030, '피의 분노', 'Blood Rage'),
  ('SMS_ORC_AXE', 'CLEAVE', 0.32, 0, 0, None, 'hammer', 0xA0B080, '도끼 휩쓸기', 'Axe Sweep'),
  ('SMS_ORC_ROAR', 'PULSE_DEBUFF', 2, 4, 28, 'Weakness', 'shout', 0x90A060, '전쟁 함성', 'War Roar'),
  ('SMS_ORC_THICK', 'STAT_HP', 0.15, 0, 0, None, 'heartplus', 0x80A050, '두꺼운 가죽', 'Thick Hide'),
  ('SMS_ORC_FEAST', 'KILL_HEAL', 0.1, 0, 0, None, 'bone', 0xD0B090, '승리의 포효', 'Victory Howl')]),
 ('CENTAUR', 'RANGED', [
  ('SMS_CEN_GALLOP', 'HASTE_ON_HIT', 0, 3, 12, None, 'boot', 0xC89060, '질주 사격', 'Gallop Shot'),
  ('SMS_CEN_HOOF', 'KNOCK', 0.36, 0, 7, None, 'ram', 0xA07040, '말발굽', 'Hoof Kick'),
  ('SMS_CEN_LEG', 'ON_HIT', 0.26, 3, 0, 'Cripple', 'barb', 0xD0A070, '다리 노리기', 'Leg Shot'),
  ('SMS_CEN_PLAINS', 'RANGED_BONUS', 0.18, 3, 0, None, 'arrows', 0xE0C080, '초원의 활', 'Plains Bow'),
  ('SMS_CEN_STAMINA', 'STAT_HP', 0.12, 0, 0, None, 'heartplus', 0xB08050, '말의 체력', 'Horse Stamina')]),
 ('SALAMANDER', 'MID', [
  ('SMS_SAL_SCORCH', 'ON_HIT', 0.22, 0, 0, 'Burning', 'fistfire', 0xFF7030, '그슬리기', 'Scorch'),
  ('SMS_SAL_BLAZE', 'PULSE_DAMAGE', 1, 0.6, 22, 'Burning', 'burst', 0xF05020, '불꽃 꼬리', 'Blaze Tail'),
  ('SMS_SAL_HEAT', 'RANGED_BONUS', 0.15, 2, 0, None, 'orb', 0xFFA050, '열기 모으기', 'Gather Heat'),
  ('SMS_SAL_MAGMA', 'STAT_DR', 3, 3, 0, None, 'plate', 0xC04020, '용암 비늘', 'Magma Scales'),
  ('SMS_SAL_SPIT', 'SPIT', 5, 0.7, 7, 'Burning', 'drops', 0xFFC060, '불침 뱉기', 'Fire Spit')]),
 ('DARK_ELF', 'MELEE', [
  ('SMS_DELF_SHADOW', 'AMBUSH', 0.3, 0, 0, None, 'moon', 0x9080C0, '그림자 기습', 'Shadow Ambush'),
  ('SMS_DELF_VEIN', 'ON_HIT', 0.28, 0, 0, 'Bleeding', 'blooddrop', 0xE04060, '급소 베기', 'Vein Cut'),
  ('SMS_DELF_FADE', 'STEALTH_KILL', 0, 3, 0, None, 'smoke', 0x605080, '달빛에 숨기', 'Moonfade'),
  ('SMS_DELF_DANCE', 'STAT_EVA', 4, 3, 0, None, 'feather', 0xB0A0E0, '칼춤 걸음', 'Blade Dance'),
  ('SMS_DELF_FINISH', 'EXECUTE', 0.3, 0.35, 0, None, 'crossswords', 0xD0C0F0, '마무리 일격', 'Coup de Grace')]),
 # ───── 4성
 ('MONOLITH_GOLEM', 'MELEE', [
  ('SMS_MONO_BULWARK', 'DMG_REDUCE', 0.14, 0, 0, None, 'pillar', 0x8890A8, '거석 방벽', 'Monolith Bulwark'),
  ('SMS_MONO_RUNE', 'THORN_AURA', 0.22, 0, 0, None, 'circuit', 0x70F0E0, '룬 맥동', 'Rune Pulse'),
  ('SMS_MONO_GUARD', 'SHIELD_TAMER', 0.1, 0, 32, None, 'shieldwall', 0xA0A8C0, '수호의 거석', 'Guardian Stone'),
  ('SMS_MONO_QUAKE', 'PULSE_DAMAGE', 1, 0.75, 20, 'Paralysis', 'quake2', 0x606880, '대지 진동', 'Ground Quake'),
  ('SMS_MONO_TAUNT', 'TAUNT', 4, 0, 15, None, 'exclaim', 0xC0C8E0, '우뚝 서기', 'Tower Over')]),
 ('MINOTAUR', 'MELEE', [
  ('SMS_MINO_GORE', 'DASH', 4, 1.12, 15, None, 'horns', 0xB07040, '뿔 돌진', 'Horn Charge'),
  ('SMS_MINO_AXE', 'CLEAVE', 0.36, 0, 0, None, 'hammer', 0xC8C8D0, '쌍날 도끼', 'Labrys Sweep'),
  ('SMS_MINO_RAGE', 'LOW_HP_DMG', 0.24, 0, 0, None, 'angry', 0xE04020, '미궁의 분노', 'Labyrinth Rage'),
  ('SMS_MINO_STOMP', 'KNOCK', 0.42, 0, 8, None, 'boot', 0x906040, '발 구르기', 'Stomp'),
  ('SMS_MINO_FEAST', 'KILL_FRENZY', 0.09, 10, 0, None, 'bone', 0xD09060, '피 맛', 'Taste of Blood')]),
 ('HARPY', 'MELEE', [
  ('SMS_HARP_TALON', 'ON_HIT', 0.28, 0, 0, 'Bleeding', 'claw', 0xE0A060, '발톱 할퀴기', 'Talon Rake'),
  ('SMS_HARP_DIVE', 'DASH', 5, 1.04, 14, None, 'dive', 0xC09060, '급강하', 'Dive'),
  ('SMS_HARP_SHRIEK', 'PULSE_DEBUFF', 2, 3, 26, 'Vertigo', 'sonic', 0xD080C0, '날카로운 비명', 'Shriek'),
  ('SMS_HARP_GUST', 'KNOCK', 0.3, 0, 6, None, 'wind', 0xE0D0B0, '날갯바람', 'Wing Gust'),
  ('SMS_HARP_SKY', 'STAT_EVA', 4, 3, 0, None, 'feather', 0xF0E0C0, '하늘의 몸놀림', 'Sky Dance')]),
 ('SIREN', 'RANGED', [
  ('SMS_SIR_LULL', 'ON_HIT', 0.2, 2, 0, 'Vertigo', 'music', 0xD090F0, '홀리는 노래', 'Luring Song'),
  ('SMS_SIR_CHARM', 'PULSE_DEBUFF', 2, 3, 30, 'Charm', 'heartarrow', 0xFF80C0, '세이렌의 선율', 'Siren Melody'),
  ('SMS_SIR_ECHO', 'DOUBLE', 0.17, 0.42, 0, None, 'note', 0xB070E0, '메아리', 'Echo'),
  ('SMS_SIR_TIDE', 'BARRIER', 0.12, 0, 32, None, 'bubbles', 0x70C0E0, '물결 장막', 'Tide Veil'),
  ('SMS_SIR_HIGH', 'RANGED_BONUS', 0.15, 2, 0, None, 'megaphone', 0xF0C0FF, '고음', 'High Note')]),
 ('MERMAID', 'SPECIAL', [
  ('SMS_MER_HEAL', 'HEAL_ALLY', 0.12, 0, 24, None, 'heartplus', 0x80E0D0, '바다의 치유', 'Ocean Mend'),
  ('SMS_MER_BUBBLE', 'SHIELD_TAMER', 0.1, 0, 30, None, 'bubbles', 0xA0E0FF, '물방울 보호막', 'Bubble Guard'),
  ('SMS_MER_WAVE', 'KNOCK', 0.3, 0, 7, None, 'wave', 0x50B0C0, '파도 밀기', 'Wave Push'),
  ('SMS_MER_PEARL', 'REGEN', 3, 0, 0, None, 'orb', 0xF0F0FF, '진주의 숨결', 'Pearl Breath'),
  ('SMS_MER_CHILL', 'PULSE_DEBUFF', 2, 3, 26, 'Chill', 'snow', 0x60A0E0, '심해의 냉기', 'Abyssal Chill')]),
 ('GRIFFIN', 'MELEE', [
  ('SMS_GRIF_DIVE', 'DASH', 5, 1.12, 15, None, 'dive', 0xE0C080, '하늘 강하', 'Sky Dive'),
  ('SMS_GRIF_TALON', 'HIT_EXTRA', 0.3, 0.35, 0, None, 'claw', 0xC09050, '사자 발톱', 'Lion Claw'),
  ('SMS_GRIF_SCREECH', 'PULSE_DEBUFF', 2, 2, 26, 'Paralysis', 'sonic', 0xF0F0E0, '독수리 외침', 'Eagle Screech'),
  ('SMS_GRIF_WINGS', 'STAT_EVA', 4, 3, 0, None, 'wing', 0xA07040, '큰 날개', 'Great Wings'),
  ('SMS_GRIF_PRIDE', 'BONUS_VS', 0.2, 0, 0, 'Paralysis', 'target', 0xFFD060, '왕의 사냥', "King's Hunt")]),
 ('UNICORN', 'SPECIAL', [
  ('SMS_UNI_HORN', 'HEAL_ALLY', 0.12, 0, 24, None, 'horn', 0xFFE0A0, '치유의 뿔', 'Healing Horn'),
  ('SMS_UNI_PURE', 'SHIELD_TAMER', 0.1, 0, 30, None, 'aura', 0xF0F0FF, '순백의 가호', 'Pure Ward'),
  ('SMS_UNI_RAINBOW', 'PULSE_DEBUFF', 2, 3, 28, 'Blindness', 'prism', 0xF0A0E0, '무지개 빛', 'Rainbow Flash'),
  ('SMS_UNI_CHARGE', 'DASH', 4, 1.08, 15, None, 'lance', 0xE0E0F0, '뿔 돌격', 'Horn Charge'),
  ('SMS_UNI_GRACE', 'REGEN', 3, 0, 0, None, 'heartplus', 0xC0F0C0, '성스러운 기운', 'Holy Grace')]),
 ('DULLAHAN', 'MELEE', [
  ('SMS_DUL_DREAD', 'ON_HIT', 0.15, 3, 0, 'Terror', 'ghost', 0x80F0C0, '공포의 칼날', 'Dread Blade'),
  ('SMS_DUL_SOUL', 'HIT_HEAL', 0.1, 0, 0, None, 'soul', 0x60E0A0, '넋 거두기', 'Reap Soul'),
  ('SMS_DUL_UNDYING', 'LAST_STAND', 0, 2, 0, None, 'helm', 0x707890, '죽지 않는 기사', 'Deathless Knight'),
  ('SMS_DUL_WAIL', 'PULSE_DEBUFF', 2, 3, 30, 'Terror', 'skull', 0xC0D0E0, '머리의 울음', 'Head Wail'),
  ('SMS_DUL_EXECUTE', 'EXECUTE', 0.3, 0.4, 0, None, 'bonesword', 0xA0B0C0, '목 베기', 'Behead')]),
 # ───── 5성 전설
 ('ASTREA', 'MELEE', [
  ('SMS_AST_FLASH', 'DOUBLE', 0.2, 0.5, 0, None, 'sword', 0xE8F4FF, '섬광 이연격', 'Flash Twin Cut'),
  ('SMS_AST_CLEAVE', 'CLEAVE', 0.4, 0, 0, None, 'crossswords', 0xC0D8FF, '천 개의 전장', 'Thousand Fields'),
  ('SMS_AST_PARRY', 'COUNTER', 0.25, 0.6, 0, None, 'shield', 0x90B0F0, '흘려 베기', 'Parry Cut'),
  ('SMS_AST_FOCUS', 'STAT_ACC', 4, 2, 0, None, 'aim', 0xFFFFFF, '검성의 눈', 'Saint\'s Eye'),
  ('SMS_AST_FINISH', 'EXECUTE', 0.35, 0.4, 0, None, 'lance', 0xF0E0A0, '일섬', 'Single Flash')]),
 ('LUNARIS', 'RANGED', [
  ('SMS_LUN_STAR', 'RANGED_BONUS', 0.2, 2, 0, None, 'twosparks', 0xFFF0A0, '별빛 집속', 'Starlight Focus'),
  ('SMS_LUN_METEOR', 'PULSE_DAMAGE', 1, 0.8, 22, 'Blindness', 'burst', 0xB090FF, '작은 유성', 'Small Meteor'),
  ('SMS_LUN_TWIN', 'DOUBLE', 0.2, 0.45, 0, None, 'moon', 0xD0C0FF, '쌍둥이 별', 'Twin Stars'),
  ('SMS_LUN_VEIL', 'BARRIER', 0.15, 0, 30, None, 'veil', 0x8060C0, '밤하늘 장막', 'Night Veil'),
  ('SMS_LUN_CURSE', 'ON_HIT', 0.25, 4, 0, 'Hex', 'hexstar', 0xA070E0, '별자리 저주', 'Constellation Hex')]),
 ('ELYSIA', 'SPECIAL', [
  ('SMS_ELY_PRAYER', 'HEAL_ALLY', 0.14, 0, 22, None, 'cross', 0xFFF0C0, '성녀의 기도', 'Saint\'s Prayer'),
  ('SMS_ELY_SANCT', 'SHIELD_TAMER', 0.12, 0, 28, None, 'aura', 0xFFE8A0, '성역', 'Sanctuary'),
  ('SMS_ELY_LIGHT', 'PULSE_DEBUFF', 2, 3, 26, 'Blindness', 'flash', 0xFFFFE0, '성광', 'Holy Light'),
  ('SMS_ELY_GRACE', 'REGEN', 2, 0, 0, None, 'heartplus', 0xF0FFD0, '은총', 'Grace'),
  ('SMS_ELY_SMITE', 'BONUS_VS', 0.25, 0, 0, 'Blindness', 'staff', 0xE8C060, '심판', 'Judgement')]),
 ('GARON', 'MELEE', [
  ('SMS_GAR_SLAY', 'BONUS_VS', 0.2, 0, 0, 'Vulnerable', 'target', 0xE04030, '용사냥꾼의 눈', 'Slayer\'s Eye'),
  ('SMS_GAR_GREAT', 'CLEAVE', 0.4, 0, 0, None, 'sword', 0xD0D8E8, '대검 휩쓸기', 'Greatsword Sweep'),
  ('SMS_GAR_SCAR', 'LOW_HP_DMG', 0.25, 0, 0, None, 'grit', 0xC04030, '흉터의 기억', 'Scar Memory'),
  ('SMS_GAR_ARMOR', 'DMG_REDUCE', 0.12, 0, 0, None, 'plate', 0x909AB0, '용비늘 갑옷', 'Dragonscale Armor'),
  ('SMS_GAR_BREAK', 'ON_HIT', 0.3, 3, 0, 'Vulnerable', 'hammer', 0xFF8050, '갑주 깨기', 'Armor Break')]),
 ('SILPHINA', 'RANGED', [
  ('SMS_SIL_GALE', 'BARRAGE', 1.4, 0, 10, None, 'arrows', 0x80F0E0, '폭풍 연사', 'Gale Barrage'),
  ('SMS_SIL_WIND', 'RANGED_BONUS', 0.2, 3, 0, None, 'wind', 0xC0FFF0, '바람 실은 화살', 'Wind-Borne Arrow'),
  ('SMS_SIL_STEP', 'STAT_EVA', 5, 3, 0, None, 'feather', 0xE0FFF8, '질풍 걸음', 'Gale Step'),
  ('SMS_SIL_BOLT', 'CHAIN', 0.25, 0.4, 0, None, 'bolt', 0xA0E0FF, '뇌전 화살', 'Thunder Arrow'),
  ('SMS_SIL_PIN', 'ON_HIT', 0.25, 2, 0, 'Roots', 'barb', 0x60C0B0, '꿰뚫어 박기', 'Pinning Shot')]),
 ('BARKAN', 'MELEE', [
  ('SMS_BAR_WALL', 'TAUNT', 5, 0, 14, None, 'shieldwall', 0x7090D0, '철벽', 'Iron Wall'),
  ('SMS_BAR_GUARD', 'SHIELD_TAMER', 0.12, 0, 28, None, 'shieldperson', 0xF0D070, '주군 수호', 'Lord\'s Guard'),
  ('SMS_BAR_BASH', 'KNOCK', 0.42, 0, 7, None, 'shield', 0xA0B0D0, '방패 밀치기', 'Shield Bash'),
  ('SMS_BAR_HOLD', 'DMG_REDUCE', 0.15, 0, 0, None, 'pillar', 0xC0C8E0, '성문 지키기', 'Hold the Gate'),
  ('SMS_BAR_SPIKE', 'REFLECT', 0.18, 0, 0, None, 'spikes', 0xE0E8F0, '가시 방패', 'Spiked Shield')]),
 ('KAEL', 'MID', [
  ('SMS_KAEL_TWIN', 'DOUBLE', 0.2, 0.45, 0, None, 'crossswords', 0xB080F0, '쌍단검', 'Twin Daggers'),
  ('SMS_KAEL_VEIN', 'ON_HIT', 0.32, 0, 0, 'Bleeding', 'blooddrop', 0xE03050, '핏줄 긋기', 'Open Veins'),
  ('SMS_KAEL_SHADOW', 'AMBUSH', 0.36, 0, 0, None, 'smoke', 0x6050A0, '그림자 습격', 'Shadow Strike'),
  ('SMS_KAEL_VANISH', 'STEALTH_KILL', 0, 4, 0, None, 'darkeye2', 0x404070, '사라지기', 'Vanish'),
  ('SMS_KAEL_MARK', 'MARK', 0.2, 6, 0, None, 'eyetarget', 0xD060F0, '죽음의 표식', 'Death Mark')]),
 ('FREYA', 'RANGED', [
  ('SMS_FRE_ICE', 'ON_HIT', 0.35, 3, 0, 'Chill', 'snow', 0xC0F0FF, '얼음 화살', 'Ice Arrow'),
  ('SMS_FRE_BLIZZ', 'PULSE_DAMAGE', 1, 0.75, 22, 'Chill', 'crystal', 0x90D8FF, '눈보라', 'Blizzard'),
  ('SMS_FRE_CROWN', 'BARRIER', 0.15, 0, 30, None, 'crystalplus', 0xE0F8FF, '얼음 왕관', 'Ice Crown'),
  ('SMS_FRE_SHARD', 'BONUS_VS', 0.22, 0, 0, 'Chill', 'prism', 0xA0E0FF, '얼어붙은 적', 'Frozen Prey'),
  ('SMS_FRE_FROST', 'PULSE_DEBUFF', 2, 2, 28, 'Roots', 'quake', 0x70B0E0, '서리 족쇄', 'Frost Shackle')]),
]

# 소환수 계통 공용 기술 (수수한 능력 상승): (enum, 배울 레벨, 점수, tpl, a, b, 한국어, 영어, glyph, color)
SHARED = {
 'MELEE': [
  ('SMK_M_POWER', 1, 1, 'STAT_DMG', 0.1, 0, '힘 단련', 'Strength Drill', 'fist', 0xFF9A7A),
  ('SMK_M_GUARD', 1, 1, 'STAT_DR', 2, 4, '단단한 몸', 'Sturdy Body', 'shield', 0x8AC8FF),
  ('SMK_M_VIGOR', 6, 2, 'STAT_HP', 0.15, 0, '체력 단련', 'Vigor', 'heartplus', 0x8AF08A),
  ('SMK_M_SENSE', 10, 2, 'STAT_ACC', 3, 3, '전투 감각', 'Battle Sense', 'aim', 0xFFC86A),
  ('SMK_M_STEADY', 14, 3, 'DMG_REDUCE', 0.08, 0, '굳건함', 'Steadfast', 'pillar', 0xC0C8E0)],
 'RANGED': [
  ('SMK_R_AIM', 1, 1, 'STAT_ACC', 3, 3, '정조준', 'Steady Aim', 'aim', 0xFFC86A),
  ('SMK_R_STEP', 1, 1, 'STAT_EVA', 3, 3, '몸놀림', 'Footwork', 'feather', 0x8AC8FF),
  ('SMK_R_RANGE', 6, 2, 'RANGED_BONUS', 0.12, 2, '원거리 숙련', 'Range Drill', 'crosshair', 0xFFE080),
  ('SMK_R_POWER', 10, 2, 'STAT_DMG', 0.08, 0, '힘 단련', 'Strength Drill', 'fist', 0xFF9A7A),
  ('SMK_R_VIGOR', 14, 3, 'STAT_HP', 0.12, 0, '체력 단련', 'Vigor', 'heartplus', 0x8AF08A)],
 'SPECIAL': [
  ('SMK_S_STEP', 1, 1, 'STAT_EVA', 3, 3, '몸놀림', 'Footwork', 'feather', 0x8AC8FF),
  ('SMK_S_WARD', 1, 1, 'DMG_REDUCE', 0.06, 0, '마력 보호', 'Mana Ward', 'aura', 0xC8A0FF),
  ('SMK_S_VIGOR', 6, 2, 'STAT_HP', 0.15, 0, '체력 단련', 'Vigor', 'heartplus', 0x8AF08A),
  ('SMK_S_GUARD', 10, 2, 'STAT_DR', 2, 4, '단단한 몸', 'Sturdy Body', 'shield', 0xA0B0D0),
  ('SMK_S_REST', 14, 3, 'REGEN', 6, 0, '회복력', 'Resilience', 'lotus', 0x70F070)],
 'MID': [
  ('SMK_X_SENSE', 1, 1, 'STAT_ACC', 3, 3, '거리 재기', 'Gauge Distance', 'crosshair', 0xFFC86A),
  ('SMK_X_GUARD', 1, 1, 'STAT_DR', 2, 4, '단단한 몸', 'Sturdy Body', 'shield', 0x8AC8FF),
  ('SMK_X_VIGOR', 6, 2, 'STAT_HP', 0.13, 0, '체력 단련', 'Vigor', 'heartplus', 0x8AF08A),
  ('SMK_X_POWER', 10, 2, 'STAT_DMG', 0.09, 0, '힘 단련', 'Strength Drill', 'fist', 0xFF9A7A),
  ('SMK_X_FLOW', 14, 3, 'STAT_EVA', 3, 3, '치고 빠지기', 'Hit and Run', 'wind', 0x9AE8C0)],
}
