/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

//황금 인장: 금화를 찍어 최대 체력 30%만큼 보호막
public class GildedSeal extends GoldDevice {
	{ image = ItemSpriteSheet.GOLD_SEAL; }
	@Override protected int baseCost() { return 30; }
	@Override protected int perDepth() { return 6; }
	@Override protected float cooldown() { return 80; }
	@Override protected void apply( Hero hero ) {
		Buff.affect( hero, Barrier.class ).setShield( Math.round( hero.HT * 0.3f ) );
	}
}
