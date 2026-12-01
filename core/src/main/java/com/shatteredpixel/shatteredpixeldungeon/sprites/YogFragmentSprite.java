/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 요그제바 분체: 시공의 힘으로 이 차원에 투사된 요그제바의 일면.
 * 가슴에 요그제바의 눈을 박은 날렵한 기동 기사 (등 뒤에 시공 날개 넷, 머리 뒤에 시계 고리, 손에 에너지 검)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.audio.Sample;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.noosa.tweeners.PosTweener;
import com.watabou.noosa.tweeners.Tweener;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

//yog_fragment.png: 64x64 칸, 69프레임 (오른쪽을 봄)
//  0-7 대기 (떠서 흔들림, 날개·시계 고리가 돎)
//  8-13 돌진 (웅크림 → 앞으로 기울며 분사 → 잔상 → 급제동)
// 14-22 베기 (크게 젖힘 → 초승달 베기 → 끝까지 휘두름 → 거둠)
// 23-26 시공 화살 조준 (칼을 거두고 주먹 포구를 앞으로, 충전 고리) / 27-30 발사 (섬광 → 반동 → 칼을 다시 뽑음)
// 31-36 시간의 원 (칼을 하늘로, 시계 고리가 커지고 바늘이 돎)
// 37-43 발판 붕괴 (솟구침 → 정점에서 버팀 → 내리꽂음 → 충격파)
// 44-50 시공 왜곡 (몸이 조각나 가로 틈으로 빨려 듦, 거꾸로 틀면 다시 나타남) / 51-54 숨음 (허공의 틈 사이로 눈만 엿봄)
// 55-68 쓰러짐 (휘청 → 추진기·칼·시계 고리가 꺼짐 → 주저앉음 → 장갑이 튕겨 나가며 틈으로 빨려 듦 → 번쩍)
public class YogFragmentSprite extends MobSprite {

	private static final float DASH_TIME = 0.42f;
	private static final float DASH_HOLD = 0.3f;	//처음 30%는 웅크렸다가 튀어 나감

	private Animation dashStart, dashLoop, dashEnd;
	private Animation aimUp, aimLoop;
	private Animation cast;
	private Animation slamUp, slamHold, slamDown;
	private Animation warpOut, hidden, warpIn;

	private Emitter thrustBack, thrustFront;
	private Emitter eyeGlow;
	private Emitter charge;

	private boolean dashing = false;
	private boolean thrustStrong = false;
	private float ghostTimer = 0;
	private boolean slashFx = false;
	private boolean slamFx = false;
	private int dieFx = -1;

	public YogFragmentSprite() {
		super();

		texture( Assets.Sprites.YOG_FRAGMENT );
		TextureFilm frames = new TextureFilm( texture, 64, 64 );

		idle = new Animation( 8, true );
		idle.frames( frames, 0, 1, 2, 3, 4, 5, 6, 7 );

		dashStart = new Animation( 14, false );
		dashStart.frames( frames, 8, 9 );
		dashLoop = new Animation( 16, true );
		dashLoop.frames( frames, 10, 11 );
		dashEnd = new Animation( 10, false );
		dashEnd.frames( frames, 12, 12, 13 );
		run = dashLoop;

		attack = new Animation( 16, false );
		attack.frames( frames, 14, 15, 16, 16, 17, 18, 19, 19, 20, 21, 22 );

		aimUp = new Animation( 12, false );
		aimUp.frames( frames, 23, 24 );
		aimLoop = new Animation( 8, true );
		aimLoop.frames( frames, 25, 26 );

		zap = new Animation( 12, false );
		zap.frames( frames, 27, 28, 29, 29, 30 );

		cast = new Animation( 11, false );
		cast.frames( frames, 31, 32, 33, 34, 35, 36, 33, 34, 35, 36 );

		slamUp = new Animation( 10, false );
		slamUp.frames( frames, 37, 38 );
		slamHold = new Animation( 6, true );
		slamHold.frames( frames, 39, 38 );
		slamDown = new Animation( 13, false );
		slamDown.frames( frames, 40, 41, 41, 42, 43 );

		warpOut = new Animation( 12, false );
		warpOut.frames( frames, 44, 45, 46, 47, 48, 49, 50 );
		hidden = new Animation( 6, true );
		hidden.frames( frames, 51, 52, 53, 54 );
		warpIn = new Animation( 13, false );
		warpIn.frames( frames, 50, 49, 48, 47, 46, 45, 44 );

		die = new Animation( 9, false );
		die.frames( frames, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68 );

		play( idle );
	}

