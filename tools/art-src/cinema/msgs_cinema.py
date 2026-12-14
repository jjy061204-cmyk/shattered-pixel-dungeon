# 영화관·나무 문구 (한/영). 실행하면 messages 파일에 넣음
import sys
sys.path.insert(0, '/home/claude/shattered-pixel-dungeon/tools/art-src/tools')
from setprops import set_keys

MSG = '/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages/'
L = 'levels.modernlevel.'
A = 'actors.mobs.npcs.modernclerk.'
G = 'actors.mobs.npcs.moviegoer.'
I = 'items.modern.'

KO, EN = {}, {}
def p(key, ko, en):
    KO[key] = ko; EN[key] = en

# ---------------- 나무 ----------------
p(L + 'prop_ginkgo_name', '은행나무', 'ginkgo tree')
p(L + 'prop_ginkgo_desc', '부채 모양 잎이 빽빽한 은행나무입니다. 어떤 나무는 벌써 노랗게 물들었습니다.', 'A ginkgo tree thick with fan-shaped leaves. Some of them have already turned gold.')
p(L + 'use_ginkgo_0', '발밑에서 은행 냄새가 살짝 올라옵니다. 밟지 않게 조심합니다.', 'A faint smell of ginkgo nuts rises from your feet. You step carefully.')
p(L + 'use_ginkgo_1', '노란 잎 한 장이 어깨 위로 팔랑 떨어집니다.', 'A yellow leaf flutters down onto your shoulder.')
p(L + 'prop_cherry_tree_name', '벚나무', 'cherry tree')
p(L + 'prop_cherry_tree_desc', '분홍 꽃이 구름처럼 핀 벚나무입니다. 바닥에 꽃잎이 흩어져 있습니다.', 'A cherry tree in full pink bloom, petals scattered on the ground.')
p(L + 'use_cherry_tree_0', '바람이 불자 꽃잎이 눈처럼 흩날립니다.', 'A breeze sends petals swirling like snow.')
p(L + 'use_cherry_tree_1', '꽃잎 하나가 머리카락에 걸렸습니다.', 'A petal gets caught in your hair.')
p(L + 'prop_maple_tree_name', '단풍나무', 'maple tree')
p(L + 'prop_maple_tree_desc', '붉고 노란 잎이 섞여 불타는 듯한 단풍나무입니다.', 'A maple tree ablaze with red and orange leaves.')
p(L + 'use_maple_tree_0', '손바닥만 한 빨간 잎을 하나 주워 봅니다. 책갈피로 좋겠습니다.', 'You pick up a red leaf the size of your palm. It would make a nice bookmark.')
p(L + 'use_maple_tree_1', '나무 아래 낙엽이 바스락 소리를 냅니다.', 'Fallen leaves crunch beneath the tree.')
p(L + 'prop_pine_tree_name', '소나무', 'pine tree')
p(L + 'prop_pine_tree_desc', '붉은 줄기가 멋스럽게 휜 소나무입니다. 잎이 층층이 납작하게 퍼져 있습니다.', 'A pine with a gracefully bent red trunk and flat, layered needles.')
p(L + 'use_pine_tree_0', '솔잎 냄새가 상쾌합니다.', 'The scent of pine needles is refreshing.')
p(L + 'use_pine_tree_1', '줄기에 송진이 맺혀 반짝입니다.', 'Beads of resin glisten on the trunk.')
p(L + 'prop_birch_name', '자작나무', 'birch tree')
p(L + 'prop_birch_desc', '하얀 줄기에 검은 무늬가 있는 자작나무 두 그루입니다.', 'Two birch trees with white bark marked in black.')
p(L + 'use_birch_0', '하얀 껍질이 종이처럼 얇게 벗겨져 있습니다.', 'The white bark peels away as thin as paper.')
p(L + 'use_birch_1', '연두색 잎이 바람에 사락사락 흔들립니다.', 'Light green leaves rustle in the wind.')
p(L + 'prop_willow_name', '버드나무', 'willow')
p(L + 'prop_willow_desc', '가는 가지가 연못 쪽으로 길게 늘어진 버드나무입니다.', 'A willow whose thin branches droop toward the pond.')
p(L + 'use_willow_0', '늘어진 가지를 커튼처럼 젖히고 지나갑니다.', 'You part the hanging branches like a curtain.')
p(L + 'use_willow_1', '가지 끝이 수면을 살짝 스칩니다.', 'The tips of the branches skim the water.')
p(L + 'prop_metasequoia_name', '메타세쿼이아', 'dawn redwood')
p(L + 'prop_metasequoia_desc', '곧게 위로 뻗은 좁은 원뿔 모양 나무입니다.', 'A tall, narrow cone of a tree reaching straight up.')
p(L + 'use_metasequoia_0', '올려다보니 꼭대기가 까마득합니다.', 'You look up. The top seems very far away.')
p(L + 'use_metasequoia_1', '부드러운 잎이 깃털 같습니다.', 'The soft leaves feel like feathers.')
p(L + 'prop_planter_tree_desc', '광장 바닥에 놓인 둥근 콘크리트 화분에 둥글게, 또는 원뿔 모양으로 다듬은 나무가 심겨 있습니다.', 'A round concrete planter on the plaza with a tree clipped into balls or a cone.')
p(L + 'prop_hedge_desc', '반듯하게 다듬은 회양목 울타리가 공원과 영화관을 나눕니다.', 'A neatly trimmed boxwood hedge separating the park from the cinema.')

