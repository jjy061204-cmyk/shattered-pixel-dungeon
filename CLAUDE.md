# Mirror Pixel Dungeon — Claude Code 작업 메모

Shattered Pixel Dungeon(녹픽던) 포크로 만드는 모드. 사용자와는 한국어로 이야기한다.
진행 상황 전체 정리: `tools/art-src/summary_doc.md` (claude.ai 프로젝트 "녹픽던 모딩"의 `claude/미러픽셀던전_추가사항_정리.md`와 같은 내용)

## 반드시 지킬 규칙
- **뱀파이어 영웅의 그림과 기본 스탠딩은 건드리지 않는다.** 꼭 고쳐야 하면 어디를 고칠지 먼저 말하고 허락받는다. (스킬 이펙트는 해당 없음)
- **맵 도트**: 사용자가 준 GPT 그림을 최대한 바탕으로 쓰고, 원작 녹픽던 맵 도트의 스타일·구조를 살린다. 멋대로 새 그림을 지어내지 않는다.
- **보스 패턴**: 시간제한 패턴 금지. 피할 수 없는 원거리 공격 금지 — 모든 공격은 미리 표시(예고)한다.
- 원작 녹픽던의 느낌을 지킨다.
- 서명 키(keystore)는 공개 저장소에 있다 (사용자 확인함).

## 빌드·배포
- 커밋 끝에 붙임:
  ```
  Co-Authored-By: Claude <noreply@anthropic.com>
  ```
- 푸시: `git push origin HEAD:master HEAD:strawberry-milk`
- master에 푸시하면 GitHub Actions(`.github/workflows/build.yml`)가 디버그 APK를 만들어 `latest` 릴리스에 올림:
  https://github.com/jjy061204-cmyk/shattered-pixel-dungeon/releases/download/latest/MirrorPixelDungeon.apk
- CI 확인: `gh run list -L 5`, `gh run view <id>`
- PC에서 바로 실행해 확인: `./gradlew desktop:debug` (JDK 17 필요). 가능하면 고친 뒤 실행해서 확인한다.
- 번역 문구: `core/src/main/assets/messages/*/*_ko.properties`(한국어)와 기본(영어) 파일 둘 다. `tools/art-src/tools/setprops.py`의 `set_keys(path, dict)`로 넣으면 줄바꿈이 `\n`으로 바뀌어 들어감.

## 보고 방식
- 짧은 한국어. APK 링크를 맨 앞에.
- 빌드 통과 여부와, 게임을 직접 실행해 봤는지 아닌지를 항상 밝힌다.

