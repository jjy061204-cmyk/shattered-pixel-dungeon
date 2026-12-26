/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마탑 대마법사 (마법사·마도사): 화염 고리, 서리 격자, 낙뢰, 연이은 혜성. 붙으면 룬을 남기고 사라짐. 두 번째 국면에 방어막과 돌아가는 광선
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.utils.Random;

import java.util.ArrayList;

//피해는 다른 보스의 약 65% (12-27, 사용자 요청): 마법은 방어력으로 줄지 않아 같은 수치면 두 배 가까이 아픔
public class TowerArchmage extends Champion {

	{
		spriteClass = CitadelSprites.TowerArchmage.class;
		hp( 560 );
		defenseSkill = 22;
	}

	private static final float BURN = 2;
	private static final int RING = 0, FROST = 1, THUNDER = 2, COMETS = 3, BLINK = 4, BEAMS = 5;

	@Override
	public int damageRoll() { return Random.NormalIntRange( 16, 26 ); }

	@Override
	protected boolean ranged() { return true; }

	@Override
	protected int pace() { return second ? 2 : 3; }

	@Override
	protected float[] weights() {
		int d = Dungeon.level.distance( pos, enemy.pos );
		if (d <= 1 && slip <= 0) return new float[]{ 0.5f, 0.5f, 0, 0, 5, 0 };
		return new float[]{ 3, 3, 3, 2.5f, 0, second ? 3 : 0 };
	}

	@Override
	protected boolean use( int m ) {
		cast();
		switch (m){
			case RING:
				call( "ring" );
				anchor = enemy.pos;
				combo = 1;
				aim( ChampionStrike.Style.FIRE, ring( anchor, 1, 2 ), 14, 21, 0 ).burn( BURN );
				return true;
			case FROST:
				call( "frost" );
				anchor = enemy.pos;
				combo = 1;
				grid( true );
				return true;
			case THUNDER: {
				call( "thunder" );
				ArrayList<Integer> cells = rays( enemy.pos, 12, true, false );
				int w = Dungeon.level.width(), n = Random.Int( 2 ) == 0 ? w + 1 : w - 1;
				for (int i = 1, c = enemy.pos + n; i <= 8 && floor( c ); i++, c += n) cells.add( c );
				for (int i = 1, c = enemy.pos - n; i <= 8 && floor( c ); i++, c -= n) cells.add( c );
				aim( ChampionStrike.Style.STORM, cells, 16, 23, 0 );
				return true;
			}
			case COMETS:
				call( "comets" );
				combo = second ? 3 : 2;
				comet();
				return true;
			case BLINK: {
				int to = away( 4, 7 );
				if (to == -1) return false;
				slip = second ? 7 : 9;
				int old = pos;
				hop( to, true );
				call( "blink" );
				aim( ChampionStrike.Style.ARCANE, ring( old, 0, 1 ), 15, 22, 0 );
				return true;
			}
			case BEAMS:
				call( "beams" );
				combo = 3;
				beams( true );
				return true;
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) {
		cast();
		if (m == RING) aim( ChampionStrike.Style.FIRE, ring( anchor, 0, 1 ), 17, 25, 0 ).burn( BURN );
		else if (m == FROST) grid( false );
		else if (m == COMETS) comet();
		else if (m == BEAMS) beams( left % 2 == 1 );
		else return false;
		return true;
	}

	private void grid( boolean on ){
		ArrayList<Integer> cells = new ArrayList<>();
		int w = Dungeon.level.width(), odd = (anchor % w + anchor / w) % 2;
		for (int c : ring( anchor, 0, 3 )) if (((c % w + c / w) % 2 == odd) == on) cells.add( c );
		aim( ChampionStrike.Style.ICE, cells, 13, 20, 0 );
	}

	private void comet(){
		aim( ChampionStrike.Style.FIRE, ring( enemy.pos, 0, 1 ), 18, 26, 0 ).burn( BURN ).art( ChampionStrike.Art.METEOR, pos, enemy.pos );
		if (Dungeon.level.heroFOV[enemy.pos]) MageFX.fall( FxSheet.F_METEOR, MageFX.floor( enemy.pos ), 0.1f, 0.6f, 90, 30, 0.1f, null );
	}

	private void beams( boolean straight ){
		aim( ChampionStrike.Style.ARCANE, rays( pos, 24, straight, !straight ), 17, 25, 0 );
	}

	@Override
	protected void onSecond() {
		Buff.affect( this, Barrier.class ).setShield( 80 );
		if (sprite != null) MageFX.circle( sprite, School.STAR );
	}
}
