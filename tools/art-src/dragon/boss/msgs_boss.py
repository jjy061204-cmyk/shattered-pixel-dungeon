# 25층 붉은 고룡 보스 문구 (한/영)
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools'))
from setprops import set_keys

ROOT = os.path.join(HERE, '..', '..', '..', '..', 'core', 'src', 'main', 'assets', 'messages')
A = 'actors.mobs.reddragon.'
KO_A = {
    A+'name': '붉은 고룡',
    A+'desc': '벽화 속 맹약의 고룡입니다. 요그를 봉인하던 용이 긴 잠에서 깨어났지만, 그 꿈은 이미 요그의 타락에 물들었습니다. 진홍 비늘 틈으로 숨결의 불빛이 새어 나옵니다.\n\n몸이 5x5칸을 차지하며, 어디에 붙어 싸우느냐에 따라 공격이 다릅니다. 앞에서는 물고 불을 뿜고, 옆 앞쪽은 앞발로 할퀴고, 옆 뒤쪽은 날개로 밀쳐 내고, 뒤에서는 꼬리를 휘두릅니다. 모든 공격은 주홍빛 예고 칸을 먼저 보여 줍니다.\n\n체력이 줄어들 때마다 방 끝으로 날아가 방을 휩쓰는 브레스를 뿜습니다. 흰 대리석 기둥 뒤나 금빛 샘에 몸을 숨기십시오.',
    A+'notice': '...작은 것이 둥지에 들었구나. 꿈속의 목소리가 너를 태우라 하는구나!',
    A+'invulnerable': '하늘',
    A+'bite': '물기!',
    A+'cone': '불길!',
    A+'claw': '할퀴기!',
    A+'wing': '날개!',
    A+'tail': '꼬리!',
    A+'turn': '몸을 튼다',
    A+'fireball': '불덩이!',
    A+'inhale': '숨을 들이마신다!',
    A+'warn_first': '고룡이 주홍빛 칸을 노립니다. 다음 차례에 그 칸으로 공격이 들어옵니다!',
    A+'breath_warn': '고룡이 숨을 깊이 들이마십니다! 2턴 뒤 주홍빛 칸을 모두 불태웁니다. 기둥 뒤 그늘이나 금빛 샘으로 피하십시오!',
    A+'breath_again': '고룡이 다시 숨을 들이마십니다!',
    A+'flood': '둥지가 흔들리며 용암 수로가 넘치려 합니다!',
    A+'phase2': '고룡의 숨결에 달아오른 용암 수로가 끓어오릅니다.',
    A+'phase3': '고룡의 비늘 틈으로 보랏빛 핏줄이 번집니다. 타락한 공격에 맞으면 회복이 멈춥니다!',
    A+'phase4': '고룡이 분노합니다! 공격이 쉴 새 없이 몰아칩니다.',
    A+'corrupt': '그만... 내 꿈에서 나가라... 아니, 태워라! 모두 태워라!',
    A+'enrage': '맹약 따위...! 이 둥지와 함께 재가 되어라!',
    A+'defeated': '...검을... 든... 작은 자여... 이제야... 꿈에서... 깨는구나...',
    A+'kill': '붉은 고룡에게 짓밟혀 쓰러졌습니다...',
    A+'fire_kill': '고룡의 불길에 타 버렸습니다...',
    A+'breath_kill': '고룡의 브레스에 재가 되었습니다...',
    'actors.mobs.reddragon$part.name': '붉은 고룡',
    'actors.mobs.reddragon$part.desc': '붉은 고룡의 거대한 몸입니다.',
    'actors.mobs.reddragon$blight.name': '요그의 타락',
    'actors.mobs.reddragon$blight.desc': '타락한 고룡에게 맞아 보랏빛 기운이 몸에 스며들었습니다. 이 상태가 이어지는 동안 체력이 회복되지 않습니다.\n\n남은 시간: %s턴.',
}
EN_A = {
    A+'name': 'red elder dragon',
    A+'desc': 'The pact-dragon of the murals. The dragon that once kept Yog sealed has woken from its long sleep, but its dreams are already stained by Yog\'s corruption. The glow of its breath leaks between crimson scales.\n\nIts body fills 5x5 tiles, and it attacks differently depending on where you fight it. From the front it bites and spits fire, from the front flank it rakes with its claws, from the rear flank it beats you away with its wings, and from behind it sweeps its tail. Every attack is first shown with vermilion warning tiles.\n\nEach time it is badly hurt it flies to the edge of the room and unleashes a breath that sweeps the chamber. Take cover behind the white marble pillars or in the golden springs.',
    A+'notice': '...A little thing has entered my nest. The voice in my dreams tells me to burn you!',
    A+'invulnerable': 'airborne',
    A+'bite': 'bite!',
    A+'cone': 'flames!',
    A+'claw': 'claws!',
    A+'wing': 'wings!',
    A+'tail': 'tail!',
    A+'turn': 'turning',
    A+'fireball': 'fireball!',
    A+'inhale': 'inhaling!',
    A+'warn_first': 'The dragon is aiming at the vermilion tiles. Its attack will land there on its next turn!',
    A+'breath_warn': 'The dragon draws a deep breath! In 2 turns it will burn every vermilion tile. Hide behind a pillar or in a golden spring!',
    A+'breath_again': 'The dragon draws breath again!',
    A+'flood': 'The nest shakes and the lava channel is about to overflow!',
    A+'phase2': 'Heated by the dragon\'s breath, the lava channel begins to boil.',
    A+'phase3': 'Purple veins spread between the dragon\'s scales. Its corrupted attacks will stop your healing!',
    A+'phase4': 'The dragon is enraged! Its attacks come without pause.',
    A+'corrupt': 'Stop... get out of my dream... no, burn! Burn it all!',
    A+'enrage': 'The pact means nothing...! Turn to ash along with this nest!',
    A+'defeated': '...little one... with the sword... at last... I wake... from the dream...',
    A+'kill': 'You were trampled by the red elder dragon...',
    A+'fire_kill': 'You were burned by the dragon\'s flames...',
    A+'breath_kill': 'You were turned to ash by the dragon\'s breath...',
    'actors.mobs.reddragon$part.name': 'red elder dragon',
    'actors.mobs.reddragon$part.desc': 'The vast body of the red elder dragon.',
    'actors.mobs.reddragon$blight.name': 'Yog\'s corruption',
    'actors.mobs.reddragon$blight.desc': 'A blow from the corrupted dragon has seeped purple taint into your body. While it lasts, you cannot regain health.\n\nTurns remaining: %s.',
}
L = 'levels.dragonbosslevel.'
KO_L = {
    L+'entry': '거대한 둥지 한가운데에서 무언가가 숨을 쉽니다. 뜨거운 바람이 흰 대리석 위로 불어옵니다.',
    L+'pillar_breaks': '기둥이 무너져 내립니다!',
    L+'victory': '고룡이 쓰러지자 둥지 위쪽 금빛 감실이 열리며 아래로 내려가는 계단이 드러납니다. 보물 더미에서 금화가 쏟아져 나옵니다.',
    L+'pillar_name': '흰 대리석 기둥',
    L+'pillar_desc': '둥지를 받치는 굵은 흰 대리석 기둥입니다. 고룡의 브레스를 한두 번은 막아 줄 것 같습니다.',
    L+'cracked_pillar_name': '금 간 기둥',
    L+'cracked_pillar_desc': '브레스에 그을리고 금이 간 기둥입니다. 한 번 더 막으면 무너질 것입니다.',
    L+'hoard_name': '보물 더미',
    L+'hoard_desc': '고룡이 긴 세월 모아 온 금화와 장신구가 쌓여 있습니다. 고룡이 지키는 한 손댈 수 없습니다.',
    L+'nest_name': '둥지 고리',
    L+'nest_desc': '금줄을 박은 돌이 커다란 고리를 그립니다. 고룡이 몸을 말고 잠들던 자리입니다.',
    L+'spring_desc': '둥지 바닥에서 솟는 금빛 샘입니다. 물속에 들어가 있으면 브레스의 불길을 절반쯤 피하고 불이 붙지 않습니다.',
    L+'exit_desc': '금빛 감실 바닥에 열린 계단입니다. 아래에서 시공이 뒤틀리는 기척이 느껴집니다.',
}
EN_L = {
    L+'entry': 'Something breathes at the heart of the great nest. A hot wind blows across the white marble.',
    L+'pillar_breaks': 'The pillar collapses!',
    L+'victory': 'As the dragon falls, the golden alcove above the nest opens to reveal stairs leading down. Gold spills out of the treasure hoards.',
    L+'pillar_name': 'white marble pillar',
    L+'pillar_desc': 'A thick white marble pillar holding up the nest. It looks like it could block the dragon\'s breath once or twice.',
    L+'cracked_pillar_name': 'cracked pillar',
    L+'cracked_pillar_desc': 'A pillar scorched and cracked by the breath. It will collapse if it blocks one more.',
    L+'hoard_name': 'treasure hoard',
    L+'hoard_desc': 'Gold coins and jewelry the dragon has gathered over long ages. You can\'t touch them while the dragon stands guard.',
    L+'nest_name': 'nest ring',
    L+'nest_desc': 'Gold-inlaid stones trace a great ring. This is where the dragon slept, curled up.',
    L+'spring_desc': 'A golden spring welling up from the nest floor. Standing in it lets you avoid about half of the breath\'s flames, and you won\'t catch fire.',
    L+'exit_desc': 'Stairs opened in the floor of the golden alcove. You can feel space and time twisting below.',
}
set_keys(os.path.join(ROOT, 'actors', 'actors_ko.properties'), KO_A)
set_keys(os.path.join(ROOT, 'actors', 'actors.properties'), EN_A)
set_keys(os.path.join(ROOT, 'levels', 'levels_ko.properties'), KO_L)
set_keys(os.path.join(ROOT, 'levels', 'levels.properties'), EN_L)
print('ok')
