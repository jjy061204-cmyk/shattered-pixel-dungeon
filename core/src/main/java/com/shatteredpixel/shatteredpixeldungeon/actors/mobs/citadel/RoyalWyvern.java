/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용기사의 비룡: 주인이 뛰어내린 뒤 따로 날아다니며 내리찍고 불을 뿜음. 용기사가 쓰러지면 하늘로 달아남
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.ConeAOE;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;

import com.watabou.noosa.tweeners.AlphaTweener;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class RoyalWyvern extends Mob implements Champion.Follower {

	{
		spriteClass = CitadelSprites.Wyvern.class;
		HP = HT = 300;
		defenseSkill = 24;
		EXP = 0;
		maxLvl = -2;
		flying = true;
		viewDistance = 12;
		HUNTING = new Hunt();

		properties.add( Property.BOSS_MINION );
	}

	private int wait = 2;
	private boolean breath = false;

	@Override
	public int damageRoll() { return Random.NormalIntRange( 20, 32 ); }

	@Override
	public int attackSkill( Char target ) { return 38; }

	@Override
	public int drRoll() { return super.drRoll() + Random.NormalIntRange( 0, 12 ); }

	@Override
	protected boolean act() {
		if (paralysed == 0 && ChampionStrike.pending( this )){
			spend( TICK );
			return true;
		}
		if (wait > 0) wait--;
		return super.act();
	}

	private class Hunt extends Mob.Hunting {
		@Override
		public boolean act( boolean enemyInFOV, boolean justAlerted ) {
			if (enemyInFOV && wait <= 0 && !isCharmedBy( enemy ) && Dungeon.level.distance( pos, enemy.pos ) <= 7){
				enemySeen = true;
				target = enemy.pos;
				wait = 4;
				breath = !breath;
				if (breath){
					ArrayList<Integer> cells = new ArrayList<>();
					ConeAOE cone = new ConeAOE( new Ballistica( pos, enemy.pos, Ballistica.WONT_STOP ), 6, 45, Ballistica.STOP_TARGET | Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
					for (int c : cone.cells) if (c != pos && Champion.floor( c )) cells.add( c );
					ChampionStrike.aim( RoyalWyvern.this, ChampionStrike.Style.FIRE, cells, 20, 30, 0 ).art( ChampionStrike.Art.BREATH, pos, enemy.pos );
				} else {
					ChampionStrike.aim( RoyalWyvern.this, ChampionStrike.Style.STEEL, Champion.ring( enemy.pos, 0, 1 ), 24, 36, 0 ).art( ChampionStrike.Art.LAND, pos, enemy.pos ).leap( enemy.pos );
				}
				if (sprite != null){
					sprite.turnTo( pos, enemy.pos );
					sprite.showStatus( CharSprite.WARNING, Messages.get( Dragoon.class, breath ? "breath" : "swoop" ) );
				}
				spend( ChampionStrike.fairDelay() );
				return true;
			}
			return super.act( enemyInFOV, justAlerted );
		}
	}

	@Override
	public void scatter() {
		final CharSprite s = sprite;
		destroy();
		if (s == null) return;
		if (s.parent == null || !s.visible){
			s.killAndErase();
			return;
		}
		s.speed.y = -60;
		s.parent.add( new AlphaTweener( s, 0, 1.2f ){
			@Override
			protected void onComplete() {
				super.onComplete();
				s.killAndErase();
			}
		} );
	}

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "wait", wait );
		b.put( "breath", breath );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		wait = b.getInt( "wait" );
		breath = b.getBoolean( "breath" );
	}
}
