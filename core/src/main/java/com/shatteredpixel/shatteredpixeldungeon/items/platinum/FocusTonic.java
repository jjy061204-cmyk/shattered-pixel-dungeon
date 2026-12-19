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

//필중: 15턴 동안 모든 공격이 반드시 맞음
public class FocusTonic extends PlatinumTonic {

	{
		image = ItemSpriteSheet.TONIC_FOCUS;
	}

	@Override
	protected void drink( Hero hero ) {
		give( hero, Sure.class, 15f );
	}

	public static class Sure extends TonicBuff {
		@Override protected Class<? extends PlatinumTonic> tonic() { return FocusTonic.class; }
		@Override protected int iconIndex() { return BuffIndicator.MARK; }
		@Override protected int tint() { return 0x9AF0FF; }
	}
}
