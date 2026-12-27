/*
 * Shattered Pixel Dungeon 모드: 현대 상점가
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//곰젤리: 말랑한 방어막
public class GummyBears extends Food {

	{
		image = ItemSpriteSheet.GUMMY_BEARS;
		energy = 50f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		Barrier b = Buff.affect( hero, Barrier.class );
		b.setShield( Math.max( 1, Math.round( hero.HT * 0.08f ) ) );
	}

	@Override
	protected float eatingTime() {
		return 1f;
	}

	@Override
	public int value() {
		return 12 * quantity;
	}
}
