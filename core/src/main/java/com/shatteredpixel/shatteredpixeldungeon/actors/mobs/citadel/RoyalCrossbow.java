/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 쇠뇌 기사: 쏘기 전에 화살이 날아갈 길을 한 번 겨눔 (바닥에 표시). 붙으면 짧은 칼로 싸움
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.List;

public class RoyalCrossbow extends RoyalKnight {

	{
		spriteClass = CitadelSprites.Crossbow.class;
		HP = HT = 80;
		defenseSkill = 22;
		HUNTING = new Shooting();
	}

	private int reload = 0;

	@Override
	public int damageRoll() { return Random.NormalIntRange( 16, 26 ); }

	@Override
	public int drRoll() { return super.drRoll() / 2; }

	@Override
	protected boolean shield(){ return false; }

	@Override
	protected boolean act() {
		if (!downed() && paralysed == 0 && ChampionStrike.pending( this )){
			spend( TICK );
			return true;
		}
		if (reload > 0) reload--;
		return super.act();
	}

	private class Shooting extends Mob.Hunting {
		@Override
		public boolean act( boolean enemyInFOV, boolean justAlerted ) {
			if (enemyInFOV && !isCharmedBy( enemy ) && !Dungeon.level.adjacent( pos, enemy.pos ) && Dungeon.level.distance( pos, enemy.pos ) <= 7){
				Ballistica line = new Ballistica( pos, enemy.pos, Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
				int at = line.path.indexOf( enemy.pos );
				if (at > 0 && at <= line.dist){
					enemySeen = true;
					target = enemy.pos;
					if (reload > 0){
						spend( TICK );   //그 자리에서 화살을 다시 먹임
						return true;
					}
					List<Integer> cells = line.subPath( 1, Math.min( line.dist, 8 ) );
					ChampionStrike.aim( RoyalCrossbow.this, ChampionStrike.Style.ARROW, cells, 26, 38, 0 )
							.art( ChampionStrike.Art.ARROW, pos, cells.get( cells.size() - 1 ) );
					reload = 3;
					if (sprite != null){
						sprite.turnTo( pos, enemy.pos );
						sprite.zap( enemy.pos );
						sprite.showStatus( CharSprite.WARNING, Messages.get( RoyalCrossbow.class, "aim" ) );
					}
					Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.6f, 1.4f );
					spend( TICK );
					return true;
				}
			}
			return super.act( enemyInFOV, justAlerted );
		}
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "reload", reload );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		reload = bundle.getInt( "reload" );
	}
}
