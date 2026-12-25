/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 나락의 마법 막대의 폭발 (12-26, 사용자 요청): 떨어진 칸과 둘레 여덟 칸을 칸 모양 그대로 타락의 입자가 채우며 넘쳐흐름
 *  원작 타락의 입자(ShadowParticle)와 같은 네모 도트를 칸마다 4x4로 빈틈없이 놓아, 가운데에서 바깥으로 밀려 번지고 가장자리부터 잦아듦. 벽에는 번지지 않음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.ColorMath;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

public class AbyssFlood extends Group {

	private static final int GRID = 4;
	private static final float DOT = DungeonTilemap.SIZE / (float) GRID, SPREAD = 0.26f, LAST = 1.45f;

	private float time = 0;

	//center에서 넘쳐 나옴. 보이는 열린 칸만
	public static void burst( int center ){
		AbyssFlood low = new AbyssFlood(), high = new AbyssFlood();
		int w = Dungeon.level.width();
		float cx = (center % w + 0.5f) * DungeonTilemap.SIZE, cy = (center / w + 0.5f) * DungeonTilemap.SIZE;
		float far = 1.5f * DungeonTilemap.SIZE;
		for (int i : PathFinder.NEIGHBOURS9){
			int c = center + i;
			if (c < 0 || c >= Dungeon.level.length() || Dungeon.level.solid[c] || !Dungeon.level.heroFOV[c]) continue;
			float left = c % w * DungeonTilemap.SIZE, top = c / w * DungeonTilemap.SIZE;
			for (int gx = 0; gx < GRID; gx++) for (int gy = 0; gy < GRID; gy++){
				float x = left + (gx + 0.5f) * DOT, y = top + (gy + 0.5f) * DOT;
				//네모꼴로 번지도록 가로·세로 가운데 먼 쪽을 거리로 셈
				float d = Math.max( Math.abs( x - cx ), Math.abs( y - cy ) ) / far;
				low.add( new Dot( x, y, d * SPREAD + Random.Float( 0.05f ), 0.72f + 0.34f * (1f - d) + Random.Float( 0.16f ), DOT + 0.6f, 0 ) );
				//겉에서 부글거리며 솟는 것
				if (Random.Int( 2 ) == 0) low.add( new Dot( x + Random.Float( -1.5f, 1.5f ), y + Random.Float( -1.5f, 1.5f ), d * SPREAD + 0.1f + Random.Float( 0.6f ), 0.3f + Random.Float( 0.25f ), Random.Float( 1.5f, 4.5f ), 1 ) );
			}
			//칸 위로 넘쳐 오르는 원작의 타락 입자
			for (int n = 0; n < 5; n++) high.add( new Dot( left + Random.Float( 1, DungeonTilemap.SIZE - 1 ), top + Random.Float( 5, DungeonTilemap.SIZE ), (i == 0 ? 0 : 0.14f) + Random.Float( 0.45f ), 0.55f + Random.Float( 0.3f ), Random.Float( 3f, 5.5f ), 2 ) );
			CellEmitter.get( c ).start( ShadowParticle.UP, 0.09f, i == 0 ? 7 : 5 );
		}
		GameScene.floorGizmo( low );
		GameScene.effectGizmo( high );
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		if (time > LAST) killAndErase();
	}

	@Override
	public boolean isVisible(){ return visible; }

	//kind 0: 칸을 채우는 바탕 / 1: 겉에서 이는 거품 / 2: 솟아오르는 것
	private static class Dot extends PixelParticle {
		private final float delay, life, big;
		private final int kind;
		//바탕이 한 빛깔로 평평해지지 않게 도트마다 다른 농담과 일렁임
		private final float shade = Random.Float( -0.34f, 0.34f ), wave = Random.Float( 6.28f );
		private float t = 0;

		Dot( float x, float y, float delay, float life, float big, int kind ){
			this.x = x - 0.5f;
			this.y = y - 0.5f;
			this.delay = delay;
			this.life = life;
			this.big = big;
			this.kind = kind;
			left = lifespan = delay + life;
			if (kind == 2) speed.set( Random.Float( -5, 5 ), Random.Float( -34, -18 ) );
			am = 0;
			size( 0 );
		}

		@Override
		public void update(){
			boolean on = t >= delay;
			if (!on){
				//아직 번져 오지 않음
				t += Game.elapsed;
				left -= Game.elapsed;
				return;
			}
			super.update();
			t += Game.elapsed;
			float p = Math.min( 1f, (t - delay) / life );
			if (kind == 0){
				//밀려올 때 보랏빛으로 밝았다가 짙은 어둠으로 가라앉고, 끝에 오그라듦
				size( big * Math.min( 1f, p * 9f ) * (p > 0.72f ? (1f - p) / 0.28f : 1f) );
				color( p < 0.16f ? ColorMath.interpolate( 0xC878F0, 0x5A1678, Math.min( 1f, p / 0.16f ) ) : ColorMath.interpolate( 0x6E1E92, 0x12001C, Math.max( 0f, Math.min( 1f, (p - 0.16f) / 0.62f + 0.22f + shade + 0.16f * (float) Math.sin( t * 11f + wave ) ) ) ) );
				am = 0.92f;
			} else if (kind == 1){
				size( big * (float) Math.sin( Math.PI * p ) );
				color( ColorMath.interpolate( 0x8A34B4, 0x2C0840, p ) );
				am = 0.9f;
			} else {
				size( big * (1f - p) );
				color( ColorMath.interpolate( 0x7C2AA4, 0x0A0010, p ) );
				am = p < 0.5f ? 0.95f : 0.95f * (1f - p) * 2f;
			}
		}
	}
}