# ---------------- 영화관 바깥 ----------------
p(L + 'prop_movie_poster_name', '영화 광고판', 'movie poster board')
p(L + 'prop_movie_poster_desc', '불이 들어오는 유리 광고판에 이번 주 상영작 포스터가 걸려 있습니다.', "A lit glass case showing this week's movie posters.")
p(L + 'use_movie_poster_0', '"절찬 상영 중" 스티커가 붙어 있습니다. 매표소는 안쪽 왼편입니다.', 'A "Now Showing" sticker. The ticket counter is inside on the left.')
p(L + 'use_movie_poster_1', '포스터 속 주인공이 이쪽을 노려봅니다. 어쩐지 던전 몬스터보다 무섭습니다.', 'The hero on the poster glares at you. Somehow scarier than dungeon monsters.')
p(L + 'prop_cinema_sign_name', '영화관 간판', 'cinema sign')
p(L + 'prop_cinema_sign_desc', '전구가 빙 둘러 박힌 영화관 간판입니다. 필름 릴 그림과 함께 큼직하게 CINEMA라고 적혀 있습니다.', 'A cinema marquee ringed with light bulbs, with a film reel and big CINEMA letters.')
p(L + 'prop_wall_poster_name', '상영작 포스터', 'movie poster')
p(L + 'prop_wall_poster_desc', '액션, 로맨스, 공포, SF. 오늘 상영하는 네 편의 포스터가 벽에 나란히 걸려 있습니다.', "Action, romance, horror and sci-fi: posters of today's four films hang side by side.")

