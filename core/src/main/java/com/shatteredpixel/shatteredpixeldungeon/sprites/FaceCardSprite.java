/*
 * Shattered Pixel Dungeon 모드: 도박사 '야바위'의 엎어 둔 카드 (12-29)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.noosa.TextureFilm;

public class FaceCardSprite extends MobSprite {

	public FaceCardSprite() {
		super();
		texture( Assets.Sprites.FACE_CARD );
		TextureFilm frames = new TextureFilm( texture, 14, 16 );

		idle = new Animation( 6, true );
		idle.frames( frames, 0, 0, 0, 1, 2, 3 );
		run = idle.clone();
		attack = idle.clone();
		zap = idle.clone();

		die = new Animation( 14, false );
		die.frames( frames, 4, 5, 6, 7, 7, 7, 7 );

		play( idle );
	}

	//종이라 피가 튀지 않음
	@Override
	public int blood() {
		return 0xFFFAF6EC;
	}
}
