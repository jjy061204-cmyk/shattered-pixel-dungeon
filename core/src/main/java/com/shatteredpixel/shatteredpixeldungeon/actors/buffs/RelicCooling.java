/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도금한 유물이 폭주를 견뎌 내고 식는 동안 (폭주한 턴만큼). 유물은 제자리(가방·장비 칸·퀵슬롯)에 그대로 있되 쓸 수 없음
 *  남은 턴은 유물이 스스로 지니고(Artifact.rest), 이 버프가 턴마다 하나씩 줄임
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
import com.shatteredpixel.shatteredpixeldungeon.levels.VaultLevel;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

public class RelicCooling extends Buff {

	{
		type = buffType.NEUTRAL;
		revivePersists = true;
	}

	//예전 저장에서만: 버프가 들고 있던 유물
	private Artifact relic = null;
	private int left = 0, slot = -1;

	public Artifact relic(){ return relic; }

	//식는 데 걸리는 턴 (특성 '빠른 냉각')
	public static int turns( Hero hero, int rage ){
		return Math.max( 1, Math.round( rage * RelicOverload.coolingMult( hero ) ) );
	}

	//식혀야 할 유물이 있으면 붙어 있게
	public static void tend( Hero hero ){
		Buff.affect( hero, RelicCooling.class );
	}

	//버프가 들고 있던 유물을 가방에 넣고 식히기 시작 (예전 저장)
	static void take( Hero hero, Artifact a, int turns, int slot ){
		a.restFor( turns );
		hand( hero, a, slot );
		tend( hero );
		GLog.w( Messages.get( RelicCooling.class, "started", a.name(), a.restLeft() ) );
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
		Hero hero = (Hero) target;
		if (relic != null){
			Artifact a = relic;
			relic = null;
			take( hero, a, left, slot );
		}
		boolean any = false;
		RelicRage rage = hero.buff( RelicRage.class );
		if (hero.isAlive()) for (Artifact a : resting( hero )){
			any = true;
			if (a.raging() && rage != null && rage.kept()) continue;   //아직 폭주하는 중
			if (a.coolDown( hero )){
				GLog.p( Messages.get( this, "ready", a.name() ) );
				Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.6f, 1.4f );
			}
		}
		//금고 안에서는 짐을 맡겨 두므로 나올 때까지 기다림
		if (!any && hero.isAlive() && !(Dungeon.level instanceof VaultLevel)) detach();
		else spend( TICK );
		return true;
	}

	private static ArrayList<Artifact> resting( Hero hero ){
		ArrayList<Artifact> out = new ArrayList<>();
		if (hero != null) for (Item i : hero.belongings) if (i instanceof Artifact && ((Artifact) i).resting()) out.add( (Artifact) i );
		return out;
	}

	//지금 식고 있는 것 가운데 가장 먼저 다 식을 유물
	private Artifact soonest(){
		Artifact best = null;
		if (target instanceof Hero) for (Artifact a : resting( (Hero) target )) if (!a.raging() && (best == null || a.restLeft() < best.restLeft())) best = a;
		return best;
	}

	//폭주하는 동안에는 폭주 버프가 대신 보임
	@Override public int icon(){ return soonest() == null ? BuffIndicator.NONE : BuffIndicator.RELIC_COOLING; }
	@Override public void tintIcon( Image icon ){ icon.resetColor(); }

	@Override
	public float iconFadePercent(){
		Artifact a = soonest();
		return a == null ? 0 : Math.max( 0, Math.min( 1, a.restFade() ) );
	}

	@Override
	public String iconTextDisplay(){
		Artifact a = soonest();
		return a == null ? "" : Integer.toString( a.restLeft() );
	}

	@Override
	public String desc(){
		StringBuilder s = new StringBuilder( Messages.get( this, "desc" ) ).append( "\n" );
		if (target instanceof Hero) for (Artifact a : resting( (Hero) target )) if (!a.raging()) s.append( "\n" ).append( Messages.get( this, "line", Messages.titleCase( a.name() ), a.restLeft() ) );
		return s.toString();
	}

	private static final String RELIC = "relic", LEFT = "left", SLOT = "slot";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		if (relic != null){
			bundle.put( RELIC, relic );
			bundle.put( LEFT, left );
			bundle.put( SLOT, slot );
		}
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		if (bundle.contains( RELIC )){
			relic = (Artifact) bundle.get( RELIC );
			left = bundle.getInt( LEFT );
			slot = bundle.getInt( SLOT );
		}
	}
}
