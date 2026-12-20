/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//황금 향로: 금화를 태워 60턴 동안 축복
public class GoldenCenser extends GoldDevice {
	{ image = ItemSpriteSheet.GOLD_CENSER; }
	@Override protected int baseCost() { return 20; }
	@Override protected int perDepth() { return 4; }
	@Override protected float cooldown() { return 100; }
	@Override protected void apply( Hero hero ) { Buff.prolong( hero, Bless.class, 60f ); }
}
