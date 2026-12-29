/*
 * Mirror Pixel Dungeon — 풍요의 뿔 '삼키는 뿔' 그림: 적의 모습이 작아지며 뿔 속으로 빨려 들어감.
 * 게임 안의 적과는 이어지지 않는 그림만의 복사본
 */
package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

public class SwallowFX extends Image {

	private static final float PULL = 0.42f;

	private final PointF from, to, size;
	private final CharSprite eater;
	private float time = 0;

	private Callback gulped;

	//gulped: 다 삼킨 순간 (그림을 보여 줄 수 없으면 곧바로)
	public static void show( CharSprite prey, CharSprite eater, Callback gulped ){
		if (prey == null || !prey.visible || prey.parent == null){
			if (gulped != null) gulped.call();
			return;
		}
		SwallowFX fx = new SwallowFX( prey, eater );
		fx.gulped = gulped;
		GameScene.effect( fx );
	}

	private SwallowFX( CharSprite prey, CharSprite eater ){
		super();
		flipHorizontal = prey.flipHorizontal;
		copy( prey );
		scale = new PointF( prey.scale.x, prey.scale.y );
		resetColor();
		size = new PointF( scale.x, scale.y );
		origin.set( width / 2f, height / 2f );
		from = prey.center();
		to = eater.center();
		this.eater = eater;
		put( 0 );
	}

	private void put( float p ){
		//처음엔 버티다가 순식간에 빨려 들어감. 다가갈수록 길쭉하게 늘어남
		float k = p * p * p;
		float shake = p < 0.45f ? (float) Math.sin( p * 70f ) * 0.8f : 0;
		float shrink = 1f - 0.9f * k;
		scale.set( size.x * shrink * (1f - 0.25f * p), size.y * shrink * (1f + 0.15f * p) );
		x = from.x + (to.x - from.x) * k + shake - width / 2f;
		y = from.y + (to.y - from.y) * k - height / 2f;
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		if (time >= PULL){
			if (eater.parent != null) eater.emitter().burst( Speck.factory( Speck.STEAM ), 3 );
			killAndErase();
			if (gulped != null) gulped.call();
			return;
		}
		put( time / PULL );
	}
}