# ---------------- 로비 ----------------
p(L + 'prop_ticket_counter_name', '매표소', 'ticket counter')
p(L + 'prop_ticket_counter_desc', '좌석 배치도가 뜬 화면이 놓인 붉은 계산대입니다. 여기서 관람권을 삽니다.', 'A red counter with a seat map on screen. Buy movie tickets here.')
p(L + 'prop_cinema_counter_name', '계산대', 'counter')
p(L + 'prop_cinema_counter_desc', '붉은 천을 두른 영화관 계산대입니다.', 'A cinema counter wrapped in red cloth.')
p(L + 'prop_popcorn_machine_name', '팝콘 기계', 'popcorn machine')
p(L + 'prop_popcorn_machine_desc', '유리 상자 안에서 팝콘이 톡톡 튀어 오릅니다. 버터 냄새가 로비 가득합니다.', 'Popcorn pops inside a glass case. The lobby smells of butter.')
p(L + 'prop_food_warmer_name', '보온 진열대', 'food warmer')
p(L + 'prop_food_warmer_desc', '따끈한 핫도그와 치즈 소스가 담긴 보온 진열대입니다.', 'A heated case with hot dogs and cheese sauce.')
p(L + 'prop_soda_fountain_name', '음료 기계', 'soda fountain')
p(L + 'prop_soda_fountain_desc', '레버를 당기면 탄산음료가 나오는 기계입니다. 옆에 종이컵이 높이 쌓여 있습니다.', 'Pull a lever and soda pours out. Paper cups are stacked high beside it.')
p(L + 'prop_standee_name', '홍보판', 'movie standee')
p(L + 'prop_standee_desc', '받침대 위에 세운 개봉 예정작 홍보판입니다.', 'A promotional board for an upcoming film, set on a stand.')
p(L + 'use_standee_0', '"다음 달 개봉! 던전 속 영웅들의 이야기" ...어디서 들어 본 이야기 같습니다.', '"Coming next month! A tale of heroes in a dungeon." ...Sounds oddly familiar.')
p(L + 'use_standee_1', '홍보판 옆에서 사진을 찍으라는 발자국 스티커가 붙어 있습니다.', 'A footprint sticker on the floor invites you to take a photo beside the board.')
p(L + 'prop_lobby_sofa_name', '대기석 소파', 'lobby sofa')
p(L + 'prop_lobby_sofa_desc', '붉은 벨벳을 씌운 긴 소파입니다. 상영을 기다리는 사람들이 앉는 곳입니다.', 'A long red velvet sofa where people wait for the show.')
p(L + 'use_lobby_sofa_0', '푹신합니다. 잠깐 앉았는데 일어나기 싫어집니다.', "It's soft. You sit for a moment and don't want to get up.")
p(L + 'use_lobby_sofa_1', '쿠션 틈에 팝콘 한 알이 끼어 있습니다.', 'A single popcorn kernel is wedged between the cushions.')
p(L + 'prop_claw_machine_name', '인형뽑기 기계', 'claw machine')
p(L + 'prop_claw_machine_desc', '분홍 기계 안에 동그란 인형들이 잔뜩 들어 있습니다. 한 판에 코인 1개입니다.', 'A pink machine full of round plush toys. One coin per try.')
p(L + 'claw_win_0', '집게가 인형을 꽉 잡았다! ...들고 다니기엔 너무 커서, 지켜보던 아이에게 건네주었다. 아이가 활짝 웃는다.', "The claw grabs a plush! ...It's too big to carry, so you hand it to a watching child, who beams.")
p(L + 'claw_win_1', '뽑았다! 동그란 노란 인형이다. 매점 직원이 박수를 쳐 주었다. 인형은 로비 소파에 앉혀 두었다.', 'Got it! A round yellow plush. The concession clerk claps. You leave it sitting on the lobby sofa.')
p(L + 'claw_lose_0', '집게가 인형을 스치고 허공을 집었다.', 'The claw brushes the plush and grabs thin air.')
p(L + 'claw_lose_1', '들어 올렸다... 떨어졌다. 아깝다!', 'Lifted... and dropped. So close!')
p(L + 'claw_lose_2', '집게 힘이 너무 약하다. 던전의 함정보다 더 교활하다.', 'The claw is far too weak. More devious than any dungeon trap.')
p(L + 'prop_photo_booth_name', '네 컷 사진 부스', 'photo booth')
p(L + 'prop_photo_booth_desc', '커튼 안에서 네 장을 연달아 찍어 주는 사진 부스입니다. 한 번에 코인 2개입니다.', 'A booth that snaps four photos in a row behind a curtain. Two coins a session.')
p(L + 'photo_no_coin', '코인이 2개 있어야 사진을 찍을 수 있다.', 'You need 2 coins for a photo session.')
p(L + 'photo_0', '찰칵, 찰칵, 찰칵, 찰칵! 네 컷 중 한 장은 눈을 감았다.', 'Snap, snap, snap, snap! You blinked in one of the four.')
p(L + 'photo_1', '머리띠 소품을 쓰고 찍었다. 던전에 돌아가면 아무도 믿지 않을 것이다.', 'You posed with a silly headband. Nobody in the dungeon would believe it.')
p(L + 'photo_2', '무기를 들고 비장하게 찍었다. 영화 포스터 같다.', 'You posed grimly with your weapon. It looks like a movie poster.')
p(L + 'photo_3', '사진이 뽑혀 나왔다. 소중히 접어 가방 깊숙이 넣었다.', 'The strip slides out. You fold it carefully and tuck it deep in your bag.')

