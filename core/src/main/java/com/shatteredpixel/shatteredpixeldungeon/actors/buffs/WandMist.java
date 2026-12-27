/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 막대 장인의 '잿빛 자루' (12-28): 겨눈 자리 3x3에 몇 턴 동안 남아, 안에 있는 적에게 매 턴 막대의 마법을 거는 안개
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.CraftedWand;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.LinkedHashMap;

public class WandMist extends Buff {

	private CraftedWand wand;
	private int cell, left, floor;
	private float power;
	private final ArrayList<Emitter> smoke = new ArrayList<>();

	{
		//영웅의 차례가 끝난 뒤, 몹보다 먼저
		actPriority = HERO_PRIO - 1;
	}

	private static int floor(){
		return Dungeon.depth + 1000*Dungeon.branch;
	}

	public static void spread( Hero hero, CraftedWand wand, int cell, float power ){
		WandMist m = new WandMist();
		m.wand = wand;
		m.cell = cell;
		m.power = power;
		m.left = CraftedWand.MIST_TURNS;
		m.floor = floor();
		if (!m.attachTo( hero )) return;
		m.sting( true );
		m.spend( TICK );
	}

	private boolean covers( int c ){
		return c >= 0 && c < Dungeon.level.length() && !Dungeon.level.solid[c];
	}

	private void sting( boolean first ){
		LinkedHashMap<Char, Float> hits = new LinkedHashMap<>();
		for (int i : PathFinder.NEIGHBOURS9){
			int c = cell + i;
			if (!covers( c )) continue;
			Char ch = Actor.findChar( c );
			if (EastArm.foe( target, ch )) hits.put( ch, power * CraftedWand.MIST );
		}
		wand.resolve( (Hero) target, hits, cell, first );
		left--;
	}

	@Override
	public boolean act() {
		if (left <= 0 || floor != floor() || !target.isAlive()){
			detach();
			return true;
		}
		sting( false );
		if (left <= 0){
			detach();
			return true;
		}
		spend( TICK );
		return true;
	}

	@Override
	public void fx( boolean on ) {
		for (Emitter e : smoke) e.on = false;
		smoke.clear();
		if (!on || floor != floor() || wand == null) return;
		for (int i : PathFinder.NEIGHBOURS9){
			int c = cell + i;
			if (!covers( c )) continue;
			Emitter e = CellEmitter.get( c );
			e.pour( new Haze( wand.magic.color ), 0.12f );
			smoke.add( e );
		}
	}

	private static final String WAND = "wand", CELL = "cell", LEFT = "left", POWER = "power", FLOOR = "floor";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( WAND, wand );
		bundle.put( CELL, cell );
		bundle.put( LEFT, left );
		bundle.put( POWER, power );
		bundle.put( FLOOR, floor );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		wand = (CraftedWand) bundle.get( WAND );
		cell = bundle.getInt( CELL );
		left = bundle.getInt( LEFT );
		power = bundle.getFloat( POWER );
		floor = bundle.getInt( FLOOR );
	}

	//마법 빛깔로 물든 느린 안개 덩이
	private static class Haze extends Emitter.Factory {
		private final int color;
		Haze( int color ){ this.color = color; }
		@Override
		public void emit( Emitter emitter, int index, float x, float y ) {
			((Puff) emitter.recycle( Puff.class )).reset( x, y, color );
		}
	}

	public static class Puff extends PixelParticle {
		public void reset( float x, float y, int color ){
			revive();
			this.x = x;
			this.y = y;
			color( Random.Int( 3 ) == 0 ? 0xE8E4DC : color );
			left = lifespan = Random.Float( 0.7f, 1.2f );
			speed.set( Random.Float( -4, 4 ), Random.Float( -7, -2 ) );
		}
		@Override
		public void update() {
			super.update();
			float p = left / lifespan;
			am = 0.42f * (p > 0.7f ? (1 - p)/0.3f : p/0.7f);
			size( 2 + 3*(1 - p) );
		}
	}
}
