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
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ClockworkExoskeleton;
import com.shatteredpixel.shatteredpixeldungeon.items.food.ChocoCoin;
import com.shatteredpixel.shatteredpixeldungeon.items.food.FortuneCookie;
import com.shatteredpixel.shatteredpixeldungeon.items.food.VipSteak;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.FurnaceAxe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PressureLance;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ShadeStiletto;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.StormAegis;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.ThunderJavelin;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClockworkArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.RavenMail;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.RivetArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.StormPlate;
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
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DuskHalberd;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EngineBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GearSaw;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PistonGauntlet;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PistonHammer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.StormlordBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.TempestBow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.RavenBlade;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.utils.Random;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

//운명의 딜러의 뽑기: 확률·천장·배너·보상 상자
// - 5성 5%, 4성 15%, 3성 80%
// - 10번 안에 4성 이상 1개는 꼭 나옴, 5성이 50번(카드 카운팅으로 45/40/35번) 안 나오면 다음은 5성
// - 배너 다섯 장: 테마 배너 셋(로열 카지노 · 폭풍의 성 · 스팀펑크 공방) + 유물 배너(골동품 경매) + 통상(행운의 테이블)
// - 테마 배너: 5성은 그 테마의 전용 장비(+1~2)만, 층마다 바뀌는 픽업과 반반. 4성 특수 장비도 그 테마 것
// - 유물 배너: 5성은 모두 강화 유물(+5~6), 유물은 이 배너에서만 나옴
// - 통상: 모든 테마의 장비가 무작위로 (픽업 없음)
// - 픽업 반반에서 지면 다음 5성은 그 배너의 픽업이 확정 (천장은 모든 배너가 함께 씀)
// - 3성: 물약·주문서·음식·버프 아이템 / 4성: +1~2 장비 또는 4티어 특수 장비(+0)
public class Gacha {

	public static final float RATE_5 = 0.05f;
	public static final float RATE_4 = 0.15f;
	public static final int PITY_4 = 10;
	public static final int PITY_5 = 50;

	//어나더 캐릭터 마스터: 적 한 마리마다 칩 1개 대신 확률이 낮음
	// 6성 0.1% · 5성 0.5% · 4성 14.3% · 3성 85.1%, 5성 천장 160회 (6성은 천장 없음)
	public static final float MASTER_RATE_6 = 0.001f;
	public static final float MASTER_RATE_5 = 0.005f;
	public static final float MASTER_RATE_4 = 0.143f;
	public static final int PITY_5_MASTER = 160;

	public static boolean master(){
		return com.shatteredpixel.shatteredpixeldungeon.AnotherMode.isMaster( Dungeon.hero );
	}

	//3성 안에서의 비율 (물약 · 주문서 · 음식 · 버프 아이템)
	public static final float[] THREE_SPLIT = { 30, 30, 20, 20 };
	//4성 일반 장비의 비율 (무기 · 갑옷 · 완드 · 반지)
	public static final float[] FOUR_SPLIT = { 35, 25, 20, 20 };

	//뽑기 테마: 테마마다 4성 특수 장비와 5성 전용 장비
	public enum Theme {
		CASINO( new Class<?>[]{ DiceMace.class, DealersRake.class, ChipMail.class },
				new Class<?>[]{ JackpotHammer.class, RoyalFlush.class, HighRollerSuit.class,
						AceOfSpades.class, QueenOfHearts.class, DoubleOrNothing.class,
						RouletteShield.class, LuckySeven.class, PokerFace.class } ),
		STORM(  new Class<?>[]{ TempestBow.class, RavenBlade.class, RavenMail.class },
				new Class<?>[]{ StormlordBlade.class, DuskHalberd.class, StormPlate.class,
						ThunderJavelin.class, StormAegis.class, ShadeStiletto.class } ),
		STEAM(  new Class<?>[]{ PistonHammer.class, GearSaw.class, RivetArmor.class },
				new Class<?>[]{ EngineBlade.class, PistonGauntlet.class, ClockworkArmor.class,
						ClockworkExoskeleton.class, FurnaceAxe.class, PressureLance.class } );

		public final Class<?>[] four;
		public final Class<?>[] five;

