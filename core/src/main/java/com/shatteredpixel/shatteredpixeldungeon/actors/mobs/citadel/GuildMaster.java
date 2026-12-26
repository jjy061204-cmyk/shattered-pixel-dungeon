/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도적 길드마스터 (도적·유물수집가): 꿰뚫고 지나가는 암습, 단검 부채, 화약 주머니. 두 번째 국면에는 그림자 둘이 함께 달려듦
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
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.bombs.Bomb;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;

import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;

public class GuildMaster extends Champion {

	{
		spriteClass = CitadelSprites.GuildMaster.class;
		hp( 800 );
		defenseSkill = 30;
	}

	private static final int AMBUSH = 0, KNIVES = 1, POWDER = 2;

	@Override
	public int damageRoll() { return Random.NormalIntRange( 20, 32 ); }

	@Override
	public float speed() { return super.speed() * 1.25f; }

	@Override
	protected float[] weights() {
		int d = Dungeon.level.distance( pos, enemy.pos );
		return new float[]{ 4, d <= 5 ? 3 : 0, 2.5f };
	}

	@Override
	protected boolean use( int m ) {
		switch (m){
			case AMBUSH:
				if (rooted || !ambush()) return false;
				combo = second ? 2 : 1;
				return true;
			case KNIVES:
				call( "knives" );
				aim( ChampionStrike.Style.STEEL, cone( enemy.pos, 6, 55 ), 24, 36, 0 ).art( ChampionStrike.Art.KNIVES, pos, enemy.pos ).bleed( 6 );
				return true;
			case POWDER: {
				call( "powder" );
				cast();
				HashSet<Integer> cells = new HashSet<>();
				ArrayList<Integer> near = ring( enemy.pos, 1, 3 );
				for (int i = 0; i < (second ? 4 : 3) && !near.isEmpty(); i++){
					int at = i == 0 ? enemy.pos : Random.element( near );
					cells.addAll( ring( at, 0, 1 ) );
					if (Dungeon.level.heroFOV[pos]) ((MissileSprite) sprite.parent.recycle( MissileSprite.class )).reset( pos, at, new Bomb(), null );
				}
				aim( ChampionStrike.Style.BOMB, cells, 30, 44, 1 );
				return true;
			}
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) { return m == AMBUSH && !rooted && ambush(); }

	private boolean ambush(){
		int d = Dungeon.level.distance( pos, enemy.pos );
		ArrayList<Integer> path = line( enemy.pos, d + 3 );
		if (path.isEmpty()) return false;
		call( "ambush" );
		ArrayList<Integer> cells = new ArrayList<>( path );
		//그림자 둘: 영웅을 지나는 다른 두 줄
		if (second){
			int dir = ChampionStrike.away( pos, enemy.pos ), w = Dungeon.level.width();
			int[] ways = { 1, w, w + 1, w - 1 };
			int made = 0;
			for (int i = Random.Int( 4 ), k = 0; k < 4 && made < 2; k++, i = (i + 1) % 4){
				int n = ways[i];
				if (n == dir || n == -dir) continue;
				made++;
				for (int s = -3; s <= 3; s++) if (floor( enemy.pos + n * s )) cells.add( enemy.pos + n * s );
			}
		}
		if (Dungeon.level.heroFOV[pos]){
			CellEmitter.get( pos ).burst( SmokeParticle.FACTORY, 8 );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
		}
		aim( ChampionStrike.Style.SHADOW, cells, 28, 44, 0 ).art( ChampionStrike.Art.SHADOW_DASH, pos, end( path ) ).bleed( 10 ).dash( path, false );
		return true;
	}
}
