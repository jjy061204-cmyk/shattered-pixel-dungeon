/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 미늘창 기사: 두 칸 떨어진 적까지 찌름
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CitadelSprites;
import com.watabou.utils.Random;

public class RoyalHalberdier extends RoyalKnight {

	{
		spriteClass = CitadelSprites.Halberdier.class;
		HP = HT = 95;
		defenseSkill = 22;
	}

	@Override
	public int damageRoll() { return Random.NormalIntRange( 24, 40 ); }

	@Override
	public int drRoll() { return super.drRoll() * 3 / 4; }

	@Override
	protected boolean shield(){ return false; }

	@Override
	protected boolean canAttack( Char enemy ) {
		return super.canAttack( enemy )
				|| Dungeon.level.distance( pos, enemy.pos ) == 2 && new Ballistica( pos, enemy.pos, Ballistica.PROJECTILE ).collisionPos == enemy.pos;
	}
}
