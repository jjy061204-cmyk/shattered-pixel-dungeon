/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점의 영약 (원작 물약과 다른 특수 효과)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

//마시면 곧바로 효과. 감정할 필요 없음(상점에서 이름을 보고 삼)
public abstract class PlatinumTonic extends Item {

	public static final String AC_DRINK = "DRINK";

	{
		stackable = true;
		defaultAction = AC_DRINK;
		bones = false;
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_DRINK );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ) {
		if (action.equals( AC_DRINK )) return Messages.get( PlatinumTonic.class, "ac_drink" );
		return super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_DRINK )){
			detach( hero.belongings.backpack );
			hero.sprite.operate( hero.pos );
			Sample.INSTANCE.play( Assets.Sounds.DRINK );
			drink( hero );
			hero.spendAndNext( 1f );
		}
	}

	protected abstract void drink( Hero hero );

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 30 * quantity; }

	// ---- 효과 버프 (이름·설명은 영약 쪽 문구를 씀) ----

	public static abstract class TonicBuff extends FlavourBuff {
		{ type = buffType.POSITIVE; announced = true; }
		public float total = 1;
		protected abstract Class<? extends PlatinumTonic> tonic();
		protected abstract int iconIndex();
		protected abstract int tint();
		public TonicBuff set( float turns ){ total = turns; return this; }
		@Override public int icon() { return iconIndex(); }
		@Override public void tintIcon( Image icon ) {
			int c = tint();
			icon.hardlight( ((c >> 16) & 0xFF) / 255f, ((c >> 8) & 0xFF) / 255f, (c & 0xFF) / 255f );
		}
		@Override public float iconFadePercent() { return Math.max( 0, (total - visualcooldown()) / total ); }
		@Override public String name() { return Messages.get( tonic(), "buff_name" ); }
		@Override public String desc() { return Messages.get( tonic(), "buff_desc", dispTurns() ); }
		@Override public void storeInBundle( Bundle b ) { super.storeInBundle( b ); b.put( "total", total ); }
		@Override public void restoreFromBundle( Bundle b ) { super.restoreFromBundle( b ); total = Math.max( 1, b.getFloat( "total" ) ); }
	}

	protected static <T extends TonicBuff> void give( Hero hero, Class<T> cls, float turns ){
		Buff.prolong( hero, cls, turns ).set( turns );
	}

	// ---- 훅 ----

	//받는 피해 (역전의 영약: 25% 감소, 배수진의 영약: 체력이 1 밑으로 떨어지지 않음)
	public static int onHeroDamaged( Hero hero, int dmg ){
		if (dmg <= 0) return dmg;
		if (hero.buff( ReversalTonic.Guard.class ) != null) dmg = Math.max( 1, Math.round( dmg * 0.75f ) );
		if (hero.buff( LastStandTonic.Stand.class ) != null && dmg >= hero.HP + hero.shielding()){
			dmg = Math.max( 0, hero.HP + hero.shielding() - 1 );
		}
		return dmg;
	}

	public static boolean sureHit( Char ch ){
		return ch.buff( FocusTonic.Sure.class ) != null;
	}

	//행운의 영약: 쓰러뜨린 적이 금화를 떨어뜨림
	public static void onEnemySlain( Mob m ){
		Hero hero = Dungeon.hero;
		if (hero == null || m == null || hero.buff( FortuneTonic.Luck.class ) == null) return;
		Dungeon.level.drop( new Gold( 3 + 2 * Dungeon.depth + Random.Int( Dungeon.depth + 2 ) ), m.pos ).sprite.drop();
	}
}
