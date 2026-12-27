/*
 * Shattered Pixel Dungeon 모드: 현대 도시 가게의 음식 105종 (12-28)
 *  tools/art-src/market/gen_foods2.py 가 만드는 파일 - 배부름·값·효과를 고치려면 그 표를 고쳐 다시 만들 것
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ArtifactRecharge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barkskin;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.BlobImmunity;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FireImbue;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FrostImbue;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Healing;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Levitation;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MindVision;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.PhysicalEmpower;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Recharging;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Stamina;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.WellFed;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.FoodSheet;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

public class ModernFoods {

	//먹는 법: 0 보통, 1 재빨리, 2 마심, 3 조리해서 6턴
	private static abstract class Dish extends Food {
		private final int price, way;
		Dish( int image, float energy, int price, int way ){
			this.image = image;
			this.energy = energy;
			this.price = price;
			this.way = way;
			bones = false;
		}

		protected abstract void taste( Hero hero );

		@Override
		protected void satisfy( Hero hero ){
			super.satisfy( hero );
			taste( hero );
		}

		@Override
		protected float eatingTime(){
			return way == 1 ? 1f : way == 3 ? 6f : super.eatingTime();
		}

		@Override
		protected void eatSFX(){
			if (way == 2) Sample.INSTANCE.play( Assets.Sounds.DRINK );
			else super.eatSFX();
		}

		@Override
		public int value(){
			return price * quantity;
		}
	}

	// ── 편의점

	//김밥
	public static class Gimbap extends Dish {
		public Gimbap(){ super( ItemSpriteSheet.GIMBAP, 220f, 15, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, WellFed.class ).setTurns( 20 );
		}
	}

	//달걀 샌드위치
	public static class EggSandwich extends Dish {
		public EggSandwich(){ super( ItemSpriteSheet.EGG_SANDWICH, 180f, 14, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
		}
	}

	//호빵
	public static class SteamedBun extends Dish {
		public SteamedBun(){ super( ItemSpriteSheet.STEAMED_BUN, 130f, 11, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			ModernEffects.heal( hero, 0.06f );
		}
	}

	//맥반석 달걀
	public static class BakedEggs extends Dish {
		public BakedEggs(){ super( ItemSpriteSheet.BAKED_EGGS, 100f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 2 + hero.lvl/6, 5 );
		}
	}

	//멜론 얼음과자
	public static class IceBar extends Dish {
		public IceBar(){ super( ItemSpriteSheet.ICE_BAR, 40f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			Buff.affect( hero, FrostImbue.class, 8f );
		}
	}

	// ── 카페

	//녹차 라떼
	public static class MatchaLatte extends Dish {
		public MatchaLatte(){ super( ItemSpriteSheet.MATCHA_LATTE, 80f, 16, 2 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
			Buff.prolong( hero, Recharging.class, 8f );
		}
	}

	//레모네이드
	public static class Lemonade extends Dish {
		public Lemonade(){ super( ItemSpriteSheet.LEMONADE, 30f, 14, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			Buff.detach( hero, Weakness.class );
			Buff.affect( hero, Haste.class, 4f );
		}
	}

	//치즈케이크
	public static class Cheesecake extends Dish {
		public Cheesecake(){ super( ItemSpriteSheet.CHEESECAKE, 160f, 18, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
			Buff.affect( hero, WellFed.class ).setTurns( 15 );
		}
	}

	//스콘
	public static class Scone extends Dish {
		public Scone(){ super( ItemSpriteSheet.SCONE, 170f, 13, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.06f );
		}
	}

	//티라미수
	public static class Tiramisu extends Dish {
		public Tiramisu(){ super( ItemSpriteSheet.TIRAMISU, 140f, 20, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
			Buff.affect( hero, Haste.class, 4f );
		}
	}

	// ── 먹자골목 분식 노점

	//군만두
	public static class FriedDumplings extends Dish {
		public FriedDumplings(){ super( ItemSpriteSheet.FRIED_DUMPLINGS, 150f, 11, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.07f );
		}
	}

	//김말이 튀김
	public static class SeaweedRolls extends Dish {
		public SeaweedRolls(){ super( ItemSpriteSheet.SEAWEED_ROLLS, 110f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.05f );
		}
	}

	//오징어튀김
	public static class SquidFritters extends Dish {
		public SquidFritters(){ super( ItemSpriteSheet.SQUID_FRITTERS, 140f, 12, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Slow.class );
			Buff.affect( hero, Haste.class, 3f );
		}
	}

	//라볶이
	public static class Rabokki extends Dish {
		public Rabokki(){ super( ItemSpriteSheet.RABOKKI, 260f, 18, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Buff.affect( hero, FireImbue.class ).set( 6f );
		}
	}

	//꼬마김밥
	public static class MiniGimbap extends Dish {
		public MiniGimbap(){ super( ItemSpriteSheet.MINI_GIMBAP, 130f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.04f );
			Buff.affect( hero, WellFed.class ).setTurns( 10 );
		}
	}

	// ── 먹자골목 붕어빵 노점

	//슈크림 붕어빵
	public static class CustardFishbread extends Dish {
		public CustardFishbread(){ super( ItemSpriteSheet.CUSTARD_FISHBREAD, 130f, 11, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.08f );
		}
	}

	//호두과자
	public static class WalnutCakes extends Dish {
		public WalnutCakes(){ super( ItemSpriteSheet.WALNUT_CAKES, 110f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, ArtifactRecharge.class ).set( 5f );
		}
	}

	//국화빵
	public static class FlowerBread extends Dish {
		public FlowerBread(){ super( ItemSpriteSheet.FLOWER_BREAD, 120f, 9, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
		}
	}

	//땅콩빵
	public static class PeanutBread extends Dish {
		public PeanutBread(){ super( ItemSpriteSheet.PEANUT_BREAD, 120f, 10, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Barkskin.conditionallyAppend( hero, 6 + hero.lvl/5, 1 );
		}
	}

	//씨앗호떡
	public static class SeedHotteok extends Dish {
		public SeedHotteok(){ super( ItemSpriteSheet.SEED_HOTTEOK, 170f, 14, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
			Buff.prolong( hero, Stamina.class, 10f );
		}
	}

	// ── 먹자골목 꼬치 노점

	//떡꼬치
	public static class RicecakeSkewer extends Dish {
		public RicecakeSkewer(){ super( ItemSpriteSheet.RICECAKE_SKEWER, 120f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 3 + hero.lvl/6, 4 );
		}
	}

	//양꼬치
	public static class LambSkewer extends Dish {
		public LambSkewer(){ super( ItemSpriteSheet.LAMB_SKEWER, 160f, 15, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.prolong( hero, Adrenaline.class, 4f );
		}
	}

	//토마토 베이컨 꼬치
	public static class BaconTomatoSkewer extends Dish {
		public BaconTomatoSkewer(){ super( ItemSpriteSheet.BACON_TOMATO_SKEWER, 120f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Bleeding.class );
			ModernEffects.heal( hero, 0.06f );
		}
	}

	//새우꼬치
	public static class ShrimpSkewer extends Dish {
		public ShrimpSkewer(){ super( ItemSpriteSheet.SHRIMP_SKEWER, 130f, 14, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.10f );
		}
	}

	//삼겹 대파꼬치
	public static class PorkSkewer extends Dish {
		public PorkSkewer(){ super( ItemSpriteSheet.PORK_SKEWER, 170f, 14, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
		}
	}

	// ── 먹자골목 군고구마 노점

	//군옥수수
	public static class GrilledCorn extends Dish {
		public GrilledCorn(){ super( ItemSpriteSheet.GRILLED_CORN, 160f, 10, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, Light.class, 80f );
		}
	}

	//알감자 버터구이
	public static class ButterPotatoes extends Dish {
		public ButterPotatoes(){ super( ItemSpriteSheet.BUTTER_POTATOES, 180f, 12, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Buff.affect( hero, WellFed.class ).setTurns( 15 );
		}
	}

	//가래떡 구이
	public static class GrilledRicecake extends Dish {
		public GrilledRicecake(){ super( ItemSpriteSheet.GRILLED_RICECAKE, 150f, 9, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Barkskin.conditionallyAppend( hero, 5 + hero.lvl/5, 1 );
		}
	}

	//구운 쥐포
	public static class GrilledFilefish extends Dish {
		public GrilledFilefish(){ super( ItemSpriteSheet.GRILLED_FILEFISH, 70f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Blindness.class );
			Buff.affect( hero, MindVision.class, 5f );
		}
	}

	//은행꼬치
	public static class GinkgoSkewer extends Dish {
		public GinkgoSkewer(){ super( ItemSpriteSheet.GINKGO_SKEWER, 60f, 8, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Poison.class );
			ModernEffects.heal( hero, 0.04f );
		}
	}

	// ── 영화관 매점

	//캐러멜 팝콘
	public static class CaramelPopcorn extends Dish {
		public CaramelPopcorn(){ super( ItemSpriteSheet.CARAMEL_POPCORN, 180f, 20, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
			Buff.affect( hero, Haste.class, 4f );
		}
	}

	//버터구이 오징어
	public static class ButterSquid extends Dish {
		public ButterSquid(){ super( ItemSpriteSheet.BUTTER_SQUID, 140f, 17, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Vertigo.class );
			Buff.affect( hero, PhysicalEmpower.class ).set( 3 + hero.lvl/6, 5 );
		}
	}

	//츄러스
	public static class Churros extends Dish {
		public Churros(){ super( ItemSpriteSheet.CHURROS, 150f, 15, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
		}
	}

	//프레첼
	public static class Pretzel extends Dish {
		public Pretzel(){ super( ItemSpriteSheet.PRETZEL, 170f, 14, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.08f );
		}
	}

	//슬러시
	public static class Slush extends Dish {
		public Slush(){ super( ItemSpriteSheet.SLUSH, 40f, 13, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			Buff.affect( hero, FrostImbue.class, 8f );
		}
	}

	// ── 치킨집

	//파닭
	public static class ScallionChicken extends Dish {
		public ScallionChicken(){ super( ItemSpriteSheet.SCALLION_CHICKEN, 310f, 31, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.14f );
			Buff.detach( hero, Charm.class );
			Buff.affect( hero, Haste.class, 4f );
		}
	}

	//마늘치킨
	public static class GarlicChicken extends Dish {
		public GarlicChicken(){ super( ItemSpriteSheet.GARLIC_CHICKEN, 310f, 31, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
			Buff.prolong( hero, BlobImmunity.class, 15f );
		}
	}

	//치즈 가루 치킨
	public static class CheeseChicken extends Dish {
		public CheeseChicken(){ super( ItemSpriteSheet.CHEESE_CHICKEN, 320f, 32, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.12f );
			Buff.prolong( hero, Bless.class, 12f );
		}
	}

	//치즈볼
	public static class CheeseBalls extends Dish {
		public CheeseBalls(){ super( ItemSpriteSheet.CHEESE_BALLS, 140f, 14, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.07f );
		}
	}

	//코울슬로
	public static class Coleslaw extends Dish {
		public Coleslaw(){ super( ItemSpriteSheet.COLESLAW, 50f, 7, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Ooze.class );
			Buff.detach( hero, Weakness.class );
			ModernEffects.heal( hero, 0.05f );
		}
	}

	// ── 과일가게

	//키위
	public static class Kiwi extends Dish {
		public Kiwi(){ super( ItemSpriteSheet.KIWI, 70f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Weakness.class );
			Buff.affect( hero, Healing.class ).setHeal( Math.max( 1, Math.round( hero.HT * 0.10f ) ), 0, 1 );
		}
	}

	//파인애플
	public static class Pineapple extends Dish {
		public Pineapple(){ super( ItemSpriteSheet.PINEAPPLE, 150f, 16, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
			Barkskin.conditionallyAppend( hero, 8 + hero.lvl/5, 1 );
		}
	}

	//망고
	public static class Mango extends Dish {
		public Mango(){ super( ItemSpriteSheet.MANGO, 100f, 16, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
			Buff.affect( hero, Light.class, 60f );
		}
	}

	//블루베리
	public static class Blueberries extends Dish {
		public Blueberries(){ super( ItemSpriteSheet.BLUEBERRIES, 50f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Blindness.class );
			Buff.affect( hero, MindVision.class, 8f );
		}
	}

	//체리
	public static class Cherries extends Dish {
		public Cherries(){ super( ItemSpriteSheet.CHERRIES, 50f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.prolong( hero, Bless.class, 10f );
		}
	}

	// ── 사탕가게

	//과일 탕후루
	public static class Tanghulu extends Dish {
		public Tanghulu(){ super( ItemSpriteSheet.TANGHULU, 70f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
			Buff.affect( hero, Haste.class, 3f );
		}
	}

	//마시멜로
	public static class Marshmallows extends Dish {
		public Marshmallows(){ super( ItemSpriteSheet.MARSHMALLOWS, 50f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.prolong( hero, Levitation.class, 4f );
		}
	}

	//젤리빈
	public static class JellyBeans extends Dish {
		public JellyBeans(){ super( ItemSpriteSheet.JELLY_BEANS, 40f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			int r = Random.Int( 4 );
			if (r == 0)      Buff.affect( hero, Haste.class, 5f );
			else if (r == 1) Buff.prolong( hero, Bless.class, 8f );
			else if (r == 2) Buff.prolong( hero, Recharging.class, 5f );
			else             ModernEffects.shield( hero, 0.08f );
			GLog.p( Messages.get( this, "taste_" + r ) );
		}
	}

	//캐러멜
	public static class Caramels extends Dish {
		public Caramels(){ super( ItemSpriteSheet.CARAMELS, 60f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, ArtifactRecharge.class ).set( 6f );
		}
	}

	//초콜릿 트러플
	public static class Truffles extends Dish {
		public Truffles(){ super( ItemSpriteSheet.TRUFFLES, 80f, 17, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
			Buff.prolong( hero, Adrenaline.class, 3f );
		}
	}

	// ── 패스트푸드점

	//새우버거
	public static class ShrimpBurger extends Dish {
		public ShrimpBurger(){ super( ItemSpriteSheet.SHRIMP_BURGER, 260f, 21, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
			ModernEffects.shield( hero, 0.08f );
		}
	}

	//치킨버거
	public static class ChickenBurger extends Dish {
		public ChickenBurger(){ super( ItemSpriteSheet.CHICKEN_BURGER, 300f, 24, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.14f );
		}
	}

	//치즈스틱
	public static class CheeseSticks extends Dish {
		public CheeseSticks(){ super( ItemSpriteSheet.CHEESE_STICKS, 130f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
		}
	}

	//애플파이
	public static class ApplePie extends Dish {
		public ApplePie(){ super( ItemSpriteSheet.APPLE_PIE, 170f, 13, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			ModernEffects.heal( hero, 0.08f );
		}
	}

	//소프트콘
	public static class SoftCone extends Dish {
		public SoftCone(){ super( ItemSpriteSheet.SOFT_CONE, 70f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			ModernEffects.heal( hero, 0.06f );
		}
	}

	// ── 밀키트 가게

	//밀푀유나베 밀키트
	public static class NabeKit extends Dish {
		public NabeKit(){ super( ItemSpriteSheet.NABE_KIT, 430f, 42, 3 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			ModernEffects.heal( hero, 0.25f );
			Buff.affect( hero, WellFed.class ).setTurns( 40 );
		}
	}

	//비빔밥 밀키트
	public static class BibimbapKit extends Dish {
		public BibimbapKit(){ super( ItemSpriteSheet.BIBIMBAP_KIT, 420f, 40, 3 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.15f );
			Buff.prolong( hero, Bless.class, 25f );
		}
	}

	//순두부찌개 밀키트
	public static class SundubuKit extends Dish {
		public SundubuKit(){ super( ItemSpriteSheet.SUNDUBU_KIT, 380f, 38, 3 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Buff.affect( hero, Healing.class ).setHeal( Math.max( 1, Math.round( hero.HT * 0.40f ) ), 0, 1 );
		}
	}

	//해물파전 밀키트
	public static class PajeonKit extends Dish {
		public PajeonKit(){ super( ItemSpriteSheet.PAJEON_KIT, 400f, 40, 3 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
			Barkskin.conditionallyAppend( hero, 14 + hero.lvl/5, 1 );
			Buff.affect( hero, WellFed.class ).setTurns( 30 );
		}
	}

	//갈비찜 밀키트
	public static class GalbiKit extends Dish {
		public GalbiKit(){ super( ItemSpriteSheet.GALBI_KIT, 480f, 48, 3 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.20f );
			Buff.prolong( hero, Adrenaline.class, 8f );
		}
	}

	// ── 편의점 상품 (12-28 더함)

	//참치마요 삼각김밥
	public static class TunaTriangle extends Dish {
		public TunaTriangle(){ super( FoodSheet.TUNA_TRIANGLE, 160f, 12, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.05f );
		}
	}

	//비빔 삼각김밥
	public static class BibimTriangle extends Dish {
		public BibimTriangle(){ super( FoodSheet.BIBIM_TRIANGLE, 160f, 12, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, FireImbue.class ).set( 5f );
		}
	}

	//돈가스 도시락
	public static class CutletBox extends Dish {
		public CutletBox(){ super( FoodSheet.CUTLET_BOX, 340f, 30, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
			Buff.affect( hero, WellFed.class ).setTurns( 20 );
		}
	}

	//제육 컵밥
	public static class PorkCupRice extends Dish {
		public PorkCupRice(){ super( FoodSheet.PORK_CUP_RICE, 280f, 21, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 3 + hero.lvl/6, 5 );
		}
	}

	//통조림 햄
	public static class CannedHam extends Dish {
		public CannedHam(){ super( FoodSheet.CANNED_HAM, 200f, 18, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.10f );
		}
	}

	//짜장 컵라면
	public static class JjajangCup extends Dish {
		public JjajangCup(){ super( FoodSheet.JJAJANG_CUP, 240f, 17, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
			Buff.affect( hero, WellFed.class ).setTurns( 10 );
		}
	}

	//컵우동
	public static class UdonCup extends Dish {
		public UdonCup(){ super( FoodSheet.UDON_CUP, 230f, 17, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			ModernEffects.heal( hero, 0.08f );
		}
	}

	//매운 볶음면
	public static class FireNoodles extends Dish {
		public FireNoodles(){ super( FoodSheet.FIRE_NOODLES, 250f, 20, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, FireImbue.class ).set( 10f );
			Buff.affect( hero, Haste.class, 3f );
		}
	}

	//컵쌀국수
	public static class RiceNoodleCup extends Dish {
		public RiceNoodleCup(){ super( FoodSheet.RICE_NOODLE_CUP, 210f, 16, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Poison.class );
			Buff.detach( hero, Vertigo.class );
		}
	}

	//컵떡볶이
	public static class CupTteokbokki extends Dish {
		public CupTteokbokki(){ super( FoodSheet.CUP_TTEOKBOKKI, 190f, 15, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Buff.affect( hero, PhysicalEmpower.class ).set( 3 + hero.lvl/6, 4 );
		}
	}

	//닭다리 튀김
	public static class FriedDrumstick extends Dish {
		public FriedDrumstick(){ super( FoodSheet.FRIED_DRUMSTICK, 210f, 17, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.10f );
		}
	}

	//소시지 꼬치
	public static class GrilledSausage extends Dish {
		public GrilledSausage(){ super( FoodSheet.GRILLED_SAUSAGE, 150f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 2 + hero.lvl/6, 5 );
		}
	}

	//치즈 핫도그
	public static class CheeseCorndog extends Dish {
		public CheeseCorndog(){ super( FoodSheet.CHEESE_CORNDOG, 200f, 16, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.07f );
			Buff.affect( hero, WellFed.class ).setTurns( 10 );
		}
	}

	//훈제 닭가슴살
	public static class SmokedChicken extends Dish {
		public SmokedChicken(){ super( FoodSheet.SMOKED_CHICKEN, 170f, 19, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 4 + hero.lvl/6, 6 );
		}
	}

	//고기 호빵
	public static class MeatBun extends Dish {
		public MeatBun(){ super( FoodSheet.MEAT_BUN, 170f, 13, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			ModernEffects.shield( hero, 0.06f );
		}
	}

	//컵어묵
	public static class FishcakeCup extends Dish {
		public FishcakeCup(){ super( FoodSheet.FISHCAKE_CUP, 140f, 13, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Buff.detach( hero, Slow.class );
			ModernEffects.heal( hero, 0.04f );
		}
	}

	//햄치즈 샌드위치
	public static class HamSandwich extends Dish {
		public HamSandwich(){ super( FoodSheet.HAM_SANDWICH, 190f, 15, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
		}
	}

	//편의점 햄버거
	public static class StoreBurger extends Dish {
		public StoreBurger(){ super( FoodSheet.STORE_BURGER, 230f, 16, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, WellFed.class ).setTurns( 15 );
		}
	}

	//단팥빵
	public static class RedBeanBread extends Dish {
		public RedBeanBread(){ super( FoodSheet.RED_BEAN_BREAD, 170f, 11, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
		}
	}

	//크림빵
	public static class CreamBread extends Dish {
		public CreamBread(){ super( FoodSheet.CREAM_BREAD, 170f, 12, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.06f );
		}
	}

	//소보로빵
	public static class SoboroBread extends Dish {
		public SoboroBread(){ super( FoodSheet.SOBORO_BREAD, 180f, 12, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Barkskin.conditionallyAppend( hero, 6 + hero.lvl/5, 1 );
		}
	}

	//피자빵
	public static class PizzaBread extends Dish {
		public PizzaBread(){ super( FoodSheet.PIZZA_BREAD, 200f, 14, 0 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.05f );
			Buff.prolong( hero, Adrenaline.class, 3f );
		}
	}

	//카스텔라
	public static class Castella extends Dish {
		public Castella(){ super( FoodSheet.CASTELLA, 150f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.08f );
		}
	}

	//새우 과자
	public static class ShrimpChips extends Dish {
		public ShrimpChips(){ super( FoodSheet.SHRIMP_CHIPS, 80f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.04f );
		}
	}

	//고깔 과자
	public static class ConeChips extends Dish {
		public ConeChips(){ super( FoodSheet.CONE_CHIPS, 80f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 2 + hero.lvl/6, 3 );
		}
	}

	//꽈배기 과자
	public static class TwistChips extends Dish {
		public TwistChips(){ super( FoodSheet.TWIST_CHIPS, 80f, 10, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Weakness.class );
		}
	}

	//초코 막대 과자
	public static class ChocoSticks extends Dish {
		public ChocoSticks(){ super( FoodSheet.CHOCO_STICKS, 70f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, Haste.class, 4f );
		}
	}

	//초코 파이
	public static class ChocoPie extends Dish {
		public ChocoPie(){ super( FoodSheet.CHOCO_PIE, 120f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.05f );
		}
	}

	//견과류 믹스
	public static class MixedNuts extends Dish {
		public MixedNuts(){ super( FoodSheet.MIXED_NUTS, 110f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Barkskin.conditionallyAppend( hero, 7 + hero.lvl/5, 1 );
		}
	}

	//소고기 육포
	public static class BeefJerky extends Dish {
		public BeefJerky(){ super( FoodSheet.BEEF_JERKY, 130f, 17, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.prolong( hero, Adrenaline.class, 4f );
		}
	}

	//민트 껌
	public static class ChewingGum extends Dish {
		public ChewingGum(){ super( FoodSheet.CHEWING_GUM, 10f, 7, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Charm.class );
			Buff.affect( hero, MindVision.class, 3f );
		}
	}

	//포도 젤리
	public static class GrapeJelly extends Dish {
		public GrapeJelly(){ super( FoodSheet.GRAPE_JELLY, 50f, 9, 1 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.shield( hero, 0.05f );
		}
	}

	//샌드 아이스크림
	public static class IceSandwich extends Dish {
		public IceSandwich(){ super( FoodSheet.ICE_SANDWICH, 90f, 12, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			ModernEffects.shield( hero, 0.07f );
		}
	}

	//견과 아이스콘
	public static class NutCone extends Dish {
		public NutCone(){ super( FoodSheet.NUT_CONE, 110f, 13, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			ModernEffects.heal( hero, 0.07f );
		}
	}

	//튜브 얼음과자
	public static class TubeIce extends Dish {
		public TubeIce(){ super( FoodSheet.TUBE_ICE, 40f, 8, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			Buff.affect( hero, FrostImbue.class, 6f );
		}
	}

	//초코 아이스바
	public static class ChocoIceBar extends Dish {
		public ChocoIceBar(){ super( FoodSheet.CHOCO_ICE_BAR, 80f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			ModernEffects.heal( hero, 0.05f );
			Buff.affect( hero, Haste.class, 3f );
		}
	}

	//컵빙수
	public static class BingsuCup extends Dish {
		public BingsuCup(){ super( FoodSheet.BINGSU_CUP, 100f, 15, 0 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			Buff.affect( hero, Healing.class ).setHeal( Math.max( 1, Math.round( hero.HT * 0.10f ) ), 0, 1 );
		}
	}

	//초콜릿 우유
	public static class ChocoMilk extends Dish {
		public ChocoMilk(){ super( FoodSheet.CHOCO_MILK, 80f, 12, 2 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.06f );
			Buff.affect( hero, Haste.class, 3f );
		}
	}

	//두유
	public static class SoyMilk extends Dish {
		public SoyMilk(){ super( FoodSheet.SOY_MILK, 100f, 11, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Chill.class );
			Barkskin.conditionallyAppend( hero, 5 + hero.lvl/5, 1 );
		}
	}

	//요구르트
	public static class YogurtDrink extends Dish {
		public YogurtDrink(){ super( FoodSheet.YOGURT_DRINK, 40f, 9, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Weakness.class );
			ModernEffects.heal( hero, 0.04f );
		}
	}

	//스트링 치즈
	public static class StringCheese extends Dish {
		public StringCheese(){ super( FoodSheet.STRING_CHEESE, 90f, 11, 1 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.affect( hero, PhysicalEmpower.class ).set( 3 + hero.lvl/6, 3 );
		}
	}

	//비타민 음료
	public static class VitaminDrink extends Dish {
		public VitaminDrink(){ super( FoodSheet.VITAMIN_DRINK, 20f, 13, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Weakness.class );
			Buff.affect( hero, Haste.class, 3f );
		}
	}

	//오렌지 주스
	public static class OrangeJuice extends Dish {
		public OrangeJuice(){ super( FoodSheet.ORANGE_JUICE, 50f, 12, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Burning.class );
			ModernEffects.heal( hero, 0.05f );
			Buff.detach( hero, Weakness.class );
		}
	}

	//밀크티
	public static class MilkTea extends Dish {
		public MilkTea(){ super( FoodSheet.MILK_TEA, 60f, 14, 2 ); }
		@Override
		protected void taste( Hero hero ){
			ModernEffects.heal( hero, 0.05f );
			Buff.prolong( hero, Recharging.class, 5f );
		}
	}

	//숙취 해소제
	public static class HangoverTonic extends Dish {
		public HangoverTonic(){ super( FoodSheet.HANGOVER_TONIC, 20f, 18, 2 ); }
		@Override
		protected void taste( Hero hero ){
			Buff.detach( hero, Vertigo.class );
			Buff.detach( hero, Poison.class );
			Buff.detach( hero, Weakness.class );
		}
	}
}
