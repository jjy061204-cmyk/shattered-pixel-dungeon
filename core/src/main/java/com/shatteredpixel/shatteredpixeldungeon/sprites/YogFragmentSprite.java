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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.gltextures.SmartTexture;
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
import com.watabou.utils.RectF;

//yog_fragment.png: 192x192 칸(게임 안에서는 1/3배로 그려 64x64 크기, 영웅 정밀 도트와 같은 밀도), 173프레임, 오른쪽을 봄
//  12-28: 장마다 빈 둘레를 잘라 묶어 두고 자리는 YogFrames에 - 높이 든 칼·날개 끝은 칸 밖까지 그려짐 (Cell)
//  차원 조각으로 이루어진 모빌슈트풍 기사: 갈라진 장갑 사이로 허공의 빛이 새고, 등 뒤에 반투명 수정 날개
//  평소 동작은 자연스러운 기체 움직임, 목각인형(위에서 내려온 줄)은 등장·몸부림·쓰러짐에만
//    0-23  대기 (떠서 천천히 오르내림, 날개가 숨 쉬듯 펼쳐졌다 접힘, 파편이 몸 주위를 돎)
//   24-29  돌진 (1판 그대로: 웅크림 → 분사 → 잔상 → 급제동)
//   30-40  베기 (가라앉아 힘을 모음 → 칼을 들어 젖힘 → 날개를 활짝 → 초승달 베기 → 끝까지 휘두름)
//   41-47  베기 뒤 (평소 자세로 돌아옴)
//   48-55  조준 (칼이 줄어들며 주먹 포구를 들어 올림) / 56-59 조준 유지 (충전 고리, 날개가 빛남)
//   60-68  발사 (섬광 → 반동으로 뒤로 밀리며 날개가 확 펼쳐짐 → 칼이 다시 맺힘)
//   69-82  시간의 원 (칼을 하늘로, 날개를 활짝 펴고 시계 고리가 커짐 → 내림)
//   83-88  솟구침 / 89-92 공중에서 버팀 / 93-102 내리꽂음 (날개를 접고 떨어져 꽂힘 → 충격파 → 일어섬)
//  103-118 몸부림 (감춰져 있던 줄이 드러나 경련하듯 꺾임 → 웅크려 힘을 모음)  ← 목각인형
//  119-124 움찔
//  125-130 몸이 허공 조각으로 풀림 / 131-137 시공 왜곡 / 138-141 숨음
//  142-146 줄에 끌려 일어남 (등장·귀환의 끝)  ← 목각인형
//  147-172 쓰러짐 (줄이 드러남 → 머리 → 앞 손목 → 뒤 손목 → 두 무릎 차례로 끊어짐 → 고꾸라짐 → 조각나 틈으로)  ← 목각인형
//  1페이즈(12-28)는 yog_human.png: 44x32 칸 1배 도트, 56프레임 - 원작 전사의 몸에 분체의 투구·장갑·에너지 검·수정 날개 (fragment/human.py)
//    0-7 대기 / 8-9 웅크림 / 10-11 나아감 / 12-13 멈춤 / 14-18 베기 / 19-21 겨눔 / 22-23 겨눈 채 / 24-27 쏨 / 28-33 시간의 원
//    34-39 몸부림(줄에 매달림) / 40-41 떠오른 채 / 42-43 움찔 / 44-49 나타남 / 50-52 솟구침 / 53-55 내리꽂음
public class YogFragmentSprite extends MobSprite implements ChampionStrike.Lunging {

	private static final float DASH_TIME = 0.42f;
	private static final float DASH_HOLD = 0.3f;	//처음 30%는 웅크렸다가 튀어 나감

	private Animation dashStart, dashLoop, dashEnd;
	private Animation attackRecover;
	private Animation aimUp, aimLoop;
	private Animation cast;
	private Animation slamUp, slamHold, slamDown;
	private Animation rage, rageHold, flinch;
	private Animation vanish, hidden, materialize;
	private Animation windUp;                 //칼을 뒤로 젖힌 채 버팀
	private Animation roar;                   //변신을 마치고 날개를 활짝

