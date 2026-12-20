/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 뱀파이어 갑옷 능력 '생명선'의 피의 검 (effects/blood_sword.png)
 *  - 만들어질 때: 핏방울이 모여들며 검이 작게 맺혔다가 커짐
 *  - 지속되는 동안: 영웅 앞쪽 옆에 떠서 천천히 오르내림 (영웅 그림은 건드리지 않음)
 *  - 근접으로 맞힐 때: 위에서 아래로 크게 휘두르며 핏빛 초승달 자국을 남기고 제자리로
 *  - 끝날 때: 흐려지며 핏방울로 흩어짐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;

public class BloodBlade extends Image {

	public static final String TEX = "effects/blood_sword.png";
	private static final float GRIP_X = 3.5f, GRIP_Y = 3.5f;
	private static final float FORM = 0.4f, SWING = 0.26f, FADE = 0.35f;

	private final CharSprite owner;
	private float t = 0, formT = 0, swingT = -1, fadeT = -1;
	private float aimX = 1, aimY = 0;
	private boolean trailed = false;
	private float hoverAngle = -60;

	private BloodBlade( CharSprite owner, boolean form ){
		super( TEX );
		frame( 0, 0, 16, 7 );
		origin.set( GRIP_X, GRIP_Y );
		this.owner = owner;
		formT = form ? 0 : FORM;
		place();
	}

	public static BloodBlade on( CharSprite s, boolean form ){
		if (s == null || s.parent == null) return null;
		BloodBlade b = new BloodBlade( s, form );
		s.parent.add( b );
		if (form){
			//핏방울이 칼자리로 모여듦
			Emitter e = s.centerEmitter();
			if (e != null) e.burst( BloodParticle.BURST, 14 );
		}
		return b;
	}

	public boolean follows( CharSprite s ){
		return owner == s;
	}

	//근접 공격이 맞을 때: 대상 쪽으로 휘두름
	public void swing( PointF target ){
		if (fadeT >= 0) return;
		PointF c = owner.center();
		float dx = target.x - c.x, dy = target.y - c.y;
		float len = (float) Math.sqrt( dx * dx + dy * dy );
		if (len < 0.01f){ dx = owner.flipHorizontal ? -1 : 1; dy = 0; len = 1; }
		aimX = dx / len; aimY = dy / len;
		swingT = 0; trailed = false;
	}

	public void end(){
		if (fadeT < 0) fadeT = 0;
	}

	private int dir(){
		return owner.flipHorizontal ? -1 : 1;
	}

	private void place(){
		PointF c = owner.center();
		float bob = (float) Math.sin( t * 2.6f ) * 0.8f;
		float hx = c.x + dir() * 7f, hy = c.y + 1.5f + bob;
		float hover = dir() > 0 ? hoverAngle : 180 - hoverAngle;
		if (swingT < 0){
			x = hx - GRIP_X; y = hy - GRIP_Y; angle = hover;
			return;
		}
		//휘두름: 들어 올렸다가(뒤 위) 대상 쪽으로 크게 내리그음 → 다시 제자리
		float p = Math.min( 1f, swingT / SWING );
		float a0 = (float) Math.toDegrees( Math.atan2( aimY, aimX ) );
		int side = aimX >= -0.05f ? 1 : -1;
		float sweep;
		float reach;
		if (p < 0.25f){                       // 들어 올림
			float q = p / 0.25f;
			sweep = -60 - 55 * q; reach = 0;
		} else if (p < 0.6f){                 // 내리긋기
			float q = (p - 0.25f) / 0.35f;
			q = 1 - (1 - q) * (1 - q);
			sweep = -115 + 185 * q; reach = 5f * (float) Math.sin( Math.PI * q );
		} else {                              // 제자리로
			float q = (p - 0.6f) / 0.4f;
			sweep = 70 - 130 * q; reach = 0;
			float ha = dir() > 0 ? hoverAngle : 180 - hoverAngle;
			float sa = a0 + side * sweep;
			x = hx + (c.x + aimX * 3f - hx) * (1 - q) - GRIP_X;
			y = hy + (c.y + aimY * 3f - hy) * (1 - q) - GRIP_Y;
			angle = sa + (ha - sa) * q * q;
			return;
		}
		angle = a0 + side * sweep;
		x = c.x + aimX * (3f + reach) - GRIP_X;
		y = c.y + aimY * (3f + reach) - GRIP_Y;
		if (!trailed && p >= 0.3f){
			trailed = true;
			if (parent != null) parent.add( new Trail( c.x + aimX * 4f, c.y + aimY * 4f, a0 ) );
			Emitter e = owner.centerEmitter();
			if (e != null){ e.pos( c.x + aimX * 9f, c.y + aimY * 9f ); e.burst( BloodParticle.BURST, 6 ); }
		}
	}

	@Override
	public void update() {
		super.update();
		if (owner.parent == null || owner.ch == null || !owner.ch.isAlive()){
			killAndErase();
			return;
		}
		t += Game.elapsed;
		if (formT < FORM){
			formT += Game.elapsed;
			float p = Math.min( 1f, formT / FORM );
			float s = p < 0.7f ? 0.2f + 1.0f * (p / 0.7f) : 1.2f - 0.2f * ((p - 0.7f) / 0.3f);   // 맺혀서 살짝 커졌다 자리 잡음
			scale.set( s );
		} else {
			scale.set( 1f );
		}
		if (swingT >= 0){
			swingT += Game.elapsed;
			if (swingT >= SWING) swingT = -1;
		}
		place();
		visible = owner.visible;
		alpha( Math.min( 1f, owner.alpha() + 0.2f ) );
		if (fadeT >= 0){
			fadeT += Game.elapsed;
			alpha( Math.max( 0, 1 - fadeT / FADE ) );
			if (fadeT >= FADE){
				Emitter e = owner.centerEmitter();
				if (e != null){ e.pos( x + GRIP_X, y + GRIP_Y ); e.burst( BloodParticle.BURST, 8 ); }
				killAndErase();
			}
		}
	}

	//휘두른 자리에 남는 핏빛 초승달 (5장, 빛 섞기)
	public static class Trail extends Image {
		private float t = 0;
		Trail( float cx, float cy, float angleDeg ){
			super( TEX );
			frame( 0, 8, 24, 24 );
			origin.set( 6, 12 );
			x = cx - 6; y = cy - 12;
			angle = angleDeg;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			int f = (int)(t / 0.045f);
			if (f >= 5){ killAndErase(); return; }
			frame( f * 24, 8, 24, 24 );
		}
		@Override
		public void draw() {
			Blending.setLightMode();
			super.draw();
			Blending.setNormalMode();
		}
	}
}
