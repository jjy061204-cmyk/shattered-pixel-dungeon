/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 뱀파이어 궁극기 '생명선'의 이펙트 (effects/blood_sword.png, tools/art-src/vamp/blood_sword.py)
 *  - 소환: 핏빛 성배 기술 '피의 검'의 솟는 핏줄기가 온전한 칼날로 굳어, 영웅 앞에 검이 곧게 서서 붉게 빛났다가
 *    앞으로 한 번 그어 내리며 핏빛 빛으로 흩어져 몸에 스며듦 (검은 남지 않음)
 *  - 참격(12-21 2판): 기사의 장검처럼 3연격 — 1타 내려베기 → 2타 올려베기(서로 다른 방향) → 3타 찌르기.
 *    베기는 큰 참격이 휩쓸고(날 끝이 빠르게 출발해 끝에서 느려지며, 지나간 자리는 달아오른 주홍 → 진홍 → 검붉게 식음)
 *    뱀파이어 둘레로 검풍 고리가 퍼짐. 찌르기는 앞에 붉은 빛이 모였다가 창끝처럼 뾰족한 칼날이 약 3칸(꿰뚫는 마지막 칸)까지 뻗고 끝에서 충격파.
 *    12-21 3판: 기존 뱀파이어 기술(밝은 핏빛)과 다르게 짙은 적색 — 빛 섞기 없이 보통으로 겹쳐 그려 짙게 보임, 큰 참격은 조금 앞으로
 *    12-21 5판: 큰 참격은 몸 겹(짙은 적색, 보통) 위에 빛 겹(날 테두리·날 끝 섬광·반짝임·불티, 빛 섞기)을 덧그려 화려하게
 *    날이 실제로 지나가는 순간에 맞은 적마다 십자 섬광·고리·핏방울(Impact)과 칼자국(Cut), 큰 타격에 화면 흔들림.
 *    그림은 0.018초마다 한 장씩 촘촘히 찍어 두었고 시간으로 장을 고르므로 끊기지 않음
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.PointF;

import java.util.ArrayList;

public class BloodSwordFX {

	public static final String TEX = "effects/blood_sword.png";

	//그림 자리 (blood_sword.py와 맞출 것)
	private static final int SWEEP_Y = 16, THRUST_Y = 80, IMPACT_Y = 112, RING_Y = 144, GLOW_Y = 208;
	//큰 참격: 64x64 20장, 0.018초마다, 축 (18,32). 날 끝은 -120도 → +115도를 0.2초 동안 (1-(1-u)^2.5)로 휩쓺
	private static final int SW_N = 20;
	private static final float SW_DT = 0.018f, SW_T = 0.2f, A0 = -120f, A1 = 115f, SW_E = 2.5f;
	//찌르기: 80x32 22장, 0.018초마다, 축 (8,16). 0.07초 모으고 0.06초 동안 칼끝이 그림 x 12 → 53으로 뻗음 (1-(1-s)^2) — 영웅에게서 약 3칸
	private static final int TH_N = 22;
	private static final float TH_DT = 0.018f, TH_W0 = 0.07f, TH_S = 0.06f, TH_X0 = 12f, TH_LEN = 41f, TH_AXIS = 8f;

	//영웅의 내려베는 동작(초당 18장, 3번째 장부터 내려벰)에 맞춘 시작 시각
	private static final float SW_DELAY = 0.15f, TH_DELAY = 0.1f;
	private static final float SW_SCALE = 1.1f, TH_SCALE = 1.1f;

	//궁극기를 쓸 때: 피의 검이 구체화됨
	public static void summon( CharSprite s ){
		if (s == null || s.parent == null) return;
		//성배 기술 '피의 검'의 핏줄기 (더 크게)
		VampireFX.on( s, VampireFX.BLADE, 0.8f, 0.5f ).offset( s.flipHorizontal ? -6f : 6f, -6f );
		s.parent.add( new Summon( s ) );
	}