	private boolean human = false;

	private Emitter thrustBack, thrustFront;
	private Emitter eyeGlow;
	private Emitter charge;

	private boolean dashing = false;
	private boolean thrustStrong = false;
	private float ghostTimer = 0, ghostFrame = -1;
	private boolean slashFx = false;
	private boolean slamFx = false;
	private int dieFx = -1;
	private int rageFx = -1;

	//그림 한 칸 크기와 그리는 배율 (좌표·효과 위치는 모두 64 기준)
	private static final int FRAME = 192;
	private static final float SCALE = 1f / 3f;
	private static final int H_W = 44, H_H = 32;

	private static int[] range( int from, int count ){
		int[] r = new int[count];
		for (int i = 0; i < count; i++) r[i] = from + i;
		return r;
	}

	private static int[] cat( int[]... parts ){
		int n = 0;
		for (int[] p : parts) n += p.length;
		int[] r = new int[n];
		int i = 0;
		for (int[] p : parts) for (int v : p) r[i++] = v;
		return r;
	}

	private static int[] of( int... v ){
		return v;
	}

	public YogFragmentSprite() {
		super();
		//칸에 놓이지 않는 그림(공격 단추 등)도 지금 모습으로
		YogFragment now = Dungeon.level instanceof DimensionBossLevel ? ((DimensionBossLevel) Dungeon.level).fragment() : null;
		if (now != null && now.human()) human();
		else great();
		play( idle );
	}

	//투구를 쓴 사람 모습 (1페이즈)
	private void human(){
		human = true;
		texture( Assets.Sprites.YOG_HUMAN );
		TextureFilm frames = new TextureFilm( texture, H_W, H_H );
		scale.set( 1f );

		idle = anim( frames, 9, true, range( 0, 8 ) );
		dashStart = anim( frames, 14, false, 8, 9 );
		dashLoop = anim( frames, 16, true, 10, 11 );
		dashEnd = anim( frames, 10, false, 12, 13 );
		run = dashLoop;
		attack = anim( frames, 12, false, 14, 15, 16 );
		attackRecover = anim( frames, 12, false, 16, 17, 18 );
		windUp = anim( frames, 6, true, 15, 14 );
		aimUp = anim( frames, 12, false, 19, 20, 21 );
		aimLoop = anim( frames, 8, true, 22, 23 );
		zap = anim( frames, 12, false, 24, 25, 26, 27 );
		cast = anim( frames, 10, false, 28, 29, 30, 31, 32, 33, 32, 33 );
		slamUp = anim( frames, 12, false, 50, 51 );
		slamHold = anim( frames, 6, true, 51, 52 );
		slamDown = anim( frames, 10, false, 53, 53, 54, 54, 55 );
		rage = anim( frames, 12, false, 34, 35, 36, 37, 34, 36, 38, 39 );
		rageHold = anim( frames, 8, true, 40, 41 );
		flinch = anim( frames, 12, false, 42, 43 );
		materialize = anim( frames, 10, false, 44, 45, 46, 47, 48, 49 );
		vanish = anim( frames, 12, false, 49, 48, 47, 46, 45, 44 );
		hidden = anim( frames, 6, true, 44 );
		roar = cast;
		die = vanish;
	}

	private static Animation anim( TextureFilm film, int fps, boolean loop, int... f ){
		Animation a = new Animation( fps, loop );
		a.frames( film, (Object[]) box( f ) );
		return a;
	}

	//사람 ↔ 큰 기사: 그림과 동작을 통째로 바꿈. 선 칸은 그대로
	public void transform( boolean toHuman ){
		if (human == toHuman) return;
		if (motion != null){
			motion.killAndErase();
			motion = null;
		}
		dashing = plunging = false;
		synchronized (this){
			isMoving = false;
			notifyAll();
		}
		boolean flip = flipHorizontal;
		if (toHuman) human();
		else {
			human = false;
			great();
		}
		play( idle );
		flipHorizontal = flip;
		if (ch != null) place( ch.pos );
	}

