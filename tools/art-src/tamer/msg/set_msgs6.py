import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
P = 'actors.mobs.tamerpartner.'
W = 'windows.wndtamer.'
set_keys(M + 'actors/actors_ko.properties', {P + 'info_gear': '장비 보너스: 공격력 +%1$d%%, 명중 +%2$d, 방어 +%3$d, 회피 +%4$d'})
set_keys(M + 'actors/actors.properties', {P + 'info_gear': 'Equipment bonus: damage +%1$d%%, accuracy +%2$d, armor +%3$d, evasion +%4$d'})
set_keys(M + 'windows/windows_ko.properties', {
 W + 'gear_head': '장비 (잡을 때 들고 있던 것)',
 W + 'gear_weapon': '장비 보너스: 공격력 +%1$d%%, 명중 +%2$d',
 W + 'gear_armor': '장비 보너스: 방어 +%1$d, 회피 +%2$d',
})
set_keys(M + 'windows/windows.properties', {
 W + 'gear_head': 'Equipment (held when caught)',
 W + 'gear_weapon': 'Equipment bonus: damage +%1$d%%, accuracy +%2$d',
 W + 'gear_armor': 'Equipment bonus: armor +%1$d, evasion +%2$d',
})
print('done')
