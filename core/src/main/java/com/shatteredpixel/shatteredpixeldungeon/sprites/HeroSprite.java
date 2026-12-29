/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import java.util.ArrayList;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HeroDisguise;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.gltextures.SmartTexture;
import com.watabou.gltextures.TextureCache;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.RectF;

public class HeroSprite extends CharSprite {
	
	private static final int FRAME_WIDTH	= 12;
	private static final int FRAME_HEIGHT	= 15;
	
	private static final int RUN_FRAMERATE	= 20;

	//모드: 64x64칸의 세밀한 도트(꼬마 비율). 다른 영웅과 키가 비슷하도록 줄여 그림
	public static final int HD_WIDTH = 64, HD_HEIGHT = 64;
	public static final float HD_SCALE = 0.32f;

	//화면에서 도트 한 칸이 화면 한 픽셀 이상이면 또렷하게, 그보다 작아지면 뭉개지지 않게 부드럽게 줄임
	public static void smooth( com.watabou.gltextures.SmartTexture tx ){
		smooth( tx, HD_SCALE );
	}
	public static void smooth( com.watabou.gltextures.SmartTexture tx, float drawScale ){
		float r = com.watabou.noosa.Camera.main != null ? com.watabou.noosa.Camera.main.zoom * drawScale : 1f;
		int mode = r >= 0.95f ? com.watabou.glwrap.Texture.NEAREST : com.watabou.glwrap.Texture.LINEAR;
		tx.filter( mode, mode );
	}
	private HeroClass look;
	
	private static TextureFilm tiers;
	
	private Animation fly;
	private Animation read;

	//모드: 세밀한 도트 영웅의 고유 대기 동작 (가만히 있으면 가끔 재생)
	private Animation[] specials;
	private int[] idleSpecials;
	private Animation stop;
	private float idleTimer = 0, nextSpecial = 2.5f;

