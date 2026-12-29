/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도금한 유물이 폭주를 견뎌 내고 식는 동안 (폭주한 턴만큼). 유물은 이 버프가 들고 있다가 다 식으면 가방으로 돌아옴
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.collector.RelicOverload;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.Artifact;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class RelicCooling extends Buff {

	{
		type = buffType.NEUTRAL;
		revivePersists = true;
	}

	private Artifact relic = null;
	private int left = 0, full = 1, slot = -1;

	public Artifact relic(){ return relic; }

	public static void start( Hero hero, Artifact a, int turns, int slot ){
		RelicCooling c = new RelicCooling();
		c.relic = a;
		c.left = c.full = Math.max( 1, Math.round( turns * RelicOverload.coolingMult( hero ) ) );
		c.slot = slot;
		c.attachTo( hero );
		GLog.w( Messages.get( c, "started", a.name(), c.left ) );
	}

	//유물을 가방으로 (가득 찼으면 발밑에). 비어 있으면 원래 있던 퀵슬롯으로
	public static void hand( Hero hero, Item a, int slot ){
		if (!a.collect( hero.belongings.backpack )){
			if (Dungeon.level != null){
				com.shatteredpixel.shatteredpixeldungeon.items.Heap h = Dungeon.level.drop( a, hero.pos );
				if (h.sprite != null) h.sprite.drop();
			}
			return;
		}
		if (slot >= 0 && Dungeon.quickslot.getItem( slot ) == null) Dungeon.quickslot.setSlot( slot, a );
		Item.updateQuickslot();
	}

	@Override
	public boolean attachTo( com.shatteredpixel.shatteredpixeldungeon.actors.Char target ){
		return target instanceof Hero && super.attachTo( target );
	}

	@Override
	public boolean act(){
		if (--left <= 0 && target.isAlive()){
			detach();
			return true;
		}
		spend( TICK );
		return true;
	}

	@Override
	public void detach(){
		super.detach();
		if (relic == null || !(target instanceof Hero)) return;
		Artifact a = relic;
		relic = null;
		hand( (Hero) target, a, slot );
		GLog.p( Messages.get( this, "ready", a.name() ) );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.6f, 1.4f );
	}

	@Override public int icon(){ return BuffIndicator.RELIC_COOLING; }
	@Override public void tintIcon( Image icon ){ icon.resetColor(); }
	@Override public float iconFadePercent(){ return Math.max( 0, (full - left) / (float) full ); }
	@Override public String iconTextDisplay(){ return Integer.toString( Math.max( 0, left ) ); }
	@Override public String desc(){ return Messages.get( this, "desc", relic == null ? "" : relic.name(), Math.max( 0, left ) ); }

	private static final String RELIC = "relic", LEFT = "left", FULL = "full", SLOT = "slot";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		if (relic != null) bundle.put( RELIC, relic );
		bundle.put( LEFT, left );
		bundle.put( FULL, full );
		bundle.put( SLOT, slot );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		relic = bundle.contains( RELIC ) ? (Artifact) bundle.get( RELIC ) : null;
		left = bundle.getInt( LEFT );
		full = Math.max( 1, bundle.getInt( FULL ) );
		slot = bundle.getInt( SLOT );
	}
}