# ---------------- 상영관 ----------------
p(L + 'prop_screen_name', '스크린', 'screen')
p(L + 'prop_screen_desc', '상영관 앞을 가득 채운 큰 스크린입니다. 지금은 노을 지는 바다 장면이 떠 있습니다.', 'A huge screen filling the front of the hall. A sunset over the sea is showing right now.')
p(L + 'use_screen_0', '스크린 속 바다가 정말로 반짝이는 것 같습니다.', 'The sea on the screen almost seems to sparkle for real.')
p(L + 'use_screen_1', '관람권이 있으면 자리에 앉아 영화를 볼 수 있습니다.', 'With a ticket, you can sit down and watch the film.')
p(L + 'use_screen_no_ticket_0', '영화를 보려면 로비 매표소에서 관람권을 사야 합니다.', 'You need a ticket from the lobby counter to watch the film.')
p(L + 'use_screen_no_ticket_1', '관람권이 없습니다. 매표소는 로비 왼쪽입니다.', "You don't have a ticket. The ticket counter is on the left of the lobby.")
p(L + 'watch_ask', '관람권을 내고 영화를 볼까요? (10턴)', 'Hand over a ticket and watch the film? (10 turns)')
p(L + 'watch_yes', '본다', 'Watch')
p(L + 'watch_no', '나중에', 'Later')
p(L + 'prop_curtain_name', '무대 커튼', 'stage curtain')
p(L + 'prop_curtain_desc', '금빛 끈으로 묶은 붉은 벨벳 커튼입니다.', 'Red velvet curtains tied back with gold cord.')
p(L + 'use_curtain_0', '두툼한 벨벳이 손끝에 부드럽습니다.', 'The thick velvet is soft under your fingertips.')
p(L + 'use_curtain_1', '커튼 뒤에서 영사기 돌아가는 소리가 들립니다.', 'You hear a projector whirring behind the curtain.')
p(L + 'prop_speaker_name', '스피커', 'speaker')
p(L + 'prop_speaker_desc', '사람 키만 한 검은 스피커입니다.', 'A black speaker as tall as a person.')
p(L + 'use_speaker_0', '가까이 서자 낮은 소리에 가슴이 쿵쿵 울립니다.', 'Standing close, the bass thumps in your chest.')
p(L + 'use_speaker_1', '광고 음악이 흘러나옵니다. 어쩐지 귀에 맴돕니다.', 'An advert jingle plays. It gets stuck in your head.')
p(L + 'prop_cinema_seat_name', '상영관 의자', 'cinema seat')
p(L + 'prop_cinema_seat_desc', '팔걸이에 컵 받침이 달린 붉은 의자입니다. 지나갈 수 있습니다.', 'A red seat with a cup holder in the armrest. You can walk past it.')
p(L + 'prop_couple_seat_name', '커플석', 'couple seat')
p(L + 'prop_couple_seat_desc', '맨 뒷줄의 보라색 2인용 의자입니다. 가운데 팔걸이가 없습니다.', 'A purple two-person seat in the back row with no armrest in the middle.')