	/**
	 * 근접 공격 동작 (HeroSprite.attack). step: 0 = 1타 내려베기, 1 = 2타 올려베기, 2 = 3타 찌르기
	 */
	public static void slash( CharSprite from, int cell, int step ){
		if (from == null || from.parent == null) return;
		PointF c = from.center();
		Char target = Actor.findChar( cell );
		PointF t = target != null && target.sprite != null ? target.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( cell );
		float dx = t.x - c.x, dy = t.y - c.y;
		float len = (float) Math.sqrt( dx * dx + dy * dy );
		if (len < 0.01f){ dx = from.flipHorizontal ? -1 : 1; dy = 0; len = 1; }
		dx /= len; dy /= len;
		float a = (float) Math.toDegrees( Math.atan2( dy, dx ) );
		boolean right = Math.abs( dx ) < 0.05f ? !from.flipHorizontal : dx > 0;
		float side = right ? 1f : -1f;
		ArrayList<Char> hit = Lifeline.struck( from.ch, target, step );

		if (step % 3 == 2){
			//3타: 찌르기 — 대상과 그 너머를 꿰뚫음
			from.parent.add( new Thrust( c.x, c.y, a, TH_DELAY ) );
			float tt = TH_DELAY + thrustReach( len );
			from.parent.add( new Cut( t.x + dx * 6f, t.y + dy * 6f, a, tt, 1.25f ) );
			if (target != null) impactOn( target, tt, 2.2f );
			for (Char ch : hit) impactOn( ch, TH_DELAY + thrustReach( distTo( c, ch ) ), 0 );
		} else {
			//1타: 위에서 아래로 내려베기 / 2타: 아래에서 위로 올려베기 (왼쪽을 볼 땐 거울처럼 — 위아래는 늘 같게)
			boolean mirror = step % 3 == 0 ? !right : right;
			//12-21 3판: 큰 참격을 조금 앞으로 (축이 영웅 중심보다 3칸의 1/5쯤 앞)
			from.parent.add( new Sweep( c.x + dx * 3f, c.y + dy * 3f, a, mirror, SW_DELAY, false ) );
			//12-21 5판: 같은 장·같은 축의 빛 겹(달아오른 날 테두리·날 끝 섬광·반짝임·불티)을 빛 섞기로 덧그림
			from.parent.add( new Sweep( c.x + dx * 3f, c.y + dy * 3f, a, mirror, SW_DELAY, true ) );
			from.parent.add( new Ring( c.x, c.y, SW_DELAY + 0.03f ) );
			float tt = SW_DELAY + sweepPass( a, a, mirror );
			from.parent.add( new Cut( t.x, t.y, step % 3 == 0 ? a + 55f * side : a - 50f * side, tt, 1f ) );
			if (target != null) impactOn( target, tt, hit.isEmpty() ? 1.1f : 1.5f );
			for (Char ch : hit){
				PointF p = ch.sprite != null ? ch.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( ch.pos );
				impactOn( ch, SW_DELAY + sweepPass( a, (float) Math.toDegrees( Math.atan2( p.y - c.y, p.x - c.x ) ), mirror ), 0 );
			}
		}
	}

	private static float distTo( PointF c, Char ch ){
		PointF p = ch.sprite != null ? ch.sprite.center() : DungeonTilemap.raisedTileCenterToWorld( ch.pos );
		return (float) Math.hypot( p.x - c.x, p.y - c.y );
	}

	//큰 참격의 날 끝이 그 방향을 지나는 때 (참격 시작부터). 참격 밖(바로 뒤)은 검풍 고리가 닿을 때
	private static float sweepPass( float aim, float dirDeg, boolean mirror ){
		float rel = dirDeg - aim;
		while (rel > 180) rel -= 360;
		while (rel <= -180) rel += 360;
		float th = mirror ? -rel : rel;
		if (th < A0 || th > A1) return 0.14f;
		float k = (th - A0) / (A1 - A0);
		return SW_T * (1f - (float) Math.pow( 1f - k, 1f / SW_E ));
	}

