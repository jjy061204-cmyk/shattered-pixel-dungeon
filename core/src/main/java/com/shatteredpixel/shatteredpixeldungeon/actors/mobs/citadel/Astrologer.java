/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 황실 점성술사 (도박사·마스터): 뽑은 점패의 이름을 먼저 보이고 그 모양대로 터뜨림. 두 번째 국면에는 점패를 두 장씩 뽑음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class Astrologer extends Champion {

	{
		spriteClass = CitadelSprites.Astrologer.class;
		hp( 580 );
		defenseSkill = 23;
	}

	//점패
	private static final int SUN = 0, MOON = 1, STAR = 2, TOWER = 3, WHEEL = 4, DEATH = 5, BLINK = 6;
	private static final String[] CARDS = { "sun", "moon", "star", "tower", "wheel", "death" };

	@Override
	public int damageRoll() { return Random.NormalIntRange( 14, 24 ); }

	@Override
	protected boolean ranged() { return true; }

	@Override
	protected int pace() { return second ? 2 : 3; }

	@Override
	protected float[] weights() {
		if (Dungeon.level.distance( pos, enemy.pos ) <= 1 && slip <= 0) return new float[]{ 0, 1, 0, 0, 0, 0, 4 };
		return new float[]{ 3, 3, 3, 3, 2, 2, 0 };
	}

	@Override
	protected boolean use( int m ) {
		if (m == BLINK){
			int to = away( 4, 7 );
			if (to == -1) return false;
			slip = second ? 7 : 9;
			hop( to, true );
			call( "blink" );
			wait = 0;
			spend( TICK );
			return true;
		}
		cast();
		Sample.INSTANCE.play( Assets.Sounds.READ );
		//두 장을 뽑을 때는 같은 때에 터지는 것끼리 (피할 칸은 두 장을 함께 봄)
		int other = -1;
		if (second){
			int[] pair = extra( m ) == 0 ? new int[]{ STAR, TOWER, MOON } : new int[]{ SUN, DEATH };
			do other = pair[Random.Int( pair.length )]; while (other == m);
			if (m == WHEEL) other = -1;
		}
		String name = Messages.get( this, CARDS[m] );
		if (other != -1) name += " + " + Messages.get( this, CARDS[other] );
		if (sprite != null) sprite.showStatus( CharSprite.WARNING, name );
		card( m );
		if (other != -1) card( other );
		spend( ChampionStrike.fairDelay() + extra( m ) );
		return true;
	}

	private static int extra( int card ){ return card == WHEEL ? 2 : card == SUN || card == DEATH ? 1 : 0; }

	private void card( int m ){
		int e = enemy.pos, w = Dungeon.level.width();
		float extra = extra( m );
		switch (m){
			case SUN:    //둥근 불길: 두 칸 밖으로
				ChampionStrike.aim( this, ChampionStrike.Style.FIRE, ring( e, 0, 2 ), 30, 44, extra ).art( ChampionStrike.Art.METEOR, pos, e );
				break;
			case MOON:   //고리: 가만히 있으면 안전
				ChampionStrike.aim( this, ChampionStrike.Style.ICE, ring( e, 1, 2 ), 26, 38, extra );
				break;
			case STAR: { //비껴난 곳에서 여덟 갈래
				ArrayList<Integer> at = new ArrayList<>();
				for (int n : PathFinder.NEIGHBOURS8) if (floor( e + n ) && floor( e + 2 * n )) at.add( e + 2 * n );
				int c = at.isEmpty() ? e : Random.element( at );
				ChampionStrike.aim( this, ChampionStrike.Style.STAR, rays( c, 6, true, true ), 26, 38, extra ).art( ChampionStrike.Art.PENTA, pos, c );
				break;
			}
			case TOWER: { //한 줄 걸러 한 줄씩 벼락
				ArrayList<Integer> cells = new ArrayList<>();
				for (int c : ring( e, 0, 5 )) if (Math.abs( c % w - e % w ) % 2 == 0) cells.add( c );
				ChampionStrike.aim( this, ChampionStrike.Style.STORM, cells, 26, 38, extra );
				break;
			}
			case WHEEL: { //표시되지 않은 칸을 찾아가야 함
				ArrayList<Integer> cells = ring( e, 0, 4 ), near = ring( e, 1, 2 );
				for (int i = 0; i < 4 && !near.isEmpty(); i++) cells.remove( near.remove( Random.Int( near.size() ) ) );
				ChampionStrike.aim( this, ChampionStrike.Style.STAR, cells, 34, 48, extra );
				break;
			}
			case DEATH:  //광장을 가르는 십자
				ChampionStrike.aim( this, ChampionStrike.Style.DEATH, rays( e, 24, true, false ), 36, 50, extra );
				break;
		}
	}

	@Override
	protected void onSecond() {
		Buff.affect( this, Barrier.class ).setShield( 60 );
	}
}
