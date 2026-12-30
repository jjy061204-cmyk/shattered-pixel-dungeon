/*
 * Shattered Pixel Dungeon 모드: 현대 세계 층
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.MovieGoer;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Hoodie;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.LeatherJacket;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.PaddedJacket;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Tracksuit;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.TrenchCoat;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ClawHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.BurgerSet;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernFoods;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.StoreGoods;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.FriedChicken;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.SpicyChicken;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.SoyChicken;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Dakgangjeong;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.PickledRadish;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Apple;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Banana;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Strawberry;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Grapes;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Watermelon;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Tangerine;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Peach;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Lollipop;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.CottonCandy;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.GummyBears;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.StarCandy;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Dalgona;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.MintCandy;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Hamburger;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.DoubleCheeseburger;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.FrenchFries;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.OnionRings;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ChickenNuggets;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.Milkshake;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ArmyStewKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.GambasKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.CreamPastaKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.MalatangKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.SteakKit;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.*;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Crowbar;
import com.shatteredpixel.shatteredpixeldungeon.items.food.BananaMilk;
import com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Bungeoppang;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Butter;
import com.shatteredpixel.shatteredpixeldungeon.items.food.CupCoffee;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Pudding;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryCake;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryMilk;
import com.shatteredpixel.shatteredpixeldungeon.levels.features.LevelTransition;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.tiles.CustomTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Tilemap;
import com.watabou.noosa.audio.Music;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashMap;

//현대 세계 층.
//- 차원 이동 카드로만 들어오고, 귀환 카드로만 나갈 수 있음 (계단 없음)
//- 귀환의 신호기, 워프 신호기 등 다른 층간 순간이동은 막혀 있음 (Dungeon.interfloorTeleportAllowed 참고)
//- 큰길 위쪽에 편의점·카페·금은방·약국·서점, 아래쪽에 철물점·분수 광장·옷가게
//- 아랫길 건너편: 공원, 영화관(예전 주차장 자리, 로비·상영관·관객), 먹자골목
//- 도착 지점 바로 위, 횡단보도 건너편이 금은방 (금화를 코인으로 바꾸는 곳)
//- 물건은 바닥에 늘어놓지 않고, 계산대 점원에게 말을 걸어 메뉴판에서 삼 (ModernClerk 참고)
//- 가게마다 던전 물건 대신 현대 물품을 팖 (items/modern 참고)
public class ModernLevel extends Level {

	//현대 세계 층이 쓰는 분기 번호 (0: 본 던전, 1: 광산·금고)
	public static final int BRANCH = 9;

	{
		color1 = 0x8899aa;
		color2 = 0xf0f0e8;
	}

	//==== 바깥 지도 ====
	// # 벽   + 유리문   s 간판(가게 이름판)   . 가게 바닥   , 도로   _ 보도
	// L 가로등   V 자판기   T 쓰레기통   b 벤치   " 화단   ~ 분수   @ 도착 지점
	// 가게 안쪽(10x7)은 아래 SHOP_LAYOUTS 로 따로 채움
	//바깥 지형은 ModernCityData (city.py 로 그린 도시 그림과 짝)
	private static final String[] MAP = ModernCityData.TER;


	//가게 안쪽 왼쪽 위 좌표 (위쪽 5곳, 아래쪽 2곳)
	private static final int[][] SHOP_POS = {
			{1, 1}, {12, 1}, {23, 1}, {34, 1}, {45, 1},     //편의점, 카페, 금은방, 약국, 서점
			{1, 18}, {45, 18},                             //철물점, 옷가게
			{1, 33}, {12, 33},                             //상점가 광장: 과일가게, 사탕가게 (안쪽 7x7)
			{1, 48}, {15, 48}, {26, 48}                    //상점가 거리: 치킨집, 패스트푸드점, 밀키트 가게
	};
	private static final ModernClerk.Shop[] SHOP_TYPES = {
			ModernClerk.Shop.CONVENIENCE, ModernClerk.Shop.CAFE, ModernClerk.Shop.JEWELRY,
			ModernClerk.Shop.PHARMACY, ModernClerk.Shop.BOOKSTORE,
			ModernClerk.Shop.HARDWARE, ModernClerk.Shop.CLOTHING,
			ModernClerk.Shop.FRUIT, ModernClerk.Shop.CANDY,
			ModernClerk.Shop.CHICKEN, ModernClerk.Shop.BURGER, ModernClerk.Shop.MEALKIT
	};

	//==== 가게 안쪽 배치 (가로 10 x 세로 7) ====
	// . 바닥   @ 점원(계산대 자리)
	// C 계산대  R 계산대+포스기  E 계산대+커피머신  F 음료 냉장고  N 과자 진열대  U 컵라면 진열대
	// M 약 진열대  Q 약 진열대(2)  K 책장  W 공구 진열판  H 옷걸이  Y 마네킹  T 카페 탁자
	// I 키오스크  P 화분  Z 잡지 진열대  S 케이크 진열장  A 갑옷 진열대  O 커피 바
	// G 보석 유리 계산대  J 보석 진열장  X 금고  B 계산대+저울  D 금 시세 전광판
	private static final String[][] SHOP_LAYOUTS = {
		{ //편의점: 뒤쪽 냉장고, 진열대 두 줄, 문 옆 계산대
			"FFFF..FFFF",
			"..........",
			".NN..UU.Z.",
			"..........",
			".NN..UU...",
			"..........",
			"CR@C.....P",
		},
		{ //카페: 커피 바, 계산대와 케이크 진열장, 탁자, 키오스크
			"OO.P..P.OO",
			"CE@CS.....",
			"..........",
			"hTd..hTd..",
			"..........",
			"hTd..hTd.I",
			"P........P",
		},
		{ //금은방: 금고와 보석 진열장, 가운데 유리 계산대와 저울, 금 시세 전광판
			"XJJJ..JJJD",
			"..........",
			"..GB@GG...",
			"..........",
			".G......G.",
			"..........",
			"P........P",
		},
		{ //약국: 약 진열대 벽, 가운데 상담 계산대
			"MQMQ..QMQM",
			"..........",
			"CCC@CC....",
			"..........",
			".M......M.",
			"..........",
			"P........P",
		},
		{ //서점: 책장 벽과 서가, 문 옆 계산대
			"KKKK..KKKK",
			"..........",
			".KK....KK.",
			"..........",
			".KK....KK.",
			"..........",
			"C@C......Z",
		},
		{ //철물점 (문이 위쪽): 공구 진열판, 안쪽 계산대
			"..........",
			".WW....WW.",
			"..........",
			".WW....WW.",
			"..........",
			"..........",
			"AC@C....WA",
		},
		{ //옷가게 (문이 위쪽): 마네킹, 옷걸이, 안쪽 계산대
			"..........",
			"Y.HH..HH.Y",
			"..........",
			"..HH..HH..",
			"..........",
			"..........",
			"YC@C....AY",
		},
		{ //과일가게: 과일 상자, 문 옆 저울 계산대
			"aei.jn3",
			".......",
			".pp.ii.",
			".......",
			"3a...nj",
			".......",
			"C4@...P",
		},
		{ //사탕가게: 사탕 병 벽, 막대사탕, 사탕 통, 솜사탕 기계, 초콜릿 진열장, 풍선껌 기계
			"565.656",
			".......",
			"8.&&.9.",
			".......",
			"7.00..!",
			".......",
			"$%@...P",
		},
		{ //치킨집: 튀김기와 보온 진열장, 계산대, 치킨이 놓인 탁자
			"ffc.mm.sFF",
			"CR@CCC....",
			"..........",
			"htd..htd..",
			"..........",
			"htd..htd.I",
			"P........P",
		},
		{ //패스트푸드점: 그릴과 감자튀김, 메뉴판, 붉은 계산대, 붉은 의자, 식판 반납대
			"ggyy.12.sF",
			"bbq@bbb..r",
			".........I",
			"(u)..(u).I",
			"..........",
			"(u)..(u)..",
			"P........P",
		},
		{ //밀키트 가게: 냉장 진열장 벽, 냉동고, 소스 선반, 시식 조리대
			"klkl..lklk",
			"..........",
			".wx....wx.",
			"..........",
			".vv....o..",
			"..........",
			"CR@C.....I",
		},
	};

	//집기 그림 번호 (modern_props.png 안의 칸 번호)
	private static final HashMap<Character, Integer> PROP_IMG = new HashMap<>();
	static {
		PROP_IMG.put('C', 0);  PROP_IMG.put('R', 1);  PROP_IMG.put('E', 2);  PROP_IMG.put('F', 3);
		PROP_IMG.put('N', 4);  PROP_IMG.put('U', 5);  PROP_IMG.put('M', 6);  PROP_IMG.put('K', 7);
		PROP_IMG.put('W', 8);  PROP_IMG.put('H', 9);  PROP_IMG.put('Y', 10); PROP_IMG.put('T', 11);
		PROP_IMG.put('I', 12); PROP_IMG.put('P', 13); PROP_IMG.put('Z', 14); PROP_IMG.put('S', 15);
		PROP_IMG.put('A', 16); PROP_IMG.put('O', 17); PROP_IMG.put('Q', 18);
		PROP_IMG.put('G', 19); PROP_IMG.put('J', 20); PROP_IMG.put('X', 21); PROP_IMG.put('B', 22);
		PROP_IMG.put('D', 23);
		PROP_IMG.put('h', 24); PROP_IMG.put('d', 25);      //카페 의자 (지나갈 수 있음)
		//상점가 (MARKET_IMG 차례, tools/art-src/market/market_art.py)
		String m = "fcmtsgy12u()rbqklwxvoaeijnp345678 90&$%!".replace( " ", "" );
		for (int i = 0; i < m.length(); i++) PROP_IMG.put( m.charAt( i ), ModernLevel.MARKET_IMG + i );
	}
	//간판 그림 번호 (SIGN_IMG + 가게 종류 번호)
	private static final int SIGN_IMG = 32;
	//상점가 가게(ModernClerk.Shop.CHICKEN부터)는 그림 자리가 따로: 간판 256~260, 집기 261~299, 바닥 32~41, 깔개 48~52
	private static final int MARKET_SIGN = 256, MARKET_IMG = 261, MARKET_FLOOR = 32, MARKET_MAT = 48;
	private static int marketIdx( ModernClerk.Shop s ){ return s.ordinal() - ModernClerk.Shop.CHICKEN.ordinal(); }
	private static int signImg( ModernClerk.Shop s ){ return marketIdx( s ) >= 0 ? MARKET_SIGN + marketIdx( s ) : SIGN_IMG + s.ordinal(); }
	private static int floorImg( ModernClerk.Shop s, int v ){ return marketIdx( s ) >= 0 ? MARKET_FLOOR + marketIdx( s ) * 2 + v : s.ordinal() * 2 + v; }
	private static int matImg( ModernClerk.Shop s ){ return marketIdx( s ) >= 0 ? MARKET_MAT + marketIdx( s ) : 16 + s.ordinal(); }
	//나무, 버스 정류장, 분수(6x3칸) 그림 번호
	private static final int TREE_IMG = 26;
	private static final int BUS_IMG  = 27;
	private static final int FOUNTAIN_IMG = 48;
	//주차장: 차 (색 c, 앞이 왼쪽이면 128+c*4, 오른쪽이면 128+c*4+2, 두 칸)
	private static final int CAR_IMG  = 128;
	//노점 수레 (종류 t: 144+t*2, 두 칸)
	private static final int CART_IMG = 144;
	//공사장 기물
	private static final int SITE_FENCE = 160, SITE_BARRIER = 161, SITE_SIGN = 162, SITE_SAND = 163, SITE_PIPES = 164,
			SITE_MIXER = 165, SITE_TOILET = 166, SITE_DIRT = 167, SITE_EXCAVATOR = 168;
	//(쓰지 않음) 예전 주차장 자리 (왼쪽 위 칸, 크기 18x15)와 주차 칸 묶음 (왼쪽 칸 번호, 차 앞 방향: 1 오른쪽, -1 왼쪽)
	private static final int PARK_X = 19, PARK_Y = 32, PARK_W = 18, PARK_H = 15;
	private static final int[][] PARK_BLOCKS = { {1, 1}, {6, -1}, {8, 1}, {13, -1} };
	//노점: 수레 왼쪽 칸 (주인은 바로 위 칸)
	private static final int[][] STALL_POS = { {39, 35}, {43, 35}, {47, 35}, {51, 35} };
	private static final ModernClerk.Shop[] STALL_TYPES = {
			ModernClerk.Shop.TTEOKBOKKI, ModernClerk.Shop.FISHBREAD, ModernClerk.Shop.SKEWER, ModernClerk.Shop.POTATO
	};
	//공사장 (놀이터 자리)
	private static final int SITE_X0 = 11, SITE_Y0 = 32, SITE_X1 = 17, SITE_Y1 = 37;

	//==== 영화관 (예전 주차장 자리, x19~36 y32~46) ====
	//앞벽 y32 (간판·포스터·문 두 짝) / 로비 y33~37 / 가운데 벽 y38 (스크린 윗부분, 상영관 문 둘) / 상영관 y39~45
	public static final int CIN_X = 20, CIN_W = 16, CIN_LOBBY_Y = 33, CIN_HALL_Y = 39, CIN_HALL_H = 7;
	//로비 (16x5). 맨 아랫줄은 가운데 벽 윗면에 아래 절반이 가려지므로 키 큰 집기는 두지 않음
	// 1 매표원  R 매표 계산대(발권 화면)  C 붉은 계산대  2 매점 직원  O 팝콘 기계  H 핫도그·나초 보온기  D 음료 기계
	// I 무인 발권기  Y u 영화 홍보판  b B 대기 소파(두 칸)  g 인형뽑기  f F 네 컷 사진 부스(두 칸)  p 화분  m 문 앞 깔개
	private static final String[] CINEMA_LOBBY = {
			"CR1CC..mm..CO2HD",
			"................",
			"I.g..Y.bB.u.fF.I",
			"................",
			"p..............p",
	};
	//상영관 (16x7): [ ] 커튼 아랫단  S 스크린 아랫단  k 스피커  h 의자  v 커플석 (의자는 지나갈 수 있음)
	private static final String[] CINEMA_HALL = {
			"..k.[SSSSSS].k..",
			"................",
			".hhhhhh..hhhhhh.",
			".hhhhhh..hhhhhh.",
			".hhhhhh..hhhhhh.",
			".hhhhhh..hhhhhh.",
			"..vvvvv..vvvvv..",
	};
	private static final HashMap<Character, Integer> CINEMA_IMG = new HashMap<>();
	static {
		CINEMA_IMG.put('R', 212); CINEMA_IMG.put('C', 213); CINEMA_IMG.put('O', 184); CINEMA_IMG.put('H', 185);
		CINEMA_IMG.put('D', 186); CINEMA_IMG.put('I', 12);  CINEMA_IMG.put('Y', 187); CINEMA_IMG.put('u', 214);
		CINEMA_IMG.put('b', 188); CINEMA_IMG.put('B', 189); CINEMA_IMG.put('g', 190);
		CINEMA_IMG.put('f', 191); CINEMA_IMG.put('F', 192); CINEMA_IMG.put('p', 13);  CINEMA_IMG.put('k', 209);
		CINEMA_IMG.put('[', 201); CINEMA_IMG.put(']', 208); CINEMA_IMG.put('h', 210); CINEMA_IMG.put('v', 211);
	}
	//그림 번호: 간판 176~179(앞벽 x22~25), 벽 포스터 180~183(앞벽 x30~33), 스크린·커튼 윗단 193~200(가운데 벽 x24~31), 아랫단 201~208
	private static final int CIN_SIGN = 176, CIN_POSTER = 180, CIN_SCREEN_TOP = 193, CIN_SCREEN_BOT = 201;
	//관객: {x, y, 생김새, 의자에 앉았는지}
	private static final int[][] GOERS = { {26, 36, 2, 0}, {32, 36, 3, 0}, {24, 42, 1, 1}, {30, 41, 0, 1}, {31, 44, 3, 1} };
	private int[] cinemaClerkPos = { -1, -1 };

	//도시 지도 판 (영화관이 생긴 판 = 2, 공원 자리에 상점가를 짓고 아래로 넓힌 판 = 3, 음식 60종을 더 들인 판 = 4). 예전 판으로 만들어진 층은 다시 만듦 (InterlevelScene 참고)
	public static final int CITY_VERSION = 5;
	private int cityVersion = CITY_VERSION;

	public boolean outdated(){
		return cityVersion < CITY_VERSION;
	}

	//예전 판 도시 바닥에 두고 온 물건을 새로 만든 도시의 도착 지점으로 옮김
	public ModernLevel adopt( Level old ){
		for (Heap h : old.heaps.valueList())
			for (Item i : h.items.toArray( new Item[0] )) drop( i, arrivalCell() );
		return this;
	}

	//상영관 안인지 (관람권을 쓸 수 있는 곳)
	public boolean inTheater( int cell ){
		if (width() != ModernCityData.W) return false;
		int x = cell % width(), y = cell / width();
		return x >= CIN_X && x < CIN_X + CIN_W && y >= CIN_HALL_Y && y < CIN_HALL_Y + CIN_HALL_H;
	}

	//거리 잡동사니 기물 (96번부터)
	private static final int STREET_IMG = 96;
	private static final HashMap<Character, Integer> STREET = new HashMap<>();
	static {
		String chars = "hmopkcPrg";                  //소화전, 우체통, 볼라드, 화단, 자전거 거치대, 라바콘, 공중전화, 분리수거함, 이정표
		for (int i = 0; i < chars.length(); i++) STREET.put( chars.charAt(i), STREET_IMG + i );
		STREET.put( 'n', STREET_IMG + 9 );  STREET.put( 'N', STREET_IMG + 10 );   //포장마차 (2칸)
		STREET.put( 'C', STREET_IMG + 11 ); STREET.put( 'D', STREET_IMG + 12 );   //주차된 차 (2칸)
		STREET.put( 'S', STREET_IMG + 13 ); STREET.put( 'W', STREET_IMG + 14 );   //미끄럼틀, 그네
		STREET.put( 'u', STREET_IMG + 15 ); STREET.put( 'Z', STREET_IMG + 16 );   //덤불, 배달 오토바이
		STREET.put( 'x', STREET_IMG + 17 ); STREET.put( 'M', STREET_IMG + 18 );   //택배 상자, 주차 정산기
	}

	private int arrival = -1;
	private int[] clerkPos = new int[SHOP_POS.length];
	private ModernProps props;

	@Override
	public String tilesTex() {
		return Assets.Environment.TILES_MODERN;
	}

	@Override
	public String waterTex() {
		return Assets.Environment.WATER_MODERN;
	}

	@Override
	public void playLevelMusic() {
		Music.INSTANCE.play( Assets.Music.THEME_1, true );
	}

	@Override
	protected boolean build() {

		int w = 0;
		for (String row : MAP) w = Math.max(w, row.length());
		setSize( w, MAP.length );

		props = new ModernProps();
		props.setRect( 0, 0, width(), height() );
		props.data = new int[width() * height()];
		java.util.Arrays.fill( props.data, -1 );

		//바깥 지도
		int fountainX = -1, fountainY = -1;
		for (int y = 0; y < height(); y++) {
			String row = MAP[y];
			for (int x = 0; x < width(); x++) {
				char c = x < row.length() ? row.charAt(x) : '#';
				int cell = x + y * width();
				switch (c) {
					case '#': default: map[cell] = Terrain.WALL; break;
					case '+': map[cell] = Terrain.DOOR; break;
					case '.': map[cell] = Terrain.EMPTY_SP; break;
					case '_': map[cell] = Terrain.EMPTY_DECO; break;
					case 'o': map[cell] = Terrain.CUSTOM_DECO; break;      //막힌 기물 (나무, 벤치, 노점...)
					case 's':
						//가게 이름판 자리 (그림은 아래에서 가게 종류에 맞춰 덧그림)
						map[cell] = Terrain.WALL;
						break;
					case '@':
						map[cell] = Terrain.EMPTY_DECO;
						arrival = cell;
						break;
				}
			}
		}

		//가게 안쪽
		for (int s = 0; s < SHOP_POS.length; s++) {
			int left = SHOP_POS[s][0], top = SHOP_POS[s][1];
			String[] layout = SHOP_LAYOUTS[s];
			clerkPos[s] = -1;
			//간판: 가게 앞면(아래 벽)의 왼쪽에서 네 번째 칸
			props.data[(left + 3) + (top + layout.length) * width()] = signImg( SHOP_TYPES[s] );
			for (int y = 0; y < layout.length; y++) {
				for (int x = 0; x < layout[y].length(); x++) {
					char c = layout[y].charAt(x);
					int cell = (left + x) + (top + y) * width();
					if (c == '@') {
						clerkPos[s] = cell;
					} else if (PROP_IMG.containsKey(c)) {
						int img = PROP_IMG.get(c);
						//의자는 지나갈 수 있고, 나머지 집기는 막힘
						map[cell] = isChair( img ) ? Terrain.CUSTOM_DECO_EMPTY : Terrain.CUSTOM_DECO;
						props.data[cell] = img;
					}
				}
			}
		}
		//가게별 바닥 (집기보다 먼저 깔림)
		ModernFloors floors = new ModernFloors();
		floors.setRect( 0, 0, width(), height() );
		floors.data = new int[width() * height()];
		java.util.Arrays.fill( floors.data, -1 );
		for (int s = 0; s < SHOP_POS.length; s++) {
			int left = SHOP_POS[s][0], top = SHOP_POS[s][1];
			int rowsN = SHOP_LAYOUTS[s].length, colsN = SHOP_LAYOUTS[s][0].length();
			for (int y = 0; y < rowsN; y++) {
				for (int x = 0; x < colsN; x++) {
					int v = ((x * 7 + y * 13) % 5 == 0) ? 1 : 0;
					if (SHOP_TYPES[s] == ModernClerk.Shop.HARDWARE) v = (y == 5) ? 1 : 0;   //철물점: 노란 안전선 한 줄
					if (SHOP_TYPES[s] == ModernClerk.Shop.CONVENIENCE || SHOP_TYPES[s] == ModernClerk.Shop.PHARMACY) v = 0;
					if (SHOP_TYPES[s] == ModernClerk.Shop.FRUIT) v = (x + y) % 2;                           //과일가게: 초록·크림 바둑판
					if (SHOP_TYPES[s] == ModernClerk.Shop.CANDY || SHOP_TYPES[s] == ModernClerk.Shop.BURGER) v = 0;   //바둑판 무늬가 이어지게
					if (SHOP_TYPES[s] == ModernClerk.Shop.CHICKEN) v = x % 2;
					if (SHOP_TYPES[s] == ModernClerk.Shop.MEALKIT) v = y == 3 ? 1 : 0;                      //밀키트 가게: 가운데 민트 줄
					floors.data[(left + x) + (top + y) * width()] = floorImg( SHOP_TYPES[s], v );
				}
			}
			//문 앞 깔개 (문이 위쪽이면 윗줄)
			int matY = MAP[top - 1].charAt( left + 4 ) == '+' ? top : top + rowsN - 1;
			floors.data[(left + 4) + matY * width()] = matImg( SHOP_TYPES[s] );
		}
		buildCinema( floors );

		ModernGround ground = new ModernGround();
		ground.setRect( 0, 0, width(), height() );
		customTerrain.add( ground );
		customTerrain.add( floors );

		//도시 바깥 기물 (바닥 → 가게 바닥 → 기물 → 가게 집기 순서로 깔림)
		ModernCity city = new ModernCity();
		city.setRect( 0, 0, width(), height() );
		customTerrain.add( city );
		customTerrain.add( props );
		//나무 잎, 가로등 머리, 천막 지붕, 줄전구는 캐릭터보다 위
		ModernCityTop top = new ModernCityTop();
		top.setRect( 0, 0, width(), height() );
		customWalls.add( top );

		//도로 표시는 도시 바닥 그림(ModernGround)에 들어 있음

		//가장자리는 항상 벽
		for (int x = 0; x < width(); x++) {
			map[x] = Terrain.WALL;
			map[x + (height()-1) * width()] = Terrain.WALL;
		}
		for (int y = 0; y < height(); y++) {
			map[y * width()] = Terrain.WALL;
			map[width() - 1 + y * width()] = Terrain.WALL;
		}

		return arrival != -1;
	}

	//영화관 집기·바닥·벽 그림
	private void buildCinema( ModernFloors floors ){
		if (width() != ModernCityData.W || height() != ModernCityData.H) return;
		int w = width();
		//앞벽 간판과 포스터, 가운데 벽 스크린 윗단 (벽 칸 위에 덧그림)
		for (int i = 0; i < 4; i++) props.data[(22 + i) + 32 * w] = CIN_SIGN + i;
		for (int i = 0; i < 4; i++) props.data[(30 + i) + 32 * w] = CIN_POSTER + i;
		for (int i = 0; i < 8; i++) props.data[(24 + i) + 38 * w] = CIN_SCREEN_TOP + i;
		cinemaClerkPos[0] = cinemaClerkPos[1] = -1;
		for (int part = 0; part < 2; part++){
			String[] layout = part == 0 ? CINEMA_LOBBY : CINEMA_HALL;
			int top = part == 0 ? CIN_LOBBY_Y : CIN_HALL_Y;
			int screen = 0;
			for (int y = 0; y < layout.length; y++){
				for (int x = 0; x < CIN_W; x++){
					char c = layout[y].charAt(x);
					int cx = CIN_X + x, cy = top + y, cell = cx + cy * w;
					//바닥
					int f;
					if (part == 0) f = (c == 'm') ? 28 : 24 + ((cx + cy) % 2);
					else if (y == 0 && x >= 4 && x <= 11) f = 29;
					else f = (x == 0 || x == 7 || x == 8 || x == 15) ? 27 : 26;
					floors.data[cell] = f;
					if (c == '1') { cinemaClerkPos[0] = cell; continue; }
					if (c == '2') { cinemaClerkPos[1] = cell; continue; }
					if (c == 'S') { setProp( cx, cy, CIN_SCREEN_BOT + 1 + screen++, true ); continue; }
					Integer img = CINEMA_IMG.get( c );
					if (img != null) setProp( cx, cy, img, !(c == 'h' || c == 'v') );
				}
			}
		}
	}

	//지나갈 수 있는 의자 (카페 의자, 패스트푸드점 붉은 의자)
	private static boolean isChair( int img ){
		return img == 24 || img == 25 || img == MARKET_IMG + 10 || img == MARKET_IMG + 11;
	}

	private void setProp( int x, int y, int img, boolean solid ){
		int cell = x + y * width();
		map[cell] = solid ? Terrain.CUSTOM_DECO : Terrain.CUSTOM_DECO_EMPTY;
		props.data[cell] = img;
	}

	//주차 칸마다 60% 확률로 차를 세움 (색은 무작위, 앞은 차로 쪽)
	private void placeParking(){
		for (int[] blk : PARK_BLOCKS){
			int x = PARK_X + blk[0];
			for (int r = 1; r <= 13; r++){
				if (Random.Float() < 0.4f) continue;
				int c = Random.Int( 4 );
				int img = CAR_IMG + c * 4 + (blk[1] > 0 ? 2 : 0);
				setProp( x, PARK_Y + r, img, true );
				setProp( x + 1, PARK_Y + r, img + 1, true );
			}
		}
		//정산기와 라바콘
		setProp( PARK_X + 16, PARK_Y + 1, STREET_IMG + 18, true );
		setProp( PARK_X + 16, PARK_Y + 13, STREET_IMG + 5, true );
		setProp( PARK_X + 17, PARK_Y + 7, STREET_IMG + 5, true );
	}

	private int[] stallVendor = new int[STALL_POS.length];

	private void placeStalls(){
		for (int i = 0; i < STALL_POS.length; i++){
			int x = STALL_POS[i][0], y = STALL_POS[i][1];
			setProp( x, y, CART_IMG + i * 2, true );
			setProp( x + 1, y, CART_IMG + i * 2 + 1, true );
			stallVendor[i] = x + (y - 1) * width();
		}
	}

	//놀이터 자리를 가림막으로 두른 공사장으로
	private void placeSite(){
		for (int y = SITE_Y0; y <= SITE_Y1; y++){
			for (int x = SITE_X0; x <= SITE_X1; x++){
				boolean edge = y == SITE_Y0 || y == SITE_Y1 || x == SITE_X0 || x == SITE_X1;
				if (edge) setProp( x, y, SITE_FENCE, true );
				else setProp( x, y, SITE_DIRT, false );
			}
		}
		//출입구: 아래쪽 가운데는 흙길, 양옆은 차단기와 표지판
		setProp( 14, SITE_Y1, SITE_DIRT, false );
		setProp( 13, SITE_Y1, SITE_BARRIER, true );
		setProp( 15, SITE_Y1, SITE_SIGN, true );
		setProp( 12, 33, SITE_EXCAVATOR, true ); setProp( 13, 33, SITE_EXCAVATOR + 1, true );
		setProp( 16, 33, SITE_SAND, true );
		setProp( 16, 35, SITE_PIPES, true );
		setProp( 12, 35, SITE_MIXER, true );
		setProp( 16, 36, SITE_TOILET, true );
		setProp( 14, 35, STREET_IMG + 5, true );
	}

	//계단이 없으므로, 게임이 "입구"를 찾을 때는 저장되지 않는 가짜 입구(도착 지점)를 돌려줌.
	//transitions 목록은 비어 있으므로 밟아도 아무 일도 일어나지 않음.
	@Override
	public LevelTransition getTransition( LevelTransition.Type type ) {
		LevelTransition t = super.getTransition( type );
		if (t != null) return t;
		return new LevelTransition( this, arrivalCell(), LevelTransition.Type.BRANCH_ENTRANCE,
				Dungeon.depth, 0, LevelTransition.Type.BRANCH_EXIT );
	}

	private int arrivalCell(){
		if (arrival != -1) return arrival;
		//예전 버전(가로 33칸)으로 만들어진 층
		if (width() == 33) return 16 + 14 * width();
		if (width() == 45) return 22 + 21 * width();
		if (width() == 56 && height() == 24) return 27 + 21 * width();
		return 27 + 23 * width();
	}

	//==== 점원과 상품 ====

	private ModernClerk[] clerks = new ModernClerk[SHOP_POS.length];

	@Override
	protected void createMobs() {
		for (int s = 0; s < SHOP_POS.length; s++) {
			if (clerkPos[s] < 0) continue;
			ModernClerk clerk = new ModernClerk( SHOP_TYPES[s] );
			clerk.pos = clerkPos[s];
			mobs.add( clerk );
			clerks[s] = clerk;
		}
		//영화관 매표원·매점 직원, 관객
		ModernClerk.Shop[] cin = { ModernClerk.Shop.CINEMA, ModernClerk.Shop.CONCESSION };
		for (int i = 0; i < 2; i++){
			if (cinemaClerkPos[i] < 0) continue;
			ModernClerk cc = new ModernClerk( cin[i] );
			cc.pos = cinemaClerkPos[i];
			mobs.add( cc );
		}
		if (width() == ModernCityData.W && height() == ModernCityData.H){
			for (int[] g : GOERS){
				MovieGoer mg = new MovieGoer( g[2], g[3] == 1 );
				mg.pos = g[0] + g[1] * width();
				mobs.add( mg );
			}
		}
		for (int i = 0; i < ModernCityData.VENDOR_X.length && i < stallClerks.length; i++) {
			ModernClerk v = new ModernClerk( ModernClerk.Shop.valueOf( ModernCityData.VENDOR_TYPE[i] ) );
			v.pos = ModernCityData.VENDOR_X[i] + ModernCityData.VENDOR_Y[i] * width();
			mobs.add( v );
			stallClerks[i] = v;
		}
	}

	@Override
	public Mob createMob() {
		return null;
	}

	@Override
	public Actor addRespawner() {
		return null;
	}

	private ModernClerk[] stallClerks = new ModernClerk[STALL_POS.length];

	private ModernClerk clerk( ModernClerk.Shop type ){
		for (int s = 0; s < SHOP_TYPES.length; s++){
			if (SHOP_TYPES[s] == type) return clerks[s];
		}
		for (ModernClerk c : stallClerks){
			if (c != null && c.shop == type) return c;
		}
		for (Mob m : mobs){
			if (m instanceof ModernClerk && ((ModernClerk) m).shop == type) return (ModernClerk) m;
		}
		return null;
	}

	//재고 개수: lo ~ hi 중 하나
	private static int n( int lo, int hi ){
		return Random.IntRange( lo, hi );
	}

	//진열대 한 갈래: 물건마다 lo~hi개
	private static void shelf( ModernClerk c, String cat, int lo, int hi, Item... items ){
		for (Item i : items) c.addStock( i, n( lo, hi ), ModernClerk.DEAL_NONE, cat );
	}

	@Override
	protected void createItems() {

		//편의점 (12-28): 갈래 아홉 — 도시락·라면·즉석식품·빵·과자·아이스크림·유제품·음료·생활용품.
		//먹을 것 가운데 둘은 1+1, 넷은 2+1 행사 (올 때마다 다름)
		ModernClerk conv = clerk( ModernClerk.Shop.CONVENIENCE );
		if (conv != null) {
			shelf( conv, "rice", 1, 3,
					new TriangleKimbap(), new ModernFoods.TunaTriangle(), new ModernFoods.BibimTriangle(), new ModernFoods.Gimbap(), new Dosirak(),
					new ModernFoods.CutletBox(), new ModernFoods.PorkCupRice(), new ModernFoods.CannedHam() );
			shelf( conv, "noodle", 2, 4,
					new CupRamen(), new ModernFoods.JjajangCup(), new ModernFoods.UdonCup(), new ModernFoods.FireNoodles(), new ModernFoods.RiceNoodleCup(),
					new ModernFoods.CupTteokbokki() );
			shelf( conv, "hot", 1, 4,
					new HotBar(), new ModernFoods.FriedDrumstick(), new ModernFoods.GrilledSausage(), new ModernFoods.CheeseCorndog(),
					new ModernFoods.SmokedChicken(), new ModernFoods.SteamedBun(), new ModernFoods.MeatBun(), new ModernFoods.FishcakeCup(),
					new ModernFoods.BakedEggs(), new SweetPotato() );
			shelf( conv, "bread", 1, 4,
					new ModernFoods.EggSandwich(), new ModernFoods.HamSandwich(), new ModernFoods.StoreBurger(), new ModernFoods.RedBeanBread(),
					new ModernFoods.CreamBread(), new ModernFoods.SoboroBread(), new ModernFoods.PizzaBread(), new ModernFoods.Castella() );
			shelf( conv, "snack", 2, 4,
					new PotatoChips(), new ModernFoods.ShrimpChips(), new ModernFoods.ConeChips(), new ModernFoods.TwistChips(), new ModernFoods.ChocoSticks(),
					new ChocoBar(), new ModernFoods.ChocoPie(), new ModernFoods.MixedNuts(), new ModernFoods.BeefJerky(), new ModernFoods.GrapeJelly(),
					new ModernFoods.ChewingGum() );
			shelf( conv, "ice", 2, 4,
					new ModernFoods.IceBar(), new ModernFoods.IceSandwich(), new ModernFoods.NutCone(), new ModernFoods.TubeIce(), new ModernFoods.ChocoIceBar(),
					new ModernFoods.BingsuCup() );
			shelf( conv, "dairy", 2, 4,
					new BananaMilk(), new StrawberryMilk(), new ModernFoods.ChocoMilk(), new ModernFoods.SoyMilk(), new ModernFoods.YogurtDrink(),
					new ModernFoods.StringCheese(), new Pudding(), new Butter() );
			shelf( conv, "drink", 2, 4,
					new BottledWater(), new IonDrink(), new EnergyDrink(), new ModernFoods.VitaminDrink(), new Cola(), new Cider(), new ModernFoods.OrangeJuice(),
					new GrapeJuice(), new ModernFoods.MilkTea(), new CanCoffee(), new CupCoffee(), new BarleyTea(), new Sikhye(), new ModernFoods.HangoverTonic() );
			int foods = conv.size();
			ArrayList<Integer> on = new ArrayList<>();
			while (on.size() < 6){
				int i = Random.Int( foods );
				if (on.contains( i )) continue;
				conv.deals.set( i, on.size() < 2 ? ModernClerk.DEAL_ONE_PLUS_ONE : ModernClerk.DEAL_TWO_PLUS_ONE );
				//둘은 사야 덤이 붙으니 모자라지 않게
				if (on.size() >= 2) conv.counts.set( i, Math.max( 2, conv.counts.get( i ) ) );
				on.add( i );
			}
			shelf( conv, "goods", 1, 3, new HandWarmer(), new StoreGoods.WetTissue(), new StoreGoods.DustMask(), new StoreGoods.Battery(),
					new StoreGoods.Lighter(), new StoreGoods.VinylUmbrella(), new StoreGoods.DisposableCamera() );
			shelf( conv, "goods", 5, 5, new StoreGoods.ScratchTicket() );
		}

		//카페: 오늘의 메뉴 하나 30% 할인
		ModernClerk cafe = clerk( ModernClerk.Shop.CAFE );
		if (cafe != null) {
			Item[] drinks = { new CupCoffee(), new IcedAmericano(), new CafeLatte(), new BubbleTea(), new ModernFoods.MatchaLatte(), new ModernFoods.Lemonade() };
			Item[] desserts = { new StrawberryCake(), new Waffle(), new Croissant(), new Macaron(), new Pudding(), new Parfait(),
					new ModernFoods.Cheesecake(), new ModernFoods.Scone(), new ModernFoods.Tiramisu() };
			int today = Random.Int( drinks.length + desserts.length );
			for (int i = 0; i < drinks.length; i++)
				cafe.addStock( drinks[i], n( 3, 6 ), i == today ? ModernClerk.DEAL_30_OFF : ModernClerk.DEAL_NONE, "drink" );
			for (int i = 0; i < desserts.length; i++)
				cafe.addStock( desserts[i], n( 1, 4 ), i + drinks.length == today ? ModernClerk.DEAL_30_OFF : ModernClerk.DEAL_NONE, "dessert" );
		}

		//약국: 상비약과 응급용품
		ModernClerk pharm = clerk( ModernClerk.Shop.PHARMACY );
		if (pharm != null) {
			pharm.addStock( new Painkiller(), n( 2, 4 ), ModernClerk.DEAL_NONE, "medicine" );
			pharm.addStock( new Antidote(),   n( 1, 3 ), ModernClerk.DEAL_NONE, "medicine" );
			pharm.addStock( new EyeDrops(),   n( 1, 3 ), ModernClerk.DEAL_NONE, "medicine" );
			pharm.addStock( new MotionPill(), n( 2, 4 ), ModernClerk.DEAL_NONE, "medicine" );
			pharm.addStock( new Bandage(),    n( 3, 6 ), ModernClerk.DEAL_NONE, "firstaid" );
			pharm.addStock( new PainPatch(),  n( 2, 4 ), ModernClerk.DEAL_NONE, "firstaid" );
			pharm.addStock( new BurnOintment(), n( 2, 4 ), ModernClerk.DEAL_NONE, "firstaid" );
		}

		//서점: 책과 만화책
		ModernClerk books = clerk( ModernClerk.Shop.BOOKSTORE );
		if (books != null) {
			books.addStock( new Encyclopedia(), n( 2, 3 ), ModernClerk.DEAL_NONE, "book" );
			books.addStock( new Workbook(),     n( 1, 3 ), ModernClerk.DEAL_NONE, "book" );
			books.addStock( new CityMap(),      n( 1, 2 ), ModernClerk.DEAL_NONE, "book" );
			books.addStock( new SurvivalGuide(), n( 1, 3 ), ModernClerk.DEAL_NONE, "book" );
			books.addStock( new Crossword(),    n( 2, 4 ), ModernClerk.DEAL_NONE, "comic" );
			books.addStock( new ComicBook(),    n( 2, 4 ), ModernClerk.DEAL_NONE, "comic" );
		}

		//철물점: 손전등, 호루라기, 덕트 테이프, 소화기, 쇠지렛대
		ModernClerk hard = clerk( ModernClerk.Shop.HARDWARE );
		if (hard != null) {
			hard.addStock( new Flashlight(),       n( 1, 3 ), ModernClerk.DEAL_NONE, "tool" );
			hard.addStock( new Whistle(),          1,         ModernClerk.DEAL_NONE, "tool" );
			hard.addStock( new DuctTape(),         n( 2, 4 ), ModernClerk.DEAL_NONE, "tool" );
			hard.addStock( new FireExtinguisher(), n( 2, 3 ), ModernClerk.DEAL_NONE, "safety" );
			Crowbar bar = new Crowbar();
			bar.enchant( null ); bar.cursed = false; bar.level( 0 ); bar.identify( false );
			hard.addStock( bar, n( 1, 2 ), ModernClerk.DEAL_NONE, "safety" );
			hard.addStock( new HandWarmer(), n( 2, 5 ), ModernClerk.DEAL_NONE, "safety" );
			ClawHammer ham = new ClawHammer();
			ham.enchant( null ); ham.cursed = false; ham.level( 0 ); ham.identify( false );
			hard.addStock( ham, 1, ModernClerk.DEAL_NONE, "tool" );
		}

		//노점 4곳
		ModernClerk st = clerk( ModernClerk.Shop.TTEOKBOKKI );
		if (st != null) {
			st.addStock( new Tteokbokki(), n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new Sundae(),     n( 2, 4 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new Odeng(),      n( 4, 8 ), ModernClerk.DEAL_ONE_PLUS_ONE, "food" );
			st.addStock( new ModernFoods.FriedDumplings(),    n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.SeaweedRolls(),      n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.SquidFritters(),     n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.Rabokki(),           n( 2, 4 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.MiniGimbap(),        n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
		}
		st = clerk( ModernClerk.Shop.FISHBREAD );
		if (st != null) {
			st.addStock( new Bungeoppang(),  n( 4, 8 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new Gyeranppang(),  n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new Hotteok(),      n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.CustardFishbread(),  n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.WalnutCakes(),       n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.FlowerBread(),       n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.PeanutBread(),       n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.SeedHotteok(),       n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
		}
		st = clerk( ModernClerk.Shop.SKEWER );
		if (st != null) {
			st.addStock( new Dakkochi(), n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new Sotteok(),  n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.RicecakeSkewer(),    n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.LambSkewer(),        n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.BaconTomatoSkewer(), n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.ShrimpSkewer(),      n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.PorkSkewer(),        n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
		}
		st = clerk( ModernClerk.Shop.POTATO );
		if (st != null) {
			st.addStock( new SweetPotato(), n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new Chestnuts(),   n( 2, 5 ), ModernClerk.DEAL_20_OFF, "food" );
			st.addStock( new ModernFoods.GrilledCorn(),       n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.ButterPotatoes(),    n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.GrilledRicecake(),   n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.GrilledFilefish(),   n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
			st.addStock( new ModernFoods.GinkgoSkewer(),      n( 3, 6 ), ModernClerk.DEAL_NONE, "food" );
		}

		//영화관 매표소: 관람권 / 매점: 팝콘 콤보 20% 할인
		ModernClerk tix = clerk( ModernClerk.Shop.CINEMA );
		if (tix != null) {
			tix.addStock( new MovieTicket(), n( 4, 6 ), ModernClerk.DEAL_NONE, "ticket" );
		}
		ModernClerk snack = clerk( ModernClerk.Shop.CONCESSION );
		if (snack != null) {
			snack.addStock( new Popcorn(), n( 3, 6 ), ModernClerk.DEAL_20_OFF, "snack" );
			snack.addStock( new Nachos(),  n( 2, 5 ), ModernClerk.DEAL_NONE, "snack" );
			snack.addStock( new HotDog(),  n( 2, 4 ), ModernClerk.DEAL_NONE, "food" );
			snack.addStock( new ModernFoods.CaramelPopcorn(),    n( 2, 5 ), ModernClerk.DEAL_NONE, "snack" );
			snack.addStock( new ModernFoods.ButterSquid(),       n( 2, 5 ), ModernClerk.DEAL_NONE, "food" );
			snack.addStock( new ModernFoods.Churros(),           n( 3, 6 ), ModernClerk.DEAL_NONE, "snack" );
			snack.addStock( new ModernFoods.Pretzel(),           n( 2, 5 ), ModernClerk.DEAL_NONE, "snack" );
			snack.addStock( new ModernFoods.Slush(),             n( 3, 6 ), ModernClerk.DEAL_NONE, "drink" );
			snack.addStock( new Cola(),    n( 3, 6 ), ModernClerk.DEAL_NONE, "drink" );
			snack.addStock( new Cider(),   n( 3, 6 ), ModernClerk.DEAL_NONE, "drink" );
		}

		//상점가 (12-27): 치킨집·과일가게·사탕가게·패스트푸드점·밀키트 가게
		ModernClerk ck = clerk( ModernClerk.Shop.CHICKEN );
		if (ck != null) {
			ck.addStock( new FriedChicken(),   n( 2, 4 ), ModernClerk.DEAL_NONE, "chicken" );
			ck.addStock( new SpicyChicken(),   n( 2, 4 ), ModernClerk.DEAL_NONE, "chicken" );
			ck.addStock( new SoyChicken(),     n( 2, 4 ), ModernClerk.DEAL_NONE, "chicken" );
			ck.addStock( new Dakgangjeong(),   n( 3, 5 ), ModernClerk.DEAL_20_OFF, "chicken" );
			ck.addStock( new ModernFoods.ScallionChicken(),   n( 2, 4 ), ModernClerk.DEAL_NONE, "chicken" );
			ck.addStock( new ModernFoods.GarlicChicken(),     n( 2, 4 ), ModernClerk.DEAL_NONE, "chicken" );
			ck.addStock( new ModernFoods.CheeseChicken(),     n( 2, 4 ), ModernClerk.DEAL_NONE, "chicken" );
			ck.addStock( new ModernFoods.CheeseBalls(),       n( 3, 6 ), ModernClerk.DEAL_NONE, "side" );
			ck.addStock( new ModernFoods.Coleslaw(),          n( 3, 6 ), ModernClerk.DEAL_NONE, "side" );
			ck.addStock( new PickledRadish(),  n( 3, 6 ), ModernClerk.DEAL_NONE, "side" );
			ck.addStock( new Cola(),           n( 3, 6 ), ModernClerk.DEAL_NONE, "drink" );
			ck.addStock( new Cider(),          n( 3, 6 ), ModernClerk.DEAL_NONE, "drink" );
		}
		ModernClerk fr = clerk( ModernClerk.Shop.FRUIT );
		if (fr != null) {
			//제철 과일 하나는 1+1
			Item[] fruits = { new Apple(), new Banana(), new Strawberry(), new Grapes(), new Watermelon(), new Tangerine(), new Peach(),
					new ModernFoods.Kiwi(), new ModernFoods.Pineapple(), new ModernFoods.Mango(), new ModernFoods.Blueberries(), new ModernFoods.Cherries() };
			int season = Random.Int( fruits.length );
			for (int i = 0; i < fruits.length; i++)
				fr.addStock( fruits[i], n( 2, 5 ), i == season ? ModernClerk.DEAL_ONE_PLUS_ONE : ModernClerk.DEAL_NONE, "fruit" );
		}
		ModernClerk cd = clerk( ModernClerk.Shop.CANDY );
		if (cd != null) {
			Item[] candies = { new Lollipop(), new CottonCandy(), new GummyBears(), new StarCandy(), new Dalgona(), new MintCandy(),
					new ModernFoods.Tanghulu(), new ModernFoods.Marshmallows(), new ModernFoods.JellyBeans(), new ModernFoods.Caramels(), new ModernFoods.Truffles() };
			for (Item c : candies) cd.addStock( c, n( 3, 6 ), ModernClerk.DEAL_NONE, "candy" );
			cd.addStock( new ChocoBar(), n( 2, 5 ), ModernClerk.DEAL_NONE, "candy" );
			cd.addStock( new Macaron(),  n( 1, 3 ), ModernClerk.DEAL_NONE, "candy" );
		}
		ModernClerk bg = clerk( ModernClerk.Shop.BURGER );
		if (bg != null) {
			//세트: 재고는 아래 햄버거·사이드·음료의 것을 함께 씀 (맨 앞의 감자튀김과 콜라가 기본)
			for (int i = 0; i < BurgerSet.KINDS; i++) bg.addStock( new BurgerSet( i ), 1, ModernClerk.DEAL_NONE, "set" );
			bg.addStock( new Hamburger(),          n( 3, 5 ), ModernClerk.DEAL_NONE, "burger" );
			bg.addStock( new DoubleCheeseburger(), n( 2, 4 ), ModernClerk.DEAL_30_OFF, "burger" );
			shelf( bg, "burger", 3, 5, new ModernFoods.ShrimpBurger(), new ModernFoods.ChickenBurger() );
			shelf( bg, "side", 3, 6, new FrenchFries(), new OnionRings(), new ChickenNuggets(), new ModernFoods.CheeseSticks(),
					new ModernFoods.ApplePie(), new ModernFoods.SoftCone() );
			shelf( bg, "drink", 3, 6, new Cola(), new Cider(), new ModernFoods.OrangeJuice(), new IcedAmericano(), new Milkshake() );
		}
		ModernClerk mk = clerk( ModernClerk.Shop.MEALKIT );
		if (mk != null) {
			mk.addStock( new ArmyStewKit(),   n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new GambasKit(),     n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new CreamPastaKit(), n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new MalatangKit(),   n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new SteakKit(),      n( 1, 2 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new ModernFoods.NabeKit(),           n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new ModernFoods.BibimbapKit(),       n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new ModernFoods.SundubuKit(),        n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new ModernFoods.PajeonKit(),         n( 1, 3 ), ModernClerk.DEAL_NONE, "kit" );
			mk.addStock( new ModernFoods.GalbiKit(),          n( 1, 2 ), ModernClerk.DEAL_NONE, "kit" );
		}

		//옷가게: 시즌 오프, 전 품목 20% 할인
		ModernClerk clothes = clerk( ModernClerk.Shop.CLOTHING );
		if (clothes != null) {
			Armor[] wear = { new Hoodie(), new Tracksuit(), new PaddedJacket(), new LeatherJacket(), new TrenchCoat() };
			for (Armor a : wear) {
				a.inscribe( null ); a.cursed = false; a.level( 0 ); a.identify( false );
				clothes.addStock( a, n( 1, 2 ), ModernClerk.DEAL_20_OFF, "clothes" );
			}
		}
	}

	//==== 자판기 ====

	//음료 순서: 생수, 보리차, 사이다, 콜라, 캔커피, 식혜, 포도알 주스, 에너지 음료
	//자판기 종류별 진열 상품 8칸과 기본 가격 (도시 그림의 자판기 위치 순서)
	public static final int VENDING_SLOTS = 8;
	private static final int[][] VENDING_POS = { {10, 9}, {32, 9}, {53, 9}, {24, 26}, {14, 56}, {54, 38} };
	@SuppressWarnings("unchecked")
	private static final Class<? extends Item>[][] VENDING_GOODS = new Class[][]{
		//0 음료 자판기 (빨강, 편의점 옆)
		{ BottledWater.class, BarleyTea.class, Cider.class, Cola.class, CanCoffee.class, Sikhye.class, GrapeJuice.class, EnergyDrink.class },
		//1 커피·우유 자판기 (파랑, 카페 옆)
		{ CupCoffee.class, CanCoffee.class, CafeLatte.class, IcedAmericano.class, BananaMilk.class, StrawberryMilk.class, BottledWater.class, EnergyDrink.class },
		//2 탄산·에너지 자판기 (빨강, 옷가게 옆)
		{ IonDrink.class, Cola.class, Cider.class, GrapeJuice.class, BottledWater.class, BarleyTea.class, ChocoBar.class, EnergyDrink.class },
		//3 간식 자판기 (초록, 광장)
		{ PotatoChips.class, ChocoBar.class, Macaron.class, Croissant.class, Pudding.class, Waffle.class, HotBar.class, BubbleTea.class },
		//4 건강 자판기 (초록, 공원)
		{ BottledWater.class, BarleyTea.class, IonDrink.class, Sikhye.class, Bandage.class, PainPatch.class, EyeDrops.class, HandWarmer.class },
		//5 야식 자판기 (빨강, 먹자골목)
		{ CupRamen.class, TriangleKimbap.class, HotBar.class, PotatoChips.class, Cola.class, Cider.class, Sikhye.class, BottledWater.class },
	};
	private static final int[][] VENDING_BASE = {
		{ 10, 15, 20, 20, 20, 25, 25, 40 },
		{ 20, 20, 25, 25, 25, 25, 10, 40 },
		{ 20, 20, 20, 25, 10, 15, 15, 40 },
		{ 15, 15, 15, 20, 20, 25, 20, 30 },
		{ 10, 15, 20, 25, 20, 25, 25, 15 },
		{ 25, 20, 20, 15, 20, 20, 25, 10 },
	};
	//자판기 종류별 이름과 글자 색
	public static final int[] VENDING_COLOR = { 0xC8323C, 0x2E6EC8, 0xC8323C, 0x3C9658, 0x3C9658, 0xC8323C };

	public static int vendingKind( int cell ){
		if (Dungeon.level == null) return 0;
		int w = Dungeon.level.width();
		int x = cell % w, y = cell / w;
		for (int k = 0; k < VENDING_POS.length; k++){
			if (VENDING_POS[k][0] == x && VENDING_POS[k][1] == y) return k;
		}
		return 0;
	}

	public static Item vendingDrink( int cell, int i ){
		Item it = com.watabou.utils.Reflection.newInstance( VENDING_GOODS[vendingKind( cell )][i] );
		return it == null ? new BottledWater() : it;
	}

	public static int vendingPrice( int cell, int i ){
		return Math.max( 1, Math.round( VENDING_BASE[vendingKind( cell )][i] * ModernCoin.rate() / 5f ) );
	}

	//자판기마다 칸별 재고 (처음 열 때 정해짐)
	private HashMap<Integer, int[]> vending = new HashMap<>();

	public int[] vendingStock( int cell ){
		int[] st = vending.get( cell );
		if (st == null){
			st = new int[VENDING_SLOTS];
			for (int i = 0; i < st.length; i++) st[i] = Random.IntRange( 2, 5 );
			st[Random.Int( st.length )] = 0;     //하나는 품절
			vending.put( cell, st );
		}
		return st;
	}

	//==== 집기 누르기 ====

	private ModernProps props(){
		if (props != null) return props;
		for (java.util.ArrayList<CustomTilemap> list : new java.util.ArrayList[]{ customTerrain, customTiles }){
			if (list == null) continue;
			for (CustomTilemap t : list){
				if (t instanceof ModernProps) return props = (ModernProps) t;
			}
		}
		return null;
	}

	//영화관 집기 그림 번호 (없으면 -1)
	private int cinemaAt( int cell ){
		ModernProps p = props();
		if (p == null || p.data == null || cell < 0 || cell >= p.data.length) return -1;
		int d = p.data[cell];
		if (d >= CIN_SIGN && d <= 215) return d;
		//로비의 무인 발권기·화분 (가게 집기 그림을 같이 씀)
		if ((d == 12 || d == 13) && inLobby( cell )) return d;
		return -1;
	}

	private boolean inLobby( int cell ){
		if (width() != ModernCityData.W) return false;
		int x = cell % width(), y = cell / width();
		return x >= CIN_X && x < CIN_X + CIN_W && y >= CIN_LOBBY_Y && y < CIN_LOBBY_Y + CINEMA_LOBBY.length;
	}

	private int propAt( int cell ){
		ModernProps p = props();
		if (p == null || p.data == null || cell < 0 || cell >= p.data.length) return -1;
		int d = p.data[cell];
		return d >= 0 && (d < SIGN_IMG || d >= MARKET_IMG) ? d : -1;
	}

	//칸이 속한 가게 (가게 밖이면 null)
	private ModernClerk.Shop shopAt( int cell ){
		if (width() != MAP[0].length()) return null;
		int x = cell % width(), y = cell / width();
		for (int s = 0; s < SHOP_POS.length; s++){
			int l = SHOP_POS[s][0], t = SHOP_POS[s][1];
			if (x >= l && x < l + SHOP_LAYOUTS[s][0].length() && y >= t && y < t + SHOP_LAYOUTS[s].length) return SHOP_TYPES[s];
		}
		return null;
	}

	private ModernClerk findClerk( ModernClerk.Shop type ){
		if (type == null) return null;
		for (Mob m : mobs){
			if (m instanceof ModernClerk && ((ModernClerk) m).shop == type && m.isAlive()) return (ModernClerk) m;
		}
		return null;
	}

	//도시 기물 이름 (없으면 null)
	private int[] cityKeys;
	public String cityKey( int cell ){
		if (width() != ModernCityData.W || height() != ModernCityData.H) return null;
		if (cityKeys == null) cityKeys = ModernCityData.keys();
		if (cell < 0 || cell >= cityKeys.length || cityKeys[cell] < 0) return null;
		return ModernCityData.KEYS[cityKeys[cell]];
	}

	//포장마차 안에 선 주인 칸을 누르면 바로 아래 천막 칸으로 바꿔 줌 (주인 칸은 천막에 둘러싸여 못 다가감)
	public int stallFront( int cell ){
		if (cell < 0 || cell + width() >= length()) return cell;
		String k = cityKey( cell + width() );
		if (k != null && k.startsWith( "stall_" ) && map[cell] != Terrain.CUSTOM_DECO) return cell + width();
		return cell;
	}

	//계산대 뒤에 있어 다가갈 수 없는 집기(튀김기·그릴·커피 기계 등)는 그 앞의 계산대 칸까지 걸어가서 사용함
	public int frontOf( int cell, int from ){
		if (cell < 0 || cell >= length()) return cell;
		boolean[] open = passable.clone();
		for (Mob m : mobs) if (m instanceof ModernClerk) open[m.pos] = false;
		PathFinder.buildDistanceMap( from, open );
		int[] dist = PathFinder.distance.clone();
		if (nearest( cell, dist ) != Integer.MAX_VALUE) return cell;
		int best = cell, bestDist = Integer.MAX_VALUE;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = cell + n;
			if (!insideMap( c ) || !isInteractive( c )) continue;
			//바로 아래 계산대를 먼저 고름
			int d = nearest( c, dist );
			if (d != Integer.MAX_VALUE && n != width()) d += 2;
			if (d < bestDist){ bestDist = d; best = c; }
		}
		return best;
	}

	private int nearest( int cell, int[] dist ){
		int r = Integer.MAX_VALUE;
		for (int n : PathFinder.NEIGHBOURS8) if (insideMap( cell + n )) r = Math.min( r, dist[cell + n] );
		return r;
	}

	//영웅이 눌러서 다가갈 수 있는 집기인지
	public boolean isInteractive( int cell ){
		if (cell >= 0 && cell < length() && map[cell] == Terrain.CUSTOM_DECO && cityKey( cell ) != null) return true;
		if (cell < 0 || cell >= length()) return false;
		if (map[cell] == Terrain.STATUE_SP) return true;      //자판기
		if (map[cell] == Terrain.CUSTOM_DECO && isFountain( cell )) return true;
		if (map[cell] == Terrain.CUSTOM_DECO && streetAt( cell ) >= 0) return true;
		if (map[cell] == Terrain.CUSTOM_DECO && cinemaAt( cell ) >= 0) return true;
		return map[cell] == Terrain.CUSTOM_DECO && propAt( cell ) >= 0;
	}

	private boolean isFountain( int cell ){
		ModernProps p = props();
		return p != null && p.data != null && cell >= 0 && cell < p.data.length
				&& p.data[cell] >= FOUNTAIN_IMG && p.data[cell] < STREET_IMG;
	}

	private int streetAt( int cell ){
		ModernProps p = props();
		if (p == null || p.data == null || cell < 0 || cell >= p.data.length) return -1;
		int d = p.data[cell];
		if (d >= STREET_IMG && d < STREET_IMG + ModernProps.STREET_KEYS.length) return d;
		return ModernProps.extraKey( d ) != null ? d : -1;
	}

	//분수에 동전 던지기
	private void tossCoin(){
		if (!ModernCoin.spend( 1 )) {
			GLog.i( Messages.get( ModernLevel.class, "fountain_no_coin" ) );
			return;
		}
		com.watabou.noosa.audio.Sample.INSTANCE.play( Assets.Sounds.WATER );
		GLog.i( Messages.get( ModernLevel.class, "fountain_wish_" + Random.Int( 4 ) ) );
	}

	//집기 그림 번호 -> 열어 줄 상품 분류 ("menu": 점원과 이야기, "flavor": 둘러보기만)
	private static final String[] PROP_ACTION = {
			"menu", "menu", "drink", "drink", "snack", "food", "medicine", "book",
			"tool", "clothes", "clothes", "flavor", "all", "flavor", "magazine", "dessert",
			"stand", "drink", "firstaid",
			"menu", "menu", "flavor", "menu", "flavor",
			"flavor", "flavor", "flavor", "flavor"
	};
	//상점가 집기 (MARKET_IMG 차례)
	private static final String[] MARKET_ACTION = {
			"chicken", "chicken", "all", "flavor", "drink",
			"burger", "side", "all", "all", "flavor", "flavor", "flavor", "flavor", "menu", "menu",
			"kit", "kit", "kit", "kit", "flavor", "flavor",
			"fruit", "fruit", "fruit", "fruit", "fruit", "fruit", "fruit", "menu",
			"candy", "candy", "candy", "candy", "candy", "candy", "candy", "menu", "menu", "flavor"
	};

	public void interact( final int cell ){
		String ck = cityKey( cell );
		if (ck != null && map[cell] == Terrain.CUSTOM_DECO){
			if (ck.equals( "vending" )){
				final ModernLevel lvl = this;
				com.watabou.noosa.Game.runOnRenderThread( new com.watabou.utils.Callback() {
					@Override
					public void call() {
						com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show(
								new com.shatteredpixel.shatteredpixeldungeon.windows.WndVending( lvl, cell ) );
					}
				});
			} else if (ck.equals( "fountain" )){
				tossCoin();
			} else if (ck.startsWith( "stall_" )){
				ModernClerk v = findClerk( ModernClerk.Shop.valueOf( ck.substring( 6 ).toUpperCase( java.util.Locale.ENGLISH ) ) );
				if (v != null) {
					v.say( v.line( "prop" ) );
					v.openShop( null );
				} else {
					showCity( cell, ck, "no_clerk" );
				}
			} else {
				showCity( cell, ck, ck );
			}
			return;
		}
		if (isFountain( cell )){
			tossCoin();
			return;
		}
		int cin = cinemaAt( cell );
		if (cin >= 0 && map[cell] == Terrain.CUSTOM_DECO){
			interactCinema( cell, cin );
			return;
		}
		int street = streetAt( cell );
		if (street >= CART_IMG && street < CART_IMG + 8){
			//노점: 주인이 있으면 메뉴판
			ModernClerk v = findClerk( STALL_TYPES[(street - CART_IMG) / 2] );
			if (v != null) {
				v.say( v.line( "prop" ) );
				v.openShop( null );
			} else {
				showFlavor( street, ModernProps.extraKey( street ), "no_clerk" );
			}
			return;
		}
		if (street >= 0){
			String k = ModernProps.extraKey( street );
			if (k == null) k = ModernProps.STREET_KEYS[street - STREET_IMG];
			showFlavor( street, k, k );
			return;
		}
		if (map[cell] == Terrain.STATUE_SP){
			final ModernLevel lvl = this;
			com.watabou.noosa.Game.runOnRenderThread( new com.watabou.utils.Callback() {
				@Override
				public void call() {
					com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show(
							new com.shatteredpixel.shatteredpixeldungeon.windows.WndVending( lvl, cell ) );
				}
			});
			return;
		}
		int prop = propAt( cell );
		if (prop < 0) return;
		String key = ModernProps.propKey( prop );
		String act = prop >= MARKET_IMG ? MARKET_ACTION[prop - MARKET_IMG] : prop < PROP_ACTION.length ? PROP_ACTION[prop] : "flavor";
		ModernClerk.Shop type = shopAt( cell );
		ModernClerk clerk = findClerk( type );

		if (act.equals( "flavor" )){
			showFlavor( prop, key );
			return;
		}
		if (clerk == null){
			showFlavor( prop, "no_clerk" );
			return;
		}
		if (act.equals( "menu" )){
			clerk.openMenu();
			return;
		}
		String cat;
		switch (act){
			case "all": cat = null; break;
			case "magazine": cat = type == ModernClerk.Shop.BOOKSTORE ? "comic" : "goods"; break;
			case "food": cat = type == ModernClerk.Shop.CONVENIENCE ? "rice" : "food"; break;
			case "stand": cat = type == ModernClerk.Shop.HARDWARE ? "safety" : "clothes"; break;
			default: cat = act;
		}
		clerk.say( clerk.line( "prop" ) );
		clerk.openShop( cat );
	}

	//영화관 집기 누르기
	private void interactCinema( int cell, int img ){
		String key = ModernProps.cinemaKey( img );
		boolean ticketSide = cell % width() < 28;
		switch (key == null ? "" : key){
			case "ticket_counter": case "cinema_counter": case "kiosk": case "popcorn_machine": case "food_warmer": case "soda_fountain": {
				boolean tickets = key.equals( "kiosk" ) || (!key.equals( "popcorn_machine" ) && !key.equals( "food_warmer" )
						&& !key.equals( "soda_fountain" ) && ticketSide);
				ModernClerk c = findClerk( tickets ? ModernClerk.Shop.CINEMA : ModernClerk.Shop.CONCESSION );
				if (c == null) { showFlavor( img, key, "no_clerk" ); return; }
				c.say( c.line( "prop" ) );
				c.openShop( null );
				return;
			}
			case "screen": case "curtain": {
				final MovieTicket t = Dungeon.hero.belongings.getItem( MovieTicket.class );
				if (t != null && inTheater( Dungeon.hero.pos )){
					//관람권 쓰기를 묻고, 가방에서 쓰는 것과 같은 길로 씀
					com.watabou.noosa.Game.runOnRenderThread( new com.watabou.utils.Callback() {
						@Override
						public void call() {
							com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show( new com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions(
									new com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite( t ),
									Messages.titleCase( t.name() ), Messages.get( ModernLevel.class, "watch_ask" ),
									Messages.get( ModernLevel.class, "watch_yes" ), Messages.get( ModernLevel.class, "watch_no" ) ) {
								@Override
								protected void onSelect( int index ) {
									if (index == 0) t.execute( Dungeon.hero, MovieTicket.AC_WATCH );
								}
							} );
						}
					} );
				} else {
					showFlavor( img, key, t == null ? "screen_no_ticket" : key );
				}
				return;
			}
			case "claw_machine":
				if (!ModernCoin.spend( 1 )) { GLog.i( Messages.get( ModernLevel.class, "fountain_no_coin" ) ); return; }
				com.watabou.noosa.audio.Sample.INSTANCE.play( Assets.Sounds.CLICK );
				if (Random.Int( 5 ) == 0) GLog.p( Messages.get( ModernLevel.class, "claw_win_" + Random.Int( 2 ) ) );
				else GLog.i( Messages.get( ModernLevel.class, "claw_lose_" + Random.Int( 3 ) ) );
				return;
			case "photo_booth":
				if (!ModernCoin.spend( 2 )) { GLog.i( Messages.get( ModernLevel.class, "photo_no_coin" ) ); return; }
				com.watabou.noosa.audio.Sample.INSTANCE.play( Assets.Sounds.CLICK );
				GLog.p( Messages.get( ModernLevel.class, "photo_" + Random.Int( 4 ) ) );
				return;
			default:
				if (key != null) showFlavor( img, key, key );
		}
	}

	private void showCity( final int cell, final String nameKey, final String useKey ){
		final String title = Messages.titleCase( Messages.get( ModernLevel.class, "prop_" + nameKey + "_name" ) );
		final String text = Messages.get( ModernLevel.class, "use_" + useKey + "_" + Random.Int( 2 ) );
		final int[] base = ModernCityData.base();
		final int img = base[cell];
		com.watabou.noosa.Game.runOnRenderThread( new com.watabou.utils.Callback() {
			@Override
			public void call() {
				com.watabou.noosa.Image icon = img < 0 ? null : new com.watabou.noosa.Image( Assets.Environment.MODERN_CITY,
						(img % 16) * 16, (img / 16) * 16, 16, 16 );
				com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show(
						new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage(
								icon == null ? new com.watabou.noosa.Image() : icon, title, text ) );
			}
		});
	}

	private void showFlavor( final int prop, final String key ){
		showFlavor( prop, ModernProps.propKey( prop ), key );
	}

	//img: 그림 번호, nameKey: 이름 열쇠, useKey: 둘러보기 글 열쇠
	private void showFlavor( final int img, final String nameKey, final String useKey ){
		final String title = Messages.titleCase( Messages.get( ModernLevel.class, "prop_" + nameKey + "_name" ) );
		final String text = Messages.get( ModernLevel.class, "use_" + useKey + "_" + Random.Int( 2 ) );
		com.watabou.noosa.Game.runOnRenderThread( new com.watabou.utils.Callback() {
			@Override
			public void call() {
				com.watabou.noosa.Image icon = new com.watabou.noosa.Image( Assets.Environment.MODERN_PROPS,
						(img % 16) * 16, (img / 16) * 16, 16, 16 );
				com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.show(
						new com.shatteredpixel.shatteredpixeldungeon.windows.WndTitledMessage( icon, title, text ) );
			}
		});
	}

	@Override
	public int randomRespawnCell( Char ch ) {
		return arrivalCell();
	}

	//==== 저장 ====

	private static final String ARRIVAL = "modern_arrival";
	private static final String CITY_VER = "modern_city_version";

	private static final String VEND_CELLS = "vending_cells";
	private static final String VEND_STOCK = "vending_stock";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( ARRIVAL, arrival );
		bundle.put( CITY_VER, cityVersion );
		int[] cells = new int[vending.size()];
		int[] flat = new int[vending.size() * VENDING_SLOTS];
		int k = 0;
		for (Integer c : vending.keySet()){
			cells[k] = c;
			int[] st = vending.get( c );
			for (int i = 0; i < VENDING_SLOTS; i++) flat[k * VENDING_SLOTS + i] = i < st.length ? st[i] : 0;
			k++;
		}
		bundle.put( VEND_CELLS, cells );
		bundle.put( VEND_STOCK, flat );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		arrival = bundle.contains( ARRIVAL ) ? bundle.getInt( ARRIVAL ) : -1;
		cityVersion = bundle.contains( CITY_VER ) ? bundle.getInt( CITY_VER ) : 1;
		vending.clear();
		if (bundle.contains( VEND_CELLS )){
			int[] cells = bundle.getIntArray( VEND_CELLS );
			int[] flat = bundle.getIntArray( VEND_STOCK );
			for (int k = 0; k < cells.length; k++){
				int[] st = new int[VENDING_SLOTS];
				for (int i = 0; i < st.length; i++){
					int idx = k * VENDING_SLOTS + i;
					st[i] = flat != null && idx < flat.length ? flat[idx] : 0;
				}
				vending.put( cells[k], st );
			}
		}
	}

	//==== 타일 이름과 설명 ====

	@Override
	public String tileName( int tile ) {
		switch (tile) {
			case Terrain.EMPTY:       return Messages.get(ModernLevel.class, "road_name");
			case Terrain.EMPTY_DECO:  return Messages.get(ModernLevel.class, "sidewalk_name");
			case Terrain.EMPTY_SP:    return Messages.get(ModernLevel.class, "shop_floor_name");
			case Terrain.STATUE:      return Messages.get(ModernLevel.class, "lamp_name");
			case Terrain.STATUE_SP:   return Messages.get(ModernLevel.class, "vending_name");
			case Terrain.REGION_DECO: return Messages.get(ModernLevel.class, "trash_name");
			case Terrain.REGION_DECO_ALT: return Messages.get(ModernLevel.class, "bench_name");
			case Terrain.WATER:       return Messages.get(ModernLevel.class, "fountain_name");
			case Terrain.GRASS:       return Messages.get(ModernLevel.class, "flowerbed_name");
			case Terrain.WALL:        return Messages.get(ModernLevel.class, "wall_name");
			case Terrain.WALL_DECO:   return Messages.get(ModernLevel.class, "sign_name");
			case Terrain.DOOR:
			case Terrain.OPEN_DOOR:   return Messages.get(ModernLevel.class, "door_name");
			default:                  return super.tileName( tile );
		}
	}

	@Override
	public String tileDesc( int tile ) {
		switch (tile) {
			case Terrain.EMPTY:       return Messages.get(ModernLevel.class, "road_desc");
			case Terrain.EMPTY_DECO:  return Messages.get(ModernLevel.class, "sidewalk_desc");
			case Terrain.EMPTY_SP:    return Messages.get(ModernLevel.class, "shop_floor_desc");
			case Terrain.STATUE:      return Messages.get(ModernLevel.class, "lamp_desc");
			case Terrain.STATUE_SP:   return Messages.get(ModernLevel.class, "vending_desc");
			case Terrain.REGION_DECO: return Messages.get(ModernLevel.class, "trash_desc");
			case Terrain.REGION_DECO_ALT: return Messages.get(ModernLevel.class, "bench_desc");
			case Terrain.WATER:       return Messages.get(ModernLevel.class, "fountain_desc");
			case Terrain.GRASS:       return Messages.get(ModernLevel.class, "flowerbed_desc");
			case Terrain.WALL:        return Messages.get(ModernLevel.class, "wall_desc");
			case Terrain.WALL_DECO:   return Messages.get(ModernLevel.class, "sign_desc");
			case Terrain.DOOR:
			case Terrain.OPEN_DOOR:   return Messages.get(ModernLevel.class, "door_desc");
			default:                  return super.tileDesc( tile );
		}
	}

	//==== 덧그림 ====

	//가게 집기와 간판 (지도 전체 크기, -1 칸은 그리지 않음)
	public static class ModernProps extends CustomTilemap {

		{
			texture = Assets.Environment.MODERN_PROPS;
		}

		public int[] data;

		//그림 번호 -> 이름 열쇠
		public static final String[] KEYS = {
				"counter", "register", "espresso", "fridge", "snack_shelf", "noodle_shelf", "med_shelf", "book_shelf",
				"tool_rack", "clothes_rack", "mannequin", "cafe_table", "kiosk", "plant", "magazine", "cake_showcase",
				"armor_stand", "coffee_bar", "med_shelf",
				"jewel_counter", "jewel_cabinet", "safe", "scale_counter", "price_board",
				"cafe_chair", "cafe_chair", "tree", "bus_stop"
		};
		//상점가 집기 (MARKET_IMG 차례)
		public static final String[] MARKET_KEYS = {
				"fryer", "chicken_case", "shop_menu", "chicken_table", "soda_fountain",
				"grill", "fry_station", "shop_menu", "shop_menu", "tray_table", "red_chair", "red_chair", "tray_return", "counter", "register",
				"kit_fridge", "kit_fridge", "freezer", "freezer", "sauce_shelf", "stove",
				"fruit_crate", "fruit_crate", "fruit_crate", "fruit_crate", "fruit_crate", "fruit_crate", "fruit_crate", "fruit_scale",
				"candy_jars", "candy_jars", "gumball", "lolly_stand", "cotton_machine", "choco_case", "candy_bins", "counter", "register", "giant_lolly"
		};
		private static final String[] MARKET_SIGN_KEYS = { "sign_chicken", "sign_fruit", "sign_candy", "sign_burger", "sign_mealkit" };
		public static String propKey( int img ){
			if (img >= MARKET_IMG && img < MARKET_IMG + MARKET_KEYS.length) return MARKET_KEYS[img - MARKET_IMG];
			return img >= 0 && img < KEYS.length ? KEYS[img] : null;
		}
		//주차된 차, 노점 수레, 공사장 기물 이름
		public static String extraKey( int img ){
			if (img >= CAR_IMG && img < CAR_IMG + 16) return "parked_car";
			if (img >= CART_IMG && img < CART_IMG + 8) return "cart_" + STALL_TYPES[(img - CART_IMG) / 2].name().toLowerCase( java.util.Locale.ENGLISH );
			switch (img){
				case SITE_FENCE: return "site_fence";
				case SITE_BARRIER: return "barrier";
				case SITE_SIGN: return "site_sign";
				case SITE_SAND: return "sand_pile";
				case SITE_PIPES: return "pipes";
				case SITE_MIXER: return "mixer";
				case SITE_TOILET: return "porta_toilet";
				case SITE_DIRT: return "dirt";
				case SITE_EXCAVATOR: case SITE_EXCAVATOR + 1: return "excavator";
			}
			return null;
		}

		//거리 기물
		public static final String[] STREET_KEYS = {
				"hydrant", "mailbox", "bollard", "planter", "bike_rack", "cone", "phone_booth", "recycle_bins", "signpost",
				"food_cart", "food_cart", "parked_car", "parked_car", "slide", "swing", "bush", "scooter", "boxes", "pay_machine"
		};
		//가게 종류 순서 (ModernClerk.Shop)
		private static final String[] SIGN_KEYS = {
				"sign_convenience", "sign_cafe", "sign_pharmacy", "sign_bookstore", "sign_hardware", "sign_clothing",
				"sign_jewelry"
		};

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			if (data != null) v.map( data, tileW );
			return v;
		}

		//그림이 없는 칸(-1)은 그림 없음으로 처리 (칸 살펴보기에서 오류가 나지 않도록)
		@Override
		public com.watabou.noosa.Image image( int tileX, int tileY ) {
			if (data == null) return null;
			int i = tileX + tileY * tileW;
			if (i < 0 || i >= data.length || data[i] < 0) return null;
			return super.image( tileX, tileY );
		}

		private String key( int tileX, int tileY ){
			if (data == null) return null;
			int i = tileX + tileY * tileW;
			if (i < 0 || i >= data.length) return null;
			int img = data[i];
			if (propKey( img ) != null) return propKey( img );
			if (img >= MARKET_SIGN && img < MARKET_SIGN + MARKET_SIGN_KEYS.length) return MARKET_SIGN_KEYS[img - MARKET_SIGN];
			if (img >= SIGN_IMG && img < SIGN_IMG + SIGN_KEYS.length) return SIGN_KEYS[img - SIGN_IMG];
			String ek = extraKey( img );
			if (ek != null) return ek;
			if (img >= STREET_IMG && img < STREET_IMG + STREET_KEYS.length) return STREET_KEYS[img - STREET_IMG];
			if (img >= FOUNTAIN_IMG && img < STREET_IMG) return "fountain";
			String ck = cinemaKey( img );
			if (ck != null) return ck;
			return null;
		}

		//영화관 그림 번호 -> 이름 열쇠
		public static String cinemaKey( int img ){
			if (img >= 176 && img <= 179) return "cinema_sign";
			if (img >= 180 && img <= 183) return "wall_poster";
			if (img == 193 || img == 200 || img == 201 || img == 208) return "curtain";
			if (img >= 194 && img <= 207) return "screen";
			switch (img){
				case 12: return "kiosk";
				case 13: return "plant";
				case 184: return "popcorn_machine";
				case 185: return "food_warmer";
				case 186: return "soda_fountain";
				case 187: case 214: case 215: return "standee";
				case 188: case 189: return "lobby_sofa";
				case 190: return "claw_machine";
				case 191: case 192: return "photo_booth";
				case 209: return "speaker";
				case 210: return "cinema_seat";
				case 211: return "couple_seat";
				case 212: return "ticket_counter";
				case 213: return "cinema_counter";
			}
			return null;
		}

		@Override
		public String name( int tileX, int tileY ) {
			String k = key( tileX, tileY );
			return k == null ? null : Messages.get( ModernLevel.class, "prop_" + k + "_name" );
		}

		@Override
		public String desc( int tileX, int tileY ) {
			String k = key( tileX, tileY );
			return k == null ? null : Messages.get( ModernLevel.class, "prop_" + k + "_desc" );
		}

		private static final String DATA = "prop_data";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			if (data != null) bundle.put( DATA, data );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			if (bundle.contains( DATA )) data = bundle.getIntArray( DATA );
		}
	}

	//도로 위에 덧그리는 차선, 횡단보도, 정지선, 맨홀 (4차선, 66칸 x 4칸 그림)
	public static class ModernRoad extends CustomTilemap {

		public static final int ROAD_W = 66;

		{
			texture = Assets.Environment.MODERN_ROAD;
		}

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( mapSimpleImage( 0, 0, 2048 ), tileW );
			return v;
		}
	}

	//아래쪽 2차선 길 (도로 그림의 5~6번째 줄)
	public static class ModernSideRoad extends CustomTilemap {

		{
			texture = Assets.Environment.MODERN_ROAD;
		}

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( mapSimpleImage( 0, 4, 2048 ), tileW );
			return v;
		}
	}

	//가게별 바닥 그림 (modern_floors.png)
	public static class ModernFloors extends CustomTilemap {

		{
			texture = Assets.Environment.MODERN_FLOORS;
		}

		public int[] data;

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			if (data != null) v.map( data, tileW );
			return v;
		}

		@Override
		public com.watabou.noosa.Image image( int tileX, int tileY ) {
			return null;
		}

		private static final String DATA = "floor_data";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			if (data != null) bundle.put( DATA, data );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			if (bundle.contains( DATA )) data = bundle.getIntArray( DATA );
		}
	}

	//주차장 칸 선과 화살표 (modern_parking.png)
	public static class ModernParking extends CustomTilemap {

		{
			texture = Assets.Environment.MODERN_PARKING;
		}

		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( mapSimpleImage( 0, 0, 512 ), tileW );
			return v;
		}

		@Override
		public com.watabou.noosa.Image image( int tileX, int tileY ) {
			return null;
		}
	}

	//도시 바닥 (보도, 도로, 잔디, 연못...)
	public static class ModernGround extends CustomTilemap {
		{
			texture = Assets.Environment.MODERN_GROUND;
		}
		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( ModernCityData.ground(), tileW );
			return v;
		}
		@Override
		public com.watabou.noosa.Image image( int tileX, int tileY ) {
			return null;
		}
	}

	//도시 기물 아래쪽 (캐릭터보다 아래)
	public static class ModernCity extends CustomTilemap {
		{
			texture = Assets.Environment.MODERN_CITY;
		}
		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( ModernCityData.base(), tileW );
			return v;
		}
		@Override
		public com.watabou.noosa.Image image( int tileX, int tileY ) {
			if (key( tileX, tileY ) == null) return null;
			int img = ModernCityData.base()[tileX + tileY * tileW];
			if (img < 0) return null;
			return new com.watabou.noosa.Image( texture, (img % 16) * 16, (img / 16) * 16, 16, 16 );
		}
		private String key( int tileX, int tileY ){
			int[] k = ModernCityData.keys();
			int i = tileX + tileY * tileW;
			if (i < 0 || i >= k.length || k[i] < 0) return null;
			return ModernCityData.KEYS[k[i]];
		}
		@Override
		public String name( int tileX, int tileY ) {
			String k = key( tileX, tileY );
			return k == null ? null : Messages.get( ModernLevel.class, "prop_" + k + "_name" );
		}
		@Override
		public String desc( int tileX, int tileY ) {
			String k = key( tileX, tileY );
			return k == null ? null : Messages.get( ModernLevel.class, "prop_" + k + "_desc" );
		}
	}

	//도시 기물 위쪽 (캐릭터보다 위)
	public static class ModernCityTop extends CustomTilemap {
		{
			texture = Assets.Environment.MODERN_CITY_TOP;
		}
		@Override
		public Tilemap create() {
			Tilemap v = super.create();
			v.map( ModernCityData.top(), tileW );
			return v;
		}
		@Override
		public com.watabou.noosa.Image image( int tileX, int tileY ) {
			return null;
		}
	}
}
