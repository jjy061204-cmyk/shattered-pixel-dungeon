/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡 (25층 고룡의 둥지 보스)
 *
 * dragon_boss.png: 232x208 칸(게임 안에서는 2/3배로 그려 155x139), 56프레임, 오른쪽을 봄
 *  GPT 디자인 시트를 부위별로 녹픽던식으로 다시 찍은 세 자세(rd_stand·rd_inhale·rd_breath)로 만듦
 *  (tools/art-src/dragon/boss/anim.py). 서 있는 자세는 겹 여섯 장(날개·먼 앞다리·꼬리·몸·뒷다리·앞다리)으로 나눠
 *  따로 움직임: 꼬리는 뿌리에서 끝으로 물결이 번지고, 날개는 휘며 막이 접혔다 펴지고, 다리는 칸 단위로 엇갈려 딛음
 *    0-7   대기 (숨 쉬기, 날개·꼬리가 한 박자씩 늦게)   8-15  걷기 (네 발이 엇갈려 딛고 몸이 오르내림)
 *   16-17  물기 준비 / 18-20 물기      21-22 할퀴기 준비 / 23-24 할퀴기
 *   25-26  날개 젖힘 / 27-28 날개 치기  29-30 꼬리 듦 / 31-32 꼬리 휘두르기
 *   33-34  고개를 들며 달아오름        35-38 숨 들이마시기 (둘째 자세)
 *   39-41  브레스 (셋째 자세)          42-44 날갯짓 (날아오르기·내려앉기)
 *   45-46  비틀거림                    47-51 쓰러짐
 *   52-53  몸을 일으킴 (내려찍기 준비)  54 내려찍기   55 불꽃 혀
 *  발바닥 기준선 BY, 몸 가운데 AX: 5x5 몸의 가운데 칸 아래로 두 칸 내려간 곳이 발바닥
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
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.RedDragon;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.TextureFilm;
import com.watabou.noosa.tweeners.Tweener;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class RedDragonSprite extends MobSprite {

	public static final int FW = 232, FH = 208;
	public static final float SCALE = 2f / 3f;
	//발바닥 기준선과 몸 가운데 (칸 안 좌표)
	private static final int AX = 145, BY = 193;
	//한 칸 걷는 데 걸리는 시간 (큰 몸이 천천히 내딛게)
	private static final float STEP_TIME = 0.42f;

	private Animation biteUp, bite, clawUp, claw, wingUp, wing, tailUp, tail, moveUp;
	private Animation pre, inhale, breath, fly, flinchA, roarA, fireS;
	private Animation rear, rearHold, slamA, spit, staggerA;

	private float breathTime = 0;
	private float corruptT = 0;

	public RedDragonSprite() {
		super();

		texture( Assets.Sprites.DRAGON_BOSS );
		TextureFilm frames = new TextureFilm( texture, FW, FH );
		HeroSprite.smooth( texture, SCALE );
		scale.set( SCALE );

		idle = new Animation( 6, true );
		idle.frames( frames, 0, 1, 2, 3, 4, 5, 6, 7 );

		run = new Animation( 19, true );
		run.frames( frames, 8, 9, 10, 11, 12, 13, 14, 15 );

		//기본 공격 동작은 쓰지 않음 (예고 → 들어옴 은 아래 동작들로)
		attack = new Animation( 12, false );
		attack.frames( frames, 18, 19, 20 );
		zap = attack.clone();
		operate = attack.clone();

		biteUp = new Animation( 10, false );
		biteUp.frames( frames, 16, 17 );
		bite = new Animation( 14, false );
		bite.frames( frames, 18, 19, 19, 20, 0 );

		clawUp = new Animation( 10, false );
		clawUp.frames( frames, 21, 22 );
		claw = new Animation( 14, false );
		claw.frames( frames, 23, 23, 24, 0 );

		wingUp = new Animation( 10, false );
		wingUp.frames( frames, 25, 26 );
		wing = new Animation( 14, false );
		wing.frames( frames, 27, 27, 28, 0 );

		tailUp = new Animation( 10, false );
		tailUp.frames( frames, 29, 30 );
		tail = new Animation( 14, false );
		tail.frames( frames, 31, 31, 32, 0 );

		//걷기 전에 앞발을 들어 올림
		moveUp = new Animation( 10, false );
		moveUp.frames( frames, 8, 9, 10 );

		pre = new Animation( 8, false );
		pre.frames( frames, 33, 34 );
		inhale = new Animation( 6, true );
		inhale.frames( frames, 35, 36, 37, 38, 37, 36 );
		breath = new Animation( 12, true );
		breath.frames( frames, 39, 40, 41, 40 );
		fly = new Animation( 10, true );
		fly.frames( frames, 42, 43, 44, 43 );
		flinchA = new Animation( 12, false );
		flinchA.frames( frames, 45, 0 );
		staggerA = new Animation( 4, false );
		staggerA.frames( frames, 45, 46, 46, 46, 45 );
		roarA = new Animation( 6, false );
		roarA.frames( frames, 33, 34, 34, 34, 33, 0 );
		fireS = new Animation( 12, false );
		fireS.frames( frames, 17, 18, 18, 0 );

		rear = new Animation( 8, false );
		rear.frames( frames, 52, 53 );
		rearHold = new Animation( 3, true );
		rearHold.frames( frames, 53, 53, 52, 53 );
		slamA = new Animation( 12, false );
		slamA.frames( frames, 54, 54, 54, 0 );
		spit = new Animation( 12, false );
		spit.frames( frames, 55, 55, 55, 55, 17, 0 );

		die = new Animation( 7, false );
		die.frames( frames, 45, 46, 46, 47, 48, 49, 50, 51 );

		play( idle );
	}

	// ── 자리 ──

	//5x5 몸 가운데 칸 기준: 몸 가운데(AX)가 칸 가운데, 발바닥(BY)이 몸 아래 끝 (바라보는 쪽에 따라 좌우가 뒤집힘)
	@Override
	public PointF worldToCamera( int cell ) {
		final int csize = DungeonTilemap.SIZE;
		int w = Dungeon.level.width();
		float cx = ((cell % w) + 0.5f) * csize;
		float bottom = ((cell / w) + 3f) * csize - 3;
		float ax = (flipHorizontal ? (FW - AX) : AX) * SCALE;
		return new PointF(
				PixelScene.align( Camera.main, cx - ax ),
				PixelScene.align( Camera.main, bottom - BY * SCALE ) );
	}

	//방향은 고룡이 직접 정함 (몸을 트는 데 한 턴)
	@Override
	public void turnTo( int from, int to ) {
	}

	public void face( int facing ){
		flipHorizontal = facing < 0;
		if (ch != null && !isMoving) place( ch.pos );
	}

	@Override
	public void link( Char ch ) {
		super.link( ch );
		if (ch instanceof RedDragon) flipHorizontal = ((RedDragon) ch).facing < 0;
		place( ch.pos );
		renderShadow = false;
	}

	// ── 동작 ──

	private static final int P_BITE = 1, P_TONGUE = 2, P_CLAW = 3, P_WING = 4, P_TAIL = 5, P_MOVE = 6, P_FIRE = 8, P_SLAM = 10;

	public void windup( int type ){
		switch (type){
			case P_BITE: case P_TONGUE: case P_FIRE: play( biteUp ); break;
			case P_SLAM: play( rear ); break;
			case P_CLAW: play( clawUp ); break;
			case P_WING: play( wingUp ); break;
			case P_TAIL: play( tailUp ); break;
			case P_MOVE: play( moveUp ); break;
			default: break;
		}
	}

	public void strike( int type ){
		switch (type){
			case P_BITE: play( bite ); break;
			case P_TONGUE:
				play( spit );
				fireCone();
				break;
			case P_SLAM: play( slamA ); break;
			case P_FIRE: play( fireS ); break;
			case P_CLAW: play( claw ); break;
			case P_WING: play( wing ); break;
			case P_TAIL: play( tail ); break;
			default: idle(); break;
		}
	}

	private void fireCone(){
		if (ch == null || !visible) return;
		PointF m = mouth();
		for (int i = 0; i < 14; i++){
			((FlameParticle) GameScene_emitter().recycle( FlameParticle.class )).reset(
					m.x + Random.Float( -4, 4 ), m.y + Random.Float( -4, 4 ) );
		}
	}

	private com.watabou.noosa.particles.Emitter GameScene_emitter(){
		com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
		if (e != null){
			PointF m = mouth();
			e.pos( m.x - 4, m.y - 4, 8, 8 );
		}
		return e;
	}

	//입 자리 (화면 좌표)
	private PointF mouth(){
		float mx = flipHorizontal ? x + (FW - 206) * SCALE : x + 206 * SCALE;
		float my = y + 91 * SCALE;
		return new PointF( mx, my );
	}

	//걸음: 쿵 하고 내려앉음
	public void stomp( int from, int to ){
		if (parent == null){
			place( to );
			return;
		}
		move( from, to );
		if (visible){
			for (int k = 0; k < 3; k++){
				int c = to + (k - 1) + 2 * Dungeon.level.width();
				if (c >= 0 && c < Dungeon.level.length()) CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 3 );
			}
		}
	}

	public void flinch(){
		if (curAnim == idle) play( flinchA );
	}

	//부위가 부서져 비틀거림
	public void stagger(){
		play( staggerA );
	}

	//2턴 예고 동안 자세를 유지
	public void hold( int type ){
		if (type == P_SLAM && curAnim != rearHold) play( rearHold );
	}

	//한 칸 걷기: 큰 몸이 천천히 내딛음
	@Override
	public void move( int from, int to ) {
		play( run );
		motion = new com.watabou.noosa.tweeners.PosTweener( this, worldToCamera( to ), STEP_TIME );
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
	}

	//내려찍으며 두 칸 앞으로 쏠림
	public void lunge( int from, int to ){
		play( slamA );
		if (parent == null){
			place( to );
			return;
		}
		motion = new com.watabou.noosa.tweeners.PosTweener( this, worldToCamera( to ), 0.16f );
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
	}

	public void roar(){
		play( roarA );
	}

	//날아올라 방 끝에 내려앉음
	public void flyTo( int from, final int to, final int facing ){
		play( fly );
		if (parent == null){
			flipHorizontal = facing < 0;
			place( to );
			return;
		}
		jump( from, to, 56, 0.7f, new Callback() {
			@Override
			public void call() {
				flipHorizontal = facing < 0;
				place( to );
				if (visible) PixelScene.shake( 2, 0.4f );
				play( pre );
			}
		} );
	}

	public void inhale(){
		if (curAnim != fly) play( pre );
	}

	public void inhaleMore(){
		if (curAnim != inhale) play( inhale );
		if (visible){
			PointF m = mouth();
			com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
			if (e != null){
				e.pos( m.x - 10, m.y, 20, 30 );
				e.burst( FlameParticle.FACTORY, 10 );
			}
		}
	}

	//브레스: 입에서 불줄기가 뻗고 예고했던 칸들이 불길에 휩싸임
	public void breathe( int mouthCell, int[] cells ){
		play( breath );
		breathTime = 1.1f;
		if (parent == null) return;
		int shown = 0;
		for (int c : cells){
			if (c < 0 || c >= Dungeon.level.length() || !Dungeon.level.heroFOV[c]) continue;
			CellEmitter.get( c ).burst( FlameParticle.FACTORY, 4 );
			if (shown < 10 && Random.Int( 6 ) == 0){
				shown++;
				((MagicMissile) parent.recycle( MagicMissile.class )).reset( MagicMissile.FIRE, mouthCell, c, null );
			}
		}
	}

	public void land(){
		play( idle );
	}

	@Override
	public void onComplete( Animation anim ) {
		if (anim == bite || anim == claw || anim == wing || anim == tail || anim == flinchA || anim == roarA || anim == fireS
				|| anim == slamA || anim == spit || anim == staggerA){
			idle();
			return;
		}
		if (anim == pre && ch instanceof RedDragon){
			play( inhale );
			return;
		}
		if (anim == rear){
			play( rearHold );
			return;
		}
		super.onComplete( anim );
	}

	@Override
	public void onComplete( Tweener tweener ) {
		super.onComplete( tweener );
		if (!isMoving && curAnim == run) idle();
		if (!isMoving && curAnim == slamA && finished) idle();
	}

	@Override
	public void update() {
		super.update();

		if (breathTime > 0 && (breathTime -= Game.elapsed) <= 0 && curAnim == breath){
			idle();
		}

		if (ch instanceof RedDragon && ch.isAlive()){
			RedDragon d = (RedDragon) ch;
			//몸 어느 칸이든 보이면 보임
			boolean seen = false;
			int w = Dungeon.level.width();
			for (int dy = -2; dy <= 2 && !seen; dy++) for (int dx = -2; dx <= 2 && !seen; dx++){
				int c = d.pos + dx + dy * w;
				if (c >= 0 && c < Dungeon.level.length() && Dungeon.level.heroFOV[c]) seen = true;
			}
			visible = seen;

			//요그의 타락: 보랏빛 핏줄이 맥박처럼 번짐
			if (d.corrupted() && flashTime <= 0){
				corruptT += Game.elapsed;
				float p = 0.5f + 0.5f * (float) Math.sin( corruptT * 3f );
				rm = 1f; gm = 0.80f - 0.08f * p; bm = 1.05f;
				ra = 0.05f * p; ga = 0; ba = 0.12f * p;
			}

			//영웅이 몸 뒤(위쪽)에 서면 살짝 비쳐 보이게
			Char h = Dungeon.hero;
			if (h != null && h.sprite != null){
				int hx = h.pos % w, hy = h.pos / w, cx = d.pos % w, cy = d.pos / w;
				boolean behind = hy < cy + 2 && hy >= cy - 5 && Math.abs( hx - cx ) <= 5;
				alpha( behind ? 0.6f : 1f );
			}
		}
	}

	// ── 부위 칸: 그림 없음 (맞으면 본체가 번쩍임) ──

	public static class Part extends MobSprite {

		public Part(){
			super();
			texture( Assets.Sprites.DRAGON_BOSS );
			TextureFilm frames = new TextureFilm( texture, 16, 16 );
			idle = new Animation( 1, true );
			idle.frames( frames, 0 );
			run = idle.clone();
			attack = idle.clone();
			zap = idle.clone();
			operate = idle.clone();
			die = idle.clone();
			play( idle );
		}

		@Override
		public void link( Char ch ) {
			super.link( ch );
			renderShadow = false;
			visible = false;
		}

		@Override
		public void update() {
			super.update();
			visible = false;
		}

		@Override
		public void draw() {
		}

		@Override
		public void flash() {
			if (ch instanceof RedDragon.Part){
				RedDragon c = ((RedDragon.Part) ch).core();
				if (c != null && c.sprite != null) c.sprite.flash();
			}
		}

		@Override
		public void turnTo( int from, int to ) {
		}
	}
}