	//모드: 세밀한 도트 영웅의 동작 표 ({초당 프레임, 프레임...})
	//  0 대기, 1 걷기, 2 쓰러짐, 3 공격, 4 조작, 5 날기, 6 읽기, 7 멈춤(걷기 → 대기 사이), 8~ 고유 대기 동작
	public static int[][] hdAnims( HeroClass cls ){
		if (cls == HeroClass.TAMER && com.shatteredpixel.shatteredpixeldungeon.AnotherMode.drawAnother( cls )) return SUMMONER;
		switch (cls){
			case VAMPIRE: return new int[][]{
					//숨쉬기·머리카락과 드레스가 산들거림. 세 바퀴(4초)에 한 번, 약 0.25초 동안 눈을 깜빡임 (58 반쯤 감음, 59 감음, 60 반쯤 뜸)
					{12, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 58, 59, 60, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7},
					{20, 8, 9, 10, 11, 12, 13, 14, 15},                     //진행 방향을 바라보며, 머리카락이 뒤로 날리는 걸음
					{14, 16, 17, 18, 19, 20, 21},
					{18, 22, 23, 24, 25, 26, 27},                           //웅크림 → 치켜듦 → 내려벰(잔상) → 마무리
					{12, 28, 29, 30, 29, 30, 31},                           //원작 영웅처럼 살짝 숙이고, 가운데 모은 작은 두 손만 꼼지락거림
					{4, 32, 33},
					{18, 34, 35, 36, 36, 36, 35, 36, 36, 35, 34},
					{10, 54, 55, 56, 57},                                   //멈추면 바로 서고, 머리카락·드레스만 관성으로 쏠렸다 가라앉음
					{6, 37, 38, 39, 40, 41, 41, 41, 42, 42, 43, 44, 43, 44, 39, 38, 37},   //와인을 마시며 음미
					{6, 45, 46, 47, 48, 49, 50, 49, 50, 51, 51, 52, 53, 53}};             //꾸벅꾸벅 졸다가 깸
			case ELEMENTALIST: return new int[][]{
					//숨쉬기: 몸이 내려갔다 올라올 때 머리·리본이 한 박자 늦게, 드릴 머리 6마디가 위에서 아래로 물결치고 치맛단이 산들거림. 가끔 눈 깜빡임
					{12, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 0, 0, 1, 1, 2,
						2, 3, 3, 4, 4, 5, 5, 77, 78, 79, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 0, 0, 1, 1, 2, 2, 3, 3, 4,
						4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11},
					//진행 방향으로 몸을 숙이고 2~3칸 통통 튀며 발을 번갈아 내딛음, 머리·리본·치맛단이 한 박자 늦게 따라오고 드릴 머리는 뒤로 날림
					{18, 12, 13, 14, 15, 16, 17, 18, 19},
					//움찔 → 무릎이 꺾임 → 기울며 쓰러짐 → 바닥에 닿아 한 번 튕기고 드릴 머리가 퍼짐
					{12, 20, 21, 22, 23, 24, 25, 26, 27},
					//예비 동작(지팡이를 뒤로 눕힘) → 곧게 들어 꽃 끝에 빛을 모음 → 앞으로 기울여 터뜨림 → 잎이 흩날림 → 가라앉음
					{20, 28, 29, 30, 31, 32, 33, 34, 35},
					//살짝 숙여 내려다보며 가슴께 손을 꼼지락
					{12, 36, 37, 38, 39, 40, 41, 37, 38},
					//떠올라 치맛단·드릴 머리가 바람에 나부낌
					{6, 42, 43, 44, 45},
					//두루마리를 펼쳐 고개를 숙이고 눈으로 줄을 따라 읽음
					{10, 46, 47, 48, 49, 48, 49, 48, 50, 47, 46},
					//멈추면 드릴 머리·치맛단이 앞으로 쏠렸다 되돌아와 가라앉음
					{10, 73, 74, 75, 76},
					//작은 숲의 정령빛을 고개로 좇다가 지팡이 끝 꽃에 내려앉으면 방긋 → 반짝이며 흩어짐
					{7, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 62},
					//무릎을 굽혀 고개 숙여 인사, 리본·드릴 머리가 따라 흔들림
					{7, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72},
					//지팡이 꽃에서 물·불·땅·바람 빛방울이 하나씩 나와 몸 둘레를 돌고, 고개로 좇다가 꽃으로 모여 반짝 → 방긋
					{8, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 93},
					//지팡이로 바닥을 톡 치면 발치에 꽃이 차례로 피고, 꽃잎이 바람에 흩날림
					{7, 94, 95, 96, 97, 98, 99, 100, 101, 101, 102, 103, 104, 105},
					//'오호호': 고개를 살짝 젖히고 눈웃음, 어깨가 통통 들썩이며 드릴 머리가 따라 튐
					{9, 106, 107, 108, 109, 110, 111, 112, 113, 114, 115, 116, 117}};
			case MAGIC_KNIGHT: return new int[][]{
					//숨쉬기: 윗몸이 내려갔다 올라오고 머리는 반 박자 늦게, 망토 자락이 산들거림. 곁의 에테르 점토 구슬이 불꽃처럼 일렁임. 세 바퀴에 한 번 눈 깜빡임
					{12, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 8, 9, 10, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7},
					{18, 11, 12, 13, 14, 15, 16, 17, 18},                  //정령사처럼 몸 전체가 통통 튀며 발을 번갈아 내딛고, 머리·리본·옆머리가 차례로 늦게 따라오고 망토 자락이 산들, 점토 구슬도 한 박자 늦게
					{10, 46, 47, 48, 49, 50, 51, 52, 53},                  //움찔 → 무릎이 꺾여 주저앉고 고개를 떨굼, 점토가 희미한 빛가루로
					{22, 23, 24, 25, 26, 27, 28, 29, 30, 31},              //점토를 칼날로 뽑아 치켜듦 → 내려베며 잔상 호 → 끝 섬광 → 빛가루로 풀려 돌아감
					{12, 32, 33, 34, 35, 35, 36, 37},                      //앞쪽 바닥을 보고 웅크려 점토를 바닥에 대며 반짝
					{6, 38, 39},
					{9, 40, 41, 42, 43, 43, 44, 45},                       //점토에서 두루마리가 빚어짐 → 펼쳐 읽음 → 빛남 → 빛가루가 점토로
					{10, 19, 20, 21, 22},                                  //멈추면 옆머리 끝·망토 자락이 앞으로 쏠렸다 가라앉고 리본이 한 번 톡
					{7, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63},           //일렁이던 점토를 손 앞에 끌어모아 동그랗게 빚었다가 다시 풀어 놓음
					{7, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73},           //기사의 경례: 점토를 곧은 빛의 칼날로 빚어 세웠다가 내림 (행동 전용)
					//혼자 귀여운 포즈 연습: 뒤돌아 아무도 없는지 확인 → 점토로 하트를 빚어 통통 뛰며 눈웃음 → 하트가 머리 위 고양이 귀가 됨,
					// 갸웃 + 볼에 작은 하트 → 문득 정신이 들어 멈칫, 볼부터 얼굴 전체가 빨개지고 귀가 처지며 식은땀·김, 부들부들
					// → 귀가 펑 흩어지고 홱 돌아섬 → 다시 앞을 보며 아무 일 없었던 척
					{9, 74, 75, 76, 75, 74, 77, 78, 79, 80, 81, 80, 82, 83, 84, 85, 84, 85, 86, 87, 88, 89, 90, 91, 90, 91, 92, 93, 94, 95, 96, 97, 97}};
			case TAMER: return new int[][]{
					//숨쉬기: 윗몸이 내려갔다 올라오고 머리는 반 박자 늦게, 코트 자락·등불이 흔들리고 캡슐 핵이 맥동. 세 바퀴에 한 번 눈 깜빡임
					{12, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 8, 9, 10, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7},
					{18, 11, 12, 13, 14, 15, 16, 17, 18},                  //정령사처럼 몸 전체가 통통 튀며 발을 번갈아 내딛고, 머리·옆머리·배낭이 한 박자 늦게, 코트 자락·등불이 산들
					{10, 41, 42, 43, 44, 45, 46, 47, 48},                  //움찔 → 무릎이 꺾여 주저앉고 고개를 떨굼, 캡슐이 굴러감
					{18, 23, 24, 25, 26, 27, 28, 29},                      //캡슐을 치켜들었다가 앞으로 내리쳐 번쩍
					{10, 30, 31, 32, 33, 34, 33, 34},                      //웅크려 캡슐을 바닥 쪽으로 내밀고 꼼지락
					{4, 35, 36},
					{10, 37, 38, 39, 38, 39, 40},                          //캡슐 손을 내리고 두루마리를 펼쳐 읽음
					{10, 19, 20, 21, 22},                                  //멈추면 코트 자락이 앞으로 쏠렸다 가라앉고 옆머리가 한 번 톡
					{9, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58},           //캡슐을 위로 톡 던졌다가 받음
					{7, 59, 60, 61, 62, 63, 64, 65, 66}};                  //캡슐을 얼굴 곁으로 가져와 빛을 들여다보고 방긋
			case GAMBLER: return new int[][]{
					//숨쉬기: 윗몸이 내려갔다 올라오고 머리는 반 박자 늦게, 긴 뒷머리·코트 자락이 산들거림. 세 바퀴에 한 번 눈 깜빡임
					{12, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 8, 9, 10, 6, 7, 7,
						0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7},
					{18, 11, 12, 13, 14, 15, 16, 17, 18},                  //정령사처럼 몸 전체가 통통 튀며 발을 번갈아 내딛고, 머리·모자 리본·카드 손이 한 박자 늦게, 긴 머리는 뒤로 날리며 흔들림
					{10, 41, 42, 43, 44, 45, 46, 47},                      //움찔 → 주저앉고 고개를 떨굼, 카드가 흩어짐
					{18, 23, 24, 25, 26, 27, 28, 29},                      //카드 손을 뒤로 당겼다가 휙 던짐
					{10, 30, 31, 32, 33, 34, 33, 34},                      //살짝 숙여 카드를 내밀고 꼼지락
					{4, 35, 36},
					{10, 37, 38, 39, 38, 39, 40},                          //두루마리를 펼쳐 읽음
					{10, 19, 20, 21, 22},                                  //멈추면 뒷머리 끝·코트 자락이 앞으로 쏠렸다 가라앉고 리본이 한 번 톡
					{9, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57},           //카드 한 장을 튕겨 올려 빙글 돌리다 받음
					{7, 58, 59, 60, 61, 62, 63, 64, 65}};                  //카드 부채를 얼굴 곁으로 가져와 슬쩍 보고 눈웃음
			default: return null;
		}
	}

