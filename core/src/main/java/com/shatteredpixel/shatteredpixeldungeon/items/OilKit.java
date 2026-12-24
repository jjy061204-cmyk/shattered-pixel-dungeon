/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기름 추출 세트 — 자객이 전직할 때 받는 전용 아이템. 짜낸 기름 두 가지가 이 안에 담김 (가방 칸을 쓰지 않음)
 *  - 짐승 기름: 고기·버터에서 짜냄, 쓰러뜨린 짐승(isBeast)에게서도 가끔 / 식물 기름: 씨앗·열매에서 짜냄 / 상인도 팖(OilFlask)
 */
package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.QuickSlot;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroSubClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Bat;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Crab;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DragonNestMobs;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Piranha;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Rat;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Snake;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Spinner;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.quest.vault.VaultRat;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Berry;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Blandfruit;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Butter;
import com.shatteredpixel.shatteredpixeldungeon.items.food.ChargrilledMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.FrozenCarpaccio;
import com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.PhantomMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StewedMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Plant;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOilKit;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import java.util.ArrayList;

public class OilKit extends Item {

	public static final String AC_COAT = "COAT", AC_PRESS = "PRESS";
	public static final int MAX = 12, WELCOME = 3;
	public static final float KILL_CHANCE = 0.25f, MEAT_CHANCE = 0.2f, SEED_LUCK = 2f;

	public int animal = 0, plant = 0;
	//창에서 마지막으로 고른 것
	public boolean usePlant = false;
	public BladeOil.Kind chosen = BladeOil.Kind.PLAIN;

	{
		image = ItemSpriteSheet.OIL_KIT;
		defaultAction = AC_COAT;
		unique = true;
		bones = false;
	}

	public static boolean isCutthroat( Char ch ){
		return ch instanceof Hero && ((Hero) ch).subClass == HeroSubClass.CUTTHROAT;
	}

	//전직하는 순간: 세트와 기름 세 번 분량씩, 씨앗 둘. 빈 퀵슬롯이 있으면 바로 놓음
	public static void grant( Hero hero ){
		if (hero.belongings.getItem( OilKit.class ) != null) return;
		OilKit kit = new OilKit();
		kit.animal = kit.plant = WELCOME;
		kit.identify();
		if (kit.collect( hero.belongings.backpack )){
			for (int i = 0; i < QuickSlot.SIZE; i++){
				if (Dungeon.quickslot.getItem( i ) == null){
					Dungeon.quickslot.setSlot( i, kit );
					break;
				}
			}
		} else {
			Dungeon.level.drop( kit, hero.pos ).sprite.drop();
		}
		for (int i = 0; i < 2; i++){
			Item seed = Generator.randomUsingDefaults( Generator.Category.SEED );
			if (!seed.collect( hero.belongings.backpack )) Dungeon.level.drop( seed, hero.pos ).sprite.drop();
		}
		updateQuickslot();
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		//버리면 다시 얻을 수 없으므로 버리기·던지기는 뺌
		actions.remove( AC_DROP );
		actions.remove( AC_THROW );
		actions.add( AC_COAT );
		actions.add( AC_PRESS );
		return actions;
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (!action.equals( AC_COAT ) && !action.equals( AC_PRESS )) return;
		if (!isCutthroat( hero )){
			GLog.i( Messages.get( this, "not_cutthroat" ) );
			return;
		}
		if (action.equals( AC_COAT )) GameScene.show( new WndOilKit( this ) );
		else choosePress();
	}

	// ── 짜내기 ──

	public int amount( boolean ofPlant ){ return ofPlant ? plant : animal; }

	private static int animalYield( Item i ){
		if (i instanceof Butter) return 4;
		if (i instanceof MysteryMeat || i instanceof FrozenCarpaccio || i instanceof PhantomMeat) return 3;
		return i instanceof ChargrilledMeat || i instanceof StewedMeat ? 2 : 0;
	}

	private static int plantYield( Item i ){
		if (i instanceof Blandfruit) return ((Blandfruit) i).potionAttrib == null ? 3 : 0;
		return i instanceof Plant.Seed ? 2 : i instanceof Berry ? 1 : 0;
	}

	public void choosePress(){
		GameScene.selectItem( new WndBag.ItemSelector() {
			@Override
			public String textPrompt() {
				return Messages.get( OilKit.class, "press_prompt" );
			}
			@Override
			public boolean itemSelectable( Item item ) {
				return animalYield( item ) > 0 || plantYield( item ) > 0;
			}
			@Override
			public void onSelect( Item item ) {
				if (item != null) press( Dungeon.hero, item );
			}
		} );
	}

