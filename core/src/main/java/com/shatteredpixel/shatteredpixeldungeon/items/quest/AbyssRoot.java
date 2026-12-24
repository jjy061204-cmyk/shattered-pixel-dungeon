/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.quest;

import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//모드: 요그제바의 몸을 땅에 붙들던 뿌리 (요그제바의 전리품, 합성 재료)
public class AbyssRoot extends YogRelic {

	{
		image = ItemSpriteSheet.ABYSS_ROOT;
	}

	private static final ItemSprite.Glowing GLOW = new ItemSprite.Glowing( 0xE02858, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		return GLOW;
	}
}
