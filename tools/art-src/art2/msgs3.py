import os
os.chdir('/home/claude/shattered-pixel-dungeon/core/src/main/assets/messages')
def setkeys(path, kv, after_prefix):
    lines=open(path,encoding='utf-8').read().split('\n')
    keys={l.split('=',1)[0]:i for i,l in enumerate(lines) if '=' in l and not l.startswith('#')}
    new=[]
    for k,v in kv:
        if k in keys: lines[keys[k]]=f'{k}={v}'
        else: new.append(f'{k}={v}')
    if new:
        cand=[i for i,l in enumerate(lines) if l.startswith(after_prefix)]
        last=max(cand) if cand else len(lines)-1
        lines[last+1:last+1]=new
    open(path,'w',encoding='utf-8').write('\n'.join(lines))
    print(path,'add',len(new),'repl',len(kv)-len(new))

NL = '\\n\\n'
HINT_KO='이 아이템은 현대 세계의 가게에서 살 수 있습니다.'
HINT_EN='This item can be bought in the shops of the modern world.'
ko=[]; en=[]
def item(k, name_ko, desc_ko, name_en, desc_en, msg_key=None, msg_ko=None, msg_en=None):
    ko.extend([(k+'.name',name_ko),(k+'.desc',desc_ko),(k+'.discover_hint',HINT_KO)])
    en.extend([(k+'.name',name_en),(k+'.desc',desc_en),(k+'.discover_hint',HINT_EN)])
    if msg_key:
        ko.append((k+'.'+msg_key,msg_ko)); en.append((k+'.'+msg_key,msg_en))
M='items.modern.'
item(M+'hotbar','핫바','나무 막대에 길쭉한 어묵을 꽂아 노릇하게 구운 편의점 간식입니다. 계산대 옆 온장고에서 막 꺼내 따끈합니다.'+NL+'한입에 금방 먹을 수 있고, 배고픔을 조금 채우며 최대 체력의 5%를 회복합니다.',
 'hot bar','A long fish cake on a wooden stick, grilled golden. Fresh out of the warmer by the counter.'+NL+'Quick to eat. It satisfies a little hunger and restores 5% of your maximum health.',
 'eat_msg','짭짤하고 쫄깃하다!','Salty and chewy!')
item(M+'potatochips','감자칩','빵빵하게 부푼 빨간 봉지 과자입니다. 봉지 절반은 질소라는 소문이 있습니다.'+NL+'금방 먹을 수 있지만 배는 별로 차지 않습니다. 최대 체력의 3%를 회복합니다.',
 'potato chips','A puffed-up red bag of chips. Rumor says half of it is air.'+NL+'Quick to eat, but not very filling. Restores 3% of your maximum health.',
 'eat_msg','바삭바삭! 손가락에 소금이 묻었다.','Crunch! Your fingers are salty.')
item(M+'dosirak','편의점 도시락','칸칸이 나뉜 투명 뚜껑 용기에 흰밥, 제육볶음, 나물, 계란말이가 들어 있습니다. 전자레인지가 없어도 그럭저럭 먹을 만합니다.'+NL+'한 끼 식사만큼 배가 부르고 최대 체력의 10%를 회복하며, _50턴 동안 배부른 상태_가 됩니다. 다 먹는 데 시간이 좀 걸립니다.',
 'convenience store lunchbox','A divided box with a clear lid: white rice, spicy pork, seasoned greens and a rolled omelet. Edible enough even without a microwave.'+NL+'As filling as a full meal. Restores 10% of your maximum health and keeps you _well fed for 50 turns_. It takes a while to finish.',
 'eat_msg','든든하게 한 끼를 해치웠다.','A proper meal. You feel full.')
item(M+'icedamericano','아이스 아메리카노','얼음이 가득 든 투명 컵에 진한 커피를 부은 음료입니다. 초록 빨대가 꽂혀 있습니다. 한겨울에도 이것만 찾는 사람이 있다고 합니다.'+NL+'배는 거의 차지 않지만 _8턴 동안 신속_ 상태가 되고, 몸에 붙은 불도 꺼집니다.',
 'iced americano','Strong coffee poured over a cup full of ice, with a green straw. Some people drink it even in midwinter.'+NL+'Barely filling, but it gives you _haste for 8 turns_ and puts out any fire on you.',
 'eat_msg','얼음이 달그락거린다. 정신이 번쩍 든다!','The ice rattles. You feel wide awake!')
item(M+'waffle','와플','격자무늬가 선명한 노릇한 와플 위에 생크림을 한 숟갈 올렸습니다. 칸마다 시럽이 고여 있습니다.'+NL+'배고픔을 어느 정도 채우고 최대 체력의 10%를 회복합니다.',
 'waffle','A golden waffle with a crisp grid pattern, topped with a spoonful of whipped cream. Syrup pools in every square.'+NL+'Satisfies some hunger and restores 10% of your maximum health.',
 'eat_msg','겉은 바삭, 속은 촉촉하다!','Crisp outside, soft inside!')
