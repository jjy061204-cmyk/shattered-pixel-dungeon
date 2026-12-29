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
import com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink;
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
import com.shatteredpixel.shatteredpixeldungeon.items.armor.PrimeMover;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.FortunaCoin;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.exotic.ExoticPotion;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.exotic.ExoticScroll;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HouseOfFortune;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Stormbringer;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.watabou.noosa.audio.Sample;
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
// - 어나더 마스터: 3성 씨앗·룬석 / 4성 장비 또는 고급 물약·주문서 2~3개 / 5성 '마스터의' 변형 장비 / 6성 전설 장비
public class Gacha {

	public static final float RATE_5 = 0.05f;
	public static final float RATE_4 = 0.15f;
	public static final int PITY_4 = 10;
	public static final int PITY_5 = 50;

	//어나더 캐릭터 마스터: 적 한 마리마다 칩 1개 대신 확률이 낮음
	// 6성 0.1% · 5성 0.5% · 4성 14.3% · 3성 85.1%, 5성 천장 160회 (6성은 천장 없음)
	// (전직 '극한의 승부사'는 아래 EDGE_* — 4성이 없음)
	public static final float MASTER_RATE_6 = 0.001f;
	public static final float MASTER_RATE_5 = 0.005f;
	public static final float MASTER_RATE_4 = 0.143f;
	public static final int PITY_5_MASTER = 160;

	//마스터의 전직 '극한의 승부사' (12-25): 4성이 없음. 6성 0.3% · 5성 2.5% · 3성 97.2%, 4성 이상 보장도 없음 (5성 천장은 그대로)
	public static final float EDGE_RATE_6 = 0.003f;
	public static final float EDGE_RATE_5 = 0.025f;
	public static final int EDGE_CHIPS = 20;       //전직할 때 받는 밑천

	public static boolean edge(){
		return master() && Dungeon.hero.subClass == com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass.EDGE_GAMBLER;
	}

	//지금 확률 (특성까지 셈한 값). 뽑기와 창에 쓰는 숫자가 같은 곳에서 나옴
	public static float rate6(){
		if (!master()) return 0f;
		return (edge() ? EDGE_RATE_6 : MASTER_RATE_6) + com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.sixBonus( Dungeon.hero );
	}

	public static float rate5( LuckyChips st ){
		if (edge()) return EDGE_RATE_5 + com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.cliffBonus( Dungeon.hero, st );
		return master() ? MASTER_RATE_5 : RATE_5;
	}

	public static float rate4(){
		return edge() ? 0f : master() ? MASTER_RATE_4 : RATE_4;
	}

	public static float rate3( LuckyChips st ){
		return 1f - rate6() - rate5( st ) - rate4();
	}

	//창에 쓰는 확률 글자: 0.3 / 2.5 / 97.2
	public static String pct( float rate ){
		return Messages.decimalFormat( "#.##", 100 * rate );
	}

	//별의 위광이 세는 장비: 5성 전용 장비와 6성 전설 장비
	public static boolean topStar( Item it ){
		if (it == null) return false;
		for (Class<?> c : LEGENDS) if (c == it.getClass()) return true;
		for (Class<?> c : FIVE_GEAR) if (c == it.getClass()) return true;
		return false;
	}

	//마스터의 변형 장비: 피해·방어 배율, 특수 효과 확률 배율, 빛깔
	public static final float MASTER_MULT = 1.2f;
	public static final float MASTER_LUCK = 1.25f;
	//어나더 마스터의 장비: 마법부여처럼 색만 덧씌우는 반투명한 빛 (맑은 자수정 / 적뢰의 성은 붉은빛)
	public static final ItemSprite.Glowing AMETHYST_GLOW = soft( 0xD9AEFF );
	public static final ItemSprite.Glowing RED_GLOW = soft( 0xFF5466 );

	private static ItemSprite.Glowing soft( int color ){
		ItemSprite.Glowing g = new ItemSprite.Glowing( color, 1.8f );
		g.min = 0.06f;
		g.max = 0.34f;
		return g;
	}
	public static final ItemSprite.Glowing LEGEND_GLOW = new ItemSprite.Glowing( 0xFF6AD8, 1.2f );

	public static float luck( Item it, float chance ){
		if (it == null) return chance;
		float m = (it.masterForged ? MASTER_LUCK * com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.resonance( Dungeon.hero ) : 1f)
				* (1f + BREAK_LUCK * (it.limitBreak - 1));
		return Math.min( 1f, chance * m );
	}