	//소환사 (검은 후드 로브): 테이머와 그림도 동작도 따로 — tools/art-src/summoner/hero_guide/robe.py
	private static final int[][] SUMMONER = {
			//숨쉬기: 두건이 내려갔다 올라오고 소매가 반 박자 늦게, 두건 끝과 치맛자락이 산들거림. 세 바퀴에 한 번 눈 깜빡임
			{10, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7,
				0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 8, 9, 10, 6, 7, 7,
				0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7},
			{16, 11, 12, 13, 14, 15, 16, 17, 18},                  //바닥을 미끄러지듯, 자락과 두건 끝이 뒤로 흐름
			{10, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56},          //눈빛이 꺼지고 로브가 빈 옷처럼 무너져 내림, 푸른 빛 한 줄기가 빠져나감
			{18, 23, 24, 25, 26, 27, 28, 29, 30},                  //앞 소매를 들어 소매 끝에서 푸른 빛을 터뜨림
			{10, 31, 32, 33, 34, 35, 34, 35, 34},                  //고개를 숙이고 두 소매를 모아 빛을 비춤
			{6, 37, 38, 39, 40},
			{10, 41, 42, 43, 44, 45, 46, 45, 44, 42, 41},          //두루마리를 펼쳐 눈으로 줄을 따라 읽음
			{10, 19, 20, 21, 22},                                  //멈추면 자락과 소매가 앞으로 쏠렸다 가라앉음
			{9, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72},      //소매에서 나온 빛구슬이 두건 둘레를 한 바퀴 돌고 돌아옴
			{7, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86},             //소매 속에서 작은 소환수의 두 눈이 빼꼼
			{9, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101, 102}};  //발밑에 소환진이 번지고 자락이 떠오름

