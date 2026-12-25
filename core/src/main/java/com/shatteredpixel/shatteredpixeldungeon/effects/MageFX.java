/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사 마법의 그림 (12-25): 보관해 둔 영혼의 마법궁 옛 이펙트(큰 마법진·별처럼 터지는 명중)를 흰빛으로 바꿔 학파 빛깔로 물들여 씀
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BlastParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.noosa.tweeners.Tweener;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

//effects/mage_fx.png (tools/art-src/another/mage_fx.py): 0줄 마법진 48x48 8장 · 48줄 명중 10장 · 96줄 큰 명중 10장 · 144줄 빛줄기 64x16 6장
//  160줄 투사체 16x16: 얼음 창 · 바람 칼날 · 강철 칼날 · 바위 · 떨어지는 칼(16x16) · 조준 표시 / 176줄 매직 슬래시 48x48 6장
public class MageFX extends Image {

	private static final int CELL = 48;
	public static final int ICE = 0, WIND = 1, BLADE = 2, ROCK = 3;
	private static final int FALL = 4, MARK = 5;

	private final int row, w, h, count;
	private final float dur;
	private float time = 0;

	private MageFX( int row, int w, int h, int count, float dur, int color ){
		super( Assets.Effects.MAGE_FX );
		this.row = row;
		this.w = w;
		this.h = h;
		this.count = count;
		this.dur = dur;
		hardlight( color );
		set( 0 );
	}

