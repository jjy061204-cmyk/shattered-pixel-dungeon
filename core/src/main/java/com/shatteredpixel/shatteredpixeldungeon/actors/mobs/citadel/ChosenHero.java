/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용사 (결투자·마법 기사): 영웅처럼 싸우는 적 — 십자 베기, 돌진 베기와 회전 베기, 화염 물약. 한 번은 치유 물약을 마시고, 한 번은 앙크로 되살아남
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
import com.shatteredpixel.shatteredpixeldungeon.effects.Flare;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.SpellSprite;
import com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfLiquidFlame;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;

import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class ChosenHero extends Champion {

	{
		spriteClass = CitadelSprites.ChosenHero.class;
		hp( 800 );
		defenseSkill = 27;
	}

	private static final int CROSS = 0, RUSH = 1, FLASK = 2, DRINK = 3;
	private boolean drunk = false, ankh = false;

	//앙크는 영웅에게 건네줌
	@Override
	protected void onFriend() { drunk = ankh = true; }

	@Override
	public int damageRoll() { return Random.NormalIntRange( 26, 40 ); }

	@Override
	protected float[] weights() {
		int d = Dungeon.level.distance( pos, enemy.pos );
		if (!drunk && second && HP < HT * 0.3f) return new float[]{ 0, 0, 0, 1 };
		return new float[]{ d <= 3 ? 3 : 0, d >= 2 ? 3 : 0, d >= 2 ? 2 : 0, 0 };
	}

	@Override
	protected boolean use( int m ) {
		switch (m){
			case CROSS:
				call( "cross" );
				combo = second ? 2 : 1;
				cross( true );
				return true;
			case RUSH: {
				if (rooted) return false;
				ArrayList<Integer> path = line( enemy.pos, 8 );
				if (path.size() < 2) return false;
				call( "rush" );
				combo = 1;
				aim( ChampionStrike.Style.STEEL, path, 32, 46, 0 ).art( ChampionStrike.Art.LANCE, pos, end( path ) ).dash( path, true );
				return true;
			}
			case FLASK:
				call( "flask" );
				cast();
				if (Dungeon.level.heroFOV[pos]) ((MissileSprite) sprite.parent.recycle( MissileSprite.class )).reset( pos, enemy.pos, new PotionOfLiquidFlame(), null );
				aim( ChampionStrike.Style.FIRE, ring( enemy.pos, 0, second ? 2 : 1 ), 20, 30, second ? 1 : 0 );
				return true;
			case DRINK:
				drunk = true;
				call( "drink" );
				yell( Messages.get( this, "drink_yell" ) );
				int heal = Math.min( HT / 2 - HP, HT / 7 );
				if (heal > 0) HP += heal;
				if (sprite != null){
					sprite.emitter().burst( Speck.factory( Speck.HEALING ), 5 );
					sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				}
				Sample.INSTANCE.play( Assets.Sounds.DRINK );
				spend( 2 * TICK );
				return true;
		}
		return false;
	}

	@Override
	protected boolean beat( int m, int left ) {
		if (m == CROSS){
			cross( left == 0 && second );
			return true;
		}
		if (m != RUSH) return false;
		call( "spin" );
		aim( ChampionStrike.Style.STEEL, ring( pos, 1, second ? 2 : 1 ), 28, 42, second ? 1 : 0 ).art( ChampionStrike.Art.SPIN, pos, pos );
		return true;
	}

	private void cross( boolean straight ){
		step();
		aim( ChampionStrike.Style.ROYAL, rays( pos, 4, straight, !straight ), 30, 44, 0 ).art( ChampionStrike.Art.CROSS, pos, pos );
	}

	@Override
	public void onStrike( boolean hit, int from ) {
		if (sprite != null && enemy != null && move != FLASK) sprite.attack( enemy.pos, null );
	}

	@Override
	public boolean isAlive() {
		if (HP <= 0 && second && !ankh && buffs() != null){
			ankh = true;
			HP = HT / 5;
			combo = 0;
			wait = 2;
			if (sprite != null && sprite.parent != null){
				SpellSprite.show( this, SpellSprite.ANKH );
				new Flare( 5, 16 ).color( 0xFFFF00, true ).show( sprite, 3f );
				Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
				yell( Messages.get( this, "ankh" ) );
			}
		}
		return super.isAlive();
	}

	@Override
	public void storeInBundle( Bundle b ) {
		super.storeInBundle( b );
		b.put( "drunk", drunk );
		b.put( "ankh", ankh );
	}

	@Override
	public void restoreFromBundle( Bundle b ) {
		super.restoreFromBundle( b );
		drunk = b.getBoolean( "drunk" );
		ankh = b.getBoolean( "ankh" );
	}
}
