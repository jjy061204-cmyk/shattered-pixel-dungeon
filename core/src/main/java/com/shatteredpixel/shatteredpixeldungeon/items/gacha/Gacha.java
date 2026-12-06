/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러의 뽑기
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.gacha;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ChipMail;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.HighRollerSuit;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.PokerFace;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.items.food.BananaMilk;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Bonster;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Bungeoppang;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Butter;
import com.shatteredpixel.shatteredpixeldungeon.items.food.CupCoffee;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Pasty;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Pudding;
import com.shatteredpixel.shatteredpixeldungeon.items.food.SmallRation;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryCake;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryMilk;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.CanCoffee;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.IcedAmericano;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AceOfSpades;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DealersRake;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DiceMace;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DoubleOrNothing;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.JackpotHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.LuckySeven;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.QueenOfHearts;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RouletteShield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RoyalFlush;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//운명의 딜러의 뽑기: 확률·천장·배너·보상 상자
// - 5성 5%, 4성 15%, 3성 80%
// - 10번 안에 4성 이상 1개는 꼭 나옴, 5성이 50번(카드 카운팅으로 45/40/35번) 안 나오면 다음은 5성
// - 픽업 배너(장비 셋 + 유물 하나)의 5성은 반반, 지면 다음 5성은 그 배너의 픽업이 확정 (천장은 모든 배너가 함께 씀)
// - 3성: 물약·주문서·음식·버프 아이템
// - 4성: +1~2 장비(무기·갑옷·완드·반지) 또는 뽑기에서만 나오는 4티어 특수 장비(+0)
// - 5성: 강화된 유물(+3~4) 또는 5성 전용 5티어 장비(+1~2)
public class Gacha {

	public static final float RATE_5 = 0.05f;
	public static final float RATE_4 = 0.15f;
	public static final int PITY_4 = 10;
	public static final int PITY_5 = 50;

	//3성 안에서의 비율 (물약 · 주문서 · 음식 · 버프 아이템)
	public static final float[] THREE_SPLIT = { 30, 30, 20, 20 };
	//4성 일반 장비의 비율 (무기 · 갑옷 · 완드 · 반지)
	public static final float[] FOUR_SPLIT = { 35, 25, 20, 20 };

	//배너 (순서는 저장에 쓰이므로 새 배너는 뒤에 붙임. 화면에 보이는 순서는 DISPLAY)
	public enum Banner {
		CASINO   ( 0 ),     //로열 카지노: 5성 전용 장비 픽업 1
		AUCTION  ( -1 ),    //골동품 경매: 강화 유물 픽업
		TABLE    ( -1 ),    //행운의 테이블: 상시
		ROULETTE ( 1 ),     //황금 룰렛: 5성 전용 장비 픽업 2
		LOUNGE   ( 2 );     //VIP 라운지: 5성 전용 장비 픽업 3

		//장비 픽업 배너의 자리 (-1이면 장비 픽업이 아님)
		public final int gearSlot;

		Banner( int gearSlot ){
			this.gearSlot = gearSlot;
		}

		public String title(){
			return Messages.get( Gacha.class, "banner_" + name().toLowerCase() );
		}

		public String tag(){
			return Messages.get( Gacha.class, "tag_" + name().toLowerCase() );
		}

		public boolean pickup(){
			return this != TABLE;
		}

		public boolean gearPickup(){
			return gearSlot >= 0;
		}
	}

	//뽑기 창에서 넘기는 순서: 장비 픽업 셋 → 유물 픽업 → 상시
	public static final Banner[] DISPLAY = { Banner.CASINO, Banner.ROULETTE, Banner.LOUNGE, Banner.AUCTION, Banner.TABLE };

	public static int displayIndex( Banner b ){
		for (int i = 0; i < DISPLAY.length; i++) if (DISPLAY[i] == b) return i;
		return 0;
	}

	//5성 전용 장비 9종: 5층마다 장비 픽업 배너 셋이 세 개씩 차례로 픽업함
	// 1~5층 잭팟·로열 플러시·하이 롤러 수트, 6~10층 스페이드 에이스·하트 퀸·더블 오어 낫싱,
	// 11~15층 룰렛·럭키 세븐·포커 페이스, 16층부터 다시 처음부터
	public static final Class<?>[] FIVE_GEAR = { JackpotHammer.class, RoyalFlush.class, HighRollerSuit.class,
			AceOfSpades.class, QueenOfHearts.class, DoubleOrNothing.class,
			RouletteShield.class, LuckySeven.class, PokerFace.class };
	//4성 특수 장비
	public static final Class<?>[] FOUR_GEAR = { DiceMace.class, DealersRake.class, ChipMail.class };