	public static Animation hdAnim( TextureFilm film, int[] def, boolean loop ){
		Animation a = new Animation( def[0], loop );
		Object[] f = new Object[def.length - 1];
		for (int j = 1; j < def.length; j++) f[j - 1] = def[j];
		a.frames( film, f );
		return a;
	}

	//모드: 고유 동작을 직접 재생 (마법 기사의 경례 등). 없으면 시전 동작으로 대신함
	public void playSpecial( int index ){
		if (specials != null && index >= 0 && index < specials.length){
			idleTimer = 0;
			play( specials[index] );
		} else if (ch != null){
			operate( ch.pos );
		}
	}

	private boolean isSpecial( Animation a ){
		if (specials == null || a == null) return false;
		for (Animation s : specials) if (s == a) return true;
		return false;
	}

	public HeroSprite() {
		super();
		
		look = Dungeon.hero.heroClass;
		texture( sheetOf( look ) );
		updateArmor();
		
		link( Dungeon.hero );

		if (ch.isAlive())
			idle();
		else
			die();
	}

	private static String sheetOf( HeroClass cls ){
		return cls.hdSheet() != null ? cls.hdSheet() : cls.spritesheet();
	}

	public void disguise(HeroClass cls){
		look = cls;
		texture( sheetOf( cls ) );
		updateArmor();
	}
	
	public void updateArmor() {

		TextureFilm film;
		if (look != null && look.hdSheet() != null){
			film = new TextureFilm( texture, HD_WIDTH, HD_HEIGHT );
			//칸 아래 가운데를 기준으로 커지므로 발은 그대로 땅에 붙음
			float s = HD_SCALE * look.hdScale();
			smooth( texture, s );
			scale.set( s );
		} else {
			film = new TextureFilm( tiers(), Dungeon.hero.tier(), FRAME_WIDTH, FRAME_HEIGHT );
			scale.set( 1f );
		}
		
		int[][] hd = (look != null && look.hdSheet() != null) ? hdAnims( look ) : null;
		specials = null;
		stop = null;
		if (hd != null){
			idle = hdAnim( film, hd[0], true );
			run = hdAnim( film, hd[1], true );
			die = hdAnim( film, hd[2], false );
			attack = hdAnim( film, hd[3], false );
			zap = attack.clone();
			operate = hdAnim( film, hd[4], false );
			fly = hdAnim( film, hd[5], true );
			read = hdAnim( film, hd[6], false );
			stop = hdAnim( film, hd[7], false );
			specials = new Animation[hd.length - 8];
			for (int i = 8; i < hd.length; i++) specials[i - 8] = hdAnim( film, hd[i], false );
			//가만히 있을 때 저절로 나오는 고유 동작 (행동 전용 동작은 뺌: 마법 기사의 경례)
			ArrayList<Integer> pool = new ArrayList<>();
			for (int i = 0; i < specials.length; i++){
				if (look == HeroClass.MAGIC_KNIGHT && i == 1) continue;
				pool.add( i );
			}
			idleSpecials = new int[pool.size()];
			for (int i = 0; i < idleSpecials.length; i++) idleSpecials[i] = pool.get( i );
		} else {
			idle = new Animation( 1, true );
			idle.frames( film, 0, 0, 0, 1, 0, 0, 1, 1 );
			
			run = new Animation( RUN_FRAMERATE, true );
			run.frames( film, 2, 3, 4, 5, 6, 7 );
			
			die = new Animation( 20, false );
			die.frames( film, 8, 9, 10, 11, 12, 11 );
			
			attack = new Animation( 15, false );
			attack.frames( film, 13, 14, 15, 0 );
			
			zap = attack.clone();
			
			operate = new Animation( 8, false );
			operate.frames( film, 16, 17, 16, 17 );
			
			fly = new Animation( 1, true );
			fly.frames( film, 18 );

			read = new Animation( 20, false );
			read.frames( film, 19, 20, 20, 20, 20, 20, 20, 20, 20, 19 );
		}
		
		if (Dungeon.hero.isAlive())
			idle();
		else
			die();
	}
	