	private void set( int f ){ frame( f * w, row, w, h ); }

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		int f = (int) (time / dur);
		if (f >= count) killAndErase();
		else set( f );
	}

	//옅게 한 번 덮고 그 위에 빛 섞기로 한 번 더: 뒤가 비치면서도 빛깔이 탁해지지 않음
	@Override
	public void draw(){
		super.draw();
		Blending.setLightMode();
		super.draw();
		Blending.setNormalMode();
	}

	private static float angle( PointF a, PointF b ){
		return (float) Math.toDegrees( Math.atan2( b.y - a.y, b.x - a.x ) );
	}

	//시전하는 순간: 손 앞에 서는 마법진
	public static void cast( PointF from, int cell, int color ){
		PointF to = DungeonTilemap.raisedTileCenterToWorld( cell );
		float d = PointF.distance( from, to );
		if (d < 1f) return;
		MageFX fx = new MageFX( 0, CELL, CELL, 8, 0.045f, color );
		fx.origin.set( CELL / 2f );
		fx.scale.set( 0.75f );
		fx.angle = angle( from, to );
		fx.x = from.x + (to.x - from.x) / d * 8 - CELL / 2f;
		fx.y = from.y + (to.y - from.y) / d * 8 - CELL / 2f;
		GameScene.effect( fx );
	}

	//명중: 별처럼 터지는 빛
	public static void burst( PointF at, int color, boolean big ){
		MageFX fx = new MageFX( big ? CELL * 2 : CELL, CELL, CELL, 10, big ? 0.045f : 0.036f, color );
		fx.origin.set( CELL / 2f );
		if (!big) fx.scale.set( 0.75f );
		fx.x = at.x - CELL / 2f;
		fx.y = at.y - CELL / 2f;
		GameScene.effect( fx );
	}

	//몸을 감싸는 큰 고리
	public static void ring( PointF at, int color ){ burst( at, color, true ); }

	//매직 슬래시: 노린 적 위에 가로로 긋는 푸른 참격 (비춰 보는 방향에 수직)
	public static void slash( PointF from, int cell, final Callback then ){
		PointF to = DungeonTilemap.raisedTileCenterToWorld( cell );
		MageFX fx = new MageFX( 176, CELL, CELL, 6, 0.045f, 0x6CC8FF ){
			private boolean told = false;
			@Override
			public void update(){
				super.update();
				if (!told && time() > 0.12f){
					told = true;
					if (then != null) then.call();
				}
			}
		};
		fx.origin.set( CELL / 2f );
		fx.angle = angle( from, to );
		fx.x = to.x - CELL / 2f;
		fx.y = to.y - CELL / 2f;
		GameScene.effect( fx );
	}

	protected float time(){ return time; }

	//날아가는 것 (얼음 창·바람 칼날·강철 칼날·바위): 가는 쪽으로 머리를 두고 곧게
	public static void bolt( final int kind, PointF from, int cell, Emitter.Factory trail, final Callback then ){
		final PointF to = DungeonTilemap.raisedTileCenterToWorld( cell );
		final PointF start = new PointF( from.x, from.y );
		final float dist = Math.max( 1f, PointF.distance( start, to ) );
		final float speed = kind == WIND ? 260f : 320f;
		final Image im = new Image( Assets.Effects.MAGE_FX );
		im.frame( kind * 16, 160, 16, 16 );
		im.origin.set( 8 );
		im.angle = angle( start, to );
		final Emitter em = trail == null ? null : new Emitter();
		Group g = new Group(){
			private float t = 0;
			private boolean over = false;
			@Override
			public void update(){
				super.update();
				if (over) return;
				t += Game.elapsed * speed / dist;
				float p = Math.min( 1f, t );
				im.x = start.x + (to.x - start.x) * p - 8;
				im.y = start.y + (to.y - start.y) * p - 8;
				if (kind == ROCK) im.angle += 540 * Game.elapsed;
				if (em != null) em.pos( im.x + 6, im.y + 6, 4, 4 );
				if (p >= 1f){
					over = true;
					im.visible = false;
					if (em != null) em.on = false;
					if (then != null) then.call();
					killAndErase();
				}
			}
		};
		im.x = start.x - 8;
		im.y = start.y - 8;
		g.add( im );
		if (em != null){
			em.pos( start.x - 2, start.y - 2, 4, 4 );
			em.pour( trail, 0.02f );
			g.add( em );
		}
		GameScene.effectGizmo( g );
	}

	//만검: 하늘에서 내리꽂히는 칼 한 자루
	public static void fallingBlade( int cell, final float delay ){
		final PointF to = DungeonTilemap.raisedTileCenterToWorld( cell );
		final Image im = new Image( Assets.Effects.MAGE_FX );
		im.frame( FALL * 16, 160, 16, 16 );
		im.x = to.x - 8 + Random.Float( -3, 3 );
		im.alpha( 0 );
		Group g = new Group(){
			private float t = -delay;
			@Override
			public void update(){
				super.update();
				t += Game.elapsed;
				if (t < 0) return;
				float p = Math.min( 1f, t / 0.18f );
				im.y = to.y - 12 - 60 * (1f - p);
				im.alpha( t < 0.4f ? Math.min( 1f, p * 2 ) : Math.max( 0, 1f - (t - 0.4f) / 0.3f ) );
				if (t > 0.7f) killAndErase();
			}
		};
		g.add( im );
		GameScene.effectGizmo( g );
	}

	//유성: 비스듬히 떨어져 터짐
	public static void meteor( int cell ){
		PointF at = DungeonTilemap.raisedTileCenterToWorld( cell );
		burst( at, 0xFF8A3C, true );
		CellEmitter.center( cell ).burst( BlastParticle.FACTORY, 30 );
		CellEmitter.center( cell ).burst( FlameParticle.FACTORY, 14 );
	}

	//조금 뒤에 부름 (그림이 닿는 순간에 맞춤)
	public static void after( CharSprite sprite, float delay, final Callback then ){
		sprite.parent.add( new Tweener( sprite, delay ) {
			@Override
			protected void updateValues( float progress ){}
			@Override
			protected void onComplete(){
				super.onComplete();
				if (then != null) then.call();
			}
		} );
	}

	//몸 둘레를 도는 칼날 셋 (칼날 회전)
	public static class Orbit extends Group {
		private final CharSprite on;
		private final Image[] blades = new Image[3];
		private float t = 0;

		private Orbit( CharSprite on ){
			this.on = on;
			for (int i = 0; i < blades.length; i++){
				blades[i] = new Image( Assets.Effects.MAGE_FX );
				blades[i].frame( BLADE * 16, 160, 16, 16 );
				blades[i].origin.set( 8 );
				add( blades[i] );
			}
		}

		public static Orbit on( CharSprite sprite ){
			Orbit o = new Orbit( sprite );
			GameScene.effectGizmo( o );
			return o;
		}

		@Override
		public void update(){
			super.update();
			if (on == null || on.parent == null || !on.exists){ killAndErase(); return; }
			t += Game.elapsed * 5f;
			PointF c = on.center();
			for (int i = 0; i < blades.length; i++){
				float a = t + i * PointF.PI2 / blades.length;
				blades[i].x = c.x + (float) Math.cos( a ) * 14 - 8;
				blades[i].y = c.y + (float) Math.sin( a ) * 8 - 8;
				blades[i].angle = (float) Math.toDegrees( a ) + 90;
				blades[i].alpha( Math.sin( a ) < 0 ? 0.6f : 0.95f );
				blades[i].visible = on.visible;
			}
		}
	}

	// ── 자동 조준 표시
	private static Image mark = null;

	public static void mark( final CharSprite sprite ){
		unmark();
		if (sprite == null) return;
		mark = new Image( Assets.Effects.MAGE_FX ){
			private float t = 0;
			@Override
			public void update(){
				super.update();
				if (sprite.parent == null || !sprite.exists){ killAndErase(); return; }
				t += Game.elapsed;
				PointF c = sprite.center();
				x = c.x - 8;
				y = c.y - 8;
				alpha( 0.65f + 0.3f * (float) Math.sin( t * 6 ) );
			}
		};
		mark.frame( MARK * 16, 160, 16, 16 );
		GameScene.effect( mark );
	}

	public static void unmark(){
		if (mark != null) mark.killAndErase();
		mark = null;
	}

	// ── 떠오르는 빛가루
	public static void motes( CharSprite sprite, int n, int color ){
		if (sprite == null || sprite.parent == null) return;
		Mote.tint = color;
		sprite.emitter().burst( Mote.RISE, n );
	}

	public static class Mote extends PixelParticle {
		static int tint = 0x6CC8FF;
		public static final Emitter.Factory RISE = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ){
				((Mote) emitter.recycle( Mote.class )).reset( x, y );
			}
			@Override
			public boolean lightMode(){ return true; }
		};
		private void reset( float x, float y ){
			revive();
			this.x = x;
			this.y = y;
			color( tint );
			left = lifespan = Random.Float( 0.5f, 0.9f );
			speed.polar( Random.Float( PointF.PI2 ), 6 );
			speed.y -= 22;
		}
		@Override
		public void update(){
			super.update();
			float p = left / lifespan;
			am = 0.7f * p;
			size( p > 0.5f ? 2 : 1 );
		}
	}
}
