/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 불길 혀 한 가닥 (effects/dragon_flame.png, tools/art-src/dragon/boss/fire.py)
 *  12x20 도트 8장 x 3줄: 갈래진 불길이 치솟았다가 끝이 찢기며 연기로 사그라짐
 *  칸마다 여러 가닥을 겹쳐 피워서 '용의 불'을 그림 (블롭 DragonFlame, 불꽃 혀·불씨탄·브레스)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.Random;

public class DragonFlameTongue extends Image {

	public static final int W = 12, H = 20, FRAMES = 8;

	private TextureFilm film;
	private int variant;
	private float time, delay, rise, frameTime;
	//true 면 다 타면 그룹에서 지움 (이미터 밖에서 혼자 쓸 때)
	private boolean erase = false;

	public DragonFlameTongue() {
		super( Assets.Effects.DRAGON_FLAME );
		film = new TextureFilm( texture, W, H );
		origin.set( W / 2f, H );
		frame( film.get( 0 ) );
	}

	//(x, y): 불길 밑동 가운데 (월드 좌표)
	public DragonFlameTongue reset( float x, float y, float delay, float scl ) {
		revive();
		variant = Random.Int( 3 );
		this.x = x - W / 2f;
		this.y = y - H;
		this.delay = delay;
		time = 0;
		rise = Random.Float( 3f, 9f );
		frameTime = Random.Float( 0.055f, 0.075f );
		scale.set( scl );
		flipHorizontal = Random.Int( 2 ) == 0;
		frame( film.get( variant * FRAMES ) );
		alpha( 1f );
		visible = delay <= 0;
		erase = false;
		return this;
	}

	public DragonFlameTongue eraseWhenDone(){
		erase = true;
		return this;
	}

	@Override
	public void update() {
		super.update();
		if (delay > 0){
			delay -= Game.elapsed;
			if (delay > 0) return;
			visible = true;
		}
		time += Game.elapsed;
		int f = (int)(time / frameTime);
		if (f >= FRAMES){
			if (erase) killAndErase();
			else kill();
			return;
		}
		frame( film.get( variant * FRAMES + f ) );
		y -= rise * Game.elapsed;
		alpha( f >= 6 ? 0.8f : 1f );
	}
}