	//찌르기 칼끝이 영웅 중심에서 dist만큼 닿는 때 (찌르기 시작부터)
	private static float thrustReach( float dist ){
		float x = TH_AXIS + dist / TH_SCALE;
		float q = Math.max( 0, Math.min( 1, (x - TH_X0) / TH_LEN ) );
		float s = 1f - (float) Math.sqrt( 1f - q );
		return TH_W0 + TH_S * s;
	}

	//날이 지나가는 순간의 충격 (십자 섬광·고리·핏방울, shake > 0이면 화면 흔들림)
	private static void impactOn( Char ch, float delay, float shake ){
		if (ch == null || ch.sprite == null || ch.sprite.parent == null) return;
		ch.sprite.parent.add( new Impact( ch.sprite, delay, shake ) );
	}

	//큰 참격
	public static class Sweep extends Image {
		private final float delay;
		private final boolean glow;
		private float t = 0;
		Sweep( float cx, float cy, float angleDeg, boolean mirror, float delay, boolean glow ){
			super( TEX );
			this.glow = glow;
			frame( 0, glow ? GLOW_Y : SWEEP_Y, 64, 64 );
			origin.set( 18, 32 );
			x = cx - 18; y = cy - 32;
			angle = angleDeg;
			flipVertical = mirror;
			scale.set( SW_SCALE );
			this.delay = delay;
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			int f = (int)((t - delay) / SW_DT);
			if (f >= SW_N){ killAndErase(); return; }
			visible = true;
			frame( f * 64, glow ? GLOW_Y : SWEEP_Y, 64, 64 );
		}
		@Override
		public void draw() {
			if (glow){
				Blending.setLightMode();
				super.draw();
				Blending.setNormalMode();
			} else {
				super.draw();
			}
		}
	}

	//찌르기
	public static class Thrust extends Image {
		private final float delay;
		private float t = 0;
		Thrust( float cx, float cy, float angleDeg, float delay ){
			super( TEX );
			frame( 0, THRUST_Y, 80, 32 );
			origin.set( TH_AXIS, 16 );
			x = cx - TH_AXIS; y = cy - 16;
			angle = angleDeg;
			scale.set( TH_SCALE );
			this.delay = delay;
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			int f = (int)((t - delay) / TH_DT);
			if (f >= TH_N){ killAndErase(); return; }
			visible = true;
			frame( f * 80, THRUST_Y, 80, 32 );
		}
	}

	//베기 때 뱀파이어 둘레로 퍼지는 검풍 고리
	public static class Ring extends Image {
		private final float delay;
		private float t = 0;
		Ring( float cx, float cy, float delay ){
			super( TEX );
			frame( 0, RING_Y, 64, 64 );
			origin.set( 32, 32 );
			x = cx - 32; y = cy - 32;
			this.delay = delay;
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			int f = (int)((t - delay) / 0.02f);
			if (f >= 12){ killAndErase(); return; }
			visible = true;
			frame( f * 64, RING_Y, 64, 64 );
		}
	}

	//적 몸에 남는 핏빛 칼자국: 한쪽 끝에서 쭉 그어진 뒤 가늘어지며 사라짐 (크기는 매 순간 바뀌어 끊기지 않음)
	public static class Cut extends Image {
		private final float delay, size;
		private float t = 0;
		Cut( float cx, float cy, float angleDeg, float delay, float size ){
			super( TEX );
			frame( 32, 0, 40, 9 );
			origin.set( 0, 4.5f );
			double r = Math.toRadians( angleDeg );
			x = cx - (float) Math.cos( r ) * 20f * size;
			y = cy - (float) Math.sin( r ) * 20f * size - 4.5f;
			angle = angleDeg;
			this.delay = delay;
			this.size = size;
			scale.set( 0, size );
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			float u = t - delay;
			if (u < 0) return;
			visible = true;
			if (u < 0.05f){
				scale.set( size * u / 0.05f, size );
				alpha( 1f );
			} else if (u < 0.3f){
				float p = (u - 0.05f) / 0.25f;
				scale.set( size * (1f + 0.08f * p), size * (1f - 0.7f * p) );
				alpha( 1f - p );
			} else {
				killAndErase();
			}
		}
	}

