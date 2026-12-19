/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점의 영약
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;

//행운: 150턴 동안 쓰러뜨린 적이 금화를 떨어뜨림
public class FortuneTonic extends PlatinumTonic {

	{
		image = ItemSpriteSheet.TONIC_FORTUNE;
	}

	@Override
	protected void drink( Hero hero ) {
		give( hero, Luck.class, 150f );
	}

	public static class Luck extends TonicBuff {
		@Override protected Class<? extends PlatinumTonic> tonic() { return FortuneTonic.class; }
		@Override protected int iconIndex() { return BuffIndicator.UPGRADE; }
		@Override protected int tint() { return 0xFFD84A; }
	}
}
