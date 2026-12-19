# 운명의 룰렛(도박사 갑옷 기술) 칸·버프 문구 (한/영). 전직·특성·창 문구는 ../platinum/msgs.py. 실행: python3 msgs.py
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'

KO_A = {
 'actors.buffs.roulettespins.jackpot': '잭팟! 버프 세 가지를 한꺼번에 받습니다!',
 'actors.buffs.roulettespins.got': '%1$s: %2$s',
 'actors.buffs.roulettespins.crit': '급소!',
 'actors.buffs.roulettespins.boon_desc': '운명의 룰렛에서 얻은 버프입니다.\n\n%1$s\n\n남은 턴: %2$s',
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
 'actors.buffs.roulettespins.jackpot': 'Jackpot! Three buffs at once!',
 'actors.buffs.roulettespins.got': '%1$s: %2$s',
 'actors.buffs.roulettespins.crit': 'Weak spot!',
 'actors.buffs.roulettespins.boon_desc': 'A buff won on the Fate Roulette.\n\n%1$s\n\nTurns remaining: %2$s',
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
}
EN_W = {
}
set_keys(M + 'actors/actors_ko.properties', KO_A)
set_keys(M + 'actors/actors.properties', EN_A)
set_keys(M + 'windows/windows_ko.properties', KO_W)
set_keys(M + 'windows/windows.properties', EN_W)
print('ok')

# 12-20 룰렛 창 2판
set_keys(M + 'windows/windows_ko.properties', {'windows.wndroulette.title': '운명의 룰렛', 'windows.wndroulette.skip': '건너뛰기',
    'windows.wndroulette.close': '확인', 'windows.wndroulette.spinning': '두근두근... 판이 돌고 있습니다'})
set_keys(M + 'windows/windows.properties', {'windows.wndroulette.title': 'Fate Roulette', 'windows.wndroulette.skip': 'Skip',
    'windows.wndroulette.close': 'OK', 'windows.wndroulette.spinning': 'The wheel is spinning...'})