	@Override
	public void place( int p ) {
		super.place( p );
		if (Game.scene() instanceof GameScene) Camera.main.panFollow(this, 5f);
	}

	@Override
	public void move( int from, int to ) {
		super.move( from, to );
		if (ch != null && ch.flying) {
			play( fly );
		}
		Camera.main.panFollow(this, 20f);
	}

	@Override
	public void idle() {
		//모드: 걷다가 멈추면 몸은 곧바로 서되, 머리카락·옷자락이 관성으로 흔들리다 가라앉는 장면을 먼저 보여 줌
		if (stop != null && ch != null && ch.isAlive() && !sleeping && !ch.flying){
			if (curAnim == run){
				play( stop );
				return;
			}
			if (curAnim == stop && !finished) return;
		}
		plainIdle();
	}

	private void plainIdle() {
		super.idle();
		if (ch != null && ch.flying) {
			play( fly );
		}
	}

	@Override
	public void jump( int from, int to, float height, float duration,  Callback callback ) {
		super.jump( from, to, height, duration, callback );
		play( fly );
		Camera.main.panFollow(this, 20f);
	}

	public synchronized void read() {
		animCallback = new Callback() {
			@Override
			public void call() {
				idle();
				ch.onOperateComplete();
			}
		};
		play( read );
	}

	@Override
	public void bloodBurstA(PointF from, int damage) {
		//Does nothing.

		/*
		 * This is both for visual clarity, and also for content ratings regarding violence
		 * towards human characters. The heroes are the only human or human-like characters which
		 * participate in combat, so removing all blood associated with them is a simple way to
		 * reduce the violence rating of the game.
		 */
	}

	@Override
	public void update() {
		sleeping = ch.isAlive() && ((Hero)ch).resting;
		
		super.update();

		//모드: 휘두르는 동작이 끝났거나 다른 동작으로 바뀌면 다시 조작을 받음 (기술이 차례를 넘겼으면 이미 풀려 있음)
		if (animCallback == null || curAnim != attack) ((Hero) ch).release();

		//모드: 뱀파이어의 핏빛 날개가 새 그림에도 붙어 있게 함
		if (ch != null && ch.flying) com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BloodWings.ensureFx( this );
		//모드: 진조의 왕관도 새 그림 위에 다시 얹음
		if (ch != null && parent != null) com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.CrimsonCrown.Crown.ensureFx( this );

		//가만히 서 있으면 몇 초마다 고유 대기 동작을 함
		if (specials != null && ch != null && ch.isAlive() && !sleeping && !isMoving && curAnim == idle && !ch.flying){
			idleTimer += Game.elapsed;
			if (idleTimer >= nextSpecial){
				idleTimer = 0;
				nextSpecial = com.watabou.utils.Random.Float( 2.5f, 5f );
				play( specials[idleSpecials[com.watabou.utils.Random.Int( idleSpecials.length )]] );
			}
		} else if (!isSpecial( curAnim )){
			idleTimer = 0;
		}
	}

	@Override
	public synchronized void onComplete( Animation anim ) {
		if (isSpecial( anim ) || (stop != null && anim == stop)){
			plainIdle();
			return;
		}
		super.onComplete( anim );
		//콜백이 딸린 공격이나 시전(zap)은 원작에서 마지막 프레임이 대기 자세라 따로 되돌리지 않음.
		//세밀한 도트 영웅은 마지막 프레임이 휘두른 자세이므로, 다른 동작이 시작되지 않았다면 직접 대기로 되돌림
		//(콜백이 같은 동작을 다시 시작했거나 새 콜백을 걸어 두었다면 건드리지 않음)
		if (specials != null && (anim == attack || anim == zap) && curAnim == anim && finished
				&& animCallback == null && ch != null && ch.isAlive()){
			plainIdle();
		}
	}