	private void great(){
		texture( Assets.Sprites.YOG_FRAGMENT );
		TextureFilm frames = new TextureFilm( texture );
		for (int i = 0; i < YogFrames.F.length; i++) frames.add( i, new Cell( texture, YogFrames.F[i] ) );
		HeroSprite.smooth( texture, SCALE );
		scale.set( SCALE );

		//떠서 천천히 오르내림
		idle = new Animation( 9, true );
		idle.frames( frames, (Object[]) box( range( 0, 24 ) ) );

		dashStart = new Animation( 14, false );
		dashStart.frames( frames, 24, 25 );
		dashLoop = new Animation( 16, true );
		dashLoop.frames( frames, 26, 27 );
		dashEnd = new Animation( 10, false );
		dashEnd.frames( frames, 28, 28, 29 );
		run = dashLoop;

		//베기: 두 번째 초승달(36)에서 맞음, 이어서 끝까지 휘두르고 돌아오는 동작은 기다리지 않음
		attack = new Animation( 18, false );
		attack.frames( frames, (Object[]) box( of( 30, 31, 31, 32, 33, 34, 34, 35, 36 ) ) );
		attackRecover = new Animation( 14, false );
		attackRecover.frames( frames, (Object[]) box( cat( range( 37, 4 ), range( 41, 7 ) ) ) );

		//조준: 칼이 줄어들며 주먹 포구를 들어 올림
		aimUp = new Animation( 14, false );
		aimUp.frames( frames, (Object[]) box( range( 48, 8 ) ) );
		aimLoop = new Animation( 8, true );
		aimLoop.frames( frames, 56, 57, 58, 59 );

		zap = new Animation( 14, false );
		zap.frames( frames, (Object[]) box( range( 60, 9 ) ) );

		cast = new Animation( 12, false );
		cast.frames( frames, (Object[]) box( cat( range( 69, 10 ), range( 72, 7 ), range( 79, 4 ) ) ) );

		slamUp = new Animation( 12, false );
		slamUp.frames( frames, (Object[]) box( range( 83, 6 ) ) );
		slamHold = new Animation( 8, true );
		slamHold.frames( frames, 89, 90, 91, 92 );
		slamDown = new Animation( 13, false );
		slamDown.frames( frames, (Object[]) box( of( 93, 94, 95, 96, 96, 97, 98, 99, 100, 101, 102 ) ) );

		rage = new Animation( 14, false );
		rage.frames( frames, (Object[]) box( of( 103, 104, 103, 104, 105, 106, 105, 106, 107, 108, 107, 108,
				109, 110, 111, 112, 113, 114, 115, 116, 117, 118 ) ) );
		rageHold = new Animation( 10, true );
		rageHold.frames( frames, 116, 117, 118, 117 );
		flinch = new Animation( 16, false );
		flinch.frames( frames, (Object[]) box( range( 119, 6 ) ) );

		vanish = new Animation( 11, false );
		vanish.frames( frames, (Object[]) box( range( 125, 13 ) ) );
		hidden = new Animation( 6, true );
		hidden.frames( frames, 138, 139, 140, 141 );
		materialize = new Animation( 12, false );
		materialize.frames( frames, (Object[]) box( of( 137, 136, 135, 134, 133, 132, 131, 130, 129, 128, 127, 126, 125,
				142, 143, 143, 144, 145, 146 ) ) );

		die = new Animation( 10, false );
		die.frames( frames, (Object[]) box( DIE ) );

		windUp = anim( frames, 6, true, 31, 32 );
		roar = anim( frames, 10, false, cat( range( 69, 10 ), range( 72, 7 ), range( 79, 4 ) ) );
	}

	//쓰러짐 프레임 순서 (자리마다 덧붙는 효과는 update에서)
	private static final int[] DIE = { 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 159,
			160, 161, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172 };

	private static Integer[] box( int[] v ){
		Integer[] r = new Integer[v.length];
		for (int i = 0; i < v.length; i++) r[i] = v[i];
		return r;
	}

