/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

//부적: 가방에 넣어 두면, 정해진 해로운 효과·속성 피해를 받는 순간 저절로 타 없어지며 막아 줌.
//그 뒤 10턴 동안은 같은 것을 계속 막음 (부적의 잔불)
public abstract class Talisman extends Item {

	public static final float WARD_TURNS = 10f;

	public enum Kind { FIRE, POISON, PARALYSIS, FROST, SHOCK;
		public int color(){
			switch (this){
				case FIRE: return 0xFF7A3A;
				case POISON: return 0x7AD84A;
				case PARALYSIS: return 0xF0E070;
				case FROST: return 0x8AD8FF;
				default: return 0xC8A0FF;
			}
		}
	}

	{
		stackable = true;
		bones = false;
	}

	protected abstract Kind kind();

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 15 * quantity; }

	// ---- 훅 ----

	private static Kind kindOfBuff( Buff b ){
		if (b instanceof Burning) return Kind.FIRE;
		if (b instanceof Poison) return Kind.POISON;
		if (b instanceof Paralysis) return Kind.PARALYSIS;
		if (b instanceof Frost || b instanceof Chill) return Kind.FROST;
		return null;
	}

	private static final Class<?>[] SHOCK_SOURCES = {
			com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity.class,
			com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightning.class,
			com.shatteredpixel.shatteredpixeldungeon.items.weapon.enchantments.Shocking.class,
			com.shatteredpixel.shatteredpixeldungeon.levels.traps.ShockingTrap.class,
			com.shatteredpixel.shatteredpixeldungeon.levels.traps.StormTrap.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DM100.LightningBolt.class,
			com.shatteredpixel.shatteredpixeldungeon.actors.elemental.ElementalDamage.Shock.class,
	};

	private static boolean isShock( Object src ){
		if (src == null) return false;
		Class<?> c = src instanceof Class ? (Class<?>) src : src.getClass();
		for (Class<?> s : SHOCK_SOURCES) if (s.isAssignableFrom( c )) return true;
		return false;
	}

	//Char.add 에서 부름: 막았으면 true
	public static boolean blocks( Hero hero, Buff b ){
		Kind k = kindOfBuff( b );
		return k != null && guard( hero, k );
	}

	//Hero.damage 에서 부름: 번개 피해를 막았으면 true
	public static boolean blocksDamage( Hero hero, Object src ){
		return isShock( src ) && guard( hero, Kind.SHOCK );
	}

	private static boolean guard( Hero hero, Kind k ){
		Ward w = hero.buff( Ward.class );
		if (w != null && w.left[k.ordinal()] > 0) return true;
		for (Talisman t : hero.belongings.getAllItems( Talisman.class )){
			if (t.kind() != k) continue;
			t.detach( hero.belongings.backpack );
			w = Buff.affect( hero, Ward.class );
			w.left[k.ordinal()] = WARD_TURNS;
			if (hero.sprite != null){
				hero.sprite.showStatus( k.color(), Messages.get( t, "name" ) );
				hero.sprite.emitter().burst( Speck.factory( Speck.LIGHT ), 6 );
			}
			Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.6f );
			GLog.p( Messages.get( Talisman.class, "triggered", t.name() ) );
			return true;
		}
		return false;
	}

	//부적의 잔불: 종류마다 남은 턴
	public static class Ward extends Buff {
		{ type = buffType.POSITIVE; }
		public float[] left = new float[ Kind.values().length ];

		@Override
		public boolean act() {
			boolean any = false;
			for (int i = 0; i < left.length; i++){
				if (left[i] > 0){ left[i] -= TICK; any = true; }
			}
			if (!any) detach();
			spend( TICK );
			return true;
		}

		private float max(){
			float m = 0;
			for (float f : left) m = Math.max( m, f );
			return m;
		}

		@Override public int icon() { return BuffIndicator.IMMUNITY; }
		@Override public void tintIcon( Image icon ) { icon.hardlight( 1f, 0.85f, 0.5f ); }
		@Override public float iconFadePercent() { return Math.max( 0, (WARD_TURNS - max()) / WARD_TURNS ); }
		@Override public String iconTextDisplay() { return Integer.toString( (int) Math.ceil( max() ) ); }
		@Override public String name() { return Messages.get( Talisman.class, "ward_name" ); }
		@Override public String desc() {
			StringBuilder sb = new StringBuilder();
			for (Kind k : Kind.values()){
				if (left[k.ordinal()] > 0){
					if (sb.length() > 0) sb.append( ", " );
					sb.append( Messages.get( Talisman.class, "kind_" + k.name().toLowerCase( java.util.Locale.ENGLISH ) ) );
				}
			}
			return Messages.get( Talisman.class, "ward_desc", sb.toString(), (int) Math.ceil( max() ) );
		}
		@Override public void storeInBundle( Bundle b ) { super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ) {
			super.restoreFromBundle( b );
			float[] l = b.getFloatArray( "left" );
			if (l != null) for (int i = 0; i < l.length && i < left.length; i++) left[i] = l[i];
		}
	}
}
