import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/items/'
def get(path, key):
    for line in open(path, encoding='utf-8'):
        if line.startswith(key + '='): return line[len(key)+1:].rstrip('\n')
K = 'items.tamingcapsule.desc'
ko = get(M + 'items_ko.properties', K); en = get(M + 'items.properties', K)
add_ko = ' 석상·미믹·망령·피라냐 같은 특수 몬스터와 퀘스트 몬스터도 잡을 수 있습니다(보스와 움직이지 못하는 몬스터는 제외). 쓰러지는 대신 주저앉는 수정 수호자는 주저앉은 동안 캡슐을 던지면 잡힙니다.'
add_en = ' Special monsters such as statues, mimics, wraiths and piranhas, and quest monsters, can be caught too (except bosses and monsters that cannot move). Crystal guardians collapse instead of dying; throw the capsule at one while it is down.'
first_ko = ko.index('\\n\\n'); first_en = en.index('\\n\\n')
if '석상·미믹' not in ko: ko = ko[:first_ko] + add_ko + ko[first_ko:]
if 'statues, mimics' not in en: en = en[:first_en] + add_en + en[first_en:]
set_keys(M + 'items_ko.properties', {K: ko})
set_keys(M + 'items.properties', {K: en})
print(ko[:330])
