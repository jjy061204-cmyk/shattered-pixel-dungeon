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

//배수진: 15턴 동안 체력이 1 밑으로 떨어지지 않음
public class LastStandTonic extends PlatinumTonic {

	{
		image = ItemSpriteSheet.TONIC_LASTSTAND;
	}

	@Override
	protected void drink( Hero hero ) {
		give( hero, Stand.class, 15f );
	}

	public static class Stand extends TonicBuff {
		@Override protected Class<? extends PlatinumTonic> tonic() { return LastStandTonic.class; }
		@Override protected int iconIndex() { return BuffIndicator.BERSERK; }
		@Override protected int tint() { return 0xFF4A4A; }
	}
}