	private YogFragment frag(){
		return ch instanceof YogFragment ? (YogFragment) ch : null;
	}

	// ── 칸 안의 위치 (오른쪽을 볼 때 기준, 왼쪽을 보면 뒤집음) ──

	private PointF local( float lx, float ly ){
		return new PointF( x + (flipHorizontal ? width - lx : lx), y + ly );
	}

	//가슴의 요그제바 눈
	public PointF eyePoint(){
		return local( 33.5f, 21f );
	}

	//움직이는 중이면 도착할 곳의 눈 위치
	public PointF destinationEye(){
		PointF c = destinationCenter();
		return new PointF( c.x + (flipHorizontal ? -1.5f : 1.5f), c.y - height / 2f + 21f );
	}

	//주먹 포구 (조준 자세)
	public PointF muzzle(){
		return local( 56f, 21.5f );
	}

	// ── 이어 붙는 효과 ──

	@Override
	public void link( Char ch ) {
		super.link( ch );

		thrustBack = makeEmitter( Mote.THRUST, 0.05f );
		thrustFront = makeEmitter( Mote.THRUST, 0.05f );
		eyeGlow = makeEmitter( Mote.EYE, 0.22f );
		charge = makeEmitter( Mote.CHARGE, 0.025f );
		if (charge != null) charge.on = false;

		YogFragment f = frag();
		if (f != null){
			if (f.splitting()) play( hidden );
			else if (f.isAiming()) play( aimLoop );
			else if (f.isSlamming()) play( slamHold );
		}
	}

	private Emitter makeEmitter( Emitter.Factory factory, float interval ){
		Emitter e = GameScene.emitter();
		if (e != null){
			e.autoKill = false;
			e.pour( factory, interval );
		}
		return e;
	}

	private boolean bodyShown(){
		return curAnim != hidden && curAnim != warpOut && curAnim != warpIn && curAnim != die
				&& (ch == null || ch.isAlive());
	}

	@Override
	public void update() {
		super.update();

		boolean body = bodyShown();
		//발밑 추진 불꽃 (돌진·솟구칠 때는 더 세게)
		boolean strong = curAnim == dashLoop || curAnim == slamUp || curAnim == slamHold;
		float bob = (curAnim == idle) ? (float)Math.sin( curFrame / 8f * Math.PI * 2 ) * 1.2f : 0;
		if (thrustBack != null){
			PointF p = local( 28f, 55f + bob + (curAnim == slamHold ? -4 : 0) );
			thrustBack.pos( p.x - 1, p.y, 2, 1 );
			thrustBack.visible = visible;
		}
		if (thrustFront != null){
			PointF p = local( 39f, 54f + bob + (curAnim == slamHold ? -4 : 0) );
			thrustFront.pos( p.x - 1, p.y, 2, 1 );
			thrustFront.visible = visible;
		}
		//세기가 바뀔 때만 다시 뿜음
		boolean wantOn = body && curAnim != dashStart;
		if (strong != thrustStrong){
			thrustStrong = strong;
			if (thrustBack != null) thrustBack.pour( Mote.THRUST, strong ? 0.015f : 0.05f );
			if (thrustFront != null) thrustFront.pour( Mote.THRUST, strong ? 0.015f : 0.05f );
		}
		if (thrustBack != null) thrustBack.on = wantOn;
		if (thrustFront != null) thrustFront.on = wantOn;
		if (eyeGlow != null){
			PointF p = curAnim == hidden ? local( 33f, 30f ) : eyePoint();
			eyeGlow.pos( p.x - 1.5f, p.y - 1.5f + bob, 3, 3 );
			eyeGlow.visible = visible;
			eyeGlow.on = curAnim != warpOut && curAnim != warpIn && curAnim != die && (ch == null || ch.isAlive());
		}
		if (charge != null){
			PointF m = muzzle();
			charge.pos( m.x, m.y, 0, 0 );
			charge.visible = visible;
			charge.on = curAnim == aimLoop;
		}

		//돌진: 웅크렸다가 튀어 나가며 잔상을 남김
		if (dashing && motion != null){
			float p = motion.elapsed / motion.interval;
			if (p > DASH_HOLD && curAnim == dashStart) play( dashLoop );
			if (p > DASH_HOLD){
				ghostTimer -= Game.elapsed;
				if (ghostTimer <= 0){
					ghostTimer = 0.035f;
					if (visible && parent != null) parent.addToBack( new Ghost( this ) );
				}
			}
		}

		//베는 순간
		if (curAnim == attack){
			if (curFrame == 4 && !slashFx){
				slashFx = true;
				if (visible){
					Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.75f );
					burst( local( 52f, 26f ), Mote.SPARK, 10 );
				}
			}
		} else {
			slashFx = false;
		}

