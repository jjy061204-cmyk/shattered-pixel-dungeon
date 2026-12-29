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

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.ColorBlock;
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

	// ── 미리 읽기: 처음 쓰는 마법마다 그림 파일을 읽느라 화면이 멈칫하던 것을 막음 (층에 들어설 때·학파가 바뀔 때, 뒤에서 하나씩)
	private static final String[] LETTER = { "a_", "f_", "i_", "s_", "e_", "t_", "w_", "c_", "d_", "q_", "m_", "o_", "b_", "g_" };   //차례 = row()

	//대마법사는 열한 학파를 모두 써서 그림이 많이 쌓임: 층을 옮길 때 지금 펼쳐 둔 학파의 것만 남기고 비움 (InterlevelScene)
	public static void tidy( School keep ){
		String mine = LETTER[row( keep )];
		for (FxSheet s : FxSheet.values()){
			int at = s.file.indexOf( "/magic/" );
			if (at == -1) continue;
			String n = s.file.substring( at + 7 );
			if (n.startsWith( "a_" ) || n.startsWith( "g_" ) || n.startsWith( mine ) || n.endsWith( "grand.png" ) || n.endsWith( "arcane.png" )) continue;
			com.watabou.gltextures.TextureCache.remove( s.file );
		}
	}

	public static void preload( final School school ){
		final java.util.ArrayList<String> files = new java.util.ArrayList<>();
		for (int r : school == null ? new int[]{ 0 } : new int[]{ row( school ), 0 }){
			files.add( FxSheet.circle( r ).file );
			files.add( FxSheet.hand( r ).file );
			for (FxSheet s : FxSheet.values()) if (s.file.contains( "/magic/" + LETTER[r] )) files.add( s.file );
		}
		if (school == School.FIRE) files.add( FxSheet.CIRCLEL_FIRE.file );
		if (school == School.ICE) files.add( FxSheet.CIRCLEL_ICE.file );
		if (school == School.STEEL) files.add( FxSheet.CIRCLEL_STEEL.file );
		Thread t = new Thread( "마법 그림 미리 읽기" ){
			@Override
			public void run(){
				try {
					for (String f : files) com.watabou.gltextures.TextureCache.preload( f );
				} catch (Throwable e){
					//미리 읽지 못하면 쓸 때 읽음
				}
			}
		};
		t.setDaemon( true );
		t.setPriority( Thread.MIN_PRIORITY );
		t.start();
	}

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

	//바닥에서 튀어 올라 다른 칸에 내려앉음. rows: 그림의 위에서부터 보일 줄 수 (바닥의 고리는 함께 날지 않게), up: 솟는 높이
	public static void hop( final FxSheet fx, int rows, int from, int to, final float up, final float seconds, final int color, final Callback then ){
		final PointF a = floor( from ), b = floor( to );
		final SheetFX im = new SheetFX( fx ).top( rows ).at( a ).loop();
		final Emitter dust = new Emitter();
		Group g = new Group(){
			private float t = 0;
			private boolean told = false;
			@Override
			public void update(){
				super.update();
				t += Game.elapsed;
				float p = Math.min( 1f, t / seconds ), x = a.x + (b.x - a.x) * p, y = a.y + (b.y - a.y) * p - up * 4 * p * (1f - p);
				im.at( x, y );
				dust.pos( x - 2, y - 2, 4, 4 );
				Mote.tint = color;
				if (p < 1f) return;
				if (!told){
					told = true;
					dust.on = false;
					if (then != null) then.call();
				}
				//내려앉은 자리의 별이 떠오르는 동안 겹쳐 사라짐
				float left = 1f - (t - seconds) / 0.25f;
				im.alpha( Math.max( 0, left ) );
				if (left <= 0 && !dust.alive) killAndErase();
			}
			@Override
			public boolean isVisible(){ return visible; }
		};
		dust.autoKill = true;
		dust.pos( a.x - 2, a.y - 2, 4, 4 );
		dust.pour( Mote.TRAIL, 0.04f );
		g.add( dust );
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

	//곧은 길을 토막 그림으로 이음 (빛줄기·바람 자국): step 도트마다 하나, 끝으로 갈수록 each초씩 늦게
	public static void streak( FxSheet fx, PointF from, PointF to, float step, float delay, float each ){
		float d = PointF.distance( from, to ), a = SheetFX.angle( from, to );
		if (d < 1f) return;
		int n = Math.max( 1, Math.round( d / step ) );
		for (int i = 0; i < n; i++){
			float p = (i + 0.5f) / n;
			new SheetFX( fx ).at( from.x + (to.x - from.x) * p, from.y + (to.y - from.y) * p ).turn( a ).delay( delay + each * i ).show();
		}
	}

	// ── 떠다니는 것 (전격 구체): 새 자리로 미끄러져 감
	public static class Drift extends Group {
		private final SheetFX im;
		private PointF now, goal;
		private float t = 0, shown = 0;
		private boolean over = false;

		private Drift( FxSheet fx, PointF at ){
			now = at;
			goal = at;
			im = new SheetFX( fx ).at( at ).loop();
			im.alpha( 0 );
			add( im );
		}

		public static Drift at( FxSheet fx, int cell ){
			Drift d = new Drift( fx, middle( cell ) );
			GameScene.effectGizmo( d );
			return d;
		}

		public void to( PointF p ){ goal = p; }
		public void end(){ over = true; }

		@Override
		public void update(){
			super.update();
			t += Game.elapsed;
			float k = Math.min( 1f, Game.elapsed * 6f );
			now = new PointF( now.x + (goal.x - now.x) * k, now.y + (goal.y - now.y) * k );
			shown = Math.max( 0, Math.min( 1f, shown + (over ? -3.5f : 5f) * Game.elapsed ) );
			im.at( now.x, now.y + 1.2f * (float) Math.sin( t * 4 ) );
			im.alpha( shown );
			int c = Dungeon.level == null ? -1 : (int) (now.x / DungeonTilemap.SIZE) + (int) (now.y / DungeonTilemap.SIZE) * Dungeon.level.width();
			im.visible = c >= 0 && c < Dungeon.level.length() && Dungeon.level.heroFOV[c];
			if (over && shown <= 0) killAndErase();
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ── 물의 용 (수류학파 수룡): 머리가 길을 따라 나아가고, 몸 마디가 지나온 자리를 그대로 따라감
	public static class Serpent extends Group {
		public interface Pass { void at( int n ); }
		private static final int JOINTS = 17;
		private static final float SPEED = 235f, GAP = 5.2f, STEP = 2f;

		private final java.util.ArrayList<PointF> path = new java.util.ArrayList<>();
		private final float[] marks;                  //길에서 적마다의 거리
		private final SheetFX[] body = new SheetFX[JOINTS + 1];
		private final Pass pass;
		private Callback home;
		private float gone = 0;
		private int next = 0;

		//points: 시전자 → 적들 → 돌아올 자리. 그 사이를 매끈하게 구불거리며 이음
		private Serpent( java.util.ArrayList<PointF> points, Pass pass, Callback home ){
			this.pass = pass;
			this.home = home;
			marks = new float[points.size() - 2];
			PointF last = null;
			float left = 0;
			for (int i = 0; i < points.size() - 1; i++){
				PointF a = points.get( Math.max( 0, i - 1 ) ), b = points.get( i ), c = points.get( i + 1 ), d = points.get( Math.min( points.size() - 1, i + 2 ) );
				float len = Math.max( 1f, PointF.distance( b, c ) ), nx = -(c.y - b.y) / len, ny = (c.x - b.x) / len, sway = Math.min( 7f, len * 0.16f ) * (i % 2 == 0 ? 1 : -1);
				int n = Math.max( 4, Math.round( len / 1.5f ) );
				for (int j = 0; j < n; j++){
					float t = j / (float) n, s = sway * (float) Math.sin( t * PointF.PI2 ) * (float) Math.sin( t * PointF.PI );
					PointF p = new PointF( curve( a.x, b.x, c.x, d.x, t ) + nx * s, curve( a.y, b.y, c.y, d.y, t ) + ny * s );
					if (last != null) left += PointF.distance( last, p );
					if (last == null || left >= STEP){
						path.add( p );
						left = 0;
					}
					last = p;
				}
				if (i < marks.length) marks[i] = path.size() * STEP;
			}
			for (int i = JOINTS; i >= 0; i--){
				body[i] = new SheetFX( i == 0 ? FxSheet.Q_HEAD : i < 8 ? FxSheet.Q_BODY : i < 13 ? FxSheet.Q_BODYM : FxSheet.Q_BODYS ).loop();
				add( body[i] );
			}
			place();
		}

		private static float curve( float a, float b, float c, float d, float t ){
			return 0.5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
		}

		public static void go( java.util.ArrayList<PointF> points, Pass pass, Callback home ){
			GameScene.effectGizmo( new Serpent( points, pass, home ) );
		}

		private void place(){
			float end = (path.size() - 1) * STEP;
			for (int i = 0; i < body.length; i++){
				float s = gone - (i == 0 ? 0 : 6 + GAP * (i - 1));
				boolean on = s >= 0 && s <= end;
				if (on){
					int k = Math.min( path.size() - 1, Math.round( s / STEP ) );
					PointF p = path.get( k ), a = path.get( Math.max( 0, k - 2 ) ), b = path.get( Math.min( path.size() - 1, k + 2 ) );
					body[i].at( p ).turn( SheetFX.angle( a, b ) );
					//손에서 나오고 손으로 돌아오며 스밈
					body[i].alpha( Math.min( 1f, Math.min( s, end - s ) / 14f ) );
					int c = (int) (p.x / DungeonTilemap.SIZE) + (int) (p.y / DungeonTilemap.SIZE) * Dungeon.level.width();
					on = c >= 0 && c < Dungeon.level.length() && Dungeon.level.heroFOV[c];
				}
				body[i].visible = on;
			}
		}

		@Override
		public void update(){
			super.update();
			gone += SPEED * Game.elapsed;
			while (next < marks.length && gone >= marks[next]) pass.at( next++ );
			float end = (path.size() - 1) * STEP;
			if (gone >= end && home != null){
				Callback c = home;
				home = null;
				c.call();
			}
			if (gone >= end + 6 + GAP * JOINTS){
				killAndErase();
				return;
			}
			place();
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ── 한자리에 머무는 것 (모래 늪·성운은 바닥에, 뇌운은 머리 위에): 스며들듯 나타났다 사라짐
	public static class Patch extends Group {
		private final SheetFX im;
		private final int cell;
		private final float full;
		private float shown = 0;
		private boolean over = false;

		private Patch( FxSheet fx, int cell, float up, float full ){
			this.cell = cell;
			this.full = full;
			PointF p = floor( cell );
			im = new SheetFX( fx ).at( p.x, p.y - up ).loop();
			im.alpha( 0 );
			add( im );
		}

		public static Patch lay( FxSheet fx, int cell, float full ){
			Patch p = new Patch( fx, cell, 0, full );
			GameScene.floorGizmo( p );
			return p;
		}

		public static Patch over( FxSheet fx, int cell, float up, float full ){
			Patch p = new Patch( fx, cell, up, full );
			GameScene.effectGizmo( p );
			return p;
		}

		public void end(){ over = true; }

		@Override
		public void update(){
			super.update();
			shown = Math.max( 0, Math.min( 1f, shown + (over ? -2.5f : 3f) * Game.elapsed ) );
			im.alpha( shown * full );
			im.visible = Dungeon.level != null && cell < Dungeon.level.length() && Dungeon.level.heroFOV[cell];
			if (over && shown <= 0) killAndErase();
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ── 바닥에 떠 있는 별자리: 별마다 그림 하나, 별 사이에는 옅은 점선
	public static class Sky extends Group {
		private final java.util.HashMap<Integer, SheetFX> stars = new java.util.HashMap<>();
		private final java.util.HashMap<SheetFX, Float> shown = new java.util.HashMap<>();
		private final java.util.ArrayList<ColorBlock> dots = new java.util.ArrayList<>();
		private final java.util.ArrayList<Integer> dotCells = new java.util.ArrayList<>();
		private java.util.ArrayList<Integer> cells = new java.util.ArrayList<>();
		private float t = 0, line = 0;
		private boolean over = false;
		private volatile boolean gone = false;

		public boolean gone(){ return gone; }

		@Override
		public void destroy(){
			gone = true;
			super.destroy();
		}

		public static Sky open(){
			Sky s = new Sky();
			GameScene.floorGizmo( s );
			return s;
		}

		public void set( java.util.ArrayList<Integer> now, java.util.ArrayList<int[]> edges ){
			cells = new java.util.ArrayList<>( now );
			for (int c : cells) if (!stars.containsKey( c )){
				SheetFX s = new SheetFX( FxSheet.C_SKY ).at( floor( c ) ).loop();
				s.alpha( 0 );
				stars.put( c, s );
				shown.put( s, 0f );
				add( s );
			}
			for (ColorBlock d : dots) d.killAndErase();
			dots.clear();
			dotCells.clear();
			line = 0;
			for (int[] e : edges){
				PointF a = floor( e[0] ), b = floor( e[1] );
				float d = PointF.distance( a, b );
				for (float p = 9; p < d - 8; p += 4){
					ColorBlock dot = new ColorBlock( 1, 1, 0xFF9CB8FF );
					dot.x = Math.round( a.x + (b.x - a.x) * p / d );
					dot.y = Math.round( a.y + 3 + (b.y - a.y) * p / d );
					dot.am = 0;
					dots.add( dot );
					dotCells.add( (int) (dot.x / DungeonTilemap.SIZE) + (int) (dot.y / DungeonTilemap.SIZE) * Dungeon.level.width() );
					addToBack( dot );
				}
			}
		}

		public void close(){
			over = true;
			cells.clear();
		}

		private static boolean seen( int c ){ return Dungeon.level != null && c >= 0 && c < Dungeon.level.length() && Dungeon.level.heroFOV[c]; }

		@Override
		public void update(){
			super.update();
			t += Game.elapsed;
			line = Math.max( 0, Math.min( 1f, line + (over ? -3f : 1.6f) * Game.elapsed ) );
			for (int i = 0; i < dots.size(); i++){
				dots.get( i ).am = line * (0.42f + 0.22f * (float) Math.sin( t * 3 - i * 0.55f ));
				dots.get( i ).visible = seen( dotCells.get( i ) );
			}
			for (Integer c : stars.keySet().toArray( new Integer[0] )){
				SheetFX s = stars.get( c );
				float a = Math.max( 0, Math.min( 1f, shown.get( s ) + (cells.contains( c ) ? 4f : -4f) * Game.elapsed ) );
				shown.put( s, a );
				s.alpha( a );
				s.visible = seen( c );
				if (a <= 0 && !cells.contains( c )){
					stars.remove( c );
					shown.remove( s );
					s.killAndErase();
				}
			}
			if (over && line <= 0 && stars.isEmpty()) killAndErase();
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ── 몸 둘레를 도는 것 (칼날 회전)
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
