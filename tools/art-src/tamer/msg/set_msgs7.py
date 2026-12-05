import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/items/'
def get(path, key):
    for line in open(path, encoding='utf-8'):
        if line.startswith(key + '='): return line[len(key)+1:].rstrip('\n')
K = 'items.tamingcapsule.desc'
ko = get(M + 'items_ko.properties', K); en = get(M + 'items.properties', K)
o_ko = '(보스와 움직이지 못하는 몬스터는 제외).'
o_en = '(except bosses and monsters that cannot move).'
assert o_ko in ko and o_en in en
if '들고 있던 무기' not in ko: ko = ko.replace(o_ko, o_ko + ' 석상은 들고 있던 무기·갑옷을 그대로 지니고, 그 장비만큼 능력치가 더 오릅니다.')
if 'keep the weapon' not in en: en = en.replace(o_en, o_en + ' Statues keep the weapon and armor they held, and gain extra stats from that equipment.')
set_keys(M + 'items_ko.properties', {K: ko}); set_keys(M + 'items.properties', {K: en})
print('ok')
