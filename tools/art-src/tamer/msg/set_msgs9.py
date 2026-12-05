import sys
sys.path.insert(0, '/home/claude/work/tools')
from setprops import set_keys
M = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
def get(path, key):
    for line in open(path, encoding='utf-8'):
        if line.startswith(key + '='): return line[len(key)+1:].rstrip('\n')
set_keys(M + 'items/items_ko.properties', {'items.weapon.weapon.tamer_penalty': '(테이머는 무기를 다루는 힘이 %1$d 부족해, 모든 무기의 필요한 힘이 %1$d 높습니다.)'})
set_keys(M + 'items/items.properties', {'items.weapon.weapon.tamer_penalty': "(The Tamer is %1$d strength short with weapons, so every weapon's strength requirement is %1$d higher.)"})
H = 'actors.hero.heroclass.tamer_desc'
ko = get(M + 'actors/actors_ko.properties', H); en = get(M + 'actors/actors.properties', H)
o = '테이머 자신은 _장갑_을 끼고 싸웁니다.'
assert o in ko
if '힘이 2 부족' not in ko:
    ko = ko.replace(o, '테이머 자신은 _장갑_을 끼고 싸우지만 무기를 다루는 데 서툴러, 무기를 쓸 때는 _힘이 2 부족한 것으로_ 칩니다(모든 무기의 필요한 힘 +2).')
o = 'The Tamer herself fights with _gloves_.'
assert o in en
if '2 strength short' not in en:
    en = en.replace(o, "The Tamer herself fights with _gloves_, but she is clumsy with weapons: she counts as _2 strength short_ when using any weapon (every weapon's strength requirement +2).")
set_keys(M + 'actors/actors_ko.properties', {H: ko})
set_keys(M + 'actors/actors.properties', {H: en})
print('done')