		Theme( Class<?>[] four, Class<?>[] five ){
			this.four = four;
			this.five = five;
		}

		public String title(){
			return Messages.get( Gacha.class, "theme_" + name().toLowerCase() );
		}
	}

	//배너 (순서는 저장에 쓰이므로 바꾸지 않음. 화면에 보이는 순서는 DISPLAY)
	// 예전 황금 룰렛·VIP 라운지 자리를 폭풍의 성·스팀펑크 공방이 이어받음
	public enum Banner {
		CASINO  ( Theme.CASINO ),   //1 로열 카지노: 카지노 테마, 층마다 픽업
		AUCTION ( null ),           //4 골동품 경매: 강화 유물 (유물은 여기서만)
		TABLE   ( null ),           //5 행운의 테이블: 모든 테마 통상 뽑기
		STORM   ( Theme.STORM ),    //2 폭풍의 성: 다크 판타지 테마
		STEAM   ( Theme.STEAM );    //3 스팀펑크 공방: 스팀펑크 테마

		//테마 배너의 테마 (유물·통상 배너는 없음)
		public final Theme theme;

		Banner( Theme theme ){
			this.theme = theme;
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
			return theme != null;
		}
	}

	//뽑기 창에서 넘기는 순서: 로열 카지노 → 폭풍의 성 → 스팀펑크 공방 → 골동품 경매 → 행운의 테이블
	public static final Banner[] DISPLAY = { Banner.CASINO, Banner.STORM, Banner.STEAM, Banner.AUCTION, Banner.TABLE };

	public static int displayIndex( Banner b ){
		for (int i = 0; i < DISPLAY.length; i++) if (DISPLAY[i] == b) return i;
		return 0;
	}

	//모든 테마의 5성 전용 장비·4성 특수 장비 (도감·통상 뽑기에 씀)
	public static final Class<?>[] FIVE_GEAR = join( true );
	public static final Class<?>[] FOUR_GEAR = join( false );

	private static Class<?>[] join( boolean five ){
		ArrayList<Class<?>> list = new ArrayList<>();
		for (Theme t : Theme.values()) for (Class<?> c : (five ? t.five : t.four)) list.add( c );
		return list.toArray( new Class<?>[0] );
	}

	public static final Class<?>[] FOODS = { Food.class, Pasty.class, SmallRation.class, Butter.class,
			Pudding.class, StrawberryCake.class, Bungeoppang.class };
	//로열 카지노 3성 고유 음식 (카지노 배너의 음식 칸은 60%가 이것)
	public static final Class<?>[] CASINO_FOODS = { FortuneCookie.class, ChocoCoin.class, VipSteak.class };
	public static final float CASINO_FOOD_CHANCE = 0.6f;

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

	//1~5층 = 0, 6~10층 = 1, ... (골동품 경매의 픽업 유물이 바뀌는 단위)
	public static int region(){
		return Math.max( 0, (Dungeon.depth - 1) / 5 );
	}

	//테마 배너의 이번 층 픽업 (층마다 다음 장비로 바뀜)
	public static Class<?> featuredGear( Banner b ){
		Class<?>[] five = b.theme != null ? b.theme.five : FIVE_GEAR;
		return five[ Math.max( 0, Dungeon.depth - 1 ) % five.length ];
	}

	//같은 테마의 다른 5성 장비
	public static Class<?> otherGear( Theme t, Class<?> not ){
		ArrayList<Class<?>> list = new ArrayList<>();
		for (Class<?> c : t.five) if (c != not) list.add( c );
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
		boolean m = master();
		float r6 = m ? MASTER_RATE_6 : 0f;
		float r5 = m ? MASTER_RATE_5 : RATE_5;
		float r4 = m ? MASTER_RATE_4 : RATE_4;
		float r = Random.Float();
		if (r < r6) {
			stars = 6;
		} else if (st.pity5 + 1 >= pity5Cap()) {
			stars = 5;
		} else {
			if (r < r6 + r5)                                         stars = 5;
			else if (r < r6 + r5 + r4 || st.pity4 + 1 >= PITY_4)    stars = 4;
			else                                                     stars = 3;
		}

		Result res = new Result();
		res.stars = stars;
		res.banner = b;
		if (stars == 6){
			//6성은 5성 천장과 따로 셈 (4성 보장만 채움)
			st.pity5++;
			st.pity4 = 0;
			res.featured = true;
			res.item = sixStar( b );
		} else if (stars == 5){
			st.pity5 = 0;
			st.pity4 = 0;
			res.item = fiveStar( st, b, res );
		} else if (stars == 4){
			st.pity5++;
			st.pity4 = 0;
			res.item = fourStar( b );
		} else {
			st.pity5++;
			st.pity4++;
			res.item = threeStar( b );
		}
		return res;
	}