# ---------------- 직원 ----------------
for sk, (name_ko, name_en, desc_ko, desc_en, shop_ko, shop_en, promo_ko, promo_en, greet, chat, thanks, prop) in {
    'cinema': ('매표소 직원', 'ticket clerk',
               '붉은 모자와 조끼, 검은 나비넥타이를 단정히 맨 영화관 직원입니다.', 'A cinema clerk in a red cap and vest with a neat black bow tie.',
               '매표소', 'Ticket Counter',
               '오늘 상영작은 _액션·코미디·공포·SF_ 네 편이에요. 어느 걸 볼지는 들어가 봐야 알아요! 관람권은 _상영관 안에서_ 쓰세요.',
               "Today we're showing _action, comedy, horror and sci-fi_. You'll find out which one when you go in! Use the ticket _inside the hall_.",
               [('어서 오세요, 미러 시네마입니다!', 'Welcome to Mirror Cinema!'), ('몇 분이세요? 한 분이요?', 'How many? Just one?'), ('곧 상영 시작합니다!', 'The show starts soon!')],
               [('상영관은 로비 안쪽 문 두 개로 들어가요.', 'The hall is through the two doors at the back of the lobby.'),
                ('맨 뒷줄 커플석은 늘 먼저 나가요.', 'The couple seats in the back row always go first.'),
                ('상영 중엔 휴대폰은 꺼 주세요... 아, 휴대폰이 없으시구나.', "Please switch off your phone during the show... ah, you don't have one.")],
               [('즐거운 관람 되세요!', 'Enjoy the movie!'), ('관람권 여기 있습니다.', "Here's your ticket."), ('팝콘도 잊지 마세요!', "Don't forget the popcorn!")],
               [('관람권 드릴까요?', 'Would you like a ticket?'), ('좌석은 자유석이에요.', 'Seating is open.'), ('오늘 영화 다 재밌어요.', 'All of today\'s films are good.')]),
    'concession': ('매점 직원', 'concession clerk',
                   '줄무늬 종이 모자와 붉은 앞치마를 두른 매점 직원입니다. 버터 냄새가 납니다.', 'A concession clerk in a striped paper hat and red apron. Smells of butter.',
                   '매점', 'Concession Stand',
                   '갓 튀긴 팝콘, 나초, 핫도그, 음료 있어요. _팝콘은 오늘 20% 할인!_',
                   'Fresh popcorn, nachos, hot dogs and drinks. _Popcorn is 20% off today!_',
                   [('팝콘 갓 튀겼어요!', 'Popcorn, fresh out of the machine!'), ('영화엔 역시 팝콘이죠.', 'A movie needs popcorn.'), ('콜라 큰 걸로 드릴까요?', 'Large cola?')],
                   [('캐러멜 반 고소한 맛 반으로 섞어 드릴 수도 있어요.', 'I can mix half caramel, half salted.'),
                    ('나초 치즈 소스는 무한 리필... 은 아니에요.', 'Nacho cheese is bottomless... not really.'),
                    ('인형뽑기 집게, 사실 저도 한 번도 못 뽑아 봤어요.', "Honestly, I've never won that claw machine either.")],
                   [('맛있게 드세요!', 'Enjoy!'), ('뜨거우니까 조심하세요.', "Careful, it's hot."), ('쏟지 않게 꽉 잡으세요!', "Hold it tight so you don't spill!")],
                   [('뭐 드릴까요?', 'What can I get you?'), ('팝콘 냄새 좋죠?', 'Smells great, right?'), ('콤보로 드릴까요?', 'Make it a combo?')]),
}.items():
    p(A + 'name_' + sk, name_ko, name_en); p(A + 'desc_' + sk, desc_ko, desc_en)
    p(A + 'shop_' + sk, shop_ko, shop_en); p(A + 'promo_' + sk, promo_ko, promo_en)
    for kind, lst in (('greet', greet), ('chat', chat), ('thanks', thanks), ('prop', prop)):
        for i, (ko, en) in enumerate(lst): p(A + '%s_%s_%d' % (kind, sk, i), ko, en)
p(A + 'cat_ticket', '관람권', 'Tickets')