## 그림 만드는 도구
- `tools/art-src/` : 지금까지 도트를 찍은 파이썬 스크립트 모음 (Pillow 필요). 원본 참고 그림(GPT 이미지 등)은 들어 있지 않음.
  - `boss/eng.py` : 공용 도트 엔진 (모양·베벨 음영·외곽선·시트)
  - `boss/colossus.py` : 성소 수호 거상
  - `fragment/knight5.py` + `fragment/frames5.py` : 30층 요그제바 분체 3판 (192x192, 173프레임 → `yog_fragment5.png`를 `core/src/main/assets/sprites/yog_fragment.png`로)
  - `dimtiles/` : 26~29층 차원 균열 타일
  - `city/` : 현대 도시 — `city.py`(도시 전체를 한 장으로 그려 타일로 자름, 실행 전 /home/claude/work/{city,art2} 링크와 work/tiles/tiles_modern.png 필요) → `gen_java.py`(ModernCityData.java), `trees.py` 나무 9종(은행·벚·단풍·느티·소나무·자작·버드·메타세쿼이아·화분), `render_now.py` 게임 자료 그대로 맵 전체 그림
  - `dragon/` : 지옥 갈림길 '고룡의 둥지'(흰 대리석·금) — `tiles.py` 타일 시트(원작 악마의 전당 시트를 다시 칠하고 바닥·잿더미·룬 창은 새로 찍음, `recolor.py` 공용), `overlay.py` 용암·타락·벽화 덧그림과 금빛 샘, `wyvern2.py`·`kin.py`(무녀·사냥꾼)·`whelp2.py`(새끼 비룡)·`bone2.py`(용골 망령 두 칸: 머리 dn_bone_dragon·꼬리 dn_bone_tail) 몹 손도트(글자 격자, `px2.py` 공용 — shade 명암·scales 비늘 무늬), `mobs.py` 알 둥지 + 위 넷 실행, `msgs.py` 문구, `mock.py` 확인용 장면
    - `dragon/boss/` : 25층 보스 붉은 고룡 — `gpt_src.png`(사용자가 준 GPT 디자인 시트) → `extract.py` 세 자세 오리기 → (부위별 녹픽던식으로 다시 찍음, 스크립트는 없어지고 결과만) `rd_stand.png`·`rd_inhale.png`·`rd_breath.png` = **지금 쓰는 외형(사용자가 고름)**, 고칠 땐 이 그림 위에서 → `anim.py` 동작 시트(서 있는 자세를 겹 여섯 장 날개·먼 앞다리·꼬리·몸·뒷다리·앞다리로 나누고 가려진 곳은 뒤 겹을 이어 칠함. 꼬리는 세로줄 물결, 날개·기울이기는 RotSprite식, 다리·머리는 칸 단위. 부위 경계 다각형은 rd_stand 좌표, `layers.png`로 확인) → sprites/dragon_boss.png (232x208 칸 120장, 게임 안 2/3: 0-55 기본, 56-67 무거운 걸음, 68-71 잠, 72-75 깨어남, 76-81 포효, 82-101 특별 대기 셋, 102-115 브레스 쓸기(rd_breath에서 머리·입가 불길만 목 뿌리 축으로 일곱 단계 돌림), 116-119 숨 고르기). 프레임 차례는 RedDragonSprite와 맞출 것. `fx.py` 공격 이펙트 시트(effects/dragon_fx.png, DragonFx), `fire.py` 용의 불 전용 그림(effects/dragon_flame.png 갈래진 불길 혀 12x20 8장x3줄 → DragonFlameTongue·블롭 DragonFlame·DragonFlameBurst·DragonBreathJet·DragonFireball)과 큰 휩쓸기(effects/dragon_swipe.png 할퀴기 160x48·꼬리 48x224 9장씩 → DragonSwipe, 맞든 빗나가든 예고 줄 전체에 그림), `mock_fire.py` 할퀴기·쓸기 브레스·용의 불 확인 GIF, `torches.py` 보스 방 횃불(environment/custom_tiles/dragon_torch.png: 벽 횃불·용암 화로 기둥 꺼짐/켜짐), `hpbar.py` 고룡 전용 체력바(interfaces/dragon_hp.png: 원작 boss_hp.png 그림 그대로 + 둘레 금 테두리 3칸, 손도트 용 머리 초상 — 사용자가 '원작에 테두리만'을 원함), `msgs_boss.py` 문구, `mock_boss.py` 보스 방 확인 장면, `mock_patterns.py` 패턴별 예고 칸·이펙트 확인 그림, `mock_intro.py` 입장 컷씬 확인 그림(`... 출력.png gif`면 GIF)
  - `cinema/` : 영화관(예전 주차장 자리) — `cinema_art.py` 집기·스크린·바닥·직원·관객·아이템 그림을 게임 파일에 바로 붙임, `msgs_cinema.py` 문구. 배치는 ModernLevel의 CINEMA_LOBBY/CINEMA_HALL
  - `elem11/` : 정령사 게임 안 도트 6판(12-21: 4판 `base_v4.npy` 위에 드레스·왼손·다리만 `dress6.py`로 원화 구성대로 손도트 — 고칠 때 dress6 → anim3. 5판 단순 손도트는 되돌림) · 8판(12-21 저녁: 드릴은 2판 결 그대로 마디별 빛깔만 바로잡음(paint_drills), 겉치마가 양옆 끝까지·바깥 금테·프릴은 치맛단 아래 가로 단으로) · 9판(12-21 밤: 겉치마 주름을 마루까지 거리로 매끈하게, 가운데 프릴을 또렷한 가로 단으로) · 10판(치맛단 아래 프릴 없앰·겉치마가 바닥까지, 가운데 프릴 세로 줄 없앰, 정수리 짙은 점 정리 clean_hair_specks) · 4판(12-14 밤) — 사용자가 고른 2판 느낌 그대로, 앞으로도 조금씩만 손봄. `down2.py` 세 겹 축소 → `make2.py` 2판 칠하기 → `make3.py`가 그 위에서 튀는 칸 정리·검은 초록 올리기·드릴/리본 경계·얼굴 살빛·눈 한 칸 키움·볼 홍조만 손봄 → base.npy·parts.npz, `anim3.py` 동작 118장(anim12의 80장 + 고유 대기 셋: 네 정령 빛방울·꽃 피우기·'오호호' 웃음, HeroSprite ELEMENTALIST 표와 차례를 맞출 것) → sprites/elementalist_hd.png. 고칠 때: make3 → anim3. 다시 칠하거나 손도트로 바꾸지 말 것(사용자가 2판 느낌을 원함). 손도트 elem13·elem14는 버림, elem8~10도 버림(elem9/src.py만 씀)
  - `vamp/blood_sword.py` : 뱀파이어 궁극기 '생명선' 그림(effects/blood_sword.png 1760x272) — 소환되는 피의 검(0,0)·능력 아이콘(16,0, hero_icons 115에도)·칼자국(32,0, 48x6), 3연격: 큰 참격 64x64 20장(0,16, 축 18,32, 1타는 그대로·2타는 위아래 뒤집어 올려베기)·찌르기 80x32 22장(0,80, 축 8,16)·충격 32x32 8장(0,112)·(0,144)는 비어 있음(검풍 고리는 뺌)·큰 참격의 빛 겹 64x64 20장(0,208, 같은 장·축으로 빛 섞기 덧그림 — 날 테두리·날 끝 섬광·반짝임·불티). 빛깔은 짙은 적색(12-21 3판, 게임에서 빛 섞기 없이 보통으로 그림), 모두 시간으로 계산해 0.018초마다 한 장씩 촘촘히 찍음 — 시간표(A0·A1·SW_T·TH_W0 등)는 BloodSwordFX 상수와 맞출 것. 확인 GIF는 `vamp/mock_combo.py`(BloodSwordFX의 시간표를 그대로 흉내, 현재 폴더에 GIF와 장면 모음을 씀)
  - `summoner/vault_icon.py` : 예전 '소환수 책' 그림 (items.png 53줄 4칸, SUMMON_VAULT). 지금은 `summoner/tome_icons.py` — 『이차원 소환서』(53줄 6칸 SUMMON_TOME 15x15, 코드는 ContractRing 이름 그대로, 소환수 저장 SummonVault가 그 안에 있음)와 시공의 결정 1~4성(53줄 7~10칸 TIME_CRYSTAL, items/summoner/TimeCrystal)
  - `summoner/legends.py` : 5성 전설 8명 (3판 12-22) — 원작 영웅 도트(갑옷 단계 줄)는 자세·윤곽 틀로만: 칸을 부위 글자(H 머리·F 살·e 눈·T 윗옷·L 아랫옷·B 신발·C 망토)로 나눈 뒤 전설마다 새 재질로 px3가 칠하고, 머리 모양·모자·장신구·무기를 장마다 머리·손 위치에 맞춰 새로 그림(원작과 겹치는 데 없게 — 사용자 요청). 쓰러짐은 흐려지며 가라앉음 → sprites/summons/legend_*.png (20x20 16장, 원작 HeroSprite 차례 — SummonSprite.Legend). make.py가 함께 부름
  - `summoner/gpt_legends/` : 5성 전설 정밀판 8명 모두(12-22). 아스트레아·루나리스·엘리시아는 GPT판 — `*_src.png`(사용자가 준 GPT 그림, 마젠타 바탕) → `down.py` 칸 단위로 줄임(원본 한 칸 19.5px로 셋 모두 같은 키) → `tidy.py` 비슷한 색 묶기·외톨이 칸 정리·밝은 가장자리에 짙은 외곽선 → `build.py` 손볼 곳(루나리스 눈·모자 별)과 동작 16장(무기 겹을 따로 떼어 검은 RotSprite식으로 돌려 베기, 지팡이는 옮기며 끝이 빛남, 걷기는 몸 들썩임+발 하나씩, 쓰러짐은 흐려지며 가라앉음) → sprites/summons/legend_<이름>.png 48x48 16장, 게임에서 0.5배(SummonSprite.Legend(tex, 48)). legends.py는 GPT_DONE에 든 이름은 덮어쓰지 않고 build.py를 부름. 새로 받은 그림은 LEG 표에 몸 가운데·발바닥 원본 좌표와 무기 칸 고르는 규칙을 더하고 GPT_DONE에도 넣을 것. 프롬프트는 `gpt_guide/`. 나머지 다섯은 `variants.py` — 아스트레아(가론·실피나·바르칸·카엘)·엘리시아(프레야) GPT 몸 틀을 부위(머리·꼬리·리본·살·눈·밝은 천·푸른 장식·망토·남빛·금·신발)로 나눠 밝기 차례대로 새 사다리에 옮겨 칠하고(remap), 머리·갑옷은 `overlay.py`로 바꿈(12-22 새벽, 사용자 요청 '씌울 그림을 먼저 그리고 단순화해 도트로'): 8배 크기에 다각형·타원·선으로 씌울 그림을 그린 뒤 칸마다 가장 많이 덮인 재질로 48칸 도트로 줄이고, 재질마다 네 단(외곽선·그늘·바탕·빛) 베벨 명암과 외곽선을 넣음. 12-22 새벽 2판: 큰 덩어리를 평평하게 덮으면 GPT 밑그림의 명암이 죽어서(가론 머리가 덮개처럼·실피나 두건이 초록 덩어리·바르칸 갑옷이 평평) 'tint' 재질을 씀 — 밑그림이 있는 칸은 밑그림 밝기 차례대로 네 단에 옮겨 칠하고 새로 생기는 칸만 베벨. 12-22 새벽 3판(아스트레아와 겹치지 않게 실루엣부터): 새로 생기는 칸은 결 무늬(overlay.strands 머리 가닥·folds 천 주름)+왼쪽 위 빛으로 칠하고, 'under'는 몸 뒤에만, 'repaint'는 밑그림 위도 무늬로. 가론 꼬리·뒷머리를 없애고 짧고 거친 머리·뒤로 날리는 머리띠 매듭·턱수염·짙은 털 망토깃·가죽 바지, 대검은 대기·걷기 때 거꾸로 땅에 꽂고 쥠(build.frames_from의 rest_weapon=planted), 실피나 꼬리·긴 뒷머리·긴 망토를 없애고 단발·내려 쓴 두건 주름·등의 화살통(깃 셋)·가죽 조끼·짧은 초록 튜닉·가죽 바지·금 이마띠, 바르칸 꼬리 모양 깃털을 없애고 투구 위 앞에서 뒤로 흐르는 볏 장식·땅까지 끌리는 넓은 진홍 망토·허리 판·정강이받이·뒤 어깨받이, 카엘 뾰족 두건 끝·가죽 끈·주머니·어깨 가리개, 프레야 땋은 머리 한 갈래·털 뭉치 망토깃(tint — 흰 직사각형이 되던 것 고침)·얼음빛 코르셋. 투구·왕관·무기는 손도트 격자. `hero_variants.py`(원작 영웅 도트+덧붙임판)는 사용자가 되돌려 안 씀. 넷 중 GPT 그림을 받으면 LEG로 옮기고 VAR에서 뺄 것
  - `summoner/talent_icons.py` : 소환사 특성 아이콘 11개 (talent_icons 403~413) — 8배 모양 → 칸 단위 → 네 단 베벨. 특성은 Talent의 SUMMONERS_SNACK~CRYSTAL_ECHO(어나더 테이머일 때 테이머 특성 대신), 효과가 같은 것은 Talent.SUMMONER_ALIAS로 테이머 특성 점수를 대신함(Hero.pointsInTalent)
  - `summoner/legend_ui.py` : 5성 전용 창(WndLegend) 그림 interfaces/legend_ui.png — 전설마다 테두리 나인패치 32x32(여백 9, y=0)·문장 16x16(y=32), 차례는 WndLegend.ORDER. `mock_legend_ui.py`로 창 확인 그림
  - `summoner/msgs_legends.py` : 5성 대사(상황별: appear·boss·faint·levelup·kill·hero_low·idle·interact, 개수는 LegendVoice.COUNTS)·별칭·배경 이야기 한/영 → actors.mobs.summons.legendvoice.*. 5성 정밀판 시트는 24장(16~23 특별 대기 — build.py, Legend 스프라이트가 가만히 있을 때 가끔 재생)
  - `uskills/gen_summon.py` + `summon_spec.py` : 소환수 43종 고유 기술 5개씩(215)과 계통 공용 기술 15개 — 아이콘(partner_skills.png 120번부터)·TamerPartner 기술/종 표(SM_ 종, SUMMON_POOL)·기술 이름 문구를 만듦. `python3 gen_summon.py write`
  - `another/summoner_recolor.py` : 소환사 그림 — 테이머의 주황 톤(머리·코트·가죽)을 남색·짙은 푸른색으로(살·금 장식·눈·넥타이는 그대로) → sprites/tamer_summoner_hd.png, splash3/summoner_cut.png → `splash3/bgs3.py summoner`로 splashes/tamer_summoner.png
  - `summoner/icons.py` : 어나더 테이머 '소환사'의 소환 주문서·계약 반지 그림 (items.png 53줄 1·2칸 — 이 줄을 붙이며 items.png 높이 848, ItemSpriteSheet.TX_HEIGHT와 맞출 것)
  - `summoner/make.py` : 소환수 43종 그림 (3판 12-21, 4성은 12-22 밤 4판 24칸 — tier4.py, 예전 20칸은 tier4_v3.py: tier1~4.py에(5성은 legends.py) 종마다 **재질 글자 격자**(mat 재질 → 색, fix 고정색), `px3.py`가 녹픽던식으로 칠함 — 재질마다 8단 빛깔 사다리(hq, 12-22: 그늘은 푸른 쪽·빛은 노란 쪽, 노랑·채도 높은 빛깔은 그늘에서 덜 돌림), 빛깔 경계 체크 디더, 재질 결 플래그(make.py TEXTURES: fur·scale·stone·cloth·leaf·metal), 윗면 빛 테두리·안쪽 윤곽선, 덩어리 가장자리 거리로 입체 명암, 다른 재질 아래 그늘, 닿은 재질 빛깔의 외곽선, 얼굴 살빛은 밝게만, `stripes`로 깃털 결 — 그리고 13장 동작을 만듦 → sprites/summons/<이름>.png. 그림이 넘치면 칸을 넓히고 SummonSprite의 칸 크기를 자동으로 고침. 칸 차례: 0-1 대기, 2-5 걷기, 6-8 공격, 9-12 쓰러짐. `python3 -c "import make; make.roster('출력.png')"`로 별마다 모아 보기). 예전 px.py는 안 씀. 종 목록·특성은 actors/mobs/summons/SummonMob
  - `splash3/` : 영웅 선택 시작화면(12-14) — `cut.py` 인물 오려 내기(정령사 GPT 그림 `elem_gpt_src.png`, 테이머는 예전 시작화면에서, 도박사 `../gambler/cut.png`, 마스터는 그 금빛판), `bgs3.py` 배경 네 장(정령의 온실·탐험가의 야영지·비밀 카드룸·끝없는 카지노 회랑)을 400x225로 그려 합성 → splashes/
  - `another/` : 어나더 캐릭터 — `master_recolor.py` 도박사 그림 초록→금(마스터 도트·시작 그림), `parallel_items.py` 마스터의 4·5성 평행세계 장비 그림 30종(items.png 47~48줄, 차례는 Gacha.masterOrder(); 예전 `master_items.py`는 차례·좌표만 빌려 씀), 효과는 `items/gacha/ParallelGear.java`, `master_banners.py` 마스터 전용 배너 3장(엔드리스 카지노·적뢰의 성·고대 기술 공방, gacha.png 0,400~560), `msgs_master.py` 마스터 장비 이름·설명 한/영, `msgs_master2.py` 망가진 카드덱·마스터 특성 문구, `broken_deck.py` 망가진 카드덱 그림(46줄 15칸), `theme_banners2.py` 낡은 도서관·외계 기술 배너와 마스터판(gacha.png 0,640~880), `gen_theme_items.py` 새 테마 장비 자바 파일 생성, `msgs_themes2.py` 그 문구, `master_ui.py` 마스터 비단 UI(interfaces/master_ui.png·master_silk.png)와 배너별 카드 뒷면(gacha.png 160,230~)
  - `roulette/` : 도박사 갑옷 기술 '운명의 룰렛' — `roulette_px.py`(12-20 3판 도트판, 모두 1배: 판 roulette_frames.png(98x98, 5도마다 72장 + 빠른 판 72장)·당첨 빛줄기 roulette_spot.png·테두리/전구/바늘 5장/덮개/단추/결과 띠 roulette_px.png(좌표는 WndRoulette와 맞출 것, 단추 나인패치는 슬롯머신 창도 씀), 칸 차례·너비는 RouletteSpins.Sector와 맞출 것), `mock_px.py` 돌아가는 모습 GIF, `roulette2.py` 기술 아이콘(hero_icons 103)은 2판 때 찍은 그대로(스크립트는 지움), `roulette.py`(1판, 이제 특성 아이콘 talent_icons 397~399만), `msgs.py` 칸·버프·창 문구, `msgs2.py` 12-20 밤 칸 개편 문구(금화·행운 버프·혼돈·연금술 에너지·속임수·칩·기적, 혼돈은 CursedWand 이로운 쪽 효과)
  - `platinum/` : (상점 물건 그림은 12-20 저녁 `items4.py` — 원작식 외곽선, 새 물건 12종 포함 items.png 51줄 16칸 + 52줄 15칸. 창 그림은 `shop_ui2.py`(platinum_shop.png·platinum_lounge.png, 확인 mock_shop4.py), 새 물건 문구 `msgs_shop4.py`) 하이 롤러(도박사 두 번째 전직) 슬롯머신·도박사 전용 상점(플래티넘 라운지 '래빗 홀') — `shop_ui.py`(상점 창 나인패치 interfaces/platinum_shop.png, 주인 그림 keeper_src.png(사용자가 준 GPT 그림) → interfaces/platinum_keeper.png(110x100을 1/2로 — 사용자가 고른 판, 1배 도트판은 되돌림)·꾸민 말풍선·이름표, 좌표는 WndPlatinumShop과 맞출 것), `pixelize.py` GPT 그림을 1배 도트로 줄이는 공용 도구, `slot_machine.py` 슬롯머신 몸체·레버(slot_src.png = 사용자가 준 GPT 그림, 단추만 지움 → interfaces/slot_machine.png, 릴 창·전구 좌표는 WndSlots와 맞출 것), `mock_slots.py`, `mock_shop.py` 창 확인 그림(세로·가로 `land`), `items2.py`(12-20 2판: 상점 물건 items.png 51~52줄·릴 그림 interfaces/slots.png 20x20+릴 면 26칸, WndSlots.STRIP 차례) + `shade.py` 명암 엔진, `items.py`(1판, 이제 전직 hero_icons 102·슬롯 버튼 114·특성 talent_icons 400~402만 — write하면 물건 그림도 1판으로 덮으니 주의), `msgs.py` 전직·특성·상점·황금 몹 문구
  - `gacha/` : 운명의 딜러(도박사 첫 전직) 뽑기 — `icons3.py` 카지노 테마 장비(items.png 44줄), `icons4.py` 폭풍의 성·스팀펑크 테마 장비(45줄)와 스페이드 에이스·하트 퀸, `icons5.py` 카지노 3성 음식(45줄 끝)·테마 5성 추가분과 태엽식 강화 외골격(46줄), `icons6.py` 마스터 6성 전설 장비 4종(46줄 7~10칸), `icons7.py` 마스터 전용 4성 투척 무기 3·행운의 마법 막대(46줄 11~14칸), `icons8.py` 낡은 도서관·외계 기술 장비 16종(50줄), `ui.py` 뽑기 창 그림(`interfaces/gacha.png`: 배너 5장·카드·별·칩), `heroicons.py` 전직·버튼·운명의 딜러 특성 아이콘, `talenticons.py` 도박사 기본 특성 아이콘(talent_icons 375~385), `mastericons.py` 어나더 마스터 특성 아이콘(386~396), `msgs.py` 한/영 문구, `mock2.py` 구현 화면 목업
