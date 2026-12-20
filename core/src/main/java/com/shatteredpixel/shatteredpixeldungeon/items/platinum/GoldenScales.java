/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//황금 저울: 금화를 달아 다음 레벨까지 필요한 경험치의 20%를 얻음
public class GoldenScales extends GoldDevice {
	{ image = ItemSpriteSheet.GOLD_SCALES; }
	@Override protected int baseCost() { return 60; }
	@Override protected int perDepth() { return 15; }
	@Override protected float cooldown() { return 250; }
	@Override protected void apply( Hero hero ) {
		hero.earnExp( Math.max( 1, Math.round( hero.maxExp() * 0.2f ) ), GoldenScales.class );
	}
}
