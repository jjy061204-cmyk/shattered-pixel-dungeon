/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대 슬라임 그림: 원작 슬라임 그림을 두 배 크기로 다시 찍은 것 (28x24)
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.watabou.noosa.TextureFilm;

public class GiantSlimeSprite extends MobSprite {

	public GiantSlimeSprite() {
		super();

		texture( "sprites/giant_slime.png" );

		TextureFilm frames = new TextureFilm( texture, 28, 24 );

		idle = new Animation( 3, true );
		idle.frames( frames, 0, 1, 1, 0 );

		run = new Animation( 8, true );
		run.frames( frames, 0, 2, 3, 3, 2, 0 );

		attack = new Animation( 12, false );
		attack.frames( frames, 2, 3, 4, 6, 5 );

		die = new Animation( 10, false );
		die.frames( frames, 0, 5, 6, 7 );

		play( idle );
	}

	@Override
	public int blood() {
		return 0xFF88CC44;
	}
}
