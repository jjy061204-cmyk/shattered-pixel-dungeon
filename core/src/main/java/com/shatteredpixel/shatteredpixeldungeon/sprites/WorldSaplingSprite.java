/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 뿔: 붉은 고룡이 쓰러지며 하나 남기는 합성 재료 (장검·특대검·화염 폭발의 마법 막대 가운데 하나에)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;

//모드: 세계수의 새싹 — 원작 연꽃과 같은 칸 (tools/art-src/relics/relic_icons.py)
public class WorldSaplingSprite extends LotusSprite {

	public WorldSaplingSprite() {
		super();
		texture( Assets.Sprites.WORLD_SAPLING );
		play( idle, true );
	}
}
