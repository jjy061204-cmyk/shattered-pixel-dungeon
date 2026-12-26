/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 성녀 (성직자·뱀파이어): 빛기둥, 퍼져 나가는 파동, 축복. 체력이 줄면 자신을 치유하는 빛의 구슬을 띄움. 두 번째 국면에 줄지어 내리는 심판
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
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class Saint extends Champion {

	{
		spriteClass = CitadelSprites.Saint.class;
		hp( 680 );
		defenseSkill = 22;
	}

	private static final int PILLARS = 0, WAVE = 1, BLESS = 2, JUDGE = 3;
	private int orbs = 0;       //띄운 횟수
	private int blessCD = 0;

	@Override
	protected void onFriend() { orbs = 2; }

	@Override
	public int damageRoll() { return Random.NormalIntRange( 16, 26 ); }

	@Override
	protected boolean ranged() { return true; }

	@Override
	protected boolean act() {
		if (blessCD > 0) blessCD--;
		return super.act();
	}

	@Override
	protected int pace() { return second ? 2 : 3; }

	@Override
	protected float[] weights() {
		return new float[]{ 4, 1.5f, blessCD <= 0 ? 2 : 0, second ? 3 : 0 };
	}

	@Override
	protected boolean use( int m ) {
		cast();
		switch (m){
			case PILLARS:
				call( "pillars" );
				combo = second ? 2 : 1;
				pillars();
				return true;
			case WAVE:
				call( "wave" );
				anchor = pos;
				combo = 3;
				aim( ChampionStrike.Style.LIGHT, ring( anchor, 1, 1 ), 24, 34, 0 );
				return true;
			case BLESS:
				blessCD = 14;
				call( "bless" );
				Buff.affect( this, Barrier.class ).setShield( 30 );
				if (sprite != null) new Flare( 6, 24 ).color( 0xFFE890, true ).show( sprite, 2f );
				Sample.INSTANCE.play( Assets.Sounds.CHARMS );
				spend( TICK );
				return true;
			case JUDGE: {
				call( "judge" );
				combo = 1;
				anchor = enemy.pos;
				rows( 0 );
				return true;
			}
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) {
		cast();
		if (m == PILLARS) pillars();
		else if (m == WAVE) aim( ChampionStrike.Style.LIGHT, ring( anchor, 4 - left, 4 - left ), 24, 34, 0 );
		else if (m == JUDGE) rows( 1 );
		else return false;
		return true;
	}

	private void pillars(){
		ArrayList<Integer> near = ring( enemy.pos, 1, 3 ), cells = new ArrayList<>();
		cells.addAll( rays( enemy.pos, 1, true, false ) );
		for (int i = 0; i < 6 && !near.isEmpty(); i++) cells.add( near.remove( Random.Int( near.size() ) ) );
		aim( ChampionStrike.Style.LIGHT, cells, 26, 38, 0 );
	}

	//두 줄 걸러 한 줄씩, 다음 박자에는 한 줄 옆으로
	private void rows( int shift ){
		ArrayList<Integer> cells = new ArrayList<>();
		int w = Dungeon.level.width(), y0 = anchor / w + shift;
		for (int c : ring( anchor, 0, 9 )) if (Math.floorMod( c / w - y0, 3 ) == 0) cells.add( c );
		aim( ChampionStrike.Style.LIGHT, cells, 28, 40, 0 );
	}

	@Override
	public void damage( int dmg, Object src ) {
		super.damage( dmg, src );
		if (isAlive() && !downed() && (orbs == 0 && HP <= HT * 0.7f || orbs == 1 && HP <= HT * 0.35f)){
			orbs++;
			yell( Messages.get( this, "orbs" ) );
			int n = 0;
			ArrayList<Integer> spots = new ArrayList<>();
			for (int c : ring( middle(), 5, 7 )) if (free( c ) && Dungeon.level.distance( c, Dungeon.hero.pos ) >= 3) spots.add( c );
			while (n < 2 && !spots.isEmpty()){
				int at = spots.remove( Random.Int( spots.size() ) );
				if (!free( at )) continue;
				HolyOrb o = new HolyOrb();
				o.pos = at;
				GameScene.add( o, 1f );
				CellEmitter.get( at ).burst( Speck.factory( Speck.LIGHT ), 8 );
				n++;
			}
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP );
		}
	}

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "orbs", orbs );
		b.put( "bless", blessCD );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		orbs = b.getInt( "orbs" );
		blessCD = b.getInt( "bless" );
	}
}
