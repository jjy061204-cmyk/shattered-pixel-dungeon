# 소환사 소개 글 (12-25, 사용자 요청: 테이머가 아니라 소환사로) — 다른 새 영웅들과 같은 짜임: 누구인지 + 대표 아이템 / 시작 → 핵심 → 약점 → 또한 가지고 시작 → 감정한 채로 시작
#  python3 msgs_intro.py
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, '../tools')); from setprops import set_keys
M = os.path.join(H, '../../../core/src/main/assets/messages/'); B = 'items.summoner.summonvault.desc'
KO = {
'anothermode.tamer_short': '소환사는 차원 너머의 존재와 계약한 술사로, _이차원 소환서_를 가지고 있습니다. _소환 주문서_로 1성부터 5성까지의 소환수를 불러내고, 같은 별끼리 합쳐 _승급_시킵니다.',
'anothermode.tamer_desc': '''소환사는 불러낸 소환수를 담는 전용 무기인 _이차원 소환서_와 _소환 주문서_ 한 장을 가지고 시작합니다. 소환 주문서를 읽으면 소환수 하나가 소환서에 담기며, 담는 수에는 제한이 없습니다.

소환수는 _1성부터 5성_까지 있고 별이 높을수록 강합니다. 5성은 저마다 이름과 사연을 지닌 _전설_입니다. 소환수는 _한 번에 둘까지_ 꺼내 함께 싸우고, 레벨이 오르면 종마다 다른 _고유 기술_을 배웁니다.

같은 별의 소환수를 1·2성은 _2마리_, 3·4성은 _3마리_ 합치면 한 별 위로 _승급_합니다. 1·2성으로 태어난 소환수는 승급하면서 _상위 소환수로 진화_할 수 있습니다. 4성까지는 _역소환_해 승급 재료인 _시공의 결정_으로 바꿀 수도 있습니다.

가방의 주문서를 _다섯 장_ 바칠 때마다 소환 주문서 한 장을 얻습니다. 소환서를 강화하면 +5에 _전용기_, +10에 _궁극기_가 열립니다.

소환사는 몸이 약해 _받는 모든 피해가 15% 늘어나고_, 소환서가 아닌 무기를 들 때는 _힘이 2 더_ 필요합니다.

소환사는 또한 소환수에게 지시를 내리는 유물 _계약의 인장_, 천 갑옷, 가죽 물통, 벨벳 주머니를 가지고 시작합니다.

소환사는 다음 아이템을 감정한 채로 시작합니다.
_-_ 감정의 주문서
_-_ 심안의 물약
_-_ 자장가의 주문서'''}
EN = {
'anothermode.tamer_short': 'The Summoner fights alongside beings bound by contract from beyond the dimensions, and carries the _Interdimensional Grimoire_. _Summoning scrolls_ call forth summons of 1 to 5 stars, and merging those of the same star _raises them higher_.',
'anothermode.tamer_desc': '''The Summoner starts with a unique weapon that holds their summons, the _Interdimensional Grimoire_, and one _summoning scroll_. Reading a summoning scroll binds a new summon into the grimoire, which can hold any number of them.

Summons range from _1 to 5 stars_, and more stars mean more strength. Every 5-star is a _legend_ with a name and a story of its own. _Up to two_ summons can fight beside the Summoner at once, and as they level up each kind learns its own _unique skills_.

Merging _2_ summons of the same star at 1 or 2 stars, or _3_ at 3 or 4 stars, _ascends_ one of them by a star. Summons born at 1 or 2 stars can _evolve into a higher form_ as they ascend. Summons of up to 4 stars can also be _unsummoned_ into _time-space crystals_, which serve as material for ascending.

Every _five scrolls_ offered from the bag become one summoning scroll. Upgrading the grimoire unlocks a _signature skill_ at +5 and an _ultimate_ at +10.

The Summoner is frail: _all damage taken is increased by 15%_, and any weapon other than the grimoire needs _2 more strength_.

The Summoner also starts with the _seal of contract_, an artifact that directs their summons, as well as cloth armor, a waterskin, and a velvet pouch.

The Summoner automatically identifies:
_-_ Scrolls of Identify
_-_ Potions of Mind Vision
_-_ Scrolls of Lullaby'''}
set_keys(M + 'misc/misc_ko.properties', KO); set_keys(M + 'misc/misc.properties', EN)
for f, tail in (('items_ko', '\\n\\n테이밍 캡슐과 달리 몬스터를 잡지는 않습니다.'), ('items', '\\n\\nUnlike the taming capsule, it does not capture monsters.')):   # 소환서 설명의 테이머 비교도 뺌
    p = M + f'items/{f}.properties'; s = open(p, encoding='utf-8').read(); i = s.index(B + '='); j = s.index('\n', i); s = s[:i] + s[i:j].replace(tail, '') + s[j:]; open(p, 'w', encoding='utf-8').write(s)
