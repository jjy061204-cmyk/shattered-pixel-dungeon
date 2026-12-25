/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 마도사 마법의 이펙트 (12-26 새로 그림): 학파마다 다른 마법진과 마법마다 다른 그림 (FxSheet ← tools/art-src/another/magic/spells.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.noosa.tweeners.Tweener;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class MageFX {

	public static final int ARCANE = 0x6CC8FF;

	private static int row( School s ){ return s == null ? 0 : s.ordinal() + 1; }

	public static PointF middle( int cell ){ return DungeonTilemap.raisedTileCenterToWorld( cell ); }
	public static PointF floor( int cell ){ return DungeonTilemap.tileCenterToWorld( cell ); }

	// ── 마법진

	//손 앞에 비스듬히 서는 마법진
	public static void cast( CharSprite caster, int cell, School school ){
		PointF from = caster.center(), to = middle( cell );
		float d = PointF.distance( from, to );
		if (d < 1f) return;
		new SheetFX( FxSheet.hand( row( school ) ) ).at( from.x + (to.x - from.x) / d * 9, from.y + (to.y - from.y) / d * 9 ).turn( SheetFX.angle( from, to ) ).show();
	}

	//발밑에 그어지는 마법진
	public static void circle( CharSprite sprite, School school ){ circle( sprite, school, 1f ); }

	public static void circle( CharSprite sprite, School school, float alpha ){
		PointF c = sprite.center();
		if (alpha > 0) new SheetFX( FxSheet.circle( row( school ) ) ).at( c.x, c.y + 4 ).fade( alpha ).lay();
		motes( sprite, 5, school == null ? ARCANE : school.color );
	}

	public static void circle( int cell, School school ){
		new SheetFX( FxSheet.circle( row( school ) ) ).at( floor( cell ) ).fade( 0.75f ).lay();
	}

	// ── 한자리에서 터지는 그림

	public static SheetFX play( FxSheet fx, PointF at ){ return new SheetFX( fx ).at( at ).show(); }
	public static SheetFX play( FxSheet fx, int cell ){ return play( fx, middle( cell ) ); }

	public static void burst( PointF at ){ play( FxSheet.A_HIT, at ); }

	// ── 날아가는 것: 가는 쪽으로 머리를 두고, 빛가루를 남김

	public static void fly( final FxSheet fx, PointF from, final PointF to, final float speed, final int color, final Callback then ){
		final PointF start = new PointF( from.x, from.y );
		final float dist = Math.max( 1f, PointF.distance( start, to ) );
		//머리가 그림 가운데보다 앞에 있으므로 그만큼 뒤로
		final float bx = -(to.x - start.x) / dist * 5, by = -(to.y - start.y) / dist * 5;
		final Emitter dust = new Emitter();
		final SheetFX bolt = new SheetFX( fx ).at( start ).turn( SheetFX.angle( start, to ) ).loop();
		Group g = new Group(){
			private float t = 0;
			private boolean over = false;
			@Override
			public void update(){
				super.update();
				if (over){
					if (!dust.alive) killAndErase();
					return;
				}
				t += Game.elapsed * speed / dist;
				float p = Math.min( 1f, t );
				bolt.at( start.x + (to.x - start.x) * p + bx, start.y + (to.y - start.y) * p + by );
				dust.pos( start.x + (to.x - start.x) * p - 2, start.y + (to.y - start.y) * p - 2, 4, 4 );
				Mote.tint = color;
				if (p >= 1f){
					over = true;
					bolt.visible = false;
					bolt.killAndErase();
					dust.on = false;
					if (then != null) then.call();
				}
			}
			@Override
			public boolean isVisible(){ return visible; }
		};
		dust.autoKill = true;
		dust.pos( start.x - 2, start.y - 2, 4, 4 );
		dust.pour( Mote.TRAIL, 0.022f );
		g.add( dust );
		g.add( bolt );
		GameScene.effectGizmo( g );
	}

	public static void fly( FxSheet fx, CharSprite from, int cell, float speed, int color, Callback then ){
		fly( fx, from.center(), middle( cell ), speed, color, then );
	}

	//하늘에서 떨어져 꽂힘. tall: 떨어지는 높이, slant: 왼쪽에서 비스듬히
	public static void fall( final FxSheet fx, final PointF to, final float delay, final float seconds, final float tall, final float slant, final float stay, final Callback then ){
		final SheetFX im = new SheetFX( fx ).at( to ).loop();
		im.alpha( 0 );
		Group g = new Group(){
			private float t = -delay;
			private boolean told = false;
			@Override
			public void update(){
				super.update();
				t += Game.elapsed;
				if (t < 0) return;
				float p = Math.min( 1f, t / seconds );
				im.at( to.x - slant * (1f - p), to.y - tall * (1f - p) );
				im.alpha( t < seconds + stay ? Math.min( 1f, p * 3 ) : Math.max( 0, 1f - (t - seconds - stay) / 0.22f ) );
				if (p >= 1f && !told){
					told = true;
					if (then != null) then.call();
				}
				if (t > seconds + stay + 0.22f) killAndErase();
			}
			@Override
			public boolean isVisible(){ return visible; }
		};
		g.add( im );
		GameScene.effectGizmo( g );
	}

	// ── 번개 한 줄기: 원작의 번개 그대로, 끝에 불티
	public static void zap( PointF from, PointF to ){
		GameScene.effectGizmo( new Lightning( new PointF( from.x, from.y ), new PointF( to.x, to.y ), null ) );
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

	// ── 몸 둘레를 도는 것 (칼날 회전·별무리·새겨진 별)
	public static class Orbit extends Group {
		private final CharSprite on;
		private final SheetFX[] all;
		private final float rx, ry, up, speed;
		private final boolean along;     //머리를 도는 쪽으로 둠 (칼날)
		private float t = 0;

		private Orbit( CharSprite on, FxSheet fx, int n, float rx, float ry, float up, float speed, boolean along ){
			this.on = on;
			this.rx = rx;
			this.ry = ry;
			this.up = up;
			this.speed = speed;
			this.along = along;
			all = new SheetFX[n];
			for (int i = 0; i < n; i++){
				all[i] = new SheetFX( fx ).loop();
				add( all[i] );
			}
			place();
		}

		public static Orbit on( CharSprite sprite, FxSheet fx, int n, float rx, float ry, float up, float speed, boolean along ){
			Orbit o = new Orbit( sprite, fx, n, rx, ry, up, speed, along );
			GameScene.effectGizmo( o );
			return o;
		}

		private void place(){
			PointF c = on.center();
			for (int i = 0; i < all.length; i++){
				float a = t + i * PointF.PI2 / all.length;
				all[i].at( c.x + (float) Math.cos( a ) * rx, c.y - up + (float) Math.sin( a ) * ry );
				if (along) all[i].turn( (float) Math.toDegrees( Math.atan2( Math.cos( a ) * ry, -Math.sin( a ) * rx ) ) );
				all[i].alpha( Math.sin( a ) < 0 ? 0.6f : 0.95f );
			}
		}

		@Override
		public void update(){
			super.update();
			if (on == null || on.parent == null || !on.exists){ killAndErase(); return; }
			t += Game.elapsed * speed;
			place();
			for (SheetFX s : all) s.visible = on.visible;
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ── 자동 조준 표시
	private static SheetFX mark = null;

	public static void mark( CharSprite sprite ){
		unmark();
		if (sprite != null) mark = new SheetFX( FxSheet.A_MARK ).on( sprite, 0, 0 ).loop().show();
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
		static int tint = ARCANE;
		public static final Emitter.Factory RISE = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ){
				((Mote) emitter.recycle( Mote.class )).reset( x, y, Random.Float( 0.5f, 0.9f ), 22, 6 );
			}
			@Override
			public boolean lightMode(){ return true; }
		};
		public static final Emitter.Factory TRAIL = new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ){
				((Mote) emitter.recycle( Mote.class )).reset( x, y, Random.Float( 0.2f, 0.42f ), 4, 9 );
			}
			@Override
			public boolean lightMode(){ return true; }
		};
		private void reset( float x, float y, float life, float rise, float drift ){
			revive();
			this.x = x;
			this.y = y;
			color( tint );
			left = lifespan = life;
			speed.polar( Random.Float( PointF.PI2 ), drift );
			speed.y -= rise;
		}
		@Override
		public void update(){
			super.update();
			float p = left / lifespan;
			am = 0.75f * p;
			size( 1f );
		}
	}
}
