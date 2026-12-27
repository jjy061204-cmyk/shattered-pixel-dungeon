/*
 * Shattered Pixel Dungeon 모드: 현대 상점가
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

//크림 파스타 밀키트 (조리하느라 오래 걸리는 대신 효과가 큼)
public class CreamPastaKit extends Food {

	{
		image = ItemSpriteSheet.CREAM_PASTA_KIT;
		energy = 400f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		ModernEffects.heal( hero, 0.3f );
	}

	@Override
	protected float eatingTime() {
		return 6f;
	}

	@Override
	public int value() {
		return 40 * quantity;
	}
}
