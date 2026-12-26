/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용기사 (테이머·소환사): 비룡을 타고 내리찍기·화염 숨결·창 돌격. 체력 절반에서 뛰어내려 비룡과 따로 싸움
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class Dragoon extends Champion {

	{
		spriteClass = CitadelSprites.Dragoon.class;
		hp( 850 );
		defenseSkill = 25;
	}

	private static final int SWOOP = 0, BREATH = 1, LANCE = 2;

	@Override
	public int damageRoll() { return Random.NormalIntRange( 28, 42 ); }

	@Override
	public float speed() { return super.speed() * (second ? 1f : 1.5f); }

	@Override
	protected float[] weights() {
		int d = Dungeon.level.distance( pos, enemy.pos );
		return new float[]{ d >= 2 ? 3 : 0.5f, !second && d <= 6 ? 3 : 0, d >= 2 ? 3 : 1 };
	}

	@Override
	protected boolean use( int m ) {
		switch (m){
			case SWOOP:
				if (rooted) return false;
				call( second ? "leap" : "swoop" );
				aim( ChampionStrike.Style.STEEL, ring( enemy.pos, 0, 1 ), 32, 46, 0 ).art( ChampionStrike.Art.LAND, pos, enemy.pos ).leap( enemy.pos );
				return true;
			case BREATH:
				call( "breath" );
				combo = 1;
				breath();
				return true;
			case LANCE: {
				ArrayList<Integer> path = line( enemy.pos, second ? 9 : 6 );
				if (path.isEmpty()) return false;
				call( "lance" );
				ChampionStrike s = aim( ChampionStrike.Style.STEEL, path, 34, 50, 0 ).art( ChampionStrike.Art.LANCE, pos, end( path ) ).push( pos, 2 );
				if (!rooted) s.dash( path, true );
				return true;
			}
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) {
		if (m != BREATH || second) return false;
		breath();
		return true;
	}

	private void breath(){
		aim( ChampionStrike.Style.FIRE, cone( enemy.pos, 7, 50 ), 24, 36, 0 ).art( ChampionStrike.Art.BREATH, pos, enemy.pos );
	}

	@Override
	public void onStrike( boolean hit, int from ) {
		if (sprite != null && enemy != null && move == LANCE) sprite.attack( enemy.pos, null );
	}

	@Override
	protected void onSecond() {
		if (sprite instanceof CitadelSprites.Dragoon) ((CitadelSprites.Dragoon) sprite).dismount();
		int at = -1;
		for (int c : ring( pos, 1, 2 )) if (free( c ) && (at == -1 || Random.Int( 3 ) == 0)) at = c;
		if (at == -1) return;
		RoyalWyvern w = new RoyalWyvern();
		w.pos = at;
		w.state = w.HUNTING;
		GameScene.add( w, 1f );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 1.3f );
	}
}