	//한 장의 그림: 칸(192x192) 안에서의 자리를 함께 지님. 칸 밖으로 나간 부분도 그대로 그려짐
	private static class Cell extends RectF {
		private final short[] at;
		Cell( SmartTexture tx, short[] at ){
			super( at[0] / (float) tx.width, at[1] / (float) tx.height, (at[0] + at[2]) / (float) tx.width, (at[1] + at[3]) / (float) tx.height );
			this.at = at;
		}
	}

	//크기는 언제나 칸 크기로 (서 있는 자리·눈·포구 계산이 그대로 맞게)
	@Override
	public void frame( RectF f ){
		super.frame( f );
		if (f instanceof Cell){
			width = height = FRAME;
			updateVertices();
		}
	}

	@Override
	protected void updateVertices(){
		super.updateVertices();
		if (!(frame instanceof Cell)) return;
		short[] at = ((Cell) frame).at;
		float l = flipHorizontal ? FRAME - at[4] - at[2] : at[4], t = at[5];
		vertices[0] = vertices[12] = l;
		vertices[4] = vertices[8] = l + at[2];
		vertices[1] = vertices[5] = t;
		vertices[9] = vertices[13] = t + at[3];
	}

	@Override
	protected PointF frameOrigin( RectF f ){
		return f instanceof Cell ? new PointF( ((Cell) f).at[4], ((Cell) f).at[5] ) : null;
	}

	private YogFragment frag(){
		return ch instanceof YogFragment ? (YogFragment) ch : null;
	}

	// ── 칸 안의 위치 (오른쪽을 볼 때 기준, 왼쪽을 보면 뒤집음) ──

	//큰 기사 그림의 자리(64칸 기준) / 사람 그림의 자리(44x32칸 기준)
	private PointF spot( float gx, float gy, float hx, float hy ){
		return human ? local( hx, hy ) : local( gx, gy );
	}

	private PointF foot(){ return spot( 33f, 56f, 22f, 30f ); }

	private PointF local( float lx, float ly ){
		return new PointF( x + (flipHorizontal ? width() - lx : lx), y + ly );
	}

	//가슴의 요그제바 눈
	public PointF eyePoint(){
		return spot( 33.4f, 20.6f, 23f, 24f );
	}

	//움직이는 중이면 도착할 곳의 눈 위치
	public PointF destinationEye(){
		PointF c = destinationCenter();
		return new PointF( c.x + (flipHorizontal ? -0.4f : 0.4f), c.y - height() / 2f + (human ? 24f : 20.6f) );
	}

	//주먹 포구 (조준 자세)
	public PointF muzzle(){
		return spot( 56f, 21.5f, 29.5f, 22.5f );
	}

	// ── 이어 붙는 효과 ──

