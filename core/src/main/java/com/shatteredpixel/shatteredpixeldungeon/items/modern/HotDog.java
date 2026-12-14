/*
 * Shattered Pixel Dungeon 모드: 영화관 매점
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//핫도그: 든든한 한 끼, 체력을 꽤 회복
public class HotDog extends Food {

	{
		image = ItemSpriteSheet.HOTDOG;
		energy = 250f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		ModernEffects.heal( hero, 0.15f );
	}

	@Override
	public int value() {
		return 18 * quantity;
	}
}
