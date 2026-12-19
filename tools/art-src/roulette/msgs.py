# 하이 롤러 문구 (한/영). 실행: python3 msgs.py
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'

KO_A = {
 'actors.hero.herosubclass.high_roller': '하이 롤러',
 'actors.hero.herosubclass.high_roller_short_desc': '_하이 롤러_는 적 _10마리_를 쓰러뜨릴 때마다 _룰렛_을 돌려, 바늘이 멈춘 칸의 _전투 버프_를 받습니다.',
 'actors.hero.herosubclass.high_roller_desc': '하이 롤러는 쓰러뜨린 적 _10마리_마다 _룰렛_을 한 번 돌릴 수 있습니다. 무엇으로 쓰러뜨렸든 세며, _보스_를 쓰러뜨리면 1번 더, 전직하면 기념으로 1번을 받습니다.\n\n오른쪽 아래 _룰렛 버튼_을 누르면 판이 돌기 시작하고, _누르는 순간_ 바늘 아래에 있던 칸의 버프를 받습니다. 나쁜 칸은 없습니다.\n\n_맹공_ 피해 +30% · _질풍_ 공격 속도 +50% · _철벽_ 최대 체력 25% 보호막 · _정조준_ 명중 +50% · _그림자 걸음_ 회피 +50% · _급소_ 25% 확률로 피해 2배 · _흡혈_ 준 피해의 20% 회복 (모두 20턴)\n\n좁은 금빛 _잭팟_ 칸에 멈추면 서로 다른 버프 _세 가지_를 한꺼번에 받습니다. 룰렛을 돌리는 데는 1턴이 걸립니다.',
 'actors.hero.talent.steady_hand.title': '침착한 손',
 'actors.hero.talent.steady_hand.desc': '_+1:_ 하이 롤러의 룰렛이 _15%_ 느리게 돌아 원하는 칸에 멈추기 쉬워집니다.\n\n_+2:_ _30%_ 느리게.\n\n_+3:_ _45%_ 느리게.',
 'actors.hero.talent.double_down.title': '더블 다운',
 'actors.hero.talent.double_down.desc': '_+1:_ 룰렛 버프의 지속 시간과 철벽 보호막이 _25%_ 늘어납니다.\n\n_+2:_ _50%_.\n\n_+3:_ _75%_.',
 'actors.hero.talent.let_it_ride.title': '렛 잇 라이드',
 'actors.hero.talent.let_it_ride.desc': '_+1:_ 룰렛 버프가 걸려 있는 동안 쓰러뜨린 적은 _33%_ 확률로 _두 마리_로 셉니다.\n\n_+2:_ _67%_ 확률.\n\n_+3:_ 언제나 두 마리로 셉니다.',
 'actors.buffs.roulettespins.name': '룰렛',
 'actors.buffs.roulettespins.desc': '쓰러뜨린 적으로 모은 룰렛 횟수입니다. 오른쪽 아래 룰렛 버튼으로 돌립니다.\n\n남은 횟수: _%1$d_\n다음 횟수까지: 적 %2$d/%3$d',
 'actors.buffs.roulettespins.gain': '룰렛 +%d',
 'actors.buffs.roulettespins.welcome': '전직 기념으로 룰렛을 1번 돌릴 수 있습니다! 오른쪽 아래 룰렛 버튼을 눌러 보세요.',
 'actors.buffs.roulettespins.boss_spin': '보스를 쓰러뜨려 룰렛을 1번 더 돌릴 수 있습니다!',
 'actors.buffs.roulettespins.jackpot': '잭팟! 버프 세 가지를 한꺼번에 받습니다!',
 'actors.buffs.roulettespins.got': '%1$s: %2$s',
 'actors.buffs.roulettespins.crit': '급소!',
 'actors.buffs.roulettespins.action_name': '룰렛',
 'actors.buffs.roulettespins.boon_desc': '하이 롤러의 룰렛에서 얻은 버프입니다.\n\n%1$s\n\n남은 턴: %2$s',
 'actors.buffs.roulettespins.s_power': '맹공',
 'actors.buffs.roulettespins.s_swift': '질풍',
 'actors.buffs.roulettespins.s_guard': '철벽',
 'actors.buffs.roulettespins.s_focus': '정조준',
 'actors.buffs.roulettespins.s_dodge': '그림자 걸음',
 'actors.buffs.roulettespins.s_crit': '급소',
 'actors.buffs.roulettespins.s_leech': '흡혈',
 'actors.buffs.roulettespins.s_jackpot': '잭팟',
 'actors.buffs.roulettespins.e_power': '주는 피해 +30%',
 'actors.buffs.roulettespins.e_swift': '공격 속도 +50%',
 'actors.buffs.roulettespins.e_guard': '최대 체력 25%의 보호막',
 'actors.buffs.roulettespins.e_focus': '명중 +50%',
 'actors.buffs.roulettespins.e_dodge': '회피 +50%',
 'actors.buffs.roulettespins.e_crit': '공격이 25% 확률로 피해 2배',
 'actors.buffs.roulettespins.e_leech': '준 피해의 20%만큼 체력 회복',
 'actors.buffs.roulettespins.e_jackpot': '서로 다른 버프 세 가지를 한꺼번에',
}
EN_A = {
 'actors.hero.herosubclass.high_roller': 'high roller',
 'actors.hero.herosubclass.high_roller_short_desc': 'The _High Roller_ spins a _roulette_ every _10 enemies_ defeated, gaining the _combat buff_ the pointer lands on.',
 'actors.hero.herosubclass.high_roller_desc': 'The High Roller earns one _roulette spin_ for every _10 enemies_ defeated, however they fell. Defeating a _boss_ grants one more spin, and becoming a High Roller grants one to celebrate.\n\nPress the _roulette button_ at the bottom right and the wheel starts spinning. The sector under the pointer _at the moment you press_ is your reward. There are no bad sectors.\n\n_Onslaught_ +30% damage · _Gale_ +50% attack speed · _Bulwark_ shield of 25% max HP · _True Aim_ +50% accuracy · _Shadow Step_ +50% evasion · _Weak Spot_ 25% chance for double damage · _Leech_ heal 20% of damage dealt (all 20 turns)\n\nLanding on the narrow golden _Jackpot_ grants _three_ different buffs at once. Spinning takes 1 turn.',
 'actors.hero.talent.steady_hand.title': 'Steady Hand',
 'actors.hero.talent.steady_hand.desc': '_+1:_ The High Roller\'s roulette spins _15%_ slower, making it easier to stop where you want.\n\n_+2:_ _30%_ slower.\n\n_+3:_ _45%_ slower.',
 'actors.hero.talent.double_down.title': 'Double Down',
 'actors.hero.talent.double_down.desc': '_+1:_ Roulette buffs last _25%_ longer and the Bulwark shield is _25%_ stronger.\n\n_+2:_ _50%_.\n\n_+3:_ _75%_.',
 'actors.hero.talent.let_it_ride.title': 'Let It Ride',
 'actors.hero.talent.let_it_ride.desc': '_+1:_ While a roulette buff is active, defeated enemies have a _33%_ chance to count as _two_.\n\n_+2:_ _67%_ chance.\n\n_+3:_ They always count as two.',
 'actors.buffs.roulettespins.name': 'Roulette',
 'actors.buffs.roulettespins.desc': 'Roulette spins earned from defeated enemies. Use them with the roulette button at the bottom right.\n\nSpins: _%1$d_\nNext spin: enemies %2$d/%3$d',
 'actors.buffs.roulettespins.gain': '+%d spin',
 'actors.buffs.roulettespins.welcome': 'You get one roulette spin to celebrate your new path! Try the roulette button at the bottom right.',
 'actors.buffs.roulettespins.boss_spin': 'Defeating the boss earned you one more roulette spin!',
 'actors.buffs.roulettespins.jackpot': 'Jackpot! Three buffs at once!',
 'actors.buffs.roulettespins.got': '%1$s: %2$s',
 'actors.buffs.roulettespins.crit': 'Weak spot!',
 'actors.buffs.roulettespins.action_name': 'Roulette',
 'actors.buffs.roulettespins.boon_desc': 'A buff won on the High Roller\'s roulette.\n\n%1$s\n\nTurns remaining: %2$s',
 'actors.buffs.roulettespins.s_power': 'Onslaught',
 'actors.buffs.roulettespins.s_swift': 'Gale',
 'actors.buffs.roulettespins.s_guard': 'Bulwark',
 'actors.buffs.roulettespins.s_focus': 'True Aim',
 'actors.buffs.roulettespins.s_dodge': 'Shadow Step',
 'actors.buffs.roulettespins.s_crit': 'Weak Spot',
 'actors.buffs.roulettespins.s_leech': 'Leech',
 'actors.buffs.roulettespins.s_jackpot': 'Jackpot',
 'actors.buffs.roulettespins.e_power': '+30% damage dealt',
 'actors.buffs.roulettespins.e_swift': '+50% attack speed',
 'actors.buffs.roulettespins.e_guard': 'shield equal to 25% of max HP',
 'actors.buffs.roulettespins.e_focus': '+50% accuracy',
 'actors.buffs.roulettespins.e_dodge': '+50% evasion',
 'actors.buffs.roulettespins.e_crit': '25% chance for double damage',
 'actors.buffs.roulettespins.e_leech': 'heal 20% of damage dealt',
 'actors.buffs.roulettespins.e_jackpot': 'three different buffs at once',
}
KO_W = {
 'windows.wndroulette.title': '하이 롤러의 룰렛',
 'windows.wndroulette.info': '남은 횟수 %1$d · 다음까지 적 %2$d마리',
 'windows.wndroulette.stop': '멈춰!',
 'windows.wndroulette.again': '한 번 더',
 'windows.wndroulette.close': '닫기',
}
EN_W = {
 'windows.wndroulette.title': 'High Roller\'s Roulette',
 'windows.wndroulette.info': 'Spins %1$d · next in %2$d enemies',
 'windows.wndroulette.stop': 'Stop!',
 'windows.wndroulette.again': 'Spin again',
 'windows.wndroulette.close': 'Close',
}
set_keys(M + 'actors/actors_ko.properties', KO_A)
set_keys(M + 'actors/actors.properties', EN_A)
set_keys(M + 'windows/windows_ko.properties', KO_W)
set_keys(M + 'windows/windows.properties', EN_W)
print('ok')