	//6성 (마스터 전용): 그 배너의 픽업을 크게 강화한 것
	// 테마 배너 = 픽업 장비 +4~5 / 골동품 경매 = 픽업 유물 +8~9 / 통상 = 모든 테마 5성 장비 중 하나 +4~5
	public static final int SIX_GEAR_MIN = 4;
	public static final int SIX_RELIC_MIN = 8;

	private static Item sixStar( Banner b ){
		Item it;
		if (b.theme != null){
			it = make( featuredGear( b ) );
		} else if (b == Banner.AUCTION && featuredArtifact() != null){
			Artifact a = (Artifact) make( featuredArtifact() );
			a.transferUpgrade( SIX_RELIC_MIN + Random.Int( 2 ) );
			return clean( a );
		} else {
			it = make( Random.element( FIVE_GEAR ) );
		}
		if (it instanceof Artifact){
			((Artifact) it).transferUpgrade( SIX_RELIC_MIN + Random.Int( 2 ) );
		} else {
			it.level( SIX_GEAR_MIN + Random.Int( 2 ) );
		}
		return clean( it );
	}

	private static Item fiveStar( LuckyChips st, Banner b, Result res ){
		int g = b.ordinal();
		if (b.theme != null){
			//테마 배너: 그 테마의 5성 전용 장비만. 반반에서 지면 같은 테마의 다른 장비
			Class<?> feat = featuredGear( b );
			if (st.guaranteed[g] || Random.Int( 2 ) == 0){
				st.guaranteed[g] = false;
				res.featured = true;
				return gear5( feat );
			}
			st.guaranteed[g] = true;
			res.lost = true;
			return gear5( otherGear( b.theme, feat ) );
		}
		if (b == Banner.AUCTION){
			Class<? extends Artifact> feat = featuredArtifact();
			//유물이 다 나왔으면 모든 테마의 5성 전용 장비로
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
		//통상: 모든 테마의 5성 전용 장비 가운데 무작위
		return gear5( Random.element( FIVE_GEAR ) );
	}

	private static Item fourStar( Banner b ){
		if (Random.Int( 2 ) == 0){
			Class<?>[] pool = b.theme != null ? b.theme.four : FOUR_GEAR;
			return special4( Random.element( pool ) );
		}
		return regular4();
	}

	private static Item threeStar( Banner b ){
		switch (Random.chances( THREE_SPLIT )){
			case 0: default:
				return Generator.randomUsingDefaults( Generator.Category.POTION );   //힘 물약은 나오지 않음
			case 1:
				return Generator.randomUsingDefaults( Generator.Category.SCROLL );   //강화 주문서는 나오지 않음
			case 2:
				if (b == Banner.CASINO && Random.Float() < CASINO_FOOD_CHANCE){
					return make( Random.element( CASINO_FOODS ) );
				}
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
		if (it instanceof Artifact){
			//테마 고유 유물(태엽식 강화 외골격): 표시 강화 +3~4
			((Artifact) it).transferUpgrade( 3 + Random.Int( 2 ) );
			return clean( it );
		}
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

	//강화된 유물: 표시 강화 +5~6 (최대 +10 기준, 유물 배너에서만 나옴)
	public static final int RELIC_MIN = 5;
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
		a.transferUpgrade( RELIC_MIN + Random.Int( 2 ) );
		a.identify();
		return a;
	}

	//별 색 (3성 파랑, 4성 보라, 5성 금색)
	public static int starColor( int stars ){
		switch (stars){
			case 6: return 0xFF6AD8;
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
