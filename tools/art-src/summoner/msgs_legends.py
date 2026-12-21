# 5성 전설 대사·별칭·배경 설정 (한/영) → actors.mobs.summons.legendvoice.*
#  키: <이름>_title(별칭) · <이름>_lore(배경) · <이름>_<상황>_<번호>
#  상황과 개수는 LegendVoice.COUNTS와 맞출 것: appear 2 · boss 2 · faint 1 · levelup 1 · kill 2 · hero_low 1 · idle 3 · interact 4
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tools'))
from setprops import set_keys
ROOT = os.path.join(HERE, '..', '..', '..', 'core', 'src', 'main', 'assets', 'messages', 'actors')
P = 'actors.mobs.summons.legendvoice.'

KO = {
'astrea': dict(
 title='천 개의 전장을 지나온 검성',
 lore='어느 평행세계, 끝없는 전쟁이 이어지던 왕국의 마지막 기사단장. 왕국이 무너지던 밤에도 성문 앞에서 홀로 검을 놓지 않았고, 그 검이 꺾이기 직전 이차원의 틈이 그녀를 삼켰다.\n\n지킬 왕도 나라도 남지 않은 지금, 그녀는 다시 검을 들 이유를 찾는 중이다. 소환사에게 계약을 허락한 것도 "아직 지킬 것이 남은 사람"이라 여겼기 때문이라고 한다.',
 appear=['검은 아직 무디지 않았습니다. 명을 내려 주십시오.', '부르셨습니까. 이번 전장은 어디입니까?'],
 boss=['강자의 기척… 물러서지 마십시오. 길은 제가 엽니다.', '왕도를 지키던 밤이 떠오르는군요. 이번엔 지켜 내겠습니다.'],
 faint=['…조금 쉬겠습니다. 검을 다시 갈아 오지요.'],
 levelup=['검이 한층 가벼워졌습니다. 더 멀리 닿겠군요.'],
 kill=['한 번 휘두르면 두 번 벤다. 그것이 제 검입니다.', '다음.'],
 hero_low=['물러나십시오! 제가 앞을 막겠습니다!'],
 idle=['검집 소리가 이렇게 조용한 건 오랜만입니다.', '이 던전에도 지킬 만한 것이 있을까요.', '…예전 기사단 동료들이 그립군요.'],
 interact=['명령만 내리십시오. 제 검은 당신 것입니다.', '검술이요? 기본은 서는 법부터입니다. 발을 단단히.', '당신은 왕과 달리 앞장서는군요. 나쁘지 않습니다.', '아, 머리끈이요? 기사단 시절의 유일한 사치랍니다.']),
'lunaris': dict(
 title='별을 읽는 마녀',
 lore='밤하늘의 별이 전부 말을 거는 세계에서 온 마녀. 별자리를 엮어 미래를 점치고 유성을 끌어내리는 재주로 "별빛의 문지기"라 불렸다.\n\n어느 날 처음 보는 별 하나가 그녀에게 "다른 하늘로 가라"고 속삭였고, 그 별을 따라간 끝이 『이차원 소환서』의 한 장이었다. 본인은 이 모든 게 재미있는 장난이라 여기는 듯하다.',
 appear=['반짝~ 별들이 오늘은 네 편이래!', '불렀어? 마침 유성 하나 떨어뜨리고 싶었거든.'],
 boss=['어머, 커다란 그림자네. 별똥별 맛 좀 보여 줄까?', '별자리가 흔들려… 조심해, 쟤 진짜 세.'],
 faint=['우으… 별빛이 다 떨어졌어. 잠깐 하늘 좀 보고 올게.'],
 levelup=['새 별자리를 하나 더 외웠어! 짠~'],
 kill=['별이 가리킨 대로~', '반짝, 하고 끝!'],
 hero_low=['안 돼, 너 별이 깜빡거려! 얼른 뒤로 빠져!'],
 idle=['여긴 천장 때문에 별이 하나도 안 보여. 심심해~', '네 별자리는 뭐야? 내가 맞혀 볼까?', '쉿, 지금 별이 뭐라고 하는 중이야.'],
 interact=['점 봐 줄까? 오늘의 행운 아이템은… 음, 주문서!', '모자 만지지 마~ 별이 쏟아진단 말이야.', '마녀는 빗자루 대신 지팡이를 타. 상식이지!', '너랑 다니면 처음 보는 별이 자꾸 생겨. 재밌어.']),
'elysia': dict(
 title='빛을 나누는 성녀',
 lore='역병과 기근이 번진 세계에서 기적을 일으켜 수많은 사람을 살린 성녀. 그러나 자신을 신처럼 받드는 사람들이 서로 싸우기 시작하자, 그녀는 스스로 빛을 거두고 깊은 성소에 잠들었다.\n\n『이차원 소환서』의 부름에 눈을 뜬 그녀는 "이번에는 한 사람 곁에서, 그 사람만 지키겠다"고 맹세했다. 상처 입은 것을 보면 적이라도 잠시 망설이는 다정한 성정이다.',
 appear=['다치지 마세요. 제 빛이 닿는 곳까지는 지켜 드릴게요.', '부르셨나요? 함께라면 무섭지 않아요.'],
 boss=['저렇게 큰 어둠이라니… 그래도 빛은 꺼지지 않아요.', '기도할게요. 당신이 쓰러지지 않도록.'],
 faint=['죄송해요… 조금만, 아주 조금만 쉬고 올게요.'],
 levelup=['빛이 조금 더 따뜻해졌어요. 느껴지세요?'],
 kill=['부디, 편히 잠들기를.', '…용서하세요.'],
 hero_low=['움직이지 마세요! 지금 바로 치유할게요!'],
 idle=['이곳에도 꽃이 필까요?', '당신의 발걸음 소리를 들으면 마음이 놓여요.', '예전 성소의 종소리가 가끔 들리는 것 같아요.'],
 interact=['어디 다친 데는 없으세요? 보여 주세요.', '후광이요? 저도 끌 줄을 몰라요… 밤엔 조금 곤란해요.', '감사 인사는 괜찮아요. 함께 걸어 주는 걸로 충분해요.', '배고프시면 말씀하세요. 빵은… 아직 기적으로 못 만들어요.']),
'garon': dict(
 title='용의 피를 뒤집어쓴 사냥꾼',
 lore='용이 하늘을 지배하던 세계에서 평생 용만 사냥해 온 사냥꾼. 수십 마리의 용을 쓰러뜨리고 마지막 용의 피를 뒤집어쓴 날부터, 그의 몸은 웬만한 불길에도 타지 않게 되었다.\n\n더 사냥할 용이 없어 술로 세월을 보내던 그는 "여기엔 용보다 질긴 놈들이 있다"는 소환사의 말에 계약서에 이름을 갈겨 썼다. 투박하지만 동료는 끝까지 챙기는 사내다.',
 appear=['하, 불렀나? 마침 칼이 근질거리던 참이다.', '용은 어디 있지? …없어? 그럼 아무나 덤벼.'],
 boss=['오, 큼직한 놈이군. 용만큼 질기면 좋겠는데.', '물러서라. 큰 놈은 내 몫이다.'],
 faint=['크윽… 늙었나. 한잔 걸치고 다시 오지.'],
 levelup=['몸이 풀리는군. 이제야 사냥할 맛이 난다.'],
 kill=['용 비늘보다 무른 놈이었군.', '하! 한 방이다.'],
 hero_low=['이봐, 죽지 마라! 술값은 네가 내기로 했잖아!'],
 idle=['이 던전엔 술집이 없나?', '칼을 땅에 꽂아 두면 마음이 편하거든.', '용 한 마리만 나와 줬으면 좋겠는데.'],
 interact=['뭘 봐? 흉터? 용한테 한 대 맞은 거다. 그 용은 지금 내 칼 손잡이고.', '대검은 휘두르는 게 아니라 떨어뜨리는 거다. 무게에 맡겨.', '너, 생각보다 근성 있군. 마음에 든다.', '머리띠? 첫 사냥에서 죽은 친구 거다. …그 얘긴 그만.']),
'silphina': dict(
 title='바람을 쏘는 숲의 궁수',
 lore='천 년 된 숲을 지키던 엘프 궁수. 바람의 흐름을 읽어 보이지 않는 곳의 표적도 꿰뚫는 솜씨로, 숲을 노리던 군대를 홀로 막아 냈다는 이야기가 전해진다.\n\n숲이 불타 사라진 뒤 바람만 따라 떠돌던 그녀는 낯선 바람이 부는 쪽으로 화살을 쏘았고, 그 화살이 꽂힌 곳이 『이차원 소환서』였다. 자유를 무엇보다 아끼지만, 한 번 맺은 약속은 반드시 지킨다.',
 appear=['바람이 너를 가리켰어. 가자.', '불렀어? 화살은 넉넉히 챙겨 왔어.'],
 boss=['바람이 무거워졌어… 큰 녀석이야. 거리를 벌려.', '저 정도 덩치면 빗맞힐 일도 없겠네.'],
 faint=['쳇… 바람이 등을 돌렸네. 금방 돌아올게.'],
 levelup=['바람 소리가 더 또렷하게 들려.'],
 kill=['명중.', '바람이 길을 알려 줬어.'],
 hero_low=['뒤로 빠져! 엄호할게!'],
 idle=['지하에도 바람이 분다는 게 신기해.', '나무 냄새가 그리워.', '…쉿, 저쪽에서 뭔가 움직였어.'],
 interact=['귀? 만지면 화살 맞는다.', '활은 팔로 당기는 게 아니야. 등으로 당기는 거지.', '너랑 다니는 것도 나쁘지 않아. 바람이 자주 바뀌거든.', '깃털 장식은 숲의 장로님이 주신 거야. 소중한 거니까 조심해.']),
'barkan': dict(
 title='무너지지 않는 성벽',
 lore='성벽이 무너져도 그가 서 있는 곳만은 뚫리지 않았다는, 철벽 기사단의 마지막 방패. 백 일 동안 이어진 공성전에서 단 한 걸음도 물러서지 않은 그는 전쟁이 끝난 뒤에도 투구를 벗지 않았다.\n\n얼굴을 본 사람은 아무도 없다. 그는 『이차원 소환서』와 맺은 계약을 "새로운 맹세"라 부르며, 계약자의 등 뒤가 아니라 앞에 선다.',
 appear=['내 뒤에 서라. 그것이 내 맹세다.', '방패는 준비됐다.'],
 boss=['…거대한 적이다. 방패를 높이 든다.', '이 몸이 무너질 때까지, 아무도 지나가지 못한다.'],
 faint=['방패가… 무겁군. 다시 서겠다.'],
 levelup=['방패가 한결 단단해졌다.'],
 kill=['막아 냈다.', '…끝났다.'],
 hero_low=['내 뒤로! 지금!'],
 idle=['…', '갑옷 손질은 하루도 거르지 않는다.', '조용하군. 좋은 일이다.'],
 interact=['투구는 벗지 않는다. 이유는 묻지 마라.', '방패는 막는 것이 아니라 버티는 것이다.', '…고맙다. 함께 걸어 주어서.', '깃털 장식? 기사단의 증표다. 하나 남은 것이지.']),
'kael': dict(
 title='이름 없는 그림자',
 lore='달이 없는 밤마다 왕족이 하나씩 사라지던 세계의 암살자. 그의 이름을 아는 사람은 모두 죽었다는 소문 때문에, 사람들은 그를 그저 "그림자"라고 불렀다.\n\n마지막 의뢰인에게 배신당해 쫓기던 그는 그림자 속으로 몸을 던졌고, 빠져나온 곳이 『이차원 소환서』였다. 입은 거칠지만 계약은 철저히 지키며, 계약자 몰래 뒤를 봐주는 일이 잦다.',
 appear=['…불렀나. 할 일만 말해.', '그림자는 이미 네 옆에 있었다.'],
 boss=['큰 표적이군. 급소는… 저기다.', '정면은 맡긴다. 나는 뒤로 간다.'],
 faint=['…실수했군. 금방 돌아간다.'],
 levelup=['칼끝이 더 조용해졌다.'],
 kill=['…', '소리 없이.'],
 hero_low=['멍청하긴. 뒤로 빠져, 내가 시선을 끈다.'],
 idle=['너무 시끄럽게 걷지 마. 다 들린다.', '이 던전, 그림자가 많아서 좋군.', '…아무것도 아니다. 신경 쓰지 마.'],
 interact=['복면은 안 벗어. 얼굴 본 놈은 다 죽었거든. …농담이다. 아마.', '단검을 거꾸로 쥐는 이유? 더 빨리 찌르니까.', '…고마운 줄은 안다. 말을 안 할 뿐이지.', '목도리? 추위를 많이 타서 그래. 웃지 마.']),
'freya': dict(
 title='눈꽃 왕관의 공주',
 lore='영원한 겨울에 잠긴 왕국의 공주. 왕국을 덮친 얼음 마녀를 홀로 몰아내고 그 힘을 빼앗았지만, 그 대가로 그녀의 손이 닿는 모든 것이 얼어붙게 되었다.\n\n누구도 다치게 하고 싶지 않아 성 꼭대기에 스스로를 가두었던 그녀는 『이차원 소환서』의 부름을 "도망칠 핑계"라 부른다. 차갑게 굴지만, 계약자가 춥지 않은지 은근히 신경 쓴다.',
 appear=['흥, 불렀으면 똑바로 서 있어.', '얼어붙고 싶지 않으면 내 앞에서 비켜.'],
 boss=['저 덩치를 통째로 얼려 주지.', '물러서. 왕족의 싸움이야.'],
 faint=['…방심했어. 다음엔 안 봐줘.'],
 levelup=['얼음이 더 맑아졌어. 당연한 일이지.'],
 kill=['얼어붙어라.', '흥, 시시하긴.'],
 hero_low=['바보! 다치지 말랬잖아! …치료나 받아.'],
 idle=['이 던전은 너무 더워.', '…추우면 말해. 망토 정도는 빌려줄 수 있으니까.', '왕국의 눈은 지금도 내리고 있을까.'],
 interact=['왕관 만지지 마. 손 얼어.', '내가 차갑다고? 얼음 공주니까 당연하지.', '…같이 걸어도 된다는 허락은 한 적 없는데. 뭐, 됐어.', '땋은 머리는 시녀가 해 주던 거야. 지금은 내가 해. …잘하지?']),
}