	//맞은 자리: 십자 섬광 + 퍼지는 고리 + 핏방울 (적을 따라 움직임)
	public static class Impact extends Image {
		private final CharSprite on;
		private final float delay, shake;
		private float t = 0;
		private boolean started = false;
		Impact( CharSprite on, float delay, float shake ){
			super( TEX );
			frame( 0, IMPACT_Y, 32, 32 );
			origin.set( 16, 16 );
			this.on = on;
			this.delay = delay;
			this.shake = shake;
			scale.set( 0.8f );
			visible = false;
		}
		@Override
		public void update() {
			super.update();
			t += Game.elapsed;
			if (t < delay) return;
			PointF c = on.center();
			x = c.x - 16; y = c.y - 16;
			if (!started){
				started = true;
				if (shake > 0) PixelScene.shake( shake, 0.15f );
				Emitter e = GameScene.emitter();
				if (e != null){ e.pos( c.x - 3, c.y - 3, 6, 6 ); e.burst( BloodParticle.BURST, 8 ); }
			}
			int f = (int)((t - delay) / 0.03f);
			if (f >= 8){ killAndErase(); return; }
			visible = on.visible;
			frame( f * 32, IMPACT_Y, 32, 32 );
		}
	}

	public static class Summon extends Image {
		private static final float GROW = 0.32f, HOLD = 0.28f, CUT = 0.26f;
		private final CharSprite owner;
		private float t = 0;
		private boolean burst = false;
		Summon( CharSprite owner ){
			super( TEX );
			frame( 0, 0, 16, 7 );
			origin.set( 3.5f, 3.5f );
			this.owner = owner;
			alpha( 0 );
			place( 0 );
		}
		private int dir(){ return owner.flipHorizontal ? -1 : 1; }
		private void place( float cut ){
			PointF c = owner.center();
			x = c.x + dir() * 6f - 3.5f;
			y = c.y + 3f - 3.5f;
			//곧게 위(-90도)에서 앞쪽 아래(오른쪽을 보면 20도, 왼쪽을 보면 160도)로 그어 내림
			angle = -90f + dir() * 110f * cut * cut;
		}
		@Override
		public void update() {
			super.update();
			if (owner.parent == null){ killAndErase(); return; }
			t += Game.elapsed;
			float cut = 0;
			if (t < GROW){
				float p = t / GROW;
				scale.set( 0.3f + 1.1f * p );
				alpha( p );
			} else if (t < GROW + HOLD){
				float p = (t - GROW) / HOLD;
				scale.set( 1.4f - 0.1f * p );
				alpha( 0.85f + 0.15f * (float) Math.sin( p * Math.PI * 4 ) );
			} else if (t < GROW + HOLD + CUT){
				cut = (t - GROW - HOLD) / CUT;
				scale.set( 1.3f );
				alpha( 1f - cut * 0.7f );
				if (!burst && cut > 0.6f){
					burst = true;
					Emitter e = owner.centerEmitter();
					if (e != null) e.burst( BloodParticle.BURST, 16 );
					Emitter e2 = GameScene.emitter();
					if (e2 != null){ e2.pos( owner.center().x + dir() * 10f - 4, owner.center().y - 4, 8, 8 ); e2.burst( BloodParticle.BURST, 10 ); }
				}
			} else {
				killAndErase();
				return;
			}
			place( cut );
			visible = owner.visible;
		}
		@Override
		public void draw() {
			super.draw();
			//붉은 빛무리: 같은 그림을 조금 크게 빛 섞기로 한 번 더
			float a = alpha(), sx = scale.x, sy = scale.y;
			Blending.setLightMode();
			scale.set( sx * 1.25f, sy * 1.6f );
			alpha( a * 0.55f );
			super.draw();
			Blending.setNormalMode();
			scale.set( sx, sy );
			alpha( a );
		}
	}
}
