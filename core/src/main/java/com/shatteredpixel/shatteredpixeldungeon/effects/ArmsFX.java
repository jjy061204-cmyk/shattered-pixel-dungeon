/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 동양풍 무기·합성 장비의 타격 이펙트 — 평타마다가 아니라 그 무기의 효과가 터졌을 때만 뜸
 *  effects/arms_fx.png 48칸 7장, 원작 도트와 같은 굵기 1배 (tools/art-src/eastern/fx.py)
 *  참격은 0·45·90도 셋을 따로 찍어 두고 나머지 방향은 뒤집어 씀
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.PointF;

public class ArmsFX extends Image {

	//참격 (줄 셋씩)
	public static final int STEEL = 0, AMBER = 3, GHOST = 6, DRAGON = 9, WIND = 12;
	//몸 둘레 (줄 하나)
	public static final int WIND_RING = 15, SPIN = 16, RUNE = 17;
	private static final int STAR = 18;
	//침식이 터짐·지진·빛과 어둠의 폭발·나락의 폭발 (줄 하나)
	public static final int ROOTS = 19, QUAKE = 20, POLAR = 21, ABYSS = 22;

	//사인검: 범의 발톱 (참격처럼 줄 셋)
	public static final int TIGER = 23;
	//명멸검: 빛의 참격을 어둠의 참격이 꺼뜨림 (줄 셋)
	public static final int FLICKER = 26;

	private static final int SIZE = 48, FRAMES = 7;
	private static final float FRAME_TIME = 0.045f;

	private final int row;
	private float time = 0;

	private ArmsFX( int row, PointF at, boolean flipX, boolean flipY ){
		super( Assets.Effects.ARMS_FX );
		this.row = row;
		flipHorizontal = flipX;
		flipVertical = flipY;
		set( 0 );
		x = PixelScene.align( Camera.main, at.x - SIZE / 2f );
		y = PixelScene.align( Camera.main, at.y - SIZE / 2f );
		GameScene.effect( this );
	}

	private void set( int f ){
		frame( f * SIZE, row * SIZE, SIZE, SIZE );
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		int f = (int) (time / FRAME_TIME);
		if (f >= FRAMES) killAndErase();
		else set( f );
	}

	private static boolean seen( CharSprite s ){
		return s != null && s.visible && s.parent != null;
	}

	//맞은 이를 때린 쪽에서 가르는 참격
	public static void slash( int kind, CharSprite from, CharSprite to ){
		if (!seen( to )) return;
		PointF at = to.center();
		float dx = from == null ? 1 : at.x - from.center().x, dy = from == null ? 0 : at.y - from.center().y;
		double deg = Math.toDegrees( Math.atan2( Math.abs( dy ), Math.abs( dx ) ) );
		int turn = deg < 22.5 ? 0 : deg < 67.5 ? 1 : 2;
		new ArmsFX( kind + turn, at, dx < 0, dy < 0 );
	}

	//떨어진 적을 꿰뚫는 찌르기 (가는 은빛 창)
	public static void thrust( CharSprite from, CharSprite to ){
		if (seen( to ) && from != null) ArcaneBowFX.thrust( from.center(), to );
	}

	public static void ring( int kind, CharSprite at ){
		if (seen( at )) new ArmsFX( kind, at.center(), false, false );
	}

	//칸 위에 (그 자리의 적이 쓰러졌을 수 있을 때)
	public static void cell( int kind, int cell ){
		if (Dungeon.level.heroFOV[cell]) new ArmsFX( kind, DungeonTilemap.tileCenterToWorld( cell ), false, false );
	}

	public static void hit( CharSprite at ){
		if (seen( at )) new ArmsFX( STAR, at.center(), false, false );
	}
}
