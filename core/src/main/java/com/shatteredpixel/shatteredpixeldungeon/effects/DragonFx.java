/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 공격 이펙트 (effects/dragon_fx.png, tools/art-src/dragon/boss/fx.py)
 *  32x32 칸을 1/2배로 그려 한 칸 크기, 6프레임 x 7줄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.TextureFilm;

public class DragonFx extends Image {

	public static final int BITE = 0, CLAW = 1, WIND = 2, TAIL = 3, SLAM = 4, EMBER = 5, SHATTER = 6;

	private static final int SIZE = 32;
	private static final int FRAMES = 6;
	private static final float FRAME_TIME = 0.055f;

	private final TextureFilm film;

	private final int row;
	private float delay;
	private float time = 0;

	public DragonFx( int row, float delay ) {
		super( Assets.Effects.DRAGON_FX );
		film = new TextureFilm( texture, SIZE, SIZE );
		this.row = row;
		this.delay = delay;
		frame( film.get( row * FRAMES ) );
		scale.set( 0.5f );
		origin.set( SIZE / 2f );
		visible = delay <= 0;
	}

	//칸 가운데에 띄움. flipX: 왼쪽을 볼 때 뒤집기, flipY: 아래로 미는 바람 등
	public static DragonFx show( int type, int cell, boolean flipX, boolean flipY, float delay ){
		if (cell < 0 || Dungeon.level == null || cell >= Dungeon.level.length()) return null;
		if (!Dungeon.level.heroFOV[cell]) return null;
		DragonFx fx = new DragonFx( type, delay );
		fx.flipHorizontal = flipX;
		fx.flipVertical = flipY;
		float cx = (cell % Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE;
		float cy = (cell / Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE;
		//scale 은 origin 기준이라 원래 크기의 가운데가 칸 가운데에 오게 둠
		fx.x = cx - SIZE / 2f;
		fx.y = cy - SIZE / 2f;
		GameScene.effect( fx );
		return fx;
	}

	public static DragonFx show( int type, int cell ){
		return show( type, cell, false, false, 0 );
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
		int f = (int)(time / FRAME_TIME);
		if (f >= FRAMES){
			killAndErase();
			return;
		}
		frame( film.get( row * FRAMES + f ) );
	}
}