	private void press( Hero hero, Item item ){
		boolean ofPlant = plantYield( item ) > 0;
		int gain = Math.min( MAX - amount( ofPlant ), ofPlant ? plantYield( item ) : animalYield( item ) );
		if (gain <= 0){
			GLog.w( Messages.get( this, ofPlant ? "full_plant" : "full_animal", MAX ) );
			return;
		}
		Catalog.countUse( item.getClass() );
		item.detach( hero.belongings.backpack );
		if (ofPlant) plant += gain;
		else animal += gain;
		usePlant = ofPlant;
		GLog.p( Messages.get( this, ofPlant ? "pressed_plant" : "pressed_animal", item.name(), gain ) );
		work( hero, ofPlant ? 0xE0A028 : 0xF0E0B0 );
	}

	private void work( Hero hero, int color ){
		updateQuickslot();
		Sample.INSTANCE.play( Assets.Sounds.DRINK, 0.6f, 0.8f );
		if (hero.sprite != null){
			Splash.at( hero.sprite.center(), color, 8 );
			hero.sprite.operate( hero.pos );
		}
		hero.busy();
		hero.spend( 1f );
	}

	//쓰러뜨린 짐승에게서 기름을 거두고, 고기도 더 잘 나옴 (원래 떨어뜨리는 것과 따로)
	public static void onKill( Mob mob ){
		if (!isCutthroat( Dungeon.hero ) || !isBeast( mob )) return;
		//고기는 다른 전리품처럼 자기보다 훨씬 약한 적에게서는 나오지 않음
		if (Dungeon.hero.lvl <= mob.maxLvl + 2 && Random.Float() < MEAT_CHANCE){
			Dungeon.level.drop( new MysteryMeat(), mob.pos ).sprite.drop();
		}
		OilKit kit = Dungeon.hero.belongings.getItem( OilKit.class );
		if (kit == null || kit.animal >= MAX || Random.Float() >= KILL_CHANCE) return;
		kit.animal++;
		updateQuickslot();
		if (Dungeon.hero.sprite != null) Dungeon.hero.sprite.showStatus( 0xF0E0B0, Messages.get( OilKit.class, "gained" ) );
	}

	//짐승: 쥐·뱀·게·박쥐·거미·피라냐와 그 변종, 고룡의 둥지의 와이번과 새끼 비룡
	//(도둑·간수·놀·구울·수도승 같은 인간형, 악마, 언데드, 기계, 정령, 점액은 아님)
	public static boolean isBeast( Mob mob ){
		if (mob instanceof VaultRat) return false;
		return mob instanceof Rat || mob instanceof Snake || mob instanceof Crab || mob instanceof Bat
				|| mob instanceof Spinner || mob instanceof Piranha
				|| mob instanceof DragonNestMobs.Wyvern || mob instanceof DragonNestMobs.Whelp;
	}

	// ── 바르기 (WndOilKit) ──

	//지금 고른 대로 바를 수 없는 까닭 (null이면 바를 수 있음)
	public String cannot( Hero hero ){
		if (BladeOil.weapon( hero ) == null) return Messages.get( this, "no_weapon" );
		if (chosen != BladeOil.Kind.GOO && amount( usePlant ) < 1) return Messages.get( this, usePlant ? "no_plant" : "no_animal" );
		if (chosen.source != null && hero.belongings.getItem( chosen.source ) == null) return Messages.get( this, "no_source" );
		return null;
	}

	public void coat( Hero hero ){
		if (cannot( hero ) != null) return;
		MeleeWeapon w = BladeOil.weapon( hero );
		if (chosen.source != null){
			Item i = hero.belongings.getItem( chosen.source );
			Catalog.countUse( i.getClass() );
			i.detach( hero.belongings.backpack );
		}
		if (chosen != BladeOil.Kind.GOO){
			if (usePlant) plant--;
			else animal--;
		}
		BladeOil.coat( hero, w, chosen, usePlant );
		GLog.p( Messages.get( this, "coated", w.name(), chosen.title() ) );
		work( hero, chosen.color );
	}

	// ── 보이는 것 ──

	//퀵슬롯 숫자는 남은 기름 (두 가지 합)
	@Override
	public String status() {
		return Integer.toString( animal + plant );
	}

	@Override
	public String desc() {
		return Messages.get( this, "desc" ) + "\n\n" + Messages.get( this, "stock", animal, plant, MAX );
	}

	@Override
	public int value() { return 0; }

	private static final String ANIMAL = "animal", PLANT = "plant", USE_PLANT = "use_plant", CHOSEN = "chosen";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( ANIMAL, animal );
		bundle.put( PLANT, plant );
		bundle.put( USE_PLANT, usePlant );
		bundle.put( CHOSEN, chosen );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		animal = bundle.getInt( ANIMAL );
		plant = bundle.getInt( PLANT );
		usePlant = bundle.getBoolean( USE_PLANT );
		if (bundle.contains( CHOSEN )) chosen = bundle.getEnum( CHOSEN, BladeOil.Kind.class );
	}
}
