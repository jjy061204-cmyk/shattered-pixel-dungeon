/*
 * Shattered Pixel Dungeon 모드: 현대 상점가
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.modern;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//스테이크 밀키트 (조리하느라 오래 걸리는 대신 효과가 큼)
public class SteakKit extends Food {

	{
		image = ItemSpriteSheet.STEAK_KIT;
		energy = 450f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		ModernEffects.heal( hero, 0.15f );
		Buff.prolong( hero, Adrenaline.class, 10f );
	}

	@Override
	protected float eatingTime() {
		return 6f;
	}

	@Override
	public int value() {
		return 46 * quantity;
	}
}
