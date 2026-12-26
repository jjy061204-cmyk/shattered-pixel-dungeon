/*
 * Mirror Pixel Dungeon — 모래시계 '멈춘 자리' 그림: 모래로 그린 멈춘 시계판(3x3)과 공중에 멈춰 선 모래알.
 * 시간이 다시 흐르면 모래알이 바닥으로 떨어지며 흩어짐. 그림은 tools/art-src/collector/omens.py
 */
package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class StillSand extends Image {

	private static final int SIZE = 48, GRAINS = 26;
	private static final int[] TONES = { 0xFF9E743C, 0xFFCCA058, 0xFFECCC84, 0xFFFFEEBC };

	private float time = 0;
	private boolean flowing = false;

	public StillSand( int cell ){
		super( Assets.Effects.STILL_SAND );
		frame( 0, 0, SIZE, SIZE );
		PointF p = DungeonTilemap.tileCenterToWorld( cell );
		x = p.x - SIZE / 2f;
		y = p.y - SIZE / 2f;
		GameScene.groundEffect( this );
		for (int i = 0; i < GRAINS; i++) GameScene.effect( new Grain( p, i / (float) GRAINS ) );
	}

	//시간이 다시 흐름
	public void flow(){
		if (flowing) return;
		flowing = true;
		time = 0;
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		if (flowing){
			frame( SIZE * 5, 0, SIZE, SIZE );
			alpha( Math.max( 0, 1f - time / 0.45f ) );
			if (time > 0.45f) killAndErase();
			return;
		}
		frame( SIZE * Math.min( 4, (int) (time / 0.07f) ), 0, SIZE, SIZE );
	}

	//공중에 멈춰 선 모래알
	private class Grain extends ColorBlock {

		private final float ground, height, full, late;
		private float age = 0, fall = 0, speed = 0;

		Grain( PointF center, float order ){
			super( 1, 1, Random.element( new Integer[]{ TONES[0], TONES[1], TONES[2], TONES[3] } ) );
			float a = order * 6.283f + Random.Float( 0.25f ), r = 4 + 19 * (float) Math.sqrt( Random.Float() );
			x = Math.round( center.x + Math.cos( a ) * r );
			ground = Math.round( center.y + Math.sin( a ) * r * 0.9f );
			height = Random.IntRange( 3, 17 );
			full = Random.Float( 0.65f, 1f );
			late = 0.1f + Random.Float( 0.2f );
			y = ground - height;
			alpha( 0 );
		}

		@Override
		public void update(){
			super.update();
			age += Game.elapsed;
			if (!flowing){
				//흩뿌려진 모래가 솟다가 그대로 멈춤
				float k = Math.min( 1f, Math.max( 0, age - late ) / 0.22f );
				y = Math.round( ground - height * (1f - (1f - k) * (1f - k)) );
				alpha( k * full );
				if (!StillSand.this.exists) killAndErase();
				return;
			}
			speed += 160f * Game.elapsed;
			fall += speed * Game.elapsed;
			y = Math.min( ground, Math.round( ground - height + fall ) );
			if (y >= ground){
				float left = am - 4f * Game.elapsed;
				if (left <= 0) killAndErase();
				else alpha( left );
			}
		}
	}
}
