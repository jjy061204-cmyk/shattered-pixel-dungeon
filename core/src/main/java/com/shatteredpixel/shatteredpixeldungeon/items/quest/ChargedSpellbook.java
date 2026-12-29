/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 축전의 주문책: 도서관장이 남기는 합성 재료 (마탄·번개의 마법 막대 가운데 하나에, items/Synthesis)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.quest;

import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

public class ChargedSpellbook extends YogRelic {

	{
		image = ItemSpriteSheet.CHARGED_SPELLBOOK;
	}

	private static final ItemSprite.Glowing GLOW = new ItemSprite.Glowing( 0x58B8FF, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		return GLOW;
	}
}
