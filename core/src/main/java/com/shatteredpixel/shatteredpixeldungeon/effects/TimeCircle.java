/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 요그제바 분체가 바닥에 그린 시간의 원 (12-28): 어디까지가 원인지 한눈에 보이게 3x3 타일에 시계판을 깖
 *  느린 원 = 보라, 바늘이 느리게 거꾸로 / 빠른 원 = 하늘빛, 바늘이 빠르게. 그림은 tools/art-src/fragment/arena.py
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.TimeField;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;

public class TimeCircle extends Image {

	private static final int SIZE = 48, FRAMES = 8;

	private final int cell;
	private final boolean fast;
	private float time = 0, shown = 0;
	private int now = -1;

	private TimeCircle( int cell, boolean fast ){
		super( Assets.Effects.TIME_CIRCLE );
		this.cell = cell;
		this.fast = fast;
		PointF p = DungeonTilemap.tileCenterToWorld( cell );
		x = p.x - SIZE / 2f;
		y = p.y - SIZE / 2f;
		set( 0 );
		alpha( 0 );
	}

	public static void draw( final int cell, final boolean fast ){
		Game.runOnRenderThread( new Callback() {
			@Override
			public void call() {
				GameScene.floorEffect( new TimeCircle( cell, fast ) );
			}
		} );
	}

	//이어 하기: 남아 있는 원의 한가운데(둘레 여덟 칸도 원인 칸)를 찾아 다시 그림
	public static void restore(){
		for (int k = 0; k < 2; k++){
			Class<? extends Blob> type = k == 1 ? TimeField.Fast.class : TimeField.Slow.class;
			Blob b = Dungeon.level.blobs.get( type );
			if (b == null || b.volume <= 0 || b.cur == null) continue;
			for (int i = Dungeon.level.width(); i < Dungeon.level.length() - Dungeon.level.width(); i++){
				boolean mid = b.cur[i] > 0;
				for (int n : PathFinder.NEIGHBOURS8) if (mid && b.cur[i + n] <= 0) mid = false;
				if (mid) draw( i, k == 1 );
			}
		}
	}

	private void set( int f ){
		if (f == now) return;
		now = f;
		frame( f * SIZE, fast ? SIZE : 0, SIZE, SIZE );
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		set( (int) (time * (fast ? 11 : 2.2f)) % FRAMES );
		boolean on = Dungeon.level != null && cell < Dungeon.level.length()
				&& Blob.volumeAt( cell, fast ? TimeField.Fast.class : TimeField.Slow.class ) > 0;
		if (on || time < 0.5f) shown = Math.min( 1, shown + Game.elapsed * 4 );
		else shown -= Game.elapsed * 3;
		if (shown <= 0 && time > 0.5f) killAndErase();
		else alpha( Math.max( 0, shown ) );
	}
}