# ---------------- 관객 ----------------
GOER = [
    ('관객', 'moviegoer', '노란 니트를 입은 긴 머리 관객입니다. 팝콘 통을 무릎에 올려 두었습니다.', 'A long-haired moviegoer in a yellow sweater, popcorn bucket on her lap.'),
    ('3D 안경 관객', 'moviegoer in 3D glasses', '빨강·파랑 3D 안경을 쓴 관객입니다. 이 영화는 3D가 아닙니다.', 'A moviegoer wearing red-and-blue 3D glasses. This film is not in 3D.'),
    ('관객', 'moviegoer', '단발 금발에 초록 코트를 입은 관객입니다. 포스터를 유심히 보고 있습니다.', 'A blonde moviegoer with a bob and a green coat, studying the posters.'),
    ('관객', 'moviegoer', '야구 모자를 눌러쓴 관객입니다. 상영 시간표를 확인하고 있습니다.', 'A moviegoer in a baseball cap checking the showtimes.'),
]
SEAT = [
    [('쉿, 곧 시작해요.', 'Shh, it starts soon.'), ('팝콘 반쯤 먹었는데 아직 광고 중이에요.', "I'm halfway through my popcorn and it's still adverts."), ('이 자리가 제일 잘 보여요.', 'This seat has the best view.')],
    [('이거 3D 아니라고요? ...그래도 쓰고 볼래요.', "It's not 3D? ...I'm keeping them on anyway."), ('화면이 두 개로 보여요.', 'I see two screens.'), ('안경 벗으면 더 잘 보일 것 같기도 해요.', 'Maybe it would look better without the glasses.')],
    [('공포 영화면 어떡하죠... 눈 가릴 준비 했어요.', "What if it's a horror film... I'm ready to cover my eyes."), ('엔딩 크레딧 끝까지 보는 편이에요.', 'I always stay until the end of the credits.'), ('앞사람 머리가 커요.', "The person in front of me has a big head.")],
    [('지난주 SF 영화 대박이었어요.', "Last week's sci-fi film was amazing."), ('아, 무릎 좀 비켜 드릴게요.', "Oh, let me move my knees for you."), ('콜라를 너무 큰 걸 샀어요.', 'I bought way too big a cola.')],
]
LOBBY = [
    [('누구 기다리는 중이에요.', "I'm waiting for someone."), ('팝콘은 캐러멜이 진리죠.', 'Caramel popcorn is the truth.'), ('인형뽑기 한 판 해 볼까...', 'Should I try the claw machine...')],
    [('3D 안경은 어디서 받아요?', 'Where do I get 3D glasses?'), ('표를 잃어버렸어요...', 'I lost my ticket...'), ('네 컷 사진 같이 찍을래요?', 'Want to take a photo strip together?')],
    [('어떤 영화를 볼지 못 고르겠어요.', "I can't decide which film to see."), ('포스터 속 주인공, 당신이랑 닮았네요?', 'The hero on that poster looks like you.'), ('로맨스 영화는 혼자 보기 좀 그래요.', "Romance films are awkward to watch alone.")],
    [('시간표 보니까 10분 남았네요.', "Ten minutes until the next show."), ('매점 줄이 길어요.', 'The concession line is long.'), ('여기 영화관 의자가 진짜 편해요.', 'The seats here are really comfy.')],
]
for i, (nk, ne, dk, de) in enumerate(GOER):
    p(G + 'name_%d' % i, nk, ne); p(G + 'desc_%d' % i, dk, de)
    for j, (ko, en) in enumerate(SEAT[i]): p(G + 'seat_%d_%d' % (i, j), ko, en)
    for j, (ko, en) in enumerate(LOBBY[i]): p(G + 'lobby_%d_%d' % (i, j), ko, en)

