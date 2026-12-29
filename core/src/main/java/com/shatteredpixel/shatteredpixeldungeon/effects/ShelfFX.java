/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대한 도서관: 레일을 타고 미끄러지거나 위에서 내려앉는 책장 한 칸 (다 움직이면 지도의 책장 그림으로 바뀜)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.LibrarySprites;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.Comparator;

public class ShelfFX extends Image {

	private static final float TIME = 0.38f;

	private final int cell;
	private final float x0, y0, x1, y1;
	private final boolean fall;
	private float time = 0;

	private ShelfFX( int from, int to, boolean fall ){
		super( Assets.Effects.LIBRARY_SHELF );
		int w = Dungeon.level.width();
		cell = to;
		this.fall = fall;
		x1 = to % w * 16;
		y1 = to / w * 16 - 8;
		x0 = fall ? x1 : from % w * 16;
		y0 = fall ? y1 - 34 : from / w * 16 - 8;
		x = x0;
		y = y0;
	}

	@Override
	public void update() {
		super.update();
		time += Game.elapsed;
		float t = Math.min( 1, time / TIME );
		//처음에 천천히 움직이기 시작해 끝에서 덜컥 멈춤
		float k = t * t;
		x = PixelScene.align( x0 + (x1 - x0) * k );
		y = PixelScene.align( y0 + (y1 - y0) * k );
		if (fall) alpha( Math.min( 1, t * 2 ) );
		if (t >= 1){
			GameScene.updateMap( cell );
			if (visible && cell < Dungeon.level.heroFOV.length) CellEmitter.bottom( cell ).burst( Speck.factory( Speck.DUST ), 2 );
			killAndErase();
		}
	}

	//움직이기 전에 그 자리에서 덜컹거리는 책장 한 칸
	private static class Rattle extends Image {
		private final float bx, by;
		private final int dx, dy;
		private final ChampionStrike until;
		private float time = 0;

		Rattle( int cell, int step, ChampionStrike until ){
			super( Assets.Effects.LIBRARY_SHELF );
			int w = Dungeon.level.width();
			bx = x = cell % w * 16;
			by = y = cell / w * 16 - 8;
			dx = step == 1 ? 1 : step == -1 ? -1 : 0;
			dy = step == w ? 1 : step == -w ? -1 : 0;
			this.until = until;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			//앞으로 두 번 들썩이고 잠깐 멎음
			int k = (int) (time * 12) % 10;
			int push = k == 1 || k == 4 ? 2 : k == 0 || k == 2 || k == 3 || k == 5 ? 1 : 0;
			if (dx == 0 && dy == 0){
				x = bx + (k < 6 ? (k % 2 == 0 ? -1 : 1) : 0);
			} else {
				x = bx + dx * push;
				y = by + dy * push;
			}
			if (!until.armed()) killAndErase();
		}
	}

	//cells: {책장 칸, 갈 쪽(0 = 제자리에서 흔들림)}
	public static void brace( ArrayList<int[]> cells, ChampionStrike until ){
		Collections.sort( cells, new Comparator<int[]>() {
			@Override
			public int compare( int[] a, int[] b ) { return a[0] - b[0]; }
		} );
		for (int[] c : cells) if (Dungeon.level.heroFOV[c[0]]) GameScene.effect( new Rattle( c[0], c[1], until ) );
	}

	private static void play( ArrayList<ShelfFX> all ){
		if (all.isEmpty()) return;
		//아래쪽 책장이 위쪽 책장을 가리게
		Collections.sort( all, new Comparator<ShelfFX>() {
			@Override
			public int compare( ShelfFX a, ShelfFX b ) { return Float.compare( a.y1, b.y1 ); }
		} );
		for (ShelfFX f : all) GameScene.effect( f );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 1.2f );
		PixelScene.shake( 2, 0.4f );
	}

	//trips: {떠난 칸, 멈추는 칸}
	public static void slide( ArrayList<int[]> trips ){
		ArrayList<ShelfFX> all = new ArrayList<>();
		for (int[] t : trips){
			if (Dungeon.level.heroFOV[t[0]] || Dungeon.level.heroFOV[t[1]]) all.add( new ShelfFX( t[0], t[1], false ) );
			else GameScene.updateMap( t[1] );
		}
		play( all );
	}

	public static void land( Collection<Integer> cells ){
		ArrayList<ShelfFX> all = new ArrayList<>();
		for (int c : cells){
			if (Dungeon.level.heroFOV[c]){
				all.add( new ShelfFX( c, c, true ) );
				LibrarySprites.pages( c, 1 );
			} else GameScene.updateMap( c );
		}
		play( all );
	}
}