	@Override
	public void link( Char ch ) {
		super.link( ch );
		if (ch instanceof YogFragment) transform( ((YogFragment) ch).human() );

		thrustBack = makeEmitter( Mote.THRUST, 0.05f );
		thrustFront = makeEmitter( Mote.THRUST, 0.05f );
		eyeGlow = makeEmitter( Mote.EYE, 0.22f );
		charge = makeEmitter( Mote.CHARGE, 0.025f );
		if (charge != null) charge.on = false;

		YogFragment f = frag();
		if (f != null){
			if (f.splitting()) play( hidden );
			else if (f.breaking()) play( rageHold );
			else hold( f.stance() );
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
		return curAnim != hidden && curAnim != vanish && curAnim != materialize && curAnim != die
				&& (ch == null || ch.isAlive());
	}

	@Override
	public void update() {
		super.update();

		boolean body = bodyShown();
		//발밑 추진 불꽃 (돌진·솟구칠 때는 더 세게)
		boolean strong = curAnim == dashLoop || curAnim == slamUp || curAnim == slamHold;
		float bob = (curAnim == idle) ? (float)Math.sin( curFrame / 24f * Math.PI * 2 ) * 1.0f : 0;
		if (thrustBack != null){
			PointF p = spot( 28.3f, 53.6f + bob + (curAnim == slamHold ? -6 : 0), 20f, 28f );
			thrustBack.pos( p.x - 1, p.y, 2, 1 );
			thrustBack.visible = visible;
		}
		if (thrustFront != null){
			PointF p = spot( 39f, 53f + bob + (curAnim == slamHold ? -6 : 0), 24f, 28f );
			thrustFront.pos( p.x - 1, p.y, 2, 1 );
			thrustFront.visible = visible;
		}
		//세기가 바뀔 때만 다시 뿜음
		boolean wantOn = body && curAnim != dashStart && (!human || curAnim == dashLoop);
		if (strong != thrustStrong){
			thrustStrong = strong;
			if (thrustBack != null) thrustBack.pour( Mote.THRUST, strong ? 0.015f : 0.05f );
			if (thrustFront != null) thrustFront.pour( Mote.THRUST, strong ? 0.015f : 0.05f );
		}
		if (thrustBack != null) thrustBack.on = wantOn;
		if (thrustFront != null) thrustFront.on = wantOn;
		if (eyeGlow != null){
			PointF p = curAnim == hidden ? local( 33f, 30f ) : eyePoint();
			if (human) eyeGlow.pos( p.x - 0.5f, p.y - 0.5f, 1, 1 );
			else eyeGlow.pos( p.x - 1.5f, p.y - 1.5f + bob, 3, 3 );
			eyeGlow.visible = visible;
			eyeGlow.on = curAnim != vanish && curAnim != materialize && curAnim != die && (ch == null || ch.isAlive());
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
			//맨 뒤에 끼워 넣으면 이 그림이 한 칸 밀려 같은 프레임에 다시 불림: 프레임마다 한 번만 셈 (안 그러면 느린 기기에서 끝없이 돎)
			if (p > DASH_HOLD && ghostFrame != Game.timeTotal){
				ghostFrame = Game.timeTotal;
				ghostTimer -= Game.elapsed;
				if (ghostTimer <= 0){
					ghostTimer = 0.035f;
					if (visible && parent != null) parent.addToBack( new Ghost( this ) );
				}
			}
		}

		//베는 순간
		if (curAnim == attack){
			if (curFrame == (human ? 2 : 7) && !slashFx){
				slashFx = true;
				if (visible){
					Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.75f );
					burst( spot( 52f, 26f, 34f, 20f ), Mote.SPARK, human ? 5 : 10 );
				}
			}
		} else {
			slashFx = false;
		}

		//내리꽂는 순간
		if (curAnim == slamDown){
			if (curFrame == (human ? 0 : 2) && !slamFx){
				slamFx = true;
				if (visible){
					PixelScene.shake( 3, 0.4f );
					Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.8f, 0.8f );
					burst( spot( 47f, 56f, 26f, 30f ), Mote.WAVE, human ? 12 : 22 );
					burst( spot( 47f, 56f, 26f, 30f ), Mote.SPARK, 8 );
				}
			}
		} else {
			slamFx = false;
		}

