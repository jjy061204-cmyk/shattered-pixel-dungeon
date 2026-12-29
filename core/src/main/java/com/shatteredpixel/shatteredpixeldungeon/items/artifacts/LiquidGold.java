/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 유물수집가 전용 유물 '액체 황금' (12-30, 사용자 요청)
 *  쓰는 동안 갑옷에 스며들면 방어력 +1·행동 속도 +10%, 무기에 스며들면 공격력 +1·공격 속도 +12.5%.
 *  다른 유물에 부으면 그 유물이 도금됨 (Artifact.gild — 액체 황금은 도금한 유물 안에 들어 있음).
 *  유물이 없어지는 코드는 Artifact.rescueGold()를 부를 것 (Bookmark.rescue가 함께 부름)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MagicImmune;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Regeneration;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicCooling;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RelicRage;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Belongings;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.CollectorBonus;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.bags.Bag;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractSeal;
import com.shatteredpixel.shatteredpixeldungeon.journal.Catalog;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndOptions;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class LiquidGold extends Artifact {

	public static final String AC_POUR = "POUR", AC_GILD = "GILD";

	public static final int TURNS = 6;                //충전량 1로 스며 있는 턴
	public static final float HASTE = 0.10f, ATTACK_SPEED = 0.125f;
	public static final int COLOR = 0xFFC83C;

	{
		image = ItemSpriteSheet.LIQUID_GOLD;

		levelCap = 10;

		charge = 5;
		chargeCap = 5;

		defaultAction = AC_POUR;

		unique = true;
		bones = false;
	}

	// ───── 영웅에게 하나뿐 ─────

	public static LiquidGold held( Hero hero ){
		if (hero == null) return null;
		for (Item i : hero.belongings){
			if (i instanceof LiquidGold) return (LiquidGold) i;
			if (i instanceof Artifact && ((Artifact) i).gold != null) return ((Artifact) i).gold;
		}
		RelicRage r = hero.buff( RelicRage.class );
		if (r != null && of( r.relic() ) != null) return of( r.relic() );
		for (RelicCooling c : hero.buffs( RelicCooling.class )) if (of( c.relic() ) != null) return of( c.relic() );   //예전 저장
		return null;
	}

	private static LiquidGold of( Artifact a ){
		return a == null ? null : a instanceof LiquidGold ? (LiquidGold) a : a.gold;
	}

	//유물수집가는 하나를 지니고 시작함. 예전에 시작한 판에는 이어 할 때 한 번 건넴 (AnotherMode.onLoad)
	public static LiquidGold grant( Hero hero ){
		if (hero.heroClass != HeroClass.COLLECTOR || Dungeon.LimitedDrops.LIQUID_GOLD.dropped() || held( hero ) != null) return null;
		Dungeon.LimitedDrops.LIQUID_GOLD.drop();
		LiquidGold g = new LiquidGold();
		g.identify( false );
		Catalog.setSeen( LiquidGold.class );
		if (!g.collect( hero.belongings.backpack ) && Dungeon.level != null) Dungeon.level.drop( g, hero.pos );
		return g;
	}

	//가방으로 (가득 찼으면 발밑에)
	public void giveBack( Hero hero ){
		if (hero == null) return;
		if (!collect( hero.belongings.backpack )) Dungeon.level.drop( this, hero.pos ).sprite.drop();
		GLog.i( Messages.get( this, "returned" ) );
	}

	// ───── 스며들기 ─────

	@Override
	public ArrayList<String> actions( Hero hero ){
		ArrayList<String> actions = super.actions( hero );
		if (hero.buff( MagicImmune.class ) != null) return actions;
		if (isEquipped( hero ) && !cursed && (charge > 0 || activeBuff != null)) actions.add( AC_POUR );
		actions.add( AC_GILD );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ){
		if (action.equals( AC_POUR ) && activeBuff != null) return Messages.get( this, "ac_stop" );
		return super.actionName( action, hero );
	}

	@Override
	public void execute( final Hero hero, String action ){
		super.execute( hero, action );

		if (hero.buff( MagicImmune.class ) != null) return;

		if (action.equals( AC_GILD )){
			curUser = hero;
			curItem = this;
			GameScene.selectItem( selector );

		} else if (action.equals( AC_POUR )){
			if (activeBuff != null){
				activeBuff.detach();
				hero.sprite.operate( hero.pos );
				return;
			}
			final boolean ready = isEquipped( hero ) && !cursed && charge > 0;
			GameScene.show( new WndOptions( new ItemSprite( this ), Messages.titleCase( name() ),
					Messages.get( this, !isEquipped( hero ) ? "prompt_equip" : cursed ? "cursed" : charge <= 0 ? "no_charge" : "prompt" ),
					Messages.get( this, "to_armor" ), Messages.get( this, "to_weapon" ), Messages.get( this, "to_relic" ) ){
				@Override
				protected boolean enabled( int index ){
					return index == 2 || ready && (index == 0 ? hero.belongings.armor() != null : hero.belongings.weapon() != null);
				}
				@Override
				protected void onSelect( int index ){
					if (index == 2) LiquidGold.this.execute( hero, AC_GILD );
					else seep( hero, index == 1 );
				}
			} );
		}
	}

	private void seep( Hero hero, boolean weapon ){
		if (activeBuff != null || charge <= 0 || !hero.ready) return;
		Flow f = new Flow();
		f.weapon = weapon;
		activeBuff = f;
		f.attachTo( hero );
		Talent.onArtifactUsed( hero );
		CollectorBonus.onUse( hero, LiquidGold.class );
		Sample.INSTANCE.play( Assets.Sounds.MELD, 1f, 1.3f );
		hero.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 10 );
		hero.spend( 1f );
		hero.busy();
		hero.sprite.operate( hero.pos );
		updateQuickslot();
	}

	private static Flow flow( Hero hero ){
		if (hero == null) return null;
		Flow f = hero.buff( Flow.class );
		return f == null || hero.buff( MagicImmune.class ) != null ? null : f;
	}

	//Hero.drRoll
	public static int armor( Hero hero ){
		Flow f = flow( hero );
		return f == null || f.weapon || hero.belongings.armor() == null ? 0 : Math.round( CollectorBonus.surge() );
	}

	//Hero.damageRoll
	public static int damage( Hero hero ){
		Flow f = flow( hero );
		return f == null || !f.weapon || hero.belongings.attackingWeapon() == null ? 0 : Math.round( CollectorBonus.surge() );
	}

	//Char.spend: 모든 행동에 걸리는 시간을 나눔
	public static float haste( Hero hero ){
		Flow f = flow( hero );
		return f == null || f.weapon || hero.belongings.armor() == null ? 1f : 1f + HASTE * CollectorBonus.surge();
	}

	//Hero.attackDelay
	public static float attackSpeed( Hero hero ){
		Flow f = flow( hero );
		return f == null || !f.weapon || hero.belongings.attackingWeapon() == null ? 1f : 1f + ATTACK_SPEED * CollectorBonus.surge();
	}

	// ───── 도금 ─────

	public static boolean canGild( Item item ){
		return item instanceof Artifact && !(item instanceof LiquidGold) && !((Artifact) item).gilded() && !((Artifact) item).resting()
				&& !(item instanceof ContractSeal) && !(item instanceof ContractRing);
	}

	private static final WndBag.ItemSelector selector = new WndBag.ItemSelector() {
		@Override
		public String textPrompt(){ return Messages.get( LiquidGold.class, "gild_prompt" ); }

		@Override
		public Class<? extends Bag> preferredBag(){ return Belongings.Backpack.class; }

		@Override
		public boolean itemSelectable( Item item ){ return canGild( item ); }

		@Override
		public void onSelect( Item item ){
			if (item == null || !(curItem instanceof LiquidGold) || !canGild( item )) return;
			Hero hero = Dungeon.hero;
			LiquidGold g = (LiquidGold) curItem;
			if (!hero.ready || !hero.belongings.contains( g )) return;
			if (!g.leave( hero )) return;
			((Artifact) item).gild( g );
			show( hero );
			GLog.p( Messages.get( LiquidGold.class, "gilded", item.name() ) );
			hero.spendAndNext( 1f );
		}
	};

	//가방이나 장비 칸에서 빠짐
	private boolean leave( Hero hero ){
		if (isEquipped( hero )){
			if (!doUnequip( hero, false, false )) return false;
		} else detachAll( hero.belongings.backpack );
		Dungeon.quickslot.clearItem( this );
		return true;
	}

	//도금을 벗김 (Artifact의 '도금 제거')
	static void peel( Hero hero, Artifact relic ){
		LiquidGold g = relic.ungild();
		if (g == null) return;
		show( hero );
		GLog.i( Messages.get( LiquidGold.class, "peeled", relic.name() ) );
		g.giveBack( hero );
		hero.spendAndNext( 1f );
	}

	private static void show( Hero hero ){
		hero.sprite.operate( hero.pos );
		hero.sprite.centerEmitter().burst( MagicMissile.WhiteParticle.YELLOW, 14 );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.MELD, 0.7f, 1.4f );
	}

	//도금한 유물의 설명 아래에 붙음
	public static String note( Artifact a ){
		String key = "gild_" + a.getClass().getSimpleName().toLowerCase( java.util.Locale.ENGLISH );
		String more = Dungeon.hero != null && Dungeon.hero.heroClass == HeroClass.COLLECTOR ? Messages.get( LiquidGold.class, key ) : null;
		String s = Messages.get( LiquidGold.class, "note", Math.round( 100 * (GILD_CAP - 1f) ), Math.round( 100 * (GILD_RATE - 1f) ) );
		return more == null || more.equals( Messages.NO_TEXT_FOUND ) ? s : s + "\n\n" + more;
	}

	// ───── 충전과 성장 ─────

	@Override
	public Item upgrade(){
		super.upgrade();
		chargeCap = 5 + level() / 2;
		return this;
	}

	private void learn( int amount ){
		exp += amount;
		if (exp >= 20 * (level() + 1) && level() < levelCap){
			exp -= 20 * (level() + 1);
			upgrade();
			Catalog.countUse( LiquidGold.class );
			GLog.p( Messages.get( this, "levelup" ) );
		}
	}

	@Override
	public void activate( Char ch ){
		super.activate( ch );
		if (activeBuff != null && activeBuff.target == null) activeBuff.attachTo( ch );
	}

	@Override
	public boolean doUnequip( Hero hero, boolean collect, boolean single ){
		if (!super.doUnequip( hero, collect, single )) return false;
		if (activeBuff != null) activeBuff.detach();
		return true;
	}

	@Override
	protected ArtifactBuff passiveBuff(){
		return new Pooling();
	}

	@Override
	public void charge( Hero target, float amount ){
		if (cursed || target.buff( MagicImmune.class ) != null || charge >= cap()) return;
		partialCharge += 0.25f * amount;
		settle();
	}

	private void settle(){
		while (partialCharge >= 1f && charge < cap()){
			partialCharge--;
			charge++;
		}
		if (charge >= cap()) partialCharge = 0;
		updateQuickslot();
	}

	@Override
	public String desc(){
		String desc = Messages.get( this, "desc" );
		int s = Math.round( CollectorBonus.surge() );
		desc += "\n\n" + Messages.get( this, "desc_use", s, pct( HASTE ), s, pct( ATTACK_SPEED ), TURNS );
		return desc + "\n\n" + Messages.get( this, "desc_gild", Math.round( 100 * (GILD_CAP - 1f) ), Math.round( 100 * (GILD_RATE - 1f) ) );
	}

	private static String pct( float f ){
		return Messages.decimalFormat( "#.#", 100 * f * CollectorBonus.surge() );
	}

	@Override
	public int value(){ return 0; }

	private static final String FLOW = "flow";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		if (activeBuff != null) bundle.put( FLOW, activeBuff );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		if (bundle.contains( FLOW )){
			activeBuff = new Flow();
			activeBuff.restoreFromBundle( bundle.getBundle( FLOW ) );
		}
	}

	//스며 있지 않은 동안 황금이 다시 고임
	public class Pooling extends ArtifactBuff {
		@Override
		public boolean act(){
			spend( TICK );
			if (charge < cap() && !cursed && activeBuff == null && target.buff( MagicImmune.class ) == null && Regeneration.regenOn()){
				partialCharge += rate( target ) / (30f - level());
				settle();
			}
			return true;
		}
	}

	public class Flow extends ArtifactBuff {

		{
			type = buffType.POSITIVE;
			announced = true;
		}

		private boolean weapon = false;
		private int left = 0;

		@Override
		public boolean act(){
			if (target.buff( MagicImmune.class ) != null){
				detach();
				return true;
			}
			if (--left <= 0){
				if (charge <= 0){
					GLog.i( Messages.get( LiquidGold.class, "dried" ) );
					detach();
					return true;
				}
				charge--;
				left = Math.round( TURNS * CollectorBonus.surge() );
				learn( 10 );
				updateQuickslot();
			}
			spend( TICK );
			return true;
		}

		@Override
		public void detach(){
			activeBuff = null;
			super.detach();
			updateQuickslot();
		}

		@Override public int icon(){ return BuffIndicator.LIQUID_GOLD; }
		@Override public void tintIcon( Image icon ){ if (weapon) icon.hardlight( 1f, 0.75f, 0.55f ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (TURNS - left) / (float) TURNS ); }
		@Override public String iconTextDisplay(){ return Integer.toString( Math.max( 1, left ) ); }
		@Override public String name(){ return Messages.get( this, weapon ? "name_weapon" : "name" ); }

		@Override
		public String desc(){
			return Messages.get( this, weapon ? "desc_weapon" : "desc", Math.round( CollectorBonus.surge() ), pct( weapon ? ATTACK_SPEED : HASTE ), Math.max( 1, left ) );
		}

		private static final String WEAPON = "weapon", LEFT = "left";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( WEAPON, weapon );
			bundle.put( LEFT, left );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			weapon = bundle.getBoolean( WEAPON );
			left = bundle.getInt( LEFT );
		}
	}
}