	//피해·방어 배율 (마스터의 변형 +20%, 돌파 단계마다 +5%)
	public static float powerMult( Item it ){
		if (it == null) return 1f;
		float step = BREAK_POWER + (it.masterForged ? com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.breakBonus( Dungeon.hero ) : 0f);
		return (it.masterForged ? MASTER_MULT : 1f) * (1f + step * (it.limitBreak - 1));
	}

	// ───── 마스터의 변형 장비 그림 ─────
	//items.png 47~48줄의 차례: 테마마다 4성 셋 → 5성 (tools/art-src/another/master_items.py 와 같음)
	public static Class<?>[] masterOrder(){
		ArrayList<Class<?>> list = new ArrayList<>();
		for (Theme t : Theme.values()){
			for (Class<?> c : t.four) list.add( c );
			for (Class<?> c : t.five) list.add( c );
		}
		return list.toArray( new Class<?>[0] );
	}
	private static java.util.HashMap<Class<?>, Integer> masterImages;

	//뽑기 창·정보 창에 보여 줄 장비: 마스터라면 마스터판(전용 그림·이름)
	public static Item showGear( Class<?> cls ){
		Item it = (Item) com.watabou.utils.Reflection.newInstance( cls );
		if (it != null && master() && masterImage( cls ) >= 0) it.masterForged = true;
		//마스터의 외골격: 늘어난 충전 칸이 이어 하기 뒤가 아니라 바로 적용되게
		if (it instanceof com.shatteredpixel.shatteredpixeldungeon.items.artifacts.ClockworkExoskeleton) it.level( it.trueLevel() );
		return it;
	}

	public static int masterImage( Class<?> cls ){
		if (masterImages == null){
			masterImages = new java.util.HashMap<>();
			Class<?>[] order = masterOrder();
			for (int i = 0; i < order.length; i++) masterImages.put( order[i], ItemSpriteSheet.MASTER_GEAR + i );
		}
		Integer i = masterImages.get( cls );
		return i == null ? -1 : i;
	}

	// ───── 돌파: 같은 뽑기 장비를 합쳐 최대 5단계 ─────
	public static final String AC_BREAK = "BREAKTHROUGH";
	public static final int MAX_BREAK = 5;
	public static final float BREAK_POWER = 0.05f;   //단계마다 피해·방어 +5%
	public static final float BREAK_LUCK = 0.10f;    //단계마다 특수 효과 확률 +10%

	//돌파할 수 있는 장비: 4성 특수·5성 전용·6성 전설 (투척 무기는 개수로 쌓이므로 뺌)
	public static boolean breakable( Item it ){
		if (it == null || it instanceof MissileWeapon) return false;
		Class<?> c = it.getClass();
		for (Class<?> k : FOUR_GEAR) if (k == c) return true;
		for (Class<?> k : FIVE_GEAR) if (k == c) return true;
		for (Class<?> k : LEGENDS) if (k == c) return true;
		return false;
	}

	private static boolean partner( Hero hero, Item it, Item other ){
		return other != it && other.getClass() == it.getClass() && other.masterForged == it.masterForged
				&& !other.isEquipped( hero ) && it.limitBreak + other.limitBreak <= MAX_BREAK;
	}

	public static boolean canBreak( Hero hero, Item it ){
		if (hero == null || !breakable( it ) || it.limitBreak >= MAX_BREAK) return false;
		for (Item other : hero.belongings) if (partner( hero, it, other )) return true;
		return false;
	}

	public static void selectBreak( final Hero hero, final Item it ){
		GameScene.selectItem( new WndBag.ItemSelector() {
			@Override
			public String textPrompt() {
				return Messages.get( Gacha.class, "break_prompt", it.name() );
			}
			@Override
			public boolean itemSelectable( Item item ) {
				return partner( hero, it, item );
			}
			@Override
			public void onSelect( Item item ) {
				if (item != null && partner( hero, it, item )) doBreak( hero, it, item );
			}
		} );
	}

	public static void doBreak( Hero hero, Item it, Item other ){
		it.limitBreak = Math.min( MAX_BREAK, it.limitBreak + other.limitBreak );
		//강화 수치는 더 높은 쪽을 따름
		com.shatteredpixel.shatteredpixeldungeon.items.Bookmark.rescue( other );   //녹아 없어지는 쪽의 책갈피는 돌아옴
		if (other.level() > it.level() - com.shatteredpixel.shatteredpixeldungeon.items.Bookmark.bonus( it )) it.level( other.level() );
		other.detachAll( hero.belongings.backpack );
		hero.sprite.operate( hero.pos );
		hero.sprite.emitter().burst( Speck.factory( Speck.STAR ), 14 );
		hero.sprite.showStatus( starColor( 5 ), Messages.get( Gacha.class, "break_status", it.limitBreak ) );
		Sample.INSTANCE.play( Assets.Sounds.EVOKE );
		GLog.p( Messages.get( Gacha.class, "break_done", it.name(), it.limitBreak ) );
		hero.spend( 1f );
		hero.busy();
		it.updateQuickslot();
	}