- 정밀 도트(HD) 스프라이트는 크게 그린 뒤 `scale.set(...)` + `HeroSprite.smooth(texture, scale)`로 줄여 그린다 (예: `YogFragmentSprite` 192px × 1/3).

## 남은 일 (2026-12 기준)
- PC 버전 zip 배포: desktop 모듈의 `jpackageImage`로 Java 포함 Windows 실행 파일을 만들어 릴리스에 올리기.
  그 전에 확인할 것 — 저장 폴더가 원작과 겹치지 않게(`appPackageName`/`DesktopLauncher`의 vendor), 원작 업데이트·뉴스 알림이 뜨지 않게(desktop은 githubUpdates·shatteredNews를 씀).
- 26~29층 장치(균열 문·시간 왜곡 방·잔상·메아리 몹), 28층을 고른 광산 루트에 맞추기. (26~29층 몹은 12-20 밤 RiftEmpowered로 층마다 지역 몹 + 승천 배율 + 능력 하나)
- 고룡의 둥지: 25층 붉은 고룡은 1차 구현(게임에서 확인 필요), 층별 구조(22 기둥 회랑·23 증기 분출구·24 지구라트), 용의 보물 더미 방, 엑스칼리버 이벤트.
- 마법 기사·유물수집가 마무리, 테이머 갑옷 능력, 도박사 갑옷 기술 둘(운명의 룰렛 말고는 도적 것을 빌림).
