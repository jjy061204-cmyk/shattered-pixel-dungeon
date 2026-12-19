/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

public class WhetstoneCharm extends WeaponCharm {
	{
		image = ItemSpriteSheet.CHARM_WHETSTONE;
	}
	@Override
	public Kind kind() { return Kind.WHETSTONE; }
}