item(M+'burnointment','화상 연고','주황색 불꽃 그림이 그려진 하얀 튜브 연고입니다. 바르면 시원한 느낌이 듭니다.'+NL+'바르면 _몸에 붙은 불이 꺼지고_ 최대 체력의 10%를 회복합니다.',
 'burn ointment','A white tube of ointment with an orange flame on it. It feels cool on the skin.'+NL+'Applying it _puts out any fire on you_ and restores 10% of your maximum health.',
 'use_msg','화끈거리던 곳에 연고를 발랐다.','You apply ointment to the burns.')
item(M+'motionpill','멀미약','버스 그림이 그려진 하늘색 상자에 노란 알약이 들어 있습니다. 원래는 차를 타기 30분 전에 먹어야 합니다.'+NL+'먹으면 _어지러움과 멍한 상태가 사라집니다_.',
 'motion sickness pills',"Yellow pills in a light blue box with a bus on it. You're supposed to take them 30 minutes before a ride."+NL+'Taking one _cures vertigo and daze_.',
 'use_msg','알약을 삼키자 세상이 똑바로 보이기 시작한다.','You swallow a pill and the world stops spinning.')
item(M+'survivalguide','생존 안내서','나침반이 그려진 초록 표지의 두꺼운 책입니다. 무너진 건물에서 살아남는 법부터 수상한 바닥을 알아보는 법까지 적혀 있습니다.'+NL+'읽고 나면 _주변 8칸 안의 숨은 함정_을 모두 알아차립니다.',
 'survival guide','A thick green book with a compass on the cover. It covers everything from surviving collapsed buildings to spotting suspicious floors.'+NL+'After reading it, you notice _every hidden trap within 8 tiles_.',
 'use_msg','책장을 넘기며 주변 바닥을 유심히 살핀다.','You flip through the pages and study the floor around you.')
ko.append((M+'survivalguide.found','숨어 있던 함정 %d개를 찾아냈다!')); en.append((M+'survivalguide.found','You found %d hidden trap(s)!'))
ko.append((M+'survivalguide.none','주변에 숨은 함정은 없는 것 같다.')); en.append((M+'survivalguide.none','There seem to be no hidden traps nearby.'))
item(M+'crossword','낱말 퍼즐','파란 제목 아래 가로세로 칸이 빽빽한 퍼즐 잡지입니다. 누군가 첫 줄만 연필로 풀다 말았습니다.'+NL+'풀고 나면 _경험치를 조금_ 얻습니다. 문제집보다는 가볍습니다.',
 'crossword puzzle','A puzzle magazine with a blue title and a grid full of squares. Someone filled in just the first line in pencil.'+NL+'Solving it gives you _a little experience_. Lighter than a workbook.',
 'use_msg','마지막 칸을 채웠다. 머리가 맑아진다!','You fill in the last square. Your head feels clear!')
item(M+'handwarmer','핫팩','흔들면 따뜻해지는 하얀 주머니입니다. 가운데에 붉은 동그라미가 그려져 있습니다.'+NL+'쓰면 _얼어붙거나 추위에 굳은 몸이 풀리고_ 최대 체력의 5%를 회복합니다.',
 'hand warmer','A white pouch that heats up when you shake it, with a red circle printed in the middle.'+NL+'Using it _thaws you out from chill and frost_ and restores 5% of your maximum health.',
 'use_msg','핫팩을 흔들자 손끝까지 따뜻해진다.','You shake the hand warmer. Warmth spreads to your fingertips.')
ko.extend([('items.weapon.melee.clawhammer.name','장도리'),('items.weapon.melee.clawhammer.desc','한쪽은 못을 박고 한쪽은 못을 뽑는, 갈라진 머리가 달린 묵직한 망치입니다. 쇠지렛대보다 한 단계 무겁고 아픕니다.'),('items.weapon.melee.clawhammer.discover_hint',HINT_KO),
 ('items.armor.tracksuit.name','트레이닝복'),('items.armor.tracksuit.desc','소매에 흰 줄이 들어간 남색 운동복입니다. 가볍고 편해서 어디서든 뛰어다닐 수 있지만, 막아 주는 힘은 약합니다.'),('items.armor.tracksuit.discover_hint',HINT_KO),
 ('items.armor.trenchcoat.name','트렌치코트'),('items.armor.trenchcoat.desc','허리띠가 달린 베이지색 긴 코트입니다. 두꺼운 개버딘 천이 생각보다 튼튼해서, 입으면 왠지 탐정이 된 기분이 듭니다.'),('items.armor.trenchcoat.discover_hint',HINT_KO)])
