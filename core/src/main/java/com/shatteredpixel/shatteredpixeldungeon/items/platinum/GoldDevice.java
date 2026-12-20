/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

//금화 장치: 몇 번이고 쓸 수 있는 장치. 쓸 때마다 금화(기본 + 층마다 더)를 바치고 효과를 받음, 쓴 뒤엔 정해진 턴 동안 식음
//식는 시간은 영웅에게 붙은 숨은 버프(장치마다 남은 턴)에 저장 — 층을 옮겨도 이어짐, 가방 칸 왼쪽 위에 남은 턴
public abstract class GoldDevice extends Item {

	public static final String AC_USE = "USE";

	{
		stackable = false;
		unique = true;
		defaultAction = AC_USE;
		bones = false;
	}

	protected abstract int baseCost();
	protected abstract int perDepth();
	protected abstract float cooldown();
	protected abstract void apply( Hero hero );

	public int cost(){ return baseCost() + perDepth() * Math.max( 1, Dungeon.depth ); }

	public int turnsLeft(){
		if (Dungeon.hero == null) return 0;
		Cooldowns cd = Dungeon.hero.buff( Cooldowns.class );
		return cd == null ? 0 : cd.left( getClass().getSimpleName() );
	}

	//장치별 남은 식는 턴 (한 턴마다 1씩 줄어듦)
	public static class Cooldowns extends Buff {
		{ type = buffType.POSITIVE; revivePersists = true; }
		private final HashMap<String, Integer> left = new HashMap<>();
		int left( String k ){ Integer v = left.get( k ); return v == null ? 0 : v; }
		void set( String k, int turns ){ left.put( k, turns ); }
		@Override
		public boolean act() {
			Iterator<Map.Entry<String, Integer>> it = left.entrySet().iterator();
			while (it.hasNext()){
				Map.Entry<String, Integer> e = it.next();
				if (e.getValue() <= 1) it.remove(); else e.setValue( e.getValue() - 1 );
			}
			if (left.isEmpty()) detach();
			spend( TICK );
			return true;
		}
		@Override
		public void storeInBundle( Bundle b ) {
			super.storeInBundle( b );
			String[] k = left.keySet().toArray( new String[0] );
			int[] v = new int[k.length];
			for (int i = 0; i < k.length; i++) v[i] = left.get( k[i] );
			b.put( "cd_k", k ); b.put( "cd_v", v );
		}
		@Override
		public void restoreFromBundle( Bundle b ) {
			super.restoreFromBundle( b );
			left.clear();
			if (b.contains( "cd_k" )){
				String[] k = b.getStringArray( "cd_k" ); int[] v = b.getIntArray( "cd_v" );
				for (int i = 0; i < k.length && i < v.length; i++) left.put( k[i], v[i] );
			}
		}
	}

	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.add( AC_USE );
		return actions;
	}

	@Override
	public String actionName( String action, Hero hero ) {
		if (action.equals( AC_USE )) return Messages.get( GoldDevice.class, "ac_use", cost() );
		return super.actionName( action, hero );
	}

	@Override
	public void execute( Hero hero, String action ) {
		super.execute( hero, action );
		if (action.equals( AC_USE )){
			if (turnsLeft() > 0){
				GLog.w( Messages.get( GoldDevice.class, "cooling", turnsLeft() ) );
				return;
			}
			int c = cost();
			if (Dungeon.gold < c){
				GLog.w( Messages.get( GoldDevice.class, "no_gold", c ) );
				return;
			}
			Dungeon.gold -= c;
			Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.8f );
			hero.sprite.operate( hero.pos );
			apply( hero );
			Buff.affect( hero, Cooldowns.class ).set( getClass().getSimpleName(), (int) cooldown() );
			GLog.i( Messages.get( GoldDevice.class, "paid", c ) );
			updateQuickslot();
			hero.spendAndNext( 1f );
		}
	}

	@Override
	public String status() {
		int t = turnsLeft();
		return t > 0 ? Integer.toString( t ) : null;
	}

	@Override
	public String desc() {
		String d = Messages.get( this, "desc" ) + "\n\n" + Messages.get( GoldDevice.class, "rules", cost(), baseCost(), perDepth(), (int) cooldown() );
		int t = turnsLeft();
		if (t > 0) d += "\n\n" + Messages.get( GoldDevice.class, "cooling", t );
		return d;
	}

	@Override
	public boolean isUpgradable() { return false; }

	@Override
	public boolean isIdentified() { return true; }

	@Override
	public int value() { return 60; }
}