		//내리꽂는 순간
		if (curAnim == slamDown){
			if (curFrame == 1 && !slamFx){
				slamFx = true;
				if (visible){
					PixelScene.shake( 3, 0.4f );
					Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 0.8f );
					burst( local( 47f, 56f ), Mote.WAVE, 22 );
					burst( local( 47f, 56f ), Mote.SPARK, 8 );
				}
			}
		} else {
			slamFx = false;
		}

		//쓰러질 때 프레임마다 덧붙는 효과
		if (curAnim == die && visible && curFrame != dieFx){
			dieFx = curFrame;
			switch (curFrame){
				case 0:
					burst( eyePoint(), Mote.SPARK, 12 );
					break;
				case 3:
					//칼이 부서짐
					burst( local( 50f, 42f ), Mote.SHARD, 10 );
					Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1.3f );
					break;
				case 5:
					//장갑이 튕겨 나감
					burst( local( 33f, 32f ), Mote.SHARD, 26 );
					PixelScene.shake( 2, 0.5f );
					Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f, 0.8f );
					break;
				case 10:
					//틈이 닫히며 번쩍
					burst( local( 33f, 37f ), Mote.SPARK, 30 );
					burst( local( 33f, 37f ), Mote.WAVE, 20 );
					GameScene.flash( 0x5A2A8C );
					PixelScene.shake( 3, 0.6f );
					Sample.INSTANCE.play( Assets.Sounds.BLAST );
					break;
			}
		}
	}

	private void burst( PointF at, Emitter.Factory f, int n ){
		Emitter e = GameScene.emitter();
		if (e == null) return;
		e.pos( at.x, at.y, 0, 0 );
		e.burst( f, n );
	}

	// ── 동작 ──

	//숨는 중·조준 중·내리꽂기 직전에는 대기 자세로 돌아가지 않음
	@Override
	public void idle() {
		YogFragment f = frag();
		if (f != null && f.isAlive()){
			if (f.splitting()){ play( hidden ); return; }
			if (f.isAiming()){ play( aimLoop ); return; }
			if (f.isSlamming()){ play( slamHold ); return; }
		}
		super.idle();
	}

	//다른 곳으로 돌진 (몸은 이미 그 칸으로 옮겨져 있고, 그림만 따라감)
	public void dash( int from, int to ){
		turnTo( from, to );
		if (parent == null || (!visible && !Dungeon.level.heroFOV[to])){
			place( to );
			idle();
			return;
		}
		if (motion != null){
			motion.killAndErase();
			motion = null;
		}
		play( dashStart );
		dashing = true;
		ghostTimer = 0;
		motion = new DashTweener( this, worldToCamera( to ), DASH_TIME );
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.6f );
		burst( local( 33f, 56f ), Mote.WAVE, 10 );
	}

	@Override
	public void onComplete( Tweener tweener ) {
		boolean wasDash = dashing && tweener == motion;
		super.onComplete( tweener );
		if (wasDash){
			dashing = false;
			play( dashEnd );
			if (visible){
				burst( local( 33f, 56f ), Mote.WAVE, 14 );
				burst( local( 40f, 52f ), Mote.SPARK, 6 );
				PixelScene.shake( 1, 0.2f );
			}
		}
	}

	//시공 화살 조준
	public void aim( int cell ){
		if (ch != null) turnTo( ch.pos, cell );
		play( aimUp );
		if (visible) Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.3f );
	}

	//발사: 포구 섬광, 화살은 포구에서 나감
	public void fire( int cell, Callback onHit ){
		if (ch != null) turnTo( ch.pos, cell );
		play( zap );
		if (parent == null) {
			if (onHit != null) onHit.call();
			return;
		}
		PointF m = muzzle();
		if (visible) burst( m, Mote.SPARK, 8 );
		MagicMissile mm = (MagicMissile) parent.recycle( MagicMissile.class );
		mm.reset( MagicMissile.SHADOW, m, DungeonTilemap.raisedTileCenterToWorld( cell ), onHit != null ? onHit : new Callback() {
			@Override
			public void call() {
			}
		} );
		mm.setSpeed( 260 );
	}

	//시간의 원: 칼을 하늘로
	public void castFields(){
		play( cast );
		if (visible){
			burst( local( 33f, 11f ), Mote.CHARGE_OUT, 16 );
			burst( local( 33f, 57f ), Mote.WAVE, 16 );
		}
	}

	//발판 붕괴 예고: 솟구쳐 칼을 듦
	public void slamRaise(){
		play( slamUp );
		if (visible) burst( local( 33f, 56f ), Mote.WAVE, 8 );
	}

	//발판 붕괴: 내리꽂음
	public void slamStrike(){
		play( slamDown );
	}

	//분열: 시공 왜곡으로 사라짐
	public void vanish(){
		play( warpOut );
		if (visible){
			burst( eyePoint(), Mote.SHARD, 14 );
			Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.6f );
		}
	}

	//귀환·처음 나타날 때: 틈에서 몸이 맞춰짐
	public void materialize(){
		alpha( 1f );
		play( warpIn );
		if (visible){
			burst( local( 33f, 34f ), Mote.CHARGE_OUT, 18 );
			Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.8f );
		}
	}

	@Override
	public void onComplete( Animation anim ) {
		if (anim == dashEnd || anim == zap || anim == cast || anim == slamDown || anim == warpIn){
			idle();
			return;
		}
		if (anim == aimUp){
			play( aimLoop );
			return;
		}
		if (anim == slamUp){
			play( slamHold );
			return;
		}
		if (anim == warpOut){
			play( hidden );
			return;
		}
		super.onComplete( anim );
	}

	@Override
	public void die() {
		dashing = false;
		dieFx = -1;
		super.die();
		if (thrustBack != null) thrustBack.on = false;
		if (thrustFront != null) thrustFront.on = false;
		if (charge != null) charge.on = false;
	}

	@Override
	public void kill() {
		super.kill();
		if (thrustBack != null) thrustBack.killAndErase();
		if (thrustFront != null) thrustFront.killAndErase();
		if (eyeGlow != null) eyeGlow.killAndErase();
		if (charge != null) charge.killAndErase();
	}

	@Override
	public int blood() {
		return 0xFF9A4DFF;
	}

	// ── 돌진 움직임: 잠깐 웅크렸다가 빠르게 튀어 나가 미끄러지듯 멈춤 ──

	private static class DashTweener extends PosTweener {
		DashTweener( YogFragmentSprite s, PointF to, float time ){
			super( s, to, time );
		}
		@Override
		protected void updateValues( float progress ) {
			float p;
			if (progress < DASH_HOLD){
				p = 0;
			} else {
				float t = (progress - DASH_HOLD) / (1 - DASH_HOLD);
				//빠르게 나가서 천천히 멈춤
				p = 1 - (1 - t) * (1 - t) * (1 - t);
			}
			visual.point( PointF.inter( start, end, p ) );
		}
	}

	// ── 돌진 잔상 ──

	private static class Ghost extends Image {
		private float life = 0.32f;
		Ghost( YogFragmentSprite s ){
			super();
			copy( s );
			x = s.x;
			y = s.y;
			flipHorizontal = s.flipHorizontal;
			hardlight( Random.Int( 3 ) == 0 ? 0x6AD4F0 : 0x8A4DFF );
			alpha( 0.55f );
		}
		@Override
		public void update() {
			super.update();
			life -= Game.elapsed;
			alpha( Math.max( 0, life / 0.32f * 0.55f ) );
			if (life <= 0) killAndErase();
		}
	}

	// ── 빛 입자 ──

	public static class Mote extends PixelParticle.Shrinking {

		private int kind;

		public static final Emitter.Factory THRUST = factory( 0 );
		public static final Emitter.Factory EYE = factory( 1 );
		public static final Emitter.Factory CHARGE = factory( 2 );
		public static final Emitter.Factory SPARK = factory( 3 );
		public static final Emitter.Factory WAVE = factory( 4 );
		public static final Emitter.Factory SHARD = factory( 5 );
		public static final Emitter.Factory CHARGE_OUT = factory( 6 );

		private static Emitter.Factory factory( final int kind ){
			return new Emitter.Factory() {
				@Override
				public void emit( Emitter emitter, int index, float x, float y ) {
					((Mote) emitter.recycle( Mote.class )).reset( kind, x, y );
				}
				@Override
				public boolean lightMode() {
					return kind != 5;
				}
			};
		}

		public void reset( int kind, float x, float y ){
			revive();
			this.kind = kind;
			this.x = x;
			this.y = y;
			acc.set( 0, 0 );
			angularSpeed = 0;
			angle = 0;
			switch (kind){
				case 0: //발밑 분사: 아래로 짧게
					color( Random.oneOf( 0xE6FCFF, 0x6AD4F0, 0xA868FF ) );
					sz( Random.Float( 1, 2 ) );
					left = lifespan = Random.Float( 0.15f, 0.3f );
					speed.set( Random.Float( -4, 4 ), Random.Float( 20, 36 ) );
					break;
				case 1: //눈빛: 천천히 피어오름
					color( Random.oneOf( 0xFFA844, 0xE85C20, 0xFFECA8 ) );
					sz( Random.Float( 1, 1.6f ) );
					left = lifespan = Random.Float( 0.5f, 0.9f );
					speed.set( Random.Float( -3, 3 ), Random.Float( -10, -4 ) );
					break;
				case 2: { //충전: 포구로 빨려 듦
					float a = Random.Float( PointF.PI2 );
					float d = Random.Float( 8, 14 );
					left = lifespan = 0.28f;
					this.x = x + (float)Math.cos( a ) * d;
					this.y = y + (float)Math.sin( a ) * d;
					speed.set( -(float)Math.cos( a ) * d / lifespan, -(float)Math.sin( a ) * d / lifespan );
					color( Random.oneOf( 0xD6A0FF, 0x6AD4F0, 0xF6E2FF ) );
					sz( Random.Float( 1, 2 ) );
					break;
				}
				case 3: //불똥: 사방으로 튐
					speed.polar( Random.Float( PointF.PI2 ), Random.Float( 20, 60 ) );
					acc.set( 0, 40 );
					color( Random.oneOf( 0xFFFFFF, 0xD6A0FF, 0x6AD4F0, 0xA868FF ) );
					sz( Random.Float( 1, 2.5f ) );
					left = lifespan = Random.Float( 0.3f, 0.6f );
					break;
				case 4: //충격파: 바닥을 따라 납작하게 퍼짐
					speed.polar( Random.Float( PointF.PI2 ), Random.Float( 30, 50 ) );
					speed.y *= 0.3f;
					color( Random.oneOf( 0xA868FF, 0x7838D4, 0x6AD4F0 ) );
					sz( Random.Float( 1.5f, 2.5f ) );
					left = lifespan = Random.Float( 0.3f, 0.5f );
					break;
				case 5: //장갑 조각: 튕겨 나가 떨어짐
					speed.polar( Random.Float( PointF.PI2 ), Random.Float( 30, 70 ) );
					acc.set( 0, 120 );
					angularSpeed = Random.Float( -720, 720 );
					color( Random.oneOf( 0xCCCAE6, 0x8482AA, 0x3C2A5E, 0xA868FF ) );
					sz( Random.Float( 1.5f, 3f ) );
					left = lifespan = Random.Float( 0.5f, 0.9f );
					break;
				case 6: //퍼지는 빛: 시계 고리·틈에서 바깥으로
				default:
					speed.polar( Random.Float( PointF.PI2 ), Random.Float( 16, 30 ) );
					color( Random.oneOf( 0xD6A0FF, 0xF6E2FF, 0x6AD4F0 ) );
					sz( Random.Float( 1, 2 ) );
					left = lifespan = Random.Float( 0.4f, 0.7f );
					break;
			}
		}

		private void sz( float s ){
			this.size = s;
			size( s );
		}

		@Override
		public void update() {
			super.update();
			float p = left / lifespan;
			am = kind == 2 ? (1 - p) * 1.5f : (p > 0.8f ? (1 - p) * 5 : 1);
		}
	}
}