		//쓰러질 때 프레임마다 덧붙는 효과 (DIE 순서의 자리)
		if (curAnim == die && !human && visible && curFrame != dieFx){
			dieFx = curFrame;
			switch (curFrame){
				case 0:
					burst( eyePoint(), Mote.SPARK, 12 );
					break;
				case 2:
					//머리 줄이 끊김
					snap( local( 33f, 6f ) );
					break;
				case 4:
					//앞 손목 줄
					snap( local( 46f, 30f ) );
					break;
				case 5:
					//칼날이 부서짐
					burst( local( 47f, 42f ), Mote.SHARD, 10 );
					Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1.3f );
					break;
				case 6:
					//뒤 손목 줄
					snap( local( 21f, 31f ) );
					break;
				case 8:
					//두 무릎 줄
					snap( local( 30f, 41f ) );
					snap( local( 39f, 40f ) );
					break;
				case 11:
					//무너져 바닥에 고꾸라짐
					burst( local( 33f, 57f ), Mote.WAVE, 16 );
					PixelScene.shake( 2, 0.4f );
					Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.7f, 0.9f );
					break;
				case 12:
					//팔 하나가 꿈틀
					burst( local( 47f, 44f ), Mote.SPARK, 4 );
					break;
				case 17:
					//장갑이 튕겨 나가며 조각남
					burst( local( 33f, 42f ), Mote.SHARD, 26 );
					PixelScene.shake( 2, 0.5f );
					Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.7f, 0.8f );
					break;
				case 22:
					//틈이 닫히며 번쩍
					burst( local( 33f, 44f ), Mote.SPARK, 30 );
					burst( local( 33f, 44f ), Mote.WAVE, 20 );
					GameScene.flash( 0x5A2A8C );
					PixelScene.shake( 3, 0.6f );
					Sample.INSTANCE.play( Assets.Sounds.BLAST );
					break;
			}
		}

		//몸부림: 머리가 홱홱 꺾일 때마다 줄이 튀고, 끝에 힘을 모음
		if (curAnim == rage && visible && curFrame != rageFx){
			rageFx = curFrame;
			if (human ? curFrame % 2 == 0 : curFrame == 0 || curFrame == 4 || curFrame == 8 || curFrame == 12 || curFrame == 13){
				burst( spot( 33f, 8f, 22f, 15f ), Mote.SPARK, human ? 3 : 5 );
				Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.4f, 1.6f );
			} else if (curFrame >= 19){
				burst( local( 33f, 40f ), Mote.CHARGE_OUT, 6 );
			}
		} else if (curAnim != rage){
			rageFx = -1;
		}
	}

	//줄이 끊기는 자리
	private void snap( PointF at ){
		burst( at, Mote.SPARK, 7 );
		Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 0.6f, 1.8f );
	}

	private void burst( PointF at, Emitter.Factory f, int n ){
		Emitter e = GameScene.emitter();
		if (e == null) return;
		e.pos( at.x, at.y, 0, 0 );
		e.burst( f, n );
	}

	// ── 동작 ──

	//숨는 중·겨누는 중에는 대기 자세로 돌아가지 않음
	@Override
	public void idle() {
		YogFragment f = frag();
		if (f != null && f.isAlive()){
			if (f.splitting()){ play( hidden ); return; }
			if (f.breaking() && !dashing){ play( rageHold ); return; }
			if (f.stance() != YogFragment.Stance.NONE){ hold( f.stance() ); return; }
		}
		super.idle();
	}

	//겨눈 채 버티는 자세
	private void hold( YogFragment.Stance s ){
		switch (s){
			case CROUCH: play( dashStart ); break;
			case AIM:    play( aimLoop ); break;
			case BLADE:  play( windUp ); break;
			case RAISED: play( slamHold ); break;
			default:     break;
		}
	}

	//겨누기 시작 (어떤 자세인지는 분체가 정함)
	public void ready( int cell ){
		YogFragment f = frag();
		if (f == null) return;
		if (cell != ch.pos) turnTo( ch.pos, cell );
		switch (f.stance()){
			case CROUCH: play( dashStart ); break;
			case AIM:
				play( aimUp );
				if (visible) Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, human ? 1.5f : 1.2f );
				break;
			case BLADE:
				play( windUp );
				if (visible) burst( spot( 40f, 20f, 18f, 20f ), Mote.CHARGE_OUT, 5 );
				break;
			case RAISED:
				play( slamUp );
				if (visible) burst( foot(), Mote.WAVE, 8 );
				break;
			default: break;
		}
	}

	//베기만 보여 줌 (피해는 이미 들어감)
	public void slash( int cell ){
		if (cell != ch.pos) turnTo( ch.pos, cell );
		slashFx = true;
		play( attackRecover );
		if (visible) burst( spot( 52f, 26f, 34f, 20f ), Mote.SPARK, human ? 6 : 12 );
	}

	//시공 화살: 포구에서 줄마다 하나씩
	public void shoot( int cell, java.util.ArrayList<Integer> ends ){
		if (cell != ch.pos) turnTo( ch.pos, cell );
		play( zap );
		PointF m = muzzle();
		if (visible) burst( m, Mote.SPARK, 8 );
		for (int end : ends){
			MagicMissile mm = (MagicMissile) parent.recycle( MagicMissile.class );
			mm.reset( MagicMissile.SHADOW, m, DungeonTilemap.raisedTileCenterToWorld( end ), new Callback() {
				@Override
				public void call() {
				}
			} );
			mm.setSpeed( 420 );
		}
	}

	//포격: 굵은 빛줄기
	public void blast( int cell, int end ){
		if (cell != ch.pos) turnTo( ch.pos, cell );
		play( zap );
		if (!visible) return;
		burst( muzzle(), Mote.SPARK, 16 );
		//빛줄기는 표시된 세 줄 위를 그대로 지나감 (포구에서 바닥으로 비스듬히 그으면 표시와 어긋나 보임)
		PointF a = DungeonTilemap.tileCenterToWorld( ch.pos ), z = DungeonTilemap.tileCenterToWorld( end );
		float d = Math.max( 1f, PointF.distance( a, z ) ), k = Math.min( 14f, d ) / d;
		PointF s = new PointF( a.x + (z.x - a.x) * k, a.y + (z.y - a.y) * k );
		parent.add( new Beam.RiftRay( s, new PointF( z.x + (z.x - a.x) / d * 8, z.y + (z.y - a.y) / d * 8 ), 9f ) );
		Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, 0.6f );
		PixelScene.shake( 2, 0.4f );
	}

	//십자 참격: 칼을 휘두르자 네 줄로 빛이 뻗음
	public void crossCut( java.util.ArrayList<Integer> ends ){
		slashFx = true;
		play( attackRecover );
		if (!visible) return;
		PointF c = DungeonTilemap.tileCenterToWorld( ch.pos );
		for (int end : ends) parent.add( new Beam.RiftRay( c, DungeonTilemap.tileCenterToWorld( end ), 2.4f ) );
		Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.7f );
	}

	//예고한 길을 따라 돌진하거나(hop: 솟구쳐 내리꽂음) 옮겨 감
	@Override
	public void lunge( int from, int to, boolean hop ){
		if (!hop){
			strikeDash = true;
			dash( from, to );
			return;
		}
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
		play( slamHold );
		plunging = true;
		motion = new PlungeTweener( this, worldToCamera( to ), 0.15f );
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
	}

	private boolean strikeDash = false;    //예고한 돌진: 웅크림 없이 바로 튀어 나감
	private boolean plunging = false;      //솟구쳐 내려오는 중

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
		play( strikeDash ? dashLoop : dashStart );
		dashing = true;
		ghostTimer = 0;
		motion = new DashTweener( this, worldToCamera( to ), strikeDash ? DASH_TIME * 0.7f : DASH_TIME, strikeDash ? 0f : DASH_HOLD );
		if (strikeDash && visible) burst( spot( 40f, 30f, 30f, 22f ), Mote.SPARK, 8 );
		strikeDash = false;
		motion.listener = this;
		parent.add( motion );
		isMoving = true;
		Sample.INSTANCE.play( Assets.Sounds.BURNING, 0.6f, 1.6f );
		burst( foot(), Mote.WAVE, 10 );
	}

	@Override
	public void onComplete( Tweener tweener ) {
		if (plunging && tweener == motion){
			super.onComplete( tweener );
			plunging = false;
			slamStrike();
			return;
		}
		boolean wasDash = dashing && tweener == motion;
		super.onComplete( tweener );
		if (wasDash){
			dashing = false;
			play( dashEnd );
			if (visible){
				burst( foot(), Mote.WAVE, human ? 8 : 14 );
				burst( spot( 40f, 52f, 26f, 28f ), Mote.SPARK, human ? 3 : 6 );
				PixelScene.shake( 1, 0.2f );
			}
		}
	}

	//시간의 원: 칼을 하늘로
	public void castFields(){
		play( cast );
		if (visible){
			burst( spot( 33f, 11f, 23f, 6f ), Mote.CHARGE_OUT, human ? 8 : 16 );
			burst( foot(), Mote.WAVE, human ? 8 : 16 );
		}
	}

	//발판 붕괴 예고: 솟구쳐 칼을 듦
	public void slamRaise( int cell ){
		if (cell != ch.pos) turnTo( ch.pos, cell );
		play( slamUp );
		if (visible) burst( foot(), Mote.WAVE, 8 );
	}

	//발판 붕괴: 내리꽂음
	public void slamStrike(){
		play( slamDown );
	}

	//벽을 부수기 전: 경련하듯 몸부림
	public void rage(){
		play( rage );
		if (visible){
			burst( eyePoint(), Mote.SPARK, 14 );
			Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.6f, 0.5f );
		}
	}

	//변신을 마치고: 날개를 활짝 펴고 칼을 하늘로
	public void bellow(){
		play( roar );
		if (!visible) return;
		burst( eyePoint(), Mote.SPARK, 20 );
		burst( foot(), Mote.WAVE, 30 );
	}

	//변신: 몸이 빛에 삼켜진 자리 (컷씬이 물어봄)
	public PointF heart(){ return eyePoint(); }

	//맞으면 움찔 (가만히 있을 때만)
	public void flinch(){
		if (curAnim == idle || curAnim == attackRecover){
			play( flinch );
		}
	}

	//분열: 줄이 풀려 축 늘어졌다가 시공 왜곡으로 사라짐
	public void vanish(){
		play( vanish );
		if (visible){
			burst( eyePoint(), Mote.SHARD, 14 );
			Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.6f );
		}
	}

	//귀환·처음 나타날 때: 틈에서 몸이 맞춰짐
	public void materialize(){
		alpha( 1f );
		play( materialize );
		if (visible){
			burst( spot( 33f, 34f, 22f, 22f ), Mote.CHARGE_OUT, human ? 10 : 18 );
			Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.8f, 0.8f );
		}
	}

	@Override
	public void onComplete( Animation anim ) {
		if (anim == attack && animCallback == null){
			//맞히는 순간 다음 행동으로 넘어가고, 팔이 흔들리며 멈추는 동작은 이어서 보여 줌
			play( attackRecover );
			if (ch != null) ch.onAttackComplete();
			return;
		}
		if (anim == dashEnd || anim == zap || anim == cast || anim == slamDown || anim == materialize
				|| anim == attackRecover || anim == flinch || anim == roar){
			idle();
			return;
		}
		if (anim == rage){
			play( rageHold );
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
		if (anim == vanish){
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
		private final float hold;
		DashTweener( YogFragmentSprite s, PointF to, float time, float hold ){
			super( s, to, time );
			this.hold = hold;
		}
		@Override
		protected void updateValues( float progress ) {
			float p;
			if (progress < hold){
				p = 0;
			} else {
				float t = (progress - hold) / (1 - hold);
				//빠르게 나가서 천천히 멈춤
				p = 1 - (1 - t) * (1 - t) * (1 - t);
			}
			visual.point( PointF.inter( start, end, p ) );
		}
	}

	//솟구쳤던 자리에서 비스듬히 내리꽂힘
	private static class PlungeTweener extends PosTweener {
		private final float peak;
		PlungeTweener( YogFragmentSprite s, PointF to, float time ){
			super( s, to, time );
			peak = Math.max( 14, PointF.distance( start, end ) * 0.35f );
		}
		@Override
		protected void updateValues( float progress ) {
			PointF p = PointF.inter( start, end, progress );
			visual.point( new PointF( p.x, p.y - (float) Math.sin( Math.PI * Math.min( 1, progress * 0.9f + 0.1f ) ) * peak ) );
		}
	}

	// ── 돌진 잔상 ──

	private static class Ghost extends Image {
		private float life = 0.32f;
		Ghost( YogFragmentSprite s ){
			super();
			copy( s );
			scale = new PointF( s.scale.x, s.scale.y );
			x = s.x;
			y = s.y;
			flipHorizontal = s.flipHorizontal;
			System.arraycopy( s.vertices, 0, vertices, 0, vertices.length );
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
		public static final Emitter.Factory RIFT = factory( 7 );    //바닥 한 칸에서 솟는 시공의 빛 (예고 공격이 터질 때)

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
				case 7: //바닥에서 솟는 빛
					color( Random.oneOf( 0xF6E2FF, 0xD6A0FF, 0xA868FF, 0x7838D4 ) );
					sz( Random.Float( 1.5f, 3f ) );
					left = lifespan = Random.Float( 0.25f, 0.5f );
					speed.set( Random.Float( -4, 4 ), Random.Float( -34, -14 ) );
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