	public static final Class<?>[] FOODS = { Food.class, Pasty.class, SmallRation.class, Butter.class,
			Pudding.class, StrawberryCake.class, Bungeoppang.class };
	public static final Class<?>[] BUFFS = { CupCoffee.class, BananaMilk.class, StrawberryMilk.class,
			Bonster.class, IcedAmericano.class, CanCoffee.class };

	//한 번 뽑은 결과
	public static class Result {
		public int stars;
		public Item item;
		public Item shown;          //결과 창에서 보여 줄 사본 (가방에서 다른 묶음과 합쳐져도 그대로)
		public Banner banner;
		public boolean featured;    //픽업을 뽑음
		public boolean lost;        //픽업 반반에서 짐 (다음 5성은 픽업 확정)
		public boolean bonus;       //덤 카드로 얻은 한 장
		public boolean dropped;     //가방이 가득 차서 발밑에 떨어짐
	}

	//1~5층 = 0, 6~10층 = 1, ...
	public static int region(){
		return Math.max( 0, (Dungeon.depth - 1) / 5 );
	}

	//장비 픽업 배너의 이번 지역 픽업
	public static Class<?> featuredGear( Banner b ){
		int slot = Math.max( 0, b.gearSlot );
		return FIVE_GEAR[ (region() * 3 + slot) % FIVE_GEAR.length ];
	}

	public static Class<?> otherGear( Class<?> not ){
		ArrayList<Class<?>> list = new ArrayList<>();
		for (Class<?> c : FIVE_GEAR) if (c != not) list.add( c );
		return list.isEmpty() ? not : Random.element( list );
	}

	//아직 던전에 나오지 않은 유물들 (유물은 한 판에 하나씩만 나옴)
	@SuppressWarnings("unchecked")
	public static ArrayList<Class<? extends Artifact>> artifactsLeft(){
		ArrayList<Class<? extends Artifact>> list = new ArrayList<>();
		Generator.Category cat = Generator.Category.ARTIFACT;
		for (int i = 0; i < cat.classes.length; i++){
			if (cat.probs[i] > 0) list.add( (Class<? extends Artifact>) cat.classes[i] );
		}
		return list;
	}

	//골동품 경매의 픽업 유물: 판마다 섞어 둔 순서에서 지역 차례의 유물 (이미 나왔으면 그다음 것)
	@SuppressWarnings("unchecked")
	public static Class<? extends Artifact> featuredArtifact(){
		Generator.Category cat = Generator.Category.ARTIFACT;
		int n = cat.classes.length;
		int[] order = new int[n];
		for (int i = 0; i < n; i++) order[i] = i;
		Random.pushGenerator( Dungeon.seed ^ 0x6A09E667L );
		for (int i = n - 1; i > 0; i--){
			int j = Random.Int( i + 1 );
			int t = order[i]; order[i] = order[j]; order[j] = t;
		}
		Random.popGenerator();
		int start = region();
		for (int k = 0; k < n; k++){
			int i = order[ (start + k) % n ];
			if (cat.probs[i] > 0) return (Class<? extends Artifact>) cat.classes[i];
		}
		return null;
	}

	public static int pity5Cap(){
		return LuckyChips.pity5Cap( Dungeon.hero );
	}

	//한 번 뽑기 (천장·반반 상태는 칩 버프에 남음)
	public static Result roll( LuckyChips st, Banner b ){
		int stars;
		if (st.pity5 + 1 >= pity5Cap()) {
			stars = 5;
		} else {
			float r = Random.Float();
			if (r < RATE_5)                                         stars = 5;
			else if (r < RATE_5 + RATE_4 || st.pity4 + 1 >= PITY_4) stars = 4;
			else                                                    stars = 3;
		}

		Result res = new Result();
		res.stars = stars;
		res.banner = b;
		if (stars == 5){
			st.pity5 = 0;
			st.pity4 = 0;
			res.item = fiveStar( st, b, res );
		} else if (stars == 4){
			st.pity5++;
			st.pity4 = 0;
			res.item = fourStar();
		} else {
			st.pity5++;
			st.pity4++;
			res.item = threeStar();
		}
		return res;
	}

