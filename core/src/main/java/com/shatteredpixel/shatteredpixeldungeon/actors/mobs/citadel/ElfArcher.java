/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 엘프 궁수 (사냥꾼·정령사): 꿰뚫는 화살, 화살비, 덩굴. 붙으면 멀리 뛰어 물러남. 두 번째 국면에 화살을 연달아 쏨
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.utils.Random;

import java.util.ArrayList;

public class ElfArcher extends Champion {

	{
		spriteClass = CitadelSprites.ElfArcher.class;
		hp( 520 );
		defenseSkill = 30;
	}

	private static final int PIERCE = 0, RAIN = 1, VINES = 2, LEAP = 3;

	@Override
	public int damageRoll() { return Random.NormalIntRange( 18, 28 ); }

	@Override
	protected boolean ranged() { return true; }

	@Override
	protected int pace() { return second ? 2 : 3; }

	@Override
	protected float[] weights() {
		int d = Dungeon.level.distance( pos, enemy.pos );
		if (d <= 1 && slip <= 0) return new float[]{ 1, 0, 1, 4 };
		return new float[]{ 4, 3, enemy.rooted ? 0 : 1.6f, d <= 3 && slip <= 0 ? 1 : 0 };
	}

	@Override
	protected boolean use( int m ) {
		switch (m){
			case PIERCE:
				if (!pierce()) return false;
				combo = second ? 2 : 0;
				return true;
			case RAIN:
				call( "rain" );
				cast();
				combo = second ? 1 : 0;
				rain();
				return true;
			case VINES:
				call( "vines" );
				cast();
				aim( ChampionStrike.Style.VINE, ring( enemy.pos, 0, 1 ), 8, 14, 0 );
				return true;
			case LEAP: {
				int to = away( 5, 8 );
				if (to == -1 || rooted) return false;
				slip = second ? 7 : 9;
				call( "leap" );
				hop( to, false );
				wait = 0;      //내려서자마자 다음 화살
				spend( TICK );
				return true;
			}
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) {
		if (m == PIERCE) return pierce();
		if (m != RAIN) return false;
		rain();
		return true;
	}

	private boolean pierce(){
		ArrayList<Integer> path = line( enemy.pos, 24 );
		if (path.isEmpty()) return false;
		call( "pierce" );
		cast();
		aim( ChampionStrike.Style.ARROW, path, 32, 48, 0 ).art( ChampionStrike.Art.ARROW, pos, end( path ) );
		return true;
	}

	private void rain(){
		ArrayList<Integer> near = ring( enemy.pos, 1, second ? 3 : 2 ), cells = new ArrayList<>();
		cells.add( enemy.pos );
		int n = Math.round( near.size() * 0.45f );
		for (int i = 0; i < n && !near.isEmpty(); i++) cells.add( near.remove( Random.Int( near.size() ) ) );
		aim( ChampionStrike.Style.ARROW, cells, 24, 36, 0 );
	}
}