	//모드: 영웅 고유 공격 이펙트 (뱀파이어: 은빛 장검 참격, 정령사: 정령빛, 마법 기사: 에테르 참격·형상 기사는 무기별). 영웅 → 대상 방향으로 돌려 그림
	//주의: synchronized를 붙이지 말 것. 이 그림의 자물쇠를 쥔 채 그룹에 이펙트를 더하면(그룹 자물쇠) 그리는 쪽(그룹 → 그림)과 서로 기다리며 게임이 멈춤. 겹치면 안 되는 부분은 super가 이미 막음
	@Override
	public void attack( int cell, Callback callback ) {
		super.attack( cell, callback );
		if (callback != null && ch == Dungeon.hero) ((Hero) ch).hold();
		//테이머는 캡슐로 내리치는 동작 안에 번쩍임이 그려져 있어 따로 덧그리지 않음
		if (look != null && look.hdSheet() != null && look != HeroClass.TAMER && parent != null && ch != null && cell != ch.pos){
			//형상 기사: 빚은 무기 종류마다 다른 기본 공격 이펙트
			if (look == HeroClass.MAGIC_KNIGHT && ch instanceof com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero
					&& ((com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero) ch).subClass == com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.FORM_KNIGHT){
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero h = (com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero) ch;
				com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon form =
						h.belongings.weapon instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay
						? ((com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherClay) h.belongings.weapon).currentForm() : null;
				int row = com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EtherForms.typeOf( form ).ordinal();
				parent.add( new com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX( this, cell,
						com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX.FORM_FX, row, 0.15f, true, 0.6f, 0.3f ) );
				return;
			}
			//모드: 뱀파이어 궁극기 '혈검 개방'이 이어지는 동안은 반투명한 붉은빛 3연격(내려베기 → 올려베기 → 찌르기)
			if (look == HeroClass.VAMPIRE && com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline.active( ch )){
				com.shatteredpixel.shatteredpixeldungeon.effects.BloodSwordFX.slash( this, cell,
						com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline.swingStep( ch ) );
				return;
			}
			parent.add( new com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX( this, cell,
					look == HeroClass.VAMPIRE ? com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX.SLASH
							: look == HeroClass.ELEMENTALIST ? com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX.LEAF
							: look == HeroClass.MAGIC_KNIGHT ? com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX.ETHER
							: com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX.ALCHEMY ) );
		}
	}
	
	public void sprint( float speed ) {
		run.delay = 1f / speed / RUN_FRAMERATE;
	}
	
	public static TextureFilm tiers() {
		if (tiers == null) {
			SmartTexture texture = TextureCache.get( Assets.Sprites.ROGUE );
			tiers = new TextureFilm( texture, texture.width, FRAME_HEIGHT );
		}
		
		return tiers;
	}

	public static Image avatar( Hero hero ){
		if (hero.buff(HeroDisguise.class) != null){
			return avatar(hero.buff(HeroDisguise.class).getDisguise(), hero.tier());
		} else {
			return avatar(hero.heroClass, hero.tier());
		}
	}
	
	//모드: 세밀한 도트 영웅의 첫 프레임에서 몸이 있는 가운데 부분(48x64)을 잘라 height 높이로 줄인 그림.
	//몸을 키워 그리는 영웅(마법 기사)은 그만큼 좁게 잘라서, 초상화에서도 다른 영웅과 키가 같아 보이게 함
	public static Image hdPortrait( HeroClass cl, float height ){
		float k = cl.hdScale();
		int w = Math.round( 48f / k );
		int h = Math.min( HD_HEIGHT, Math.round( HD_HEIGHT / k ) );
		int x0 = Math.max( 0, Math.round( HD_WIDTH / 2f - w / 2f - 0.5f ) );
		Image hd = new Image( cl.hdSheet(), x0, HD_HEIGHT - h, w, h );
		smooth( hd.texture );
		hd.scale.set( height / h );
		return hd;
	}

	public static Image avatar( HeroClass cl, int armorTier ) {
		//세밀한 도트 영웅: 첫 프레임에서 몸이 있는 가운데 부분만 잘라 원래 초상화 크기(약 15칸 높이)로 줄임
		if (cl.hdSheet() != null){
			return hdPortrait( cl, 15f );
		}
		
		RectF patch = tiers().get( armorTier );
		Image avatar = new Image( cl.spritesheet() );
		RectF frame = avatar.texture.uvRect( 1, 0, FRAME_WIDTH, FRAME_HEIGHT );
		frame.shift( patch.left, patch.top );
		avatar.frame( frame );
		
		return avatar;
	}
}