	private static Item fiveStar( LuckyChips st, Banner b, Result res ){
		int g = b.ordinal();
		switch (b){
			case CASINO: case ROULETTE: case LOUNGE: {
				Class<?> feat = featuredGear( b );
				if (st.guaranteed[g] || Random.Int( 2 ) == 0){
					st.guaranteed[g] = false;
					res.featured = true;
					return gear5( feat );
				}
				st.guaranteed[g] = true;
				res.lost = true;
				if (Random.Int( 2 ) == 0 || artifactsLeft().isEmpty()){
					return gear5( otherGear( feat ) );
				} else {
					return artifact5( null );
				}
			}
			case AUCTION: {
				Class<? extends Artifact> feat = featuredArtifact();
				//유물이 다 나왔으면 5성 전용 장비로
				if (feat == null) return gear5( Random.element( FIVE_GEAR ) );
				ArrayList<Class<? extends Artifact>> others = artifactsLeft();
				others.remove( feat );
				if (st.guaranteed[g] || others.isEmpty() || Random.Int( 2 ) == 0){
					st.guaranteed[g] = false;
					res.featured = true;
					return artifact5( feat );
				}
				st.guaranteed[g] = true;
				res.lost = true;
				return artifact5( Random.element( others ) );
			}
			case TABLE: default:
				if (Random.Int( 2 ) == 0 || artifactsLeft().isEmpty()){
					return gear5( Random.element( FIVE_GEAR ) );
				}
				return artifact5( null );
		}
	}

	private static Item fourStar(){
		if (Random.Int( 2 ) == 0){
			return special4( Random.element( FOUR_GEAR ) );
		}
		return regular4();
	}

	private static Item threeStar(){
		switch (Random.chances( THREE_SPLIT )){
			case 0: default:
				return Generator.randomUsingDefaults( Generator.Category.POTION );   //힘 물약은 나오지 않음
			case 1:
				return Generator.randomUsingDefaults( Generator.Category.SCROLL );   //강화 주문서는 나오지 않음
			case 2:
				return make( Random.element( FOODS ) );
			case 3:
				return make( Random.element( BUFFS ) );
		}
	}

	private static Item make( Class<?> cls ){
		return (Item) Reflection.newInstance( cls );
	}

	//뽑기 장비는 저주 없이, 감정된 채로 나옴
	private static Item clean( Item it ){
		it.cursed = false;
		if (it instanceof Weapon && ((Weapon) it).hasCurseEnchant()) ((Weapon) it).enchant( null );
		if (it instanceof Armor && ((Armor) it).hasCurseGlyph()) ((Armor) it).inscribe( null );
		it.identify();
		return it;
	}

	public static Item gear5( Class<?> cls ){
		Item it = make( cls );
		it.level( 1 + Random.Int( 2 ) );
		return clean( it );
	}

	public static Item special4( Class<?> cls ){
		return clean( make( cls ) );
	}

	public static Item regular4(){
		Item it;
		switch (Random.chances( FOUR_SPLIT )){
			case 0: default:
				it = Generator.randomWeapon( Dungeon.depth / 5, true );
				break;
			case 1:
				it = Generator.randomArmor();
				break;
			case 2:
				it = Generator.randomUsingDefaults( Generator.Category.WAND );
				break;
			case 3:
				it = Generator.randomUsingDefaults( Generator.Category.RING );
				break;
		}
		it.level( 1 + Random.Int( 2 ) );
		clean( it );
		if (it instanceof Wand) ((Wand) it).curCharges = ((Wand) it).maxCharges;
		return it;
	}

	//강화된 유물: 표시 강화 +3~4 (최대 +10 기준)
	public static Item artifact5( Class<? extends Artifact> cls ){
		Artifact a;
		if (cls == null){
			a = Generator.randomArtifact();
			if (a == null) return gear5( Random.element( FIVE_GEAR ) );
		} else {
			Generator.removeArtifact( cls );
			a = Reflection.newInstance( cls );
		}
		a.cursed = false;
		a.transferUpgrade( 3 + Random.Int( 2 ) );
		a.identify();
		return a;
	}

	//별 색 (3성 파랑, 4성 보라, 5성 금색)
	public static int starColor( int stars ){
		switch (stars){
			case 5: return 0xFFD45A;
			case 4: return 0xC88CFF;
			default: return 0x7CC4FF;
		}
	}

	//글자로 쓸 때는 "5성"처럼 (픽셀 글꼴에는 별 기호가 없음)
	public static String starsText( int n ){
		return Messages.get( Gacha.class, "stars", n );
	}
}