# ---------------- 아이템 ----------------
HINT_KO = '이 아이템은 현대 세계의 영화관 매점에서 살 수 있습니다.'
HINT_EN = 'This item can be bought at the cinema concession stand in the modern world.'
p(I + 'popcorn.name', '팝콘', 'popcorn')
p(I + 'popcorn.desc', '빨강·하양 줄무늬 통에 고소한 버터 팝콘이 넘치도록 담겨 있습니다.\n\n배가 꽤 부르고, 최대 체력의 10%를 회복합니다.', 'A red-and-white striped bucket overflowing with buttery popcorn.\n\nQuite filling, and restores 10% of max HP.')
p(I + 'popcorn.eat_msg', '바삭바삭, 고소한 버터 맛!', 'Crunchy, buttery goodness!')
p(I + 'popcorn.discover_hint', HINT_KO, HINT_EN)
p(I + 'nachos.name', '나초', 'nachos')
p(I + 'nachos.desc', '삼각형 옥수수 칩에 노란 치즈 소스를 곁들였습니다.\n\n금방 먹을 수 있고, 최대 체력의 8%를 회복합니다.', 'Triangle corn chips with a pot of yellow cheese sauce.\n\nQuick to eat, and restores 8% of max HP.')
p(I + 'nachos.eat_msg', '치즈 소스를 듬뿍 찍어 먹었다!', 'You dunk them deep in the cheese!')
p(I + 'nachos.discover_hint', HINT_KO, HINT_EN)
p(I + 'hotdog.name', '핫도그', 'hot dog')
p(I + 'hotdog.desc', '길쭉한 빵에 소시지를 끼우고 노란 머스터드를 지그재그로 뿌렸습니다.\n\n든든하고, 최대 체력의 15%를 회복합니다.', 'A sausage in a long bun with a zigzag of yellow mustard.\n\nFilling, and restores 15% of max HP.')
p(I + 'hotdog.eat_msg', '톡 터지는 소시지가 든든하다!', 'The snappy sausage hits the spot!')
p(I + 'hotdog.discover_hint', HINT_KO, HINT_EN)
p(I + 'movieticket.name', '영화 관람권', 'movie ticket')
p(I + 'movieticket.ac_watch', '관람', 'WATCH')
p(I + 'movieticket.desc', '현대 도시 영화관 "미러 시네마"의 관람권입니다. 좌석은 자유석입니다.\n\n_상영관 안에서_ 쓰면 영화 한 편을 봅니다(10턴). 오늘 상영작 넷 중 무엇을 볼지는 들어가 봐야 압니다.\n- 액션: 방어막(최대 체력의 1/4)과 축복\n- 코미디: 체력 30% 회복\n- 공포: 경험치\n- SF: 20턴 동안 마법 막대 충전\n\n본 영화의 _여운_이 도시를 나간 뒤 _300턴_ 동안 남습니다(여운은 하나만, 새 영화를 보면 바뀜).\n- 액션: 물리 피해 +10%\n- 코미디: 자연 회복 +50%\n- 공포: 회피 +20%\n- SF: 마법 막대 충전 +25%',
  'A ticket for "Mirror Cinema" in the modern city. Open seating.\n\nUse it _inside the screening hall_ to watch a film (10 turns). Which of today\'s four films you get is a surprise.\n- Action: a barrier (1/4 of max HP) and bless\n- Comedy: restores 30% HP\n- Horror: experience\n- Sci-fi: wand recharging for 20 turns\n\nThe film\'s _afterglow_ then lasts _300 turns_ after you leave the city (only one at a time; a new film replaces it).\n- Action: +10% physical damage\n- Comedy: +50% natural regeneration\n- Horror: +20% evasion\n- Sci-fi: +25% wand recharge')
p(I + 'movieticket.not_here', '영화관 상영관 안에서만 쓸 수 있다.', 'You can only use this inside the cinema screening hall.')
p(I + 'movieticket.discover_hint', '이 아이템은 현대 세계의 영화관 매표소에서 살 수 있습니다.', 'This item can be bought at the cinema ticket counter in the modern world.')
FILMS = [
    ('액션 「강철 심장 7」', 'Action: "Heart of Steel 7"',
     '폭발, 추격, 또 폭발. 주인공은 백 번 쓰러지고 백한 번 일어난다. 상영관을 나서는 발걸음이 단단하다.',
     'Explosions, chases, more explosions. The hero falls a hundred times and rises a hundred and one. You leave with a firmer step.',
     '방어막을 얻고 축복받았다. 도시를 나가면 300턴 동안 「강철 심장 7」의 여운이 남는다.', 'You gain a barrier and are blessed. The afterglow lingers for 300 turns after you leave the city.'),
    ('코미디 「우리 집 고양이는 마왕」', 'Comedy: "My Cat Is the Demon Lord"',
     '세계 정복을 꿈꾸는 고양이가 매번 캣타워에서 떨어진다. 배가 아플 만큼 웃었다.',
     'A cat who dreams of world domination keeps falling off its cat tower. You laugh until your stomach hurts.',
     '웃다 보니 몸이 가벼워졌다. (체력 30% 회복) 도시를 나가면 300턴 동안 「우리 집 고양이는 마왕」의 여운이 남는다.', 'Laughter lightens your body. (30% HP restored) The afterglow lingers for 300 turns after you leave the city.'),
    ('공포 「지하 26층」', 'Horror: "Floor 26"',
     '끝없이 내려가는 계단, 깨진 거울, 뒤에서 들리는 발소리... 던전보다 무섭다. 그래도 많은 걸 배웠다.',
     'Endless stairs going down, broken mirrors, footsteps behind you... scarier than the dungeon. But you learned a lot.',
     '경험을 얻었다. 도시를 나가면 300턴 동안 「지하 26층」의 여운이 남는다.', 'You gain experience. The afterglow lingers for 300 turns after you leave the city.'),
    ('SF 「별의 정원사」', 'Sci-fi: "Gardener of Stars"',
     '고리 행성 사이를 떠도는 정원사가 별에 물을 준다. 마법 막대가 스크린 빛을 받아 은은하게 웅웅거린다.',
     'A gardener drifting between ringed planets waters the stars. Your wands hum softly in the screen light.',
     '20턴 동안 마법 막대가 빠르게 충전된다. 도시를 나가면 300턴 동안 「별의 정원사」의 여운이 남는다.', 'Your wands recharge quickly for 20 turns. The afterglow lingers for 300 turns after you leave the city.'),
]
for i, (tk, te, sk, se, ek, ee) in enumerate(FILMS):
    p(I + 'movieticket.title_%d' % i, tk, te); p(I + 'movieticket.story_%d' % i, sk, se); p(I + 'movieticket.effect_%d' % i, ek, ee)


