/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도박사의 카드덱 이펙트
 *  - 던질 때: 손끝에서 카드 빛이 번쩍, 날아가는 카드 뒤로 카드 색 반짝이 꼬리
 *  - 맞을 때: 카드 색 빛살 + 반짝이 폭발 + 맞은 자리 위로 커다란 카드가 떠올라 사라짐 (센 카드는 화면 흔들림)
 *  - 자신에게 쓸 때: 머리 위로 카드가 떠올라 빙글 돌며 빛나고, 몸 둘레에 반짝이가 돎
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Visual;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class CardFX {

	// ── 반짝이 입자 ──
	public static class Glint extends PixelParticle.Shrinking {
		public void reset( float x, float y, int color, float spd, float life ){
			revive();
			this.x = x;
			this.y = y;
			color( Random.Int( 3 ) == 0 ? 0xFFFFFF : color );
			size = Random.Float( 1.5f, 3f );
			left = lifespan = life;
			speed.polar( Random.Float( PointF.PI2 ), spd );
			acc.set( 0, 0 );
		}
	}

	private static Emitter.Factory glints( final int color, final float spd, final float life ){
		return new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((Glint) emitter.recycle( Glint.class )).reset( x, y, color, Random.Float( spd * 0.4f, spd ), Random.Float( life * 0.6f, life ) );
			}
			@Override
			public boolean lightMode() {
				return true;
			}
		};
	}

	// ── 날아가는 카드의 꼬리 ──
	public static class Trail extends Emitter {
		private final Visual target;
		public Trail( Visual target, int color ){
			this( target, color, 8f, 0.35f, 0.012f );
		}
		//spd 0 + 짧은 수명 + 촘촘한 간격 = 날아간 자리에 일자로 남는 잔상
		public Trail( Visual target, int color, float spd, float life, float interval ){
			this.target = target;
			pour( glints( color, spd, life ), interval );
			autoKill = false;
		}
		@Override
		public void update() {
			if (target == null || !target.alive || target.parent == null){
				on = false;
				if (countLiving() == 0){
					killAndErase();
					return;
				}
			} else {
				pos( target.x + target.width() / 2f - 1, target.y + target.height() / 2f - 1, 2, 2 );
			}
			super.update();
		}
	}

	// ── 떠올라 커지며 사라지는 큰 카드 ──
	public static class Ghost extends ItemSprite {
		private float life, time;
		private final float rise, grow, spin;
		private final int color;
		public Ghost( PointF at, int color, float duration, float rise, float grow, float spin ){
			super( ItemSpriteSheet.TAROT_CARD );
			this.color = color;
			life = duration;
			time = 0;
			this.rise = rise;
			this.grow = grow;
			this.spin = spin;
			originToCenter();
			x = at.x - width / 2f;
			y = at.y - height / 2f;
			scale.set( 1f );
			hardlight( color );
		}
		@Override
		public void update() {
			super.update();
			time += Game.elapsed;
			float p = Math.min( 1f, time / life );
			scale.set( 1f + grow * p );
			y -= rise * Game.elapsed / life;
			angle += spin * Game.elapsed;
			//처음엔 카드 그대로, 갈수록 카드 색 빛으로 바래며 사라짐
			if (p < 0.35f){
				resetColor();
				tint( color, p / 0.35f * 0.5f );
				alpha( 1f );
			} else {
				hardlight( color );
				alpha( 1f - (p - 0.35f) / 0.65f );
			}
			if (time >= life) killAndErase();
		}
	}

	// ── 바깥에서 부르는 것들 ──

	//던질 때 손끝 번쩍임 + 날아가는 카드 꼬리
	//트럼프 덱: 카드가 일자로 슈욱 날아가며 뒤로 가는 잔상 줄
	public static void streak( Visual missile, int color ){
		if (missile == null || missile.parent == null) return;
		//일반 투척 무기 빠르기에 맞춘 잔상 길이 (약 두 칸)
		missile.parent.addToBack( new Trail( missile, color, 0f, 0.12f, 0.005f ) );
	}

	public static void onThrow( CharSprite thrower, Visual missile, int color ){
		if (thrower == null || thrower.parent == null) return;
		new Flare( 5, 10 ).color( color, true ).show( thrower.parent, thrower.center(), 0.25f );
		if (missile != null){
			thrower.parent.add( new Trail( missile, color ) );
		}
	}

	//맞은 자리
	public static void onHit( Group parent, PointF at, int color, boolean strong ){
		if (parent == null) return;
		new Flare( strong ? 8 : 6, strong ? 26 : 18 ).color( color, true ).show( parent, at, strong ? 0.6f : 0.4f );
		Emitter e = new Emitter();
		e.pos( at.x - 2, at.y - 2, 4, 4 );
		e.autoKill = true;
		parent.add( e );
		e.burst( glints( color, strong ? 60f : 40f, 0.55f ), strong ? 22 : 14 );
		Ghost g = new Ghost( at, color, strong ? 0.75f : 0.55f, 10f, strong ? 1.6f : 1.0f, Random.Int( 2 ) == 0 ? 180f : -180f );
		parent.add( g );
		if (strong) PixelScene.shake( 1.5f, 0.2f );
	}

	//칩 슈터: 쏜 칩이 맞은 자리 (번쩍임 + 칩 빛깔 반짝이 + 금화 조각)
	public static void onChip( Group parent, PointF at, int color, boolean strong ){
		if (parent == null) return;
		new Flare( strong ? 8 : 5, strong ? 24 : 14 ).color( color, true ).show( parent, at, strong ? 0.55f : 0.35f );
		Emitter e = new Emitter();
		e.pos( at.x - 2, at.y - 2, 4, 4 );
		e.autoKill = true;
		parent.add( e );
		e.burst( glints( color, strong ? 55f : 36f, 0.5f ), strong ? 18 : 10 );
		if (strong) PixelScene.shake( 1.2f, 0.2f );
	}

	//칩 슈터: 자신에게 쓴 칩이 머리 위로 떠올라 빛으로 흩어짐
	public static void onChipSelf( CharSprite user, int image, int color ){
		if (user == null || user.parent == null) return;
		PointF c = user.center();
		new Flare( 6, 18 ).color( color, true ).show( user.parent, c, 0.5f );
		Ghost g = new Ghost( new PointF( c.x, c.y - user.bodyHeight() * 0.6f ), color, 0.8f, 12f, 0.7f, 0f );
		g.view( image, null );
		g.originToCenter();
		user.parent.add( g );
		Emitter e = new Emitter();
		e.pos( c.x - 6, c.y - 7, 12, 14 );
		e.autoKill = true;
		user.parent.add( e );
		e.burst( glints( color, 16f, 0.8f ), 14 );
	}

	//자신에게 쓸 때
	public static void onSelf( CharSprite user, int color ){
		if (user == null || user.parent == null) return;
		PointF c = user.center();
		new Flare( 7, 20 ).color( color, true ).show( user.parent, c, 0.55f );
		Ghost g = new Ghost( new PointF( c.x, c.y - user.height() * 0.6f ), color, 0.9f, 14f, 0.9f, 360f );
		user.parent.add( g );
		Emitter e = new Emitter();
		e.pos( c.x - user.width() / 2f, c.y - user.height() / 2f, user.width(), user.height() );
		e.autoKill = true;
		user.parent.add( e );
		e.burst( glints( color, 18f, 0.8f ), 16 );
	}
}
