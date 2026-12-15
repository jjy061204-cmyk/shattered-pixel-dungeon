/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 큰 휩쓸기 (effects/dragon_swipe.png, tools/art-src/dragon/boss/fire.py)
 *  할퀴기: 발톱 세 개가 예고한 줄을 뒤에서 앞으로 긋고, 불티 섞인 금빛 자국이 식어 검붉은 홈으로 남음 (160x48, 9장)
 *  꼬리: 가시 돋친 꼬리 끝이 예고한 세로 줄을 위에서 아래로 휩쓺 (48x224, 9장)
 *  맞든 빗나가든 예고한 자리 전체에 그려짐. 2배 도트라 1/2로 그림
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

public class DragonSwipe extends Image {

	public static final int CLAW = 0, TAIL = 1;

	private static final int CW = 160, CH = 48, LW = 48, LH = 224, FRAMES = 9;
	private static final float FRAME_TIME = 0.045f;
	//다 그은 뒤 자국이 남아 있는 시간
	private static final float LINGER = 0.8f;

	private final TextureFilm film;
	private final int type;
	private float time = 0, delay;

	private DragonSwipe( int type, float delay ){
		super( Assets.Effects.DRAGON_SWIPE );
		this.type = type;
		this.delay = delay;
		film = new TextureFilm( texture );
		for (int f = 0; f < FRAMES; f++){
			film.add( f, f * CW, 0, (f + 1) * CW, CH );
			film.add( 100 + f, f * LW, CH, (f + 1) * LW, CH + LH );
		}
		frame( film.get( type == CLAW ? 0 : 100 ) );
		origin.set( width / 2f, height / 2f );
		visible = delay <= 0;
	}

	//할퀴기: 칸 a(뒤)에서 칸 b(앞)까지 한 줄. 바라보는 쪽으로 긋고, 위쪽 줄이면 위아래를 뒤집음
	public static void claw( int from, int to, boolean faceLeft, boolean upper, float delay ){
		if (!seen( from, to )) return;
		DragonSwipe s = new DragonSwipe( CLAW, delay );
		int w = Dungeon.level.width();
		float x0 = (from % w + 0.5f) * DungeonTilemap.SIZE, y0 = (from / w + 0.5f) * DungeonTilemap.SIZE;
		float x1 = (to % w + 0.5f) * DungeonTilemap.SIZE, y1 = (to / w + 0.5f) * DungeonTilemap.SIZE;
		float len = Math.abs( x1 - x0 ) + DungeonTilemap.SIZE;
		s.scale.set( len / CW, 0.5f );
		s.x = (x0 + x1) / 2f - CW / 2f;
		s.y = (y0 + y1) / 2f - CH / 2f;
		s.flipHorizontal = faceLeft;
		s.flipVertical = upper;
		GameScene.effect( s );
	}

	//뻗어 할퀴기(앞): 칸 a(위)에서 칸 b(아래)까지 세로 한 줄을 위에서 아래로 긋음
	public static void clawDown( int top, int bottom, boolean faceLeft, float delay ){
		if (!seen( top, bottom )) return;
		DragonSwipe s = new DragonSwipe( CLAW, delay );
		int w = Dungeon.level.width();
		float x0 = (top % w + 0.5f) * DungeonTilemap.SIZE, y0 = (top / w + 0.5f) * DungeonTilemap.SIZE;
		float y1 = (bottom / w + 0.5f) * DungeonTilemap.SIZE;
		float len = Math.abs( y1 - y0 ) + DungeonTilemap.SIZE;
		s.scale.set( len / CW, 0.5f );
		s.x = x0 - CW / 2f;
		s.y = (y0 + y1) / 2f - CH / 2f;
		s.angle = 90;
		//발톱 끝이 고룡 쪽(뒤)으로 휘게
		s.flipVertical = !faceLeft;
		GameScene.effect( s );
	}

	//꼬리: 칸 a(위)에서 칸 b(아래)까지 세로 한 줄. 휩쓴 자국이 몸 바깥쪽(뒤)으로 볼록하게
	public static void tail( int top, int bottom, boolean faceLeft, float delay ){
		if (!seen( top, bottom )) return;
		DragonSwipe s = new DragonSwipe( TAIL, delay );
		int w = Dungeon.level.width();
		float x0 = (top % w + 0.5f) * DungeonTilemap.SIZE, y0 = (top / w + 0.5f) * DungeonTilemap.SIZE;
		float y1 = (bottom / w + 0.5f) * DungeonTilemap.SIZE;
		float len = Math.abs( y1 - y0 ) + DungeonTilemap.SIZE;
		s.scale.set( 0.5f, len / LH );
		s.x = x0 - LW / 2f + (faceLeft ? 4 : -4);
		s.y = (y0 + y1) / 2f - LH / 2f;
		//그림은 오른쪽으로 볼록 → 오른쪽을 보는 고룡의 뒤는 왼쪽이라 뒤집음
		s.flipHorizontal = !faceLeft;
		GameScene.effect( s );
	}

	private static boolean seen( int a, int b ){
		if (Dungeon.level == null) return false;
		int w = Dungeon.level.width();
		int ax = a % w, ay = a / w, bx = b % w, by = b / w;
		for (int y = Math.min( ay, by ); y <= Math.max( ay, by ); y++){
			for (int x = Math.min( ax, bx ); x <= Math.max( ax, bx ); x++){
				int c = x + y * w;
				if (c >= 0 && c < Dungeon.level.length() && Dungeon.level.heroFOV[c]) return true;
			}
		}
		return false;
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
		if (f < FRAMES){
			frame( film.get( (type == CLAW ? 0 : 100) + f ) );
			alpha( 1f );
		} else {
			float l = time - FRAMES * FRAME_TIME;
			if (l >= LINGER){
				killAndErase();
				return;
			}
			alpha( 1f - l / LINGER );
		}
	}
}