# ---------------- 영화의 여운 (버프) ----------------
B = 'actors.buffs.movieafterglow.'
AG = [
    ('「강철 심장 7」의 여운', 'Afterglow of "Heart of Steel 7"',
     '쓰러져도 다시 일어서던 주인공이 아직 눈앞에 선합니다. 주먹에 힘이 들어갑니다.\n\n주는 물리 피해가 _10%_ 늘어납니다.',
     'The hero who kept getting back up is still vivid in your mind. Your grip tightens.\n\nPhysical damage you deal is increased by _10%_.'),
    ('「우리 집 고양이는 마왕」의 여운', 'Afterglow of "My Cat Is the Demon Lord"',
     '캣타워에서 떨어지던 마왕 고양이가 떠올라 자꾸 웃음이 납니다. 마음이 가벼우니 몸도 가볍습니다.\n\n자연 회복이 _50%_ 빨라집니다.',
     'You keep giggling at the memory of the demon lord cat falling off its tower. A light heart makes a light body.\n\nNatural regeneration is _50%_ faster.'),
    ('「지하 26층」의 여운', 'Afterglow of "Floor 26"',
     '뒤에서 들리던 발소리가 아직 귓가에 맴돕니다. 작은 기척에도 몸이 먼저 반응합니다.\n\n회피가 _20%_ 늘어납니다.',
     'Those footsteps behind you still echo in your ears. Your body reacts to the slightest sound.\n\nEvasion is increased by _20%_.'),
    ('「별의 정원사」의 여운', 'Afterglow of "Gardener of Stars"',
     '별에 물을 주던 정원사의 손길이 떠오릅니다. 마법 막대들이 아직 은은하게 웅웅거립니다.\n\n마법 막대가 _25%_ 빨리 충전됩니다.',
     'You remember the gardener watering the stars. Your wands still hum softly.\n\nWands recharge _25%_ faster.'),
]
for i, (nk, ne, dk, de) in enumerate(AG):
    p(B + 'name_%d' % i, nk, ne); p(B + 'desc_%d' % i, dk, de)
p(B + 'paused', '도시 안에서는 여운이 줄지 않습니다. 도시를 나가면 %d턴 동안 이어집니다.', 'The afterglow does not fade inside the city. It lasts %d turns after you leave.')
p(B + 'left', '여운이 %d턴 남았습니다. 다른 영화를 보면 그 영화의 여운으로 바뀝니다.', 'The afterglow lasts %d more turns. Watching another film replaces it.')

def split(d, prefix):
    return {k: v for k, v in d.items() if k.startswith(prefix)}

if __name__ == '__main__':
    for pre, f in (('levels.', 'levels/levels'), ('actors.', 'actors/actors'), ('items.', 'items/items')):
        set_keys(MSG + f + '_ko.properties', split(KO, pre))
        set_keys(MSG + f + '.properties', split(EN, pre))
    print(len(KO), 'keys')
