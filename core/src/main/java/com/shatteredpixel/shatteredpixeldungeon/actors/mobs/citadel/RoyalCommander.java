/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 황실 기사단장 (전사·기사단장): 돌격, 세 박자 베기, 방패 태세 뒤의 밀치기. 두 번째 국면에 기사 둘을 부르고 돌격을 두 번 잇는다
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
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class RoyalCommander extends Champion {

	{
		spriteClass = CitadelSprites.Commander.class;
		hp( 900 );
		defenseSkill = 26;
	}

	private static final int CHARGE = 0, SLASHES = 1, GUARD = 2;
	private int stance = 0;   //방패를 든 남은 턴

	public boolean guarding(){ return stance > 0; }

	@Override
	public int damageRoll() { return Random.NormalIntRange( 28, 42 ); }

	@Override
	public int drRoll() { return super.drRoll() + Random.NormalIntRange( 4, 8 ); }

	@Override
	protected float[] weights() {
		int d = Dungeon.level.distance( pos, enemy.pos );
		return new float[]{ d >= 2 ? 4 : 0, d <= 3 ? 3 : 1, d <= 2 ? 1.6f : 0 };
	}

	@Override
	protected boolean act() {
		if (stance > 0 && paralysed == 0){
			if (--stance > 0){
				if (sprite instanceof CitadelSprites.Commander) ((CitadelSprites.Commander) sprite).guard();
				spend( TICK );
				return true;
			}
			//방패로 크게 밀침: 두 칸 밖까지 물러설 시간을 줌
			call( "bash" );
			aim( ChampionStrike.Style.STEEL, ring( pos, 1, 2 ), 26, 40, 1 ).art( ChampionStrike.Art.BASH, pos, pos ).push( pos, 3 );
			return true;
		}
		return super.act();
	}

	@Override
	protected boolean use( int m ) {
		switch (m){
			case CHARGE:
				if (rooted || !charge()) return false;
				if (second) combo = 1;
				return true;
			case SLASHES:
				call( "slashes" );
				combo = 2;
				slash();
				return true;
			case GUARD:
				call( "guard" );
				stance = 3;
				if (sprite instanceof CitadelSprites.Commander) ((CitadelSprites.Commander) sprite).guard();
				if (Dungeon.level.heroFOV[pos]) MageFX.play( FxSheet.R_OATH, sprite.center() );
				Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.7f );
				spend( TICK );
				return true;
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) {
		if (m == CHARGE) return charge();
		slash();
		return true;
	}

	private boolean charge(){
		ArrayList<Integer> path = line( enemy.pos, 9 );
		if (path.size() < 2) return false;
		call( "charge" );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 0.9f );
		aim( ChampionStrike.Style.ROYAL, path, 36, 52, 0 ).art( ChampionStrike.Art.ROYAL_DASH, pos, end( path ) ).push( pos, 2 ).dash( path, true );
		return true;
	}

	private void slash(){
		step();
		aim( ChampionStrike.Style.ROYAL, cone( enemy.pos, 2, 130 ), 28, 42, 0 ).art( ChampionStrike.Art.ROYAL_ARC, pos, enemy.pos );
	}

	@Override
	public void onStrike( boolean hit, int from ) {
		if (sprite != null && enemy != null && (move == SLASHES || stance == 0)) sprite.attack( enemy.pos, null );
	}

	@Override
	protected int guard( int dmg, Object src ) {
		if (stance <= 0) return dmg;
		if (sprite != null && Dungeon.level.heroFOV[pos]){
			sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "blocked" ) );
			Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY );
		}
		return Math.max( 1, dmg / 4 );
	}

	@Override
	protected void onFall() { stance = 0; }

	@Override
	protected void onSecond() {
		stance = 0;
		Mob[] aides = { new RoyalKnight(), new RoyalHalberdier() };
		int w = Dungeon.level.width(), top = middle() - 8 * w;
		for (Mob k : aides){
			int at = -1;
			for (int c : ring( top, 0, 3 )) if (free( c ) && (at == -1 || Dungeon.level.distance( c, top ) < Dungeon.level.distance( at, top ))) at = c;
			if (at == -1) continue;
			k.HP = k.HT = 70;
			k.pos = at;
			k.state = k.HUNTING;
			GameScene.add( k, 1f );
			k.beckon( Dungeon.hero.pos );
			CellEmitter.get( at ).burst( Speck.factory( Speck.LIGHT ), 5 );
		}
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE );
	}

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "stance", stance );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		stance = b.getInt( "stance" );
	}
}