EN = {
'astrea': dict(
 title='Sword Saint of a Thousand Battles',
 lore='The last knight-commander of a kingdom locked in endless war, in some parallel world. On the night the kingdom fell she held the gate alone, and just before her blade broke, a rift between worlds swallowed her.\n\nWith no king or country left to guard, she searches for a reason to raise her sword again. She is said to have accepted the summoner\'s contract because "this one still has something to protect."',
 appear=['My blade is not yet dull. Give the order.', 'You called? Where is the battlefield?'],
 boss=['A strong presence... Hold your ground. I will open the way.', 'This reminds me of the night the capital fell. This time I will hold.'],
 faint=['...I will rest a moment and sharpen my blade.'],
 levelup=['My sword feels lighter. It will reach farther.'],
 kill=['One swing, two cuts. That is my sword.', 'Next.'],
 hero_low=['Fall back! I will stand in front!'],
 idle=['It has been long since my scabbard was this quiet.', 'Is there anything worth protecting in this dungeon?', '...I miss my old comrades.'],
 interact=['Command me. My sword is yours.', 'Swordplay? It begins with how you stand. Plant your feet.', 'Unlike my king, you lead from the front. I like that.', 'The hair tie? My only luxury from the order.']),
'lunaris': dict(
 title='Witch Who Reads the Stars',
 lore='A witch from a world where every star in the sky talks. She wove constellations to read the future and pulled down meteors, and was known as "the Gatekeeper of Starlight."\n\nOne day an unfamiliar star whispered "go to another sky," and following it led her into a page of the Interdimensional Grimoire. She seems to think the whole thing is a fun prank.',
 appear=['Twinkle~ The stars are on your side today!', 'You called? I was just itching to drop a meteor.'],
 boss=['Oh my, what a big shadow. Want a taste of shooting star?', 'The constellations are shaking... careful, that one is strong.'],
 faint=['Ugh... out of starlight. Going to look at the sky for a bit.'],
 levelup=['I memorized a new constellation! Ta-da~'],
 kill=['As the stars foretold~', 'Twinkle, and done!'],
 hero_low=['No, your star is flickering! Get back, quick!'],
 idle=['The ceiling hides every star down here. Boring~', 'What is your constellation? Want me to guess?', 'Shh, the stars are talking right now.'],
 interact=['Want a reading? Today\'s lucky item is... a scroll!', 'Don\'t touch the hat~ stars will spill out.', 'Witches ride staves, not brooms. Everyone knows that!', 'Traveling with you, new stars keep appearing. It\'s fun.']),
'elysia': dict(
 title='Saint Who Shares the Light',
 lore='A saint who worked miracles and saved countless lives in a world of plague and famine. When those who worshipped her began to fight one another, she withdrew her light and slept in a deep sanctuary.\n\nAwakened by the Grimoire\'s call, she swore: "This time I will stand beside one person and protect only them." She is gentle enough to hesitate even before a wounded enemy.',
 appear=['Please don\'t get hurt. As far as my light reaches, I will protect you.', 'You called? Together, I\'m not afraid.'],
 boss=['Such a great darkness... but the light will not go out.', 'I will pray, so that you do not fall.'],
 faint=['I\'m sorry... I need to rest, just a little.'],
 levelup=['My light grew a little warmer. Can you feel it?'],
 kill=['Rest peacefully.', '...Forgive me.'],
 hero_low=['Don\'t move! I\'ll heal you right now!'],
 idle=['Do you think flowers bloom down here?', 'Hearing your footsteps puts me at ease.', 'Sometimes I think I hear the sanctuary bells.'],
 interact=['Are you hurt anywhere? Let me see.', 'The halo? I can\'t turn it off either... it\'s a bit of a problem at night.', 'No need to thank me. Walking together is enough.', 'Tell me if you\'re hungry. I can\'t make bread with miracles... yet.']),
'garon': dict(
 title='Hunter Bathed in Dragon Blood',
 lore='A hunter who spent his whole life slaying dragons in a world they once ruled. Since the day he bathed in the blood of the last dragon, ordinary fire no longer burns him.\n\nWith nothing left to hunt, he drank his years away until the summoner said "there are things here tougher than dragons." He scrawled his name on the contract. Rough, but he never abandons a comrade.',
 appear=['Ha, you called? My blade was getting itchy.', 'Where\'s the dragon? ...None? Then anyone, come at me.'],
 boss=['Oh, a big one. Hope it\'s as tough as a dragon.', 'Step back. The big ones are mine.'],
 faint=['Ugh... getting old. I\'ll grab a drink and be back.'],
 levelup=['Body\'s loosening up. Now the hunt feels right.'],
 kill=['Softer than dragon scale.', 'Ha! One hit.'],
 hero_low=['Hey, don\'t die! You\'re buying the drinks, remember!'],
 idle=['Is there no tavern in this dungeon?', 'Planting my blade in the ground calms me.', 'I wish a dragon would show up.'],
 interact=['What? The scar? A dragon\'s claw. That dragon is my sword hilt now.', 'You don\'t swing a greatsword. You drop it. Let the weight work.', 'You\'ve got more grit than I thought. I like it.', 'The headband? My friend\'s, from my first hunt. ...Drop it.']),
'silphina': dict(
 title='Forest Archer Who Shoots the Wind',
 lore='An elven archer who guarded a thousand-year-old forest. Reading the flow of the wind, she pierced targets she could not see, and legend says she alone turned back an army that came for the woods.\n\nAfter the forest burned, she wandered wherever the wind went, until she loosed an arrow toward a strange breeze. Where it landed was the Interdimensional Grimoire. She values freedom above all, but always keeps a promise.',
 appear=['The wind pointed at you. Let\'s go.', 'You called? I brought plenty of arrows.'],
 boss=['The wind grew heavy... a big one. Keep your distance.', 'With a body that size, I can\'t miss.'],
 faint=['Tch... the wind turned its back. I\'ll be back soon.'],
 levelup=['I can hear the wind more clearly now.'],
 kill=['Bullseye.', 'The wind showed me the way.'],
 hero_low=['Fall back! I\'ll cover you!'],
 idle=['Strange that the wind blows even underground.', 'I miss the smell of trees.', '...Shh, something moved over there.'],
 interact=['My ears? Touch them and you get an arrow.', 'You don\'t draw a bow with your arms. You draw with your back.', 'Traveling with you isn\'t bad. The wind changes often.', 'The feather was a gift from the forest elder. Careful with it.']),
'barkan': dict(
 title='The Wall That Never Falls',
 lore='The last shield of the Ironwall order, of whom it was said that even if the walls fell, the spot where he stood would never be breached. He did not take one step back through a hundred-day siege, and never removed his helm even after the war.\n\nNo one has seen his face. He calls his contract with the Grimoire "a new oath," and stands in front of the contractor, never behind.',
 appear=['Stand behind me. That is my oath.', 'The shield is ready.'],
 boss=['...A great enemy. Raising my shield.', 'Until I fall, no one passes.'],
 faint=['The shield... is heavy. I will stand again.'],
 levelup=['The shield grows sturdier.'],
 kill=['Held.', '...It is over.'],
 hero_low=['Behind me! Now!'],
 idle=['...', 'I tend my armor every single day.', 'Quiet. That is good.'],
 interact=['I do not remove the helm. Do not ask why.', 'A shield does not block. It endures.', '...Thank you. For walking with me.', 'The plume? Mark of the order. The last one left.']),
'kael': dict(
 title='The Nameless Shadow',
 lore='An assassin from a world where royals vanished one by one on moonless nights. Rumor said everyone who learned his name died, so people simply called him "the Shadow."\n\nBetrayed by his last client and hunted, he threw himself into the shadows and came out inside the Interdimensional Grimoire. Sharp-tongued, but he keeps his contracts to the letter, and often watches the contractor\'s back unseen.',
 appear=['...You called. Just tell me the job.', 'The shadow was already beside you.'],
 boss=['Big target. The weak spot is... there.', 'You take the front. I go behind.'],
 faint=['...My mistake. I\'ll be back.'],
 levelup=['The blade\'s edge grew quieter.'],
 kill=['...', 'Without a sound.'],
 hero_low=['Idiot. Fall back, I\'ll draw its eye.'],
 idle=['Don\'t walk so loud. I can hear everything.', 'This dungeon has plenty of shadows. Good.', '...Nothing. Never mind.'],
 interact=['The mask stays on. Everyone who saw my face died. ...Joking. Probably.', 'Why the reverse grip? It stabs faster.', '...I know I owe you. I just don\'t say it.', 'The scarf? I get cold easily. Don\'t laugh.']),
'freya': dict(
 title='Princess of the Snowflake Crown',
 lore='Princess of a kingdom sunk in eternal winter. She drove out the ice witch that seized her kingdom and took its power, but at the price that everything she touches freezes.\n\nNot wanting to hurt anyone, she locked herself atop the castle tower, and calls the Grimoire\'s summons "an excuse to run away." She acts cold, but quietly checks that her contractor is not freezing.',
 appear=['Hmph, if you called me, stand up straight.', 'Move aside unless you want to freeze.'],
 boss=['I will freeze that hulk whole.', 'Step back. This is a royal\'s fight.'],
 faint=['...I let my guard down. Next time, no mercy.'],
 levelup=['My ice grew clearer. Naturally.'],
 kill=['Freeze.', 'Hmph, boring.'],
 hero_low=['Fool! I told you not to get hurt! ...Go get healed.'],
 idle=['This dungeon is far too hot.', '...Tell me if you\'re cold. I could lend you my cape.', 'I wonder if it is still snowing in my kingdom.'],
 interact=['Don\'t touch the crown. Your hand will freeze.', 'I\'m cold? I\'m the Ice Princess. Obviously.', '...I never said you could walk with me. Well, fine.', 'My maid used to braid my hair. I do it myself now. ...It\'s good, right?']),
}

COUNTS = dict(appear=2, boss=2, faint=1, levelup=1, kill=2, hero_low=1, idle=3, interact=4)

def flatten(d):
    kv = {}
    for name, v in d.items():
        kv[P + name + '_title'] = v['title']
        kv[P + name + '_lore'] = v['lore']
        for sit, n in COUNTS.items():
            assert len(v[sit]) == n, (name, sit)
            for i, line in enumerate(v[sit]): kv[P + '%s_%s_%d' % (name, sit, i)] = line
    return kv

COMMON_KO = {P + 'talk': '말 걸기', P + 'story': '이야기', P + 'lore_head': '배경', P + 'close': '닫기', P + 'said': '%s: "%s"'}
COMMON_EN = {P + 'talk': 'Talk', P + 'story': 'Story', P + 'lore_head': 'Background', P + 'close': 'Close', P + 'said': '%s: "%s"'}

if __name__ == '__main__':
    ko = flatten(KO); ko.update(COMMON_KO)
    en = flatten(EN); en.update(COMMON_EN)
    set_keys(os.path.join(ROOT, 'actors_ko.properties'), ko)
    set_keys(os.path.join(ROOT, 'actors.properties'), en)
    print(len(ko), len(en))
