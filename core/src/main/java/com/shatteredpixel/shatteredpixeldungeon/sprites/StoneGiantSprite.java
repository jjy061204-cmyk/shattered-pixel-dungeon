/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 대지학파가 불러내는 바위 거인 (12-26): 원작 골렘의 몸과 동작에 흙빛 (tools/art-src/another/stone_giant.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.noosa.TextureFilm;

public class StoneGiantSprite extends MobSprite {

	public StoneGiantSprite(){
		super();
		texture( Assets.Sprites.STONE_GIANT );
		TextureFilm frames = new TextureFilm( texture, 17, 19 );

		idle = new Animation( 4, true );
		idle.frames( frames, 0, 1 );

		run = new Animation( 12, true );
		run.frames( frames, 2, 3, 4, 5 );

		attack = new Animation( 10, false );
		attack.frames( frames, 6, 7, 8 );

		die = new Animation( 15, false );
		die.frames( frames, 9, 10, 11, 12, 13 );

		play( idle );
	}

	@Override
	public int blood(){ return 0xFFB2966C; }
}