	//설명 끝에 붙는 돌파 안내
	public static String breakNote( Item it ){
		if (!breakable( it )) return "";
		int n = it.limitBreak;
		//12-14: 수치 없이 짧게 (단계와 합칠 수 있다는 것만)
		return "\n\n" + Messages.get( Gacha.class, n >= MAX_BREAK ? "break_note_max" : "break_note", n, MAX_BREAK );
	}

	//마스터의 장비: 원래 금빛 대신 반투명한 자수정빛(적뢰의 성은 붉은빛)
	public static ItemSprite.Glowing glow( Item it, ItemSprite.Glowing normal ){
		return it != null && it.masterForged ? masterGlow( it ) : normal;
	}

	public static ItemSprite.Glowing masterGlow( Item it ){
		return themeOf( it.getClass() ) == Theme.STORM ? RED_GLOW : AMETHYST_GLOW;
	}

	public static Theme themeOf( Class<?> cls ){
		for (Theme t : Theme.values()){
			for (Class<?> c : t.four) if (c == cls) return t;
			for (Class<?> c : t.five) if (c == cls) return t;
		}
		return null;
	}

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
						ClockworkExoskeleton.class, FurnaceAxe.class, PressureLance.class } ),
		//낡은 도서관 (마스터: 이차원 도서관)
		LIBRARY( new Class<?>[]{ com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.QuillDagger.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.TomeMace.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.LibrarianRobe.class },
				new Class<?>[]{ com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ForbiddenGrimoire.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.CandleStaff.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.BookmarkRapier.class,
						com.shatteredpixel.shatteredpixeldungeon.items.armor.ArchivePlate.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.RuneBookmark.class } ),
		//외계 기술 (마스터: 외계 함선)
		ALIEN(  new Class<?>[]{ com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PlasmaCutter.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.GravityDisc.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.EnergySuit.class },
				new Class<?>[]{ com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PhotonBlade.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GravityHammer.class, com.shatteredpixel.shatteredpixeldungeon.items.armor.NanoArmor.class,
						com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.QuantumSpear.class, com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.PlasmaGrenade.class } );

		public final Class<?>[] four;
		public final Class<?>[] five;

		Theme( Class<?>[] four, Class<?>[] five ){
			this.four = four;
			this.five = five;
		}

		public String title(){
			//어나더 마스터: 엔드리스 카지노 · 적뢰의 성 · 고대 기술 공방
			return Messages.get( Gacha.class, (master() ? "mtheme_" : "theme_") + name().toLowerCase() );
		}
	}

	//배너 (순서는 저장에 쓰이므로 바꾸지 않음. 화면에 보이는 순서는 DISPLAY)
	// 예전 황금 룰렛·VIP 라운지 자리를 폭풍의 성·스팀펑크 공방이 이어받음
	public enum Banner {
		CASINO  ( Theme.CASINO, 0, 5 ),   //로열 카지노: 카지노 테마, 층마다 픽업 (마스터: 엔드리스 카지노)
		AUCTION ( null ),           //4 골동품 경매: 강화 유물 (유물은 여기서만)
		TABLE   ( null ),           //5 행운의 테이블: 모든 테마 통상 뽑기
		STORM   ( Theme.STORM, 3, 6 ),     //폭풍의 성: 다크 판타지 테마 (마스터: 적뢰의 성)
		STEAM   ( Theme.STEAM, 4, 7 ),     //스팀펑크 공방 (마스터: 고대 기술 공방)
		LIBRARY ( Theme.LIBRARY, 8, 10 ),  //낡은 도서관 (마스터: 이차원 도서관)
		ALIEN   ( Theme.ALIEN, 9, 11 );    //외계 기술 (마스터: 외계 함선)

		//테마 배너의 테마 (유물·통상 배너는 없음)
		public final Theme theme;
		//배너 그림·이름표 칸 (GachaArt): 기본 / 어나더 마스터
		private final int artIdx, masterArtIdx;

		Banner( Theme theme ){
			this( theme, -1, -1 );
		}

		Banner( Theme theme, int artIdx, int masterArtIdx ){
			this.theme = theme;
			this.artIdx = artIdx < 0 ? ordinal() : artIdx;
			this.masterArtIdx = masterArtIdx < 0 ? this.artIdx : masterArtIdx;
		}

		public String title(){
			//어나더 마스터의 테마 배너는 이름이 다름
			if (theme != null && master()) return Messages.get( Gacha.class, "mbanner_" + name().toLowerCase() );
			return Messages.get( Gacha.class, "banner_" + name().toLowerCase() );
		}

		//배너 그림·이름표 칸 (어나더 마스터의 테마 배너는 전용 그림)
		public int art(){
			return master() ? masterArtIdx : artIdx;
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

	//테마 배너 칸 수: 뽑기 창에는 테마 배너 셋 + 골동품 경매 + 행운의 테이블 (테마 배너 셋은 보스를 쓰러뜨릴 때마다 무작위로 바뀜)
	public static final int THEME_SLOTS = 3;

	public static ArrayList<Banner> themeBanners(){
		ArrayList<Banner> list = new ArrayList<>();
		for (Banner b : Banner.values()) if (b.theme != null) list.add( b );
		return list;
	}

	//모든 테마의 5성 전용 장비·4성 특수 장비 (도감·통상 뽑기에 씀)
	//어나더 마스터 전용 4성 (모든 배너 공용): 투척 무기 셋 + 마법 막대 하나
	public static final Class<?>[] MASTER_FOUR = {
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.GildedShuriken.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MirrorKnife.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.RiftJavelin.class,
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFortune.class };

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
			EnergyDrink.class, IcedAmericano.class, CanCoffee.class };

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
			if (cat.probs[i] > 0) list.add( (Class<? extends Artifact>) Generator.artifactClass( i ) );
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
			if (cat.probs[i] > 0) return (Class<? extends Artifact>) Generator.artifactClass( i );
		}
		return null;
	}

	public static int pity5Cap(){
		return LuckyChips.pity5Cap( Dungeon.hero );
	}

	//한 번 뽑기 (천장·반반 상태는 칩 버프에 남음)
	public static Result roll( LuckyChips st, Banner b ){
		int stars;
		boolean edge = edge();
		float r6 = rate6(), r5 = rate5( st ), r4 = rate4();
		float r = Random.Float();
		if (r < r6) {
			stars = 6;
		} else if (st.pity5 + 1 >= pity5Cap()) {
			stars = 5;
		} else {
			if (r < r6 + r5)                                         stars = 5;
			else if (!edge && (r < r6 + r5 + r4 || st.pity4 + 1 >= PITY_4)) stars = 4;
			else                                                     stars = 3;
		}

		Result res = new Result();
		res.stars = stars;
		res.banner = b;
		st.threes = stars == 3 ? st.threes + 1 : 0;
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
			//극한의 승부사 티끌 모아 태산: 3성이 하나 더
			if (edge && Random.Float() < com.shatteredpixel.shatteredpixeldungeon.actors.hero.MasterTalents.grainChance( Dungeon.hero )){
				res.item.quantity( res.item.quantity() + 1 );
			}
		}
		return res;
	}

	//6성 (마스터 전용): 전설 장비
	// 로열 카지노 = 하우스 오브 포춘 / 폭풍의 성 = 스톰브링어 / 스팀펑크 공방 = 증기 거신 갑주 '프라임 무버'
	// 낡은 도서관 = 아카식 레코드 / 외계 기술 = 기함 역장 갑주 '이벤트 호라이즌'
	// 골동품 경매 = 포르투나의 금화(전설 유물, +10) / 행운의 테이블 = 전설 장비 가운데 하나
	// 무기·갑옷은 +3으로 나옴
	public static final int LEGEND_LVL = 3;
	public static final Class<?>[] LEGENDS = { HouseOfFortune.class, Stormbringer.class, PrimeMover.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AkashicRecord.class,
			com.shatteredpixel.shatteredpixeldungeon.items.armor.EventHorizon.class, FortunaCoin.class };

	public static Class<?> legendOf( Banner b ){
		switch (b){
			case CASINO:  return HouseOfFortune.class;
			case STORM:   return Stormbringer.class;
			case STEAM:   return PrimeMover.class;
			case LIBRARY: return com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AkashicRecord.class;
			case ALIEN:   return com.shatteredpixel.shatteredpixeldungeon.items.armor.EventHorizon.class;
			case AUCTION: return FortunaCoin.class;
			default:      return null;
		}
	}

	private static Item sixStar( Banner b ){
		Class<?> cls = legendOf( b );
		if (cls == null) cls = Random.element( LEGENDS );
		return legend( cls );
	}

	public static Item legend( Class<?> cls ){
		Item it = make( cls );
		if (it instanceof Artifact){
			((Artifact) it).transferUpgrade( 10 );
		} else {
			it.level( LEGEND_LVL );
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
		//마스터: 4성 장비 40% · 고급 물약·주문서 2~3개 40% · 귀한 씨앗·룬석 20% (12-20 밤: 3성에서 올라옴)
		if (master()){
			int r = Random.Int( 5 );
			if (r < 2) return exotic();
			if (r == 2) return rareSupply();
		}
		if (Random.Int( 2 ) == 0){
			Class<?>[] pool = b.theme != null ? b.theme.four : FOUR_GEAR;
			//마스터: 테마 특수 장비와 마스터 전용 4성(투척 무기·마법 막대)이 섞임
			if (master()){
				ArrayList<Class<?>> all = new ArrayList<>();
				for (Class<?> c : pool) all.add( c );
				for (Class<?> c : MASTER_FOUR) all.add( c );
				Class<?> pick = Random.element( all );
				for (Class<?> c : MASTER_FOUR) if (c == pick) return masterFour( pick );
				return special4( pick );
			}
			return special4( pool[ Random.Int( pool.length ) ] );
		}
		return regular4();
	}

	//고급 물약 또는 고급 주문서 한 종류 2~3개 (힘·강화의 고급형은 나오지 않음)
	public static Item exotic(){
		Item it;
		if (Random.Int( 2 ) == 0){
			Item p = Generator.randomUsingDefaults( Generator.Category.POTION );
			Class<?> exo = ExoticPotion.regToExo.get( p.getClass() );
			it = exo != null ? make( exo ) : p;
		} else {
			Item sc = Generator.randomUsingDefaults( Generator.Category.SCROLL );
			Class<?> exo = ExoticScroll.regToExo.get( sc.getClass() );
			it = exo != null ? make( exo ) : sc;
		}
		it.quantity( 2 + Random.Int( 2 ) );
		return it;
	}

	//마스터 4성의 귀한 씨앗·룬석: 태양초 씨앗·별꽃 씨앗(2개) 또는 마법 부여의 돌·청명의 돌(1개)
	private static final Class<?>[] RARE_SUPPLY = {
			com.shatteredpixel.shatteredpixeldungeon.plants.Sungrass.Seed.class,
			com.shatteredpixel.shatteredpixeldungeon.plants.Starflower.Seed.class,
			com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfEnchantment.class,
			com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfClairvoyance.class };

	public static Item rareSupply(){
		Item it = make( Random.element( RARE_SUPPLY ) );
		if (it instanceof com.shatteredpixel.shatteredpixeldungeon.plants.Plant.Seed) it.quantity( 2 );
		return it;
	}

	//마스터 3성에서 빠지는 것: 4성으로 올라간 넷 + 증강의 돌(아예 나오지 않음)
	private static boolean masterThreeBanned( Item it ){
		for (Class<?> c : RARE_SUPPLY) if (c == it.getClass()) return true;
		return it instanceof com.shatteredpixel.shatteredpixeldungeon.items.stones.StoneOfAugmentation;
	}

	private static Item threeStar( Banner b ){
		//마스터: 씨앗 또는 룬석 (귀한 넷은 4성으로, 증강의 돌은 빠짐)
		if (master()){
			Item it = null;
			for (int i = 0; i < 40; i++){
				it = Generator.randomUsingDefaults( Random.Int( 2 ) == 0 ? Generator.Category.SEED : Generator.Category.STONE );
				if (!masterThreeBanned( it )) break;
				it = null;
			}
			return it != null ? it : new com.shatteredpixel.shatteredpixeldungeon.plants.Fadeleaf.Seed();
		}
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
		//마스터: '마스터의' 변형 장비 (피해·방어 +20%, 특수 효과 확률 1.25배)
		it.masterForged = master();
		if (it instanceof Artifact){
			//테마 고유 유물(태엽식 강화 외골격): 표시 강화 +3~4
			((Artifact) it).transferUpgrade( 3 + Random.Int( 2 ) );
			return clean( it );
		}
		it.level( 1 + Random.Int( 2 ) );
		return clean( it );
	}

	//마스터 전용 4성: 그대로(+0) 감정해서, 막대는 가득 충전
	public static Item masterFour( Class<?> cls ){
		Item it = clean( make( cls ) );
		if (it instanceof Wand) ((Wand) it).curCharges = ((Wand) it).maxCharges;
		return it;
	}

	public static Item special4( Class<?> cls ){
		Item it = make( cls );
		//마스터: 4성 특수 장비도 마스터의 변형
		it.masterForged = master();
		return clean( it );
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
		//마스터는 한 단계 더 (+6~7)
		a.transferUpgrade( RELIC_MIN + Random.Int( 2 ) + (master() ? 1 : 0) );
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
