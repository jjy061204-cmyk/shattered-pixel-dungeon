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
 *   56-67  무거운 걸음 (디디는 장 0·6)   68-71 잠   72-75 깨어남   76-81 포효
 *   82-89  특별 대기: 둘러보고 콧김      90-95 꼬리 휘두름   96-101 날개 펴기
 * 102-115  브레스 쓸기: 브레스 자세에서 고개만 일곱 단계(위 → 아래)로 돌림, 단계마다 불빛 두 장
 * 116-119  숨 고르기 (연타 뒤 쉬는 틈): 고개를 떨구고 입을 벌린 채 가슴이 크게 오르내림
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
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonBreathJet;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.DragonFlameParticle;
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
	private static final float STEP_TIME = 0.6f;

	private Animation biteUp, bite, clawUp, claw, wingUp, wing, tailUp, tail, moveUp;
	private Animation pre, inhale, breath, fly, flinchA, roarA, fireS;
	private Animation rear, rearHold, slamA, spit, staggerA;
	private Animation sleepA, wakeA, roarIntroA, lookA, swishA, stretchA;
	//브레스 쓸기: 고개 단계마다 (0 위 … 6 아래), 단계 사이를 넘어가는 한 번짜리 동작
	public static final int PITCHES = 7;
	private final Animation[] sweepA = new Animation[PITCHES];
	private Animation sweepTurn, pantA;
	private int sweepPitch = 3, sweepTarget = 3;
	private TextureFilm film;
	//연타 뒤 숨 고르는 중
	private boolean panting = false;

	//잠든 채로 둠 (입장 컷씬에서 깨울 때까지)
	private boolean dozing = false;
	//가만히 있을 때 가끔 특별 대기 동작
	private int idleLoops = 0, nextSpecial = 3;
	private int lastFrame = -1;
	//영웅이 그림 뒤에 가려질 때만 비침
	private float fade = 1f;
	private com.watabou.noosa.Halo eyeGlow;
	private float eyeT = 0;

	private float breathTime = 0;
	private float corruptT = 0;

	public RedDragonSprite() {
		super();

		texture( Assets.Sprites.DRAGON_BOSS );
		TextureFilm frames = new TextureFilm( texture, FW, FH );
		film = frames;
		HeroSprite.smooth( texture, SCALE );
		scale.set( SCALE );

		idle = new Animation( 6, true );
		idle.frames( frames, 0, 1, 2, 3, 4, 5, 6, 7 );

		//무거운 걸음: 한 칸에 12장, 디디는 장(0·6)에서 땅이 울림
		run = new Animation( 20, true );
		run.frames( frames, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67 );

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
		moveUp.frames( frames, 56, 57, 58 );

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
		roarA = new Animation( 8, false );
		roarA.frames( frames, 76, 77, 78, 79, 78, 79, 80, 81 );
		roarIntroA = new Animation( 7, false );
		roarIntroA.frames( frames, 76, 77, 78, 79, 78, 79, 78, 79, 78, 79, 80, 81 );
		sleepA = new Animation( 2, true );
		sleepA.frames( frames, 68, 69, 70, 71 );
		wakeA = new Animation( 6, false );
		wakeA.frames( frames, 72, 73, 74, 75 );
		lookA = new Animation( 7, false );
		lookA.frames( frames, 82, 83, 84, 84, 85, 86, 87, 87, 88, 89 );
		swishA = new Animation( 8, false );
		swishA.frames( frames, 90, 91, 92, 93, 94, 95 );
		stretchA = new Animation( 6, false );
		stretchA.frames( frames, 96, 97, 98, 99, 99, 100, 101 );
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

		for (int i = 0; i < PITCHES; i++){
			sweepA[i] = new Animation( 10, true );
			sweepA[i].frames( frames, 102 + 2 * i, 103 + 2 * i, 102 + 2 * i, 103 + 2 * i, 103 + 2 * i );
		}
		pantA = new Animation( 4, true );
		pantA.frames( frames, 116, 117, 118, 119, 118, 117 );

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
		if (ch instanceof RedDragon){
			flipHorizontal = ((RedDragon) ch).facing < 0;
			dozing = !((RedDragon) ch).awake();
			panting = ((RedDragon) ch).resting();
		}
		place( ch.pos );
		renderShadow = false;
		idle();
	}

	@Override
	public void idle() {
		if (dozing) play( sleepA );
		else if (panting) play( pantA );
		else play( idle );
	}

	// ── 숨 고르기 (연타 뒤 쉬는 틈) ──

	public void pant( boolean on ){
		panting = on;
		if (on){
			if (curAnim != pantA) play( pantA );
			puff();
		} else if (curAnim == pantA){
			play( idle );
		}
	}

	public boolean panting(){
		return panting;
	}

	//숨을 몰아쉬며 콧구멍에서 연기 (가끔 불티)
	private void puff(){
		if (!visible || parent == null) return;
		PointF m = mouth();
		com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
		if (e != null){
			e.pos( m.x - 3, m.y + 2, 6, 4 );
			e.burst( Speck.factory( Speck.SMOKE ), 3 );
		}
		if (Random.Int( 2 ) == 0){
			com.watabou.noosa.particles.Emitter e2 = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
			if (e2 != null){
				e2.pos( m.x - 2, m.y + 2, 4, 3 );
				e2.burst( DragonFlameParticle.SPARK, 2 );
			}
		}
	}

	// ── 브레스 쓸기 ──

	//고개를 pitch 단계(0 위 … 6 아래)로 돌리며 cells 로 불줄기를 뿜음 (다음 갈래까지 그 자세로 불을 뿜고 있음)
	public void sweep( int pitch, int[] cells ){
		pitch = Math.max( 0, Math.min( PITCHES - 1, pitch ) );
		boolean inSweep = curAnim == sweepTurn || isSweep( curAnim );
		int from = inSweep ? sweepPitch : 3;
		sweepTarget = pitch;
		if (from != pitch){
			int n = Math.abs( pitch - from ), d = pitch > from ? 1 : -1;
			int[] fr = new int[n];
			for (int i = 0; i < n; i++) fr[i] = 102 + 2 * (from + d * (i + 1));
			sweepTurn = new Animation( 22, false );
			sweepTurn.frames( film, toObj( fr ) );
			play( sweepTurn );
		} else {
			play( sweepA[pitch] );
		}
		sweepPitch = pitch;
		breathTime = 0;
		if (parent != null && visible){
			PointF m = sweepMouth( pitch );
			DragonBreathJet.fire( m, cells, 0.6f, 110f, true );
			com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
			if (e != null){
				e.pos( m.x - 6, m.y - 6, 12, 12 );
				e.burst( DragonFlameParticle.FACTORY, 10 );
			}
		}
	}

	//다 쓸고 나서 고개를 거둠
	public void sweepEnd(){
		breathTime = 0.5f;
	}

	private boolean isSweep( Animation a ){
		if (a == null) return false;
		for (Animation s : sweepA) if (s == a) return true;
		return false;
	}

	private static Object[] toObj( int[] a ){
		Object[] o = new Object[a.length];
		for (int i = 0; i < a.length; i++) o[i] = a[i];
		return o;
	}

	//쓸기 자세의 입 (화면 좌표): 브레스 그림의 입(176, 80)을 목 뿌리(118, 86)를 축으로 돌림 — tools/art-src/dragon/boss/anim.py
	private PointF sweepMouth( int pitch ){
		float deg = -15 + 5 * pitch;
		float lift = new float[]{ 2, 1, 1, 0, -1, -1, -2 }[pitch];
		double a = Math.toRadians( deg );
		float dx = 176 - 118, dy = 80 - 86;
		//브레스 그림 좌표 → 칸 좌표 (발바닥 (111,169) 이 (AX, BY))
		float fx = 118 + (float)(Math.cos( a ) * dx - Math.sin( a ) * dy) + (AX - 111);
		float fy = 86 + (float)(Math.sin( a ) * dx + Math.cos( a ) * dy) - lift + (BY - 169);
		float mx = flipHorizontal ? x + (FW - fx) * SCALE : x + fx * SCALE;
		return new PointF( mx, y + fy * SCALE );
	}

	public PointF mouthPoint(){
		if (isSweep( curAnim ) || curAnim == sweepTurn) return sweepMouth( sweepPitch );
		return mouth();
	}

	// ── 입장 컷씬 ──

	public void doze(){
		dozing = true;
		play( sleepA );
	}

	public boolean dozing(){
		return dozing;
	}

	//눈을 뜨고 몸을 일으킴 (끝나면 그대로 선 자세)
	public void wakeUp(){
		dozing = false;
		play( wakeA );
		if (parent != null && visible){
			PointF e = eyePoint( 191, 96 );
			if (eyeGlow != null) eyeGlow.killAndErase();
			eyeGlow = new com.watabou.noosa.Halo( 5, 0xFF3A20, 0.9f ).point( e.x, e.y );
			eyeT = 1.2f;
			parent.add( eyeGlow );
		}
	}

	//등장 포효: 날개를 활짝 펴고 고개를 치켜들어 길게 울부짖음
	public void roarIntro(){
		dozing = false;
		play( roarIntroA );
		if (parent != null && visible){
			PointF m = mouth();
			com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
			if (e != null){
				e.pos( m.x - 12, m.y - 14, 10, 8 );
				e.burst( DragonFlameParticle.FACTORY, 16 );
			}
			int w = Dungeon.level.width();
			for (int dx = -3; dx <= 3; dx++){
				int c = ch.pos + dx + 2 * w;
				if (c >= 0 && c < Dungeon.level.length()) CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 4 );
			}
		}
	}

	private PointF eyePoint( float fx, float fy ){
		return new PointF( flipHorizontal ? x + (FW - fx) * SCALE : x + fx * SCALE, y + fy * SCALE );
	}

	// ── 동작 ──

	private static final int P_BITE = 1, P_TONGUE = 2, P_CLAW = 3, P_WING = 4, P_TAIL = 5, P_MOVE = 6, P_FIRE = 8, P_SLAM = 10, P_REACH = 11, P_DIVE = 12, P_FLAME_CLAW = 13;

	public void windup( int type ){
		switch (type){
			case P_BITE: case P_TONGUE: case P_FIRE: play( biteUp ); break;
			case P_SLAM: play( rear ); break;
			case P_CLAW: case P_REACH: case P_FLAME_CLAW: play( clawUp ); break;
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
			case P_CLAW: case P_REACH: play( claw ); break;
			case P_WING: play( wing ); break;
			case P_TAIL: play( tail ); break;
			default: idle(); break;
		}
	}

	private void fireCone(){
		if (ch == null || !visible) return;
		com.watabou.noosa.particles.Emitter e = GameScene_emitter();
		if (e != null) e.burst( DragonFlameParticle.FACTORY, 12 );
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

	//걸음: 발을 높이 들어 쿵 하고 내딛음
	public void stomp( int from, int to ){
		if (parent == null){
			place( to );
			return;
		}
		//먼지·땅울림은 걸음의 디디는 장에서 (footfall)
		move( from, to );
	}

	public void flinch(){
		if (curAnim == idle || curAnim == lookA || curAnim == swishA || curAnim == stretchA || curAnim == pantA) play( flinchA );
	}

	//부위가 부서져 비틀거림
	public void stagger(){
		play( staggerA );
	}

	//2턴 예고 동안 자세를 유지
	public void hold( int type ){
		if (type == P_SLAM && curAnim != rearHold) play( rearHold );
		if (type == P_DIVE && curAnim != fly) play( fly );
		if (type == P_FLAME_CLAW) chargeClaw();
	}

	//불꽃 발톱을 모음: 앞발을 치켜든 자세를 유지하고, 입가에도 불티
	public void chargeClaw(){
		if (curAnim != clawUp){
			play( clawUp );
		}
		if (visible){
			PointF m = mouth();
			com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
			if (e != null){
				e.pos( m.x - 3, m.y, 6, 4 );
				e.burst( DragonFlameParticle.SPARK, 4 );
			}
		}
	}

	// ── 강습 (12-20 밤) ──
	//날개를 크게 쳐 날아올라 떠 있음 (2턴 예고 동안): 발치에 먼지·바람, 몸이 위로 뜸
	public void soar(){
		play( fly );
		if (ch == null || parent == null) return;
		PointF up = worldToCamera( ch.pos );
		up.y -= 28;
		motion = new com.watabou.noosa.tweeners.PosTweener( this, up, 0.45f );
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
		if (visible){
			PixelScene.shake( 1.5f, 0.35f );
			com.watabou.noosa.audio.Sample.INSTANCE.play( Assets.Sounds.PUFF, 1f, 0.5f );
			int w = Dungeon.level.width();
			for (int dx = -2; dx <= 2; dx++){
				int c = ch.pos + dx + 2 * w;
				if (c >= 0 && c < Dungeon.level.length()) CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 4 );
			}
		}
	}

	//낮게 활공해 내리꽂음: 떠 있던 자리에서 낮은 호를 그리며 빠르게 날아가 쿵
	public void dive( int from, final int to, final int facing ){
		play( fly );
		if (parent == null){
			flipHorizontal = facing < 0;
			place( to );
			idle();
			return;
		}
		flipHorizontal = facing < 0;
		jump( from, to, 10, 0.3f, new Callback() {
			@Override
			public void call() {
				flipHorizontal = facing < 0;
				place( to );
				play( slamA );
				if (visible){
					PixelScene.shake( 5, 0.6f );
					int w = Dungeon.level.width();
					for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
						if (Math.abs( dx ) < 2 && Math.abs( dy ) < 2) continue;
						int c = to + dx + dy * w;
						if (c >= 0 && c < Dungeon.level.length()) CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 3 );
					}
				}
			}
		} );
	}

	//강습이 취소됨: 제자리로 내려앉음
	public void settle(){
		if (ch == null) return;
		if (parent == null){ place( ch.pos ); idle(); return; }
		motion = new com.watabou.noosa.tweeners.PosTweener( this, worldToCamera( ch.pos ), 0.3f );
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
		play( slamA );
	}

	//한 칸 걷기: 큰 몸이 천천히 내딛음
	@Override
	public void move( int from, int to ) {
		play( run );
		lastFrame = -1;
		//디딜 때(시작·한가운데·끝) 거의 멈추고, 발을 들어 옮길 때 앞으로 쏠림
		motion = new com.watabou.noosa.tweeners.PosTweener( this, worldToCamera( to ), STEP_TIME ){
			@Override
			protected void updateValues( float progress ) {
				float a = (float)(4 * Math.PI);
				super.updateValues( progress - (float)Math.sin( progress * a ) / a );
			}
		};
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
				e.burst( DragonFlameParticle.FACTORY, 10 );
			}
		}
	}

	public void land(){
		play( idle );
	}

	//발을 디딤: 땅이 울리고 발치에 먼지
	private void footfall( boolean front ){
		if (ch == null || !visible || parent == null) return;
		PixelScene.shake( 1.3f, 0.14f );
		com.watabou.noosa.audio.Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.35f, 0.55f );
		int w = Dungeon.level.width();
		int f = flipHorizontal ? -1 : 1;
		int[] xs = front ? new int[]{ f, 2 * f } : new int[]{ -f, -2 * f };
		for (int dx : xs){
			int c = ch.pos + dx + 2 * w;
			if (c >= 0 && c < Dungeon.level.length()) CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 3 );
		}
	}

	//콧김: 고개를 숙이며 콧구멍에서 연기와 불티
	private void snort(){
		if (!visible || parent == null) return;
		PointF m = mouth();
		com.watabou.noosa.particles.Emitter e = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
		if (e != null){
			e.pos( m.x - 2 * (flipHorizontal ? -1 : 1), m.y + 1, 4, 3 );
			e.burst( Speck.factory( Speck.SMOKE ), 2 );
		}
		com.watabou.noosa.particles.Emitter e2 = com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene.emitter();
		if (e2 != null){
			e2.pos( m.x - 2, m.y, 4, 3 );
			e2.burst( DragonFlameParticle.SPARK, 3 );
		}
	}

	//화면 좌표 (wx, wy)에 지금 고룡 그림의 칸이 있는지
	private boolean opaqueAt( float wx, float wy ){
		if (texture == null || frame == null) return false;
		float lx = (wx - x) / scale.x, ly = (wy - y) / scale.y;
		if (lx < 0 || ly < 0 || lx >= FW || ly >= FH) return false;
		if (flipHorizontal) lx = FW - 1 - lx;
		int tx = (int)(frame.left * texture.width + lx), ty = (int)(frame.top * texture.height + ly);
		if (tx < 0 || ty < 0 || tx >= texture.width || ty >= texture.height) return false;
		return (texture.getPixel( tx, ty ) >>> 24) > 0x60;
	}

	@Override
	public void onComplete( Animation anim ) {
		if (anim == sweepTurn){
			play( sweepA[sweepTarget] );
			return;
		}
		if (anim == pantA){
			puff();
			return;
		}
		if (anim == idle && !dozing && ch instanceof RedDragon && ch.isAlive() && !isMoving){
			if (++idleLoops >= nextSpecial){
				idleLoops = 0;
				nextSpecial = Random.IntRange( 2, 4 );
				switch (Random.Int( 3 )){
					case 0: play( lookA ); break;
					case 1: play( swishA ); break;
					default: play( stretchA ); break;
				}
				return;
			}
		}
		if (anim == lookA || anim == swishA || anim == stretchA || anim == wakeA || anim == roarIntroA){
			idle();
			return;
		}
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
		boolean stepDone = tweener == motion && curAnim == run;
		super.onComplete( tweener );
		if (stepDone) footfall( false );
		if (!isMoving && curAnim == run) idle();
		if (!isMoving && curAnim == slamA && finished) idle();
	}

	@Override
	public void update() {
		super.update();

		if (breathTime > 0 && (breathTime -= Game.elapsed) <= 0 && (curAnim == breath || isSweep( curAnim ) || curAnim == sweepTurn)){
			idle();
		}

		//걸음의 디딤 · 콧김 (장이 바뀔 때)
		if (curAnim != null && curFrame != lastFrame){
			lastFrame = curFrame;
			//앞발은 걸음 한가운데(6장)에서 디딤, 뒷발은 한 칸 이동이 끝날 때 (onComplete)
			if (curAnim == run && curFrame == 6) footfall( true );
			if (curAnim == lookA && curFrame == 6) snort();
		}
		if (curAnim != run && curAnim != lookA) lastFrame = -1;

		if (eyeGlow != null){
			eyeT -= Game.elapsed;
			eyeGlow.alpha( Math.max( 0f, Math.min( 1f, eyeT ) ) );
			if (eyeT <= 0){
				eyeGlow.killAndErase();
				eyeGlow = null;
			}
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

			//영웅이 고룡 그림(날개·꼬리·머리) 뒤에 실제로 가려질 때만 살짝 비침
			Char h = Dungeon.hero;
			boolean covered = false;
			if (h != null && h.sprite != null && h.sprite.visible && visible){
				PointF hc = h.sprite.center();
				covered = opaqueAt( hc.x, hc.y ) || opaqueAt( hc.x, hc.y - 4 ) || opaqueAt( hc.x - 3, hc.y + 2 ) || opaqueAt( hc.x + 3, hc.y + 2 );
			}
			float target = covered ? 0.55f : 1f;
			fade += (target - fade) * Math.min( 1f, Game.elapsed * 8f );
			if (Math.abs( fade - target ) < 0.01f) fade = target;
			alpha( fade );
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