en.extend([('items.weapon.melee.clawhammer.name','claw hammer'),('items.weapon.melee.clawhammer.desc','A heavy hammer with a split head: one side drives nails, the other pulls them out. A step heavier and more painful than a crowbar.'),('items.weapon.melee.clawhammer.discover_hint',HINT_EN),
 ('items.armor.tracksuit.name','tracksuit'),('items.armor.tracksuit.desc','A navy tracksuit with white stripes down the sleeves. Light and comfy enough to run anywhere, but not much protection.'),('items.armor.tracksuit.discover_hint',HINT_EN),
 ('items.armor.trenchcoat.name','trench coat'),('items.armor.trenchcoat.desc','A long beige coat with a belt. The thick gabardine is sturdier than it looks, and wearing it makes you feel like a detective.'),('items.armor.trenchcoat.discover_hint',HINT_EN)])
setkeys('items/items_ko.properties',ko,'items.modern.')
setkeys('items/items.properties',en,'items.modern.')

L='levels.modernlevel.'
lko=[('prop_cafe_table_desc','동그란 하얀 대리석 탁자입니다. 마시다 만 커피잔과 케이크 접시가 놓여 있습니다.'),
 ('prop_cafe_chair_name','카페 의자'),('prop_cafe_chair_desc','등받이가 있는 나무 의자입니다. 지나갈 수 있습니다.'),
 ('prop_tree_name','가로수'),('prop_tree_desc','잎이 무성한 둥근 나무입니다. 도시 한가운데서도 새소리가 들립니다.'),
 ('prop_bus_stop_name','버스 정류장'),('prop_bus_stop_desc','파란 지붕 아래 의자와 노선표가 있는 정류장입니다. 광고판에는 처음 보는 음료가 웃고 있습니다.'),
 ('prop_fountain_name','분수'),('prop_fountain_desc','돌 테두리 안에 맑은 물이 찰랑이는 둥근 분수입니다. 바닥에 동전이 반짝입니다. 눌러서 _코인을 던지고 소원을 빌_ 수 있습니다.'),
 ('use_tree_0','나무 그늘 아래 서니 바람이 시원합니다.'),('use_tree_1','나무 기둥에 누군가 작은 하트를 새겨 놓았습니다.'),
 ('use_bus_stop_0','노선표를 한참 들여다보지만, 던전으로 가는 버스는 없습니다.'),('use_bus_stop_1','정류장 의자에 앉아 기다려 보지만 버스는 오지 않습니다.'),
 ('fountain_no_coin','분수에 던질 코인이 없습니다.'),
 ('fountain_wish_0','코인을 던지자 퐁당 소리가 났다. 다음 층에서는 좋은 일이 있기를!'),
 ('fountain_wish_1','코인이 물속에서 반짝이며 가라앉았다. 무사히 돌아가게 해 주세요.'),
 ('fountain_wish_2','코인을 던지고 눈을 감았다. 왠지 마음이 가벼워졌다.'),
 ('fountain_wish_3','코인이 다른 동전들 사이에 내려앉았다. 다들 무슨 소원을 빌었을까?'),
]
len_=[('prop_cafe_table_desc','A round white marble table with an unfinished cup of coffee and a slice of cake on it.'),
 ('prop_cafe_chair_name','cafe chair'),('prop_cafe_chair_desc','A wooden chair with a backrest. You can walk past it.'),
 ('prop_tree_name','street tree'),('prop_tree_desc','A leafy round tree. You can hear birds even in the middle of the city.'),
 ('prop_bus_stop_name','bus stop'),('prop_bus_stop_desc',"A bus stop with a bench and a route map under a blue roof. A drink you've never seen smiles from the ad board."),
 ('prop_fountain_name','fountain'),('prop_fountain_desc','A round fountain of clear water inside a stone rim. Coins glitter on the bottom. Tap it to _toss a coin and make a wish_.'),
 ('use_tree_0','The breeze is cool in the shade of the tree.'),('use_tree_1','Someone carved a little heart into the trunk.'),
 ('use_bus_stop_0','You study the route map for a while, but no bus goes to the dungeon.'),('use_bus_stop_1','You sit and wait, but no bus comes.'),
 ('fountain_no_coin','You have no coin to toss into the fountain.'),
 ('fountain_wish_0','Plop! You hope something good happens on the next floor.'),
 ('fountain_wish_1','The coin glitters as it sinks. Let me get home safely.'),
 ('fountain_wish_2','You toss the coin and close your eyes. Somehow you feel lighter.'),
 ('fountain_wish_3','The coin settles among the others. What did everyone wish for?'),
]
setkeys('levels/levels_ko.properties',[(L+k,v) for k,v in lko],L)
setkeys('levels/levels.properties',[(L+k,v) for k,v in len_],L)
setkeys('windows/windows_ko.properties',[('windows.wndvending.tip','음료를 누르면 설명, 버튼은 구매')],'windows.wndvending')
setkeys('windows/windows.properties',[('windows.wndvending.tip','Tap a drink for info, a button to buy')],'windows.wndvending')
