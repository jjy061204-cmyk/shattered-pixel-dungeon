/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * '영혼의 마법궁'의 이펙트 3판 (12-25): 명중이 중심 — 몸을 꿰뚫은 빛의 창, 꿰인 자리의 마법진, 나간 쪽으로 튀는 수정 조각
 *  화살·꼬리·명중·맞는 순간이 모두 같은 줄(쏜 이 몸 가운데 → 마지막 적 몸 가운데) 위에 놓임
 *  그림은 방향마다 따로 찍혀 있고(0~90도 17줄) 나머지는 뒤집어 씀 — 돌리지 않으므로 도트가 깨지지 않음
 *  effects/arcane_hit·arcane_crit·arcane_shot.png — 원작 도트와 같은 굵기 1배 (tools/art-src/thrower/arcane_fx.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Gizmo;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class ArcaneBowFX extends Image {

	public static final float SPEED = 528f;      //화살 빠르기 (MissileSprite와 같이 씀)
	private static final float NOCK = 8f;        //화살 한가운데가 쏜 이 몸 가운데에서 이만큼 앞에서 출발
	private static final float HEAD = 9f;        //화살 한가운데에서 촉까지

	private static final int ROWS = 17;          //0~90도

	private final int row, size, count;
	private final float dur;
	private float time = 0;

	private ArcaneBowFX( String tex, int size, int count, float dur, PointF at, float dx, float dy ){
		super( tex );
		this.size = size;
		this.count = count;
		this.dur = dur;
		row = Math.round( (float) Math.toDegrees( Math.atan2( Math.abs( dy ), Math.abs( dx ) ) ) / 90f * (ROWS - 1) );
		flipHorizontal = dx < 0;
		flipVertical = dy < 0;
		set( 0 );
		x = PixelScene.align( Camera.main, at.x - size / 2f );
		y = PixelScene.align( Camera.main, at.y - size / 2f );
		GameScene.effect( this );
	}

	private void set( int f ){
		frame( f * size, row * size, size, size );
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		int f = (int) (time / dur);
		if (f >= count) killAndErase();
		else set( f );
	}

	//옅게 한 번 덮고 그 위에 빛 섞기로 한 번 더: 뒤가 비치면서도 푸른빛이 탁해지지 않음
	@Override
	public void draw() {
		super.draw();
		Blending.setLightMode();
		super.draw();
		Blending.setNormalMode();
	}

	private static void hitAt( PointF at, float dx, float dy, boolean crit ){
		if (crit) new ArcaneBowFX( Assets.Effects.ARCANE_CRIT, 72, 10, 0.046f, at, dx, dy );
		else      new ArcaneBowFX( Assets.Effects.ARCANE_HIT, 64, 10, 0.04f, at, dx, dy );
	}

	//화살이 나는 줄에서 이 점과 가장 가까운 자리까지의 거리
	private static float along( PointF from, PointF to, PointF p ){
		float d = PointF.distance( from, to );
		return d < 1f ? 0 : Math.max( 0, ((p.x - from.x) * (to.x - from.x) + (p.y - from.y) * (to.y - from.y)) / d );
	}

	//명중: 맞은 몸에서 화살이 지나간 자리에, 화살이 나는 쪽으로
	public static void hit( PointF from, PointF to, PointF body, boolean crit ){
		float d = PointF.distance( from, to );
		if (d < 1f){
			hitAt( body, 1, 0, crit );
			return;
		}
		float dx = (to.x - from.x) / d, dy = (to.y - from.y) / d, a = along( from, to, body );
		hitAt( new PointF( from.x + dx * a, from.y + dy * a ), dx, dy, crit );
	}

	//쏘는 순간: 활 앞의 작은 섬광
	public static void shot( PointF from, PointF to ){
		float d = PointF.distance( from, to );
		if (d < 1f) return;
		float dx = (to.x - from.x) / d, dy = (to.y - from.y) / d;
		new ArcaneBowFX( Assets.Effects.ARCANE_SHOT, 32, 5, 0.04f, new PointF( from.x + dx * NOCK, from.y + dy * NOCK ), dx, dy );
	}

	//아무도 맞히지 못한 화살은 떨어진 자리에서 작게 튀며 사라짐
	public static void fizzle( PointF from, PointF to ){
		new ArcaneBowFX( Assets.Effects.ARCANE_SHOT, 32, 5, 0.05f, to, from.x - to.x, from.y - to.y );
	}

	//활이 진화할 때: 발밑에 마법진이 펼쳐지고 빛이 위로 솟음
	public static void ascend( PointF at ){
		hitAt( new PointF( at.x, at.y + 4 ), 0, -1, true );
	}

	//화살이 출발하고 멈추는 자리를 같은 줄 위에서 조금 앞·뒤로 (꼬리가 쏜 이의 등 뒤로 나가지 않게)
	public static void nock( PointF from, PointF to ){
		float d = PointF.distance( from, to );
		if (d < NOCK * 2) return;
		float dx = (to.x - from.x) / d, dy = (to.y - from.y) / d;
		from.offset( dx * NOCK, dy * NOCK );
		to.offset( -dx * 3, -dy * 3 );
	}

	//화살촉이 이 몸의 한가운데에 닿는 때 (초)
	public static float reachTime( PointF from, PointF to, PointF body ){
		return Math.max( 0, along( from, to, body ) - NOCK - HEAD ) / SPEED;
	}

	//날아가는 동안 지나가는 적마다 정해 둔 때에 부름
	public static class Pass extends Gizmo {

		private final float[] at;
		private final Callback[] calls;
		private float time = 0;
		private int next = 0;

		public Pass( float[] at, Callback[] calls ){
			this.at = at;
			this.calls = calls;
		}

		public void cancel(){
			next = at.length;
		}

		@Override
		public void update() {
			time += Game.elapsed;
			while (next < at.length && time >= at[next]) calls[next++].call();
			if (next >= at.length) killAndErase();
		}
	}

	//화살이 지나간 줄 위에 촘촘히 남아 스러지는 빛 꼬리
	public static Emitter trail(){
		Trail t = new Trail();
		t.pour( Mote.TRAIL, 1000f );
		return t;
	}

	public static class Trail extends Emitter {

		private static final float STEP = 2.5f;
		private float lx, ly;
		private boolean begun = false;

		@Override
		protected void emit( int index ) {
			//시간이 아니라 화살이 움직인 거리만큼 뿌림
		}

		@Override
		public void update() {
			if (on && target != null && !isFrozen()){
				PointF c = target.center();
				if (!begun){
					begun = true;
					lx = c.x;
					ly = c.y;
				}
				float d = (float) Math.sqrt( (c.x - lx) * (c.x - lx) + (c.y - ly) * (c.y - ly) );
				if (d >= STEP){
					float sx = (c.x - lx) / d * STEP, sy = (c.y - ly) / d * STEP;
					for (int i = (int) (d / STEP); i > 0; i--){
						lx += sx;
						ly += sy;
						factory.emit( this, 0, lx, ly );
					}
				}
			}
			super.update();
		}
	}

	//활에 힘이 깃들거나 변할 때 몸을 감고 떠오르는 빛
	public static void motes( CharSprite sprite, int n ){
		if (sprite != null && sprite.parent != null) sprite.emitter().burst( Mote.RISE, n );
	}

	public static class Mote extends PixelParticle {

		private static final int[] COLORS = { 0x4CCCFF, 0x30B0FF, 0x88E8FF, 0xE4FBFF };

		public static final Emitter.Factory TRAIL = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((Mote) emitter.recycle( Mote.class )).reset( x, y, Random.Float( 0.16f, 0.3f ), Random.Int( 4 ) == 0 ? 7 : 0, 0 );
			}
			@Override
			public boolean lightMode() {
				return true;
			}
		};
		public static final Emitter.Factory RISE = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((Mote) emitter.recycle( Mote.class )).reset( x, y, Random.Float( 0.6f, 1.1f ), 6, -22 );
			}
			@Override
			public boolean lightMode() {
				return true;
			}
		};

		private void reset( float x, float y, float life, float spread, float rise ){
			revive();
			this.x = x - 0.5f;
			this.y = y - 0.5f;
			color( COLORS[Random.Int( COLORS.length )] );
			left = lifespan = life;
			speed.polar( Random.Float( PointF.PI2 ), spread );
			speed.y += rise;
			acc.set( 0 );
		}

		@Override
		public void update() {
			super.update();
			float p = left / lifespan;
			am = 0.65f * p;
			size( p > 0.5f ? 2 : 1 );
		}
	}
}
