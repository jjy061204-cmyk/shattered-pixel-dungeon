/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//황금 모래시계: 금모래를 흘려 12턴 동안 가속
public class GoldenHourglass extends GoldDevice {
	{ image = ItemSpriteSheet.GOLD_HOURGLASS; }
	@Override protected int baseCost() { return 35; }
	@Override protected int perDepth() { return 7; }
	@Override protected float cooldown() { return 120; }
	@Override protected void apply( Hero hero ) { Buff.prolong( hero, Haste.class, 12f ); }
}
