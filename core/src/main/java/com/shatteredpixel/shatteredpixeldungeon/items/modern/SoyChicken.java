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

//간장치킨: 짭조름하고 방어막을 얻음
public class SoyChicken extends Food {

	{
		image = ItemSpriteSheet.SOY_CHICKEN;
		energy = 300f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		ModernEffects.heal( hero, 0.1f );
		Barrier b = Buff.affect( hero, Barrier.class );
		b.setShield( Math.max( 1, Math.round( hero.HT * 0.15f ) ) );
	}

	@Override
	public int value() {
		return 30 * quantity;
	}
}
