/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 검성의 검 (12-29, 사용자 요청: 녹픽던스러우면서도 화려하게): 등 뒤에 떠 있는 빛의 검, 심검·파공참·만검귀종·일검개천.
 * 그림은 tools/art-src/another/magic/saint.py (x_*)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.List;

public class SaintFX {

	//벼리고 나서 닿기까지: 심검 · 만검귀종의 첫 검 (WAVE마다 다음 검) · 일검개천 (PILLAR마다 다음 칸)
	public static final float MIND = 0.42f, MYRIAD = 0.62f, WAVE = 0.17f, HEAVEN = 0.55f, PILLAR = 0.055f;
	private static final float SPEED = 330f, DART = 0.11f;
	private static final int TONE = 0xA8D8FF;

	private static boolean seen( Hero hero, CharSprite foe ){
		return hero.sprite != null && hero.sprite.parent != null && hero.sprite.visible && foe != null && foe.parent != null;
	}

	// ───── 등 뒤의 검: 기세만큼 부채꼴로 떠 있고, 검막을 두르면 그 검들이 몸 둘레를 돎 ─────

	public static class Halo extends Group {

		private static final int[] ORDER = { 2, 3, 1, 4, 0, 5 };

		private final Hero hero;
		private final Swordsmanship sword;
		private final SheetFX[] fan = new SheetFX[Swordsmanship.MAX_MOMENTUM];
		private final float[] lit = new float[fan.length];
		//검막: 뒤쪽 반 바퀴는 몸에 가려지고 앞쪽 반 바퀴는 몸 앞을 지남
		private final SheetFX[] far = new SheetFX[5], near = new SheetFX[5];
		private final float[] up = new float[far.length];
		private final Front front = new Front();
		private float time = 0;
		private boolean over = false;

		private static class Front extends Group {
			@Override
			public boolean isVisible(){ return visible; }
		}

		private Halo( Hero hero, Swordsmanship sword ){
			this.hero = hero;
			this.sword = sword;
			for (int i = 0; i < far.length; i++){
				add( far[i] = new SheetFX( FxSheet.X_SWORD ).loop().turn( 90 ) );
				front.add( near[i] = new SheetFX( FxSheet.X_SWORD ).loop().turn( 90 ) );
			}
			for (int i = 0; i < fan.length; i++) add( fan[i] = new SheetFX( FxSheet.X_MINI ).loop().turn( angle( i ) ) );
			place();
		}

		public static Halo rise( Hero hero, Swordsmanship sword ){
			Halo h = new Halo( hero, sword );
			GameScene.floorGizmo( h );
			GameScene.effectGizmo( h.front );
			return h;
		}

		public void end(){ over = true; }

		private static float angle( int i ){ return -90 + (ORDER[i] - 2.5f) * 27f; }

		private void place(){
			PointF c = hero.sprite.center();
			boolean show = hero.sprite.visible && hero.sprite.alpha() > 0.35f;
			for (int i = 0; i < fan.length; i++){
				float a = angle( i ), r = 10.5f + 3.5f * lit[i] + 0.8f * (float) Math.sin( time * 2.4f + i );
				double d = Math.toRadians( a );
				fan[i].at( c.x + (float) Math.cos( d ) * r, c.y + 1 + (float) Math.sin( d ) * r );
				fan[i].alpha( 0.8f * lit[i] );
				fan[i].visible = show && lit[i] > 0;
			}
			int n = Math.max( 1, sword.veil() );
			for (int i = 0; i < far.length; i++){
				double d = time * 3.4f + i * 2 * Math.PI / n;
				boolean back = Math.sin( d ) < 0;
				float x = c.x + (float) Math.cos( d ) * 13f, y = c.y + 1 + (float) Math.sin( d ) * 5f;
				far[i].at( x, y );
				near[i].at( x, y );
				far[i].alpha( 0.75f * up[i] );
				near[i].alpha( 0.95f * up[i] );
				far[i].visible = show && back && up[i] > 0;
				near[i].visible = show && !back && up[i] > 0;
			}
		}

		@Override
		public void update(){
			super.update();
			front.exists = front.parent != null;
			if (hero.sprite == null || hero.sprite.parent == null || !front.exists){
				shut();
				return;
			}
			float dt = Math.min( 0.1f, Game.elapsed );
			time += dt;
			boolean any = false;
			for (int i = 0; i < fan.length; i++){
				lit[i] = step( lit[i], !over && i < sword.momentum(), dt );
				any |= lit[i] > 0;
			}
			for (int i = 0; i < up.length; i++){
				up[i] = step( up[i], !over && i < sword.veil(), dt );
				any |= up[i] > 0;
			}
			if (over && !any){
				shut();
				return;
			}
			place();
		}

		private void shut(){
			front.killAndErase();
			killAndErase();
		}

		private static float step( float now, boolean on, float dt ){ return Math.max( 0, Math.min( 1f, now + (on ? 5f : -4f) * dt ) ); }

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ───── 날아가는 빛의 검 하나: 떠올랐다가(born) 겨누고 있다가(fire) 쏘아져 꽂힘 ─────

	private static class Flyer extends Group {

		private final SheetFX hang = new SheetFX( FxSheet.X_SWORD ).loop(), dart = new SheetFX( FxSheet.X_DART ).loop();
		private final PointF home, goal;
		private final float rest, aim, born, fire, flight, stay;
		private final FxSheet hit;
		private float time = 0;
		private boolean told = false;

		//stay: 꽂힌 채 남아 있는 시간
		Flyer( PointF home, float rest, float born, float fire, float flight, PointF goal, float stay, FxSheet hit ){
			this.home = home;
			this.goal = goal;
			this.rest = rest;
			this.born = born;
			this.fire = fire;
			this.flight = flight;
			this.stay = stay;
			this.hit = hit;
			aim = SheetFX.angle( home, goal );
			add( hang );
			add( dart );
			pose();
		}

		private static float turn( float from, float to, float p ){
			float d = ((to - from) % 360 + 540) % 360 - 180;
			return from + d * p;
		}

		private void pose(){
			boolean flying = time >= fire && time < fire + flight;
			if (time < fire){
				float in = Math.max( 0, Math.min( 1f, (time - born) / 0.12f ) ), look = Math.max( 0, Math.min( 1f, 1f - (fire - time) / 0.13f ) );
				//쏘기 바로 앞에서 살짝 뒤로 당김
				double r = Math.toRadians( aim );
				float back = 4f * look, lift = 5f * (1f - in);
				hang.at( home.x - (float) Math.cos( r ) * back, home.y - (float) Math.sin( r ) * back + lift ).turn( turn( rest, aim, look * look ) );
				hang.alpha( in );
			} else if (flying){
				float p = (time - fire) / flight;
				dart.at( home.x + (goal.x - home.x) * p, home.y + (goal.y - home.y) * p ).turn( aim );
			} else {
				double r = Math.toRadians( aim );
				hang.at( goal.x - (float) Math.cos( r ) * 6, goal.y - (float) Math.sin( r ) * 6 ).turn( aim );
				hang.alpha( Math.max( 0, 1f - Math.max( 0, time - fire - flight - stay ) / 0.16f ) );
			}
			hang.visible = !flying && time >= born && (time < fire || stay > 0);
			dart.visible = flying;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			if (!told && time >= fire + flight){
				told = true;
				if (hit != null) new SheetFX( hit ).at( goal ).turn( aim ).show();
			}
			if (time >= fire + flight + stay + 0.16f){
				killAndErase();
				return;
			}
			pose();
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	//등 뒤에서 적에게 곧장 날아가는 검
	private static void shoot( Hero hero, CharSprite foe, float delay, FxSheet hit ){
		PointF c = hero.sprite.center(), b = foe.center();
		PointF home = new PointF( c.x + Random.Float( -9, 9 ), c.y - 11 );
		GameScene.effectGizmo( new Flyer( home, -90, delay, delay + 0.05f, Math.max( 0.05f, PointF.distance( home, b ) / 420f ), b, 0, hit ) );
	}

	// ───── 평타와 튕겨 내기 ─────

	public static void attack( Hero hero, CharSprite foe, int step, boolean edge, boolean hit ){
		if (!seen( hero, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = SwordStyleFX.side( dir ) * (step % 2 == 1 ? -1f : 1f);
		boolean big = edge || step % 3 == 2;
		SwordStyleFX.blade( SwordStyleFX.image( hero ), a, dir, s, TONE, SwordStyleFX.k( 0, -104 * s, -2, 0.5f ), SwordStyleFX.k( 0.04f, -88 * s, 0, 1 ), SwordStyleFX.k( 0.14f, 58 * s, 4, 1 ), SwordStyleFX.k( 0.22f, 70 * s, 2, 0.9f ), SwordStyleFX.k( 0.30f, 74 * s, 0, 0 ) );
		new SheetFX( big ? FxSheet.X_ARCB : FxSheet.X_ARC ).at( a ).turn( dir, s < 0 ).delay( 0.03f ).show();
		if (!hit) return;
		new SheetFX( FxSheet.X_CUT ).at( b ).turn( dir + 52 * s ).delay( 0.07f ).show();
		//튕겨 낸 힘을 실은 한 번: 빛의 검 둘이 뒤따름
		if (edge){
			shoot( hero, foe, 0.08f, null );
			shoot( hero, foe, 0.14f, FxSheet.X_HIT );
		}
	}

	public static void parry( Hero hero, Char enemy ){
		if (hero.sprite == null || hero.sprite.parent == null || !hero.sprite.visible) return;
		PointF a = hero.sprite.center();
		float dir = enemy == null || enemy.sprite == null ? -90 : SheetFX.angle( a, enemy.sprite.center() );
		new SheetFX( FxSheet.X_GUARD ).at( a ).turn( dir ).show();
	}

	public static void riposte( Hero hero, CharSprite foe ){
		if (seen( hero, foe )) shoot( hero, foe, 0, FxSheet.X_CUT );
	}

	//오러 블레이드: 평타를 뒤따라 날아가는 검
	public static void wake( Hero hero, CharSprite foe ){
		if (seen( hero, foe )) shoot( hero, foe, 0.05f, FxSheet.X_CUT );
	}

	// ───── 기술 ─────

	public static void veil( Hero hero ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		new SheetFX( FxSheet.X_RING ).on( hero.sprite, 0, 1 ).show();
		MageFX.motes( hero.sprite, 8, 0xFFF0C0 );
	}

	//심검: 적을 에워싼 여덟 자루가 한꺼번에 안으로 꽂힘
	public static void mind( Hero hero, CharSprite foe ){
		if (!seen( hero, foe )) return;
		PointF b = foe.center();
		new SheetFX( FxSheet.X_HIT ).on( hero.sprite, 0, -4 ).show();
		for (int i = 0; i < 8; i++){
			double r = i * Math.PI / 4 + 0.2;
			float x = (float) Math.cos( r ), y = (float) Math.sin( r );
			GameScene.effectGizmo( new Flyer( new PointF( b.x + x * 25, b.y + y * 22 ), (float) Math.toDegrees( r ) + 100, 0.02f * i, MIND - 0.09f, 0.08f, new PointF( b.x + x * 2, b.y + y * 2 ), 0.05f, null ) );
		}
		new SheetFX( FxSheet.X_HIT ).at( b ).delay( MIND ).show();
		new SheetFX( FxSheet.X_CUT ).at( b ).turn( 35 ).delay( MIND + 0.03f ).show();
		new SheetFX( FxSheet.X_CUT ).at( b ).turn( 145 ).delay( MIND + 0.08f ).show();
	}

	//파공참의 검기가 그 칸에 닿는 때
	public static float reach( Hero hero, int cell ){
		return PointF.distance( hero.sprite.center(), MageFX.middle( cell ) ) / SPEED;
	}

	//파공참: 날아가는 검기와, 지나간 바닥에 남는 빛의 틈. 돌려줌: 끝에 닿을 때까지의 시간
	public static float rift( Hero hero, List<Integer> run ){
		final PointF a = hero.sprite.center(), b = MageFX.middle( run.get( run.size() - 1 ) );
		final float time = PointF.distance( a, b ) / SPEED;
		if (!hero.sprite.visible) return time + 0.05f;
		final float dir = SheetFX.angle( a, b );
		new SheetFX( FxSheet.X_ARCB ).at( a ).turn( dir, false ).show();
		crack( hero, run, 0 );
		final SheetFX im = new SheetFX( FxSheet.X_WAVE ).at( a ).turn( dir ).loop();
		Group g = new Group(){
			private float t = 0;
			@Override
			public void update(){
				super.update();
				t += Game.elapsed;
				float p = t / time;
				im.at( a.x + (b.x - a.x) * p, a.y + (b.y - a.y) * p );
				im.alpha( p <= 1f ? Math.min( 1f, p * 6 ) : Math.max( 0, 1f - (t - time) / 0.1f ) );
				if (t >= time + 0.1f) killAndErase();
			}
			@Override
			public boolean isVisible(){ return visible; }
		};
		g.add( im );
		GameScene.effectGizmo( g );
		return time + 0.05f;
	}

	//칸마다 이어지는 빛의 틈. each: 칸마다 늦어지는 시간 (0이면 검기가 닿는 때)
	private static void crack( Hero hero, List<Integer> run, float each ){
		for (int i = 0; i < run.size(); i++){
			PointF p = MageFX.floor( run.get( i ) );
			PointF from = i > 0 ? MageFX.floor( run.get( i - 1 ) ) : MageFX.floor( hero.pos ), to = i < run.size() - 1 ? MageFX.floor( run.get( i + 1 ) ) : p;
			new SheetFX( FxSheet.X_RIFT ).at( p ).turn( SheetFX.angle( from, to ) ).delay( each > 0 ? HEAVEN + each * i : reach( hero, run.get( i ) ) ).lay();
		}
	}

	//만검귀종: 머리 위에 부채처럼 떠오른 검들이 물결마다 적에게 내리꽂힘
	private static final int MOST = 18;
	public static void myriad( Hero hero, List<Char> foes, int hits ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		PointF c = hero.sprite.center();
		new SheetFX( FxSheet.X_CIRCLE ).at( MageFX.floor( hero.pos ) ).lay();
		int all = Math.min( MOST, hits * foes.size() ), at = 0;
		float gap = Math.min( 22f, 210f / Math.max( 1, all ) );
		for (int n = 0; n < hits; n++) for (Char foe : foes){
			if (foe.sprite == null) continue;
			PointF b = foe.sprite.center();
			b.offset( Random.Float( -4, 4 ), Random.Float( -3, 4 ) );
			float when = MYRIAD + WAVE * n;
			if (at < all){
				//가운데부터 좌우로 번갈아
				float side = (at % 2 == 0 ? 1 : -1) * ((at + 1) / 2), a = -90 + side * gap, r = at % 2 == 0 ? 31 : 38;
				double d = Math.toRadians( a );
				GameScene.effectGizmo( new Flyer( new PointF( c.x + (float) Math.cos( d ) * r, c.y - 4 + (float) Math.sin( d ) * r ), a, 0.05f + 0.018f * at, when - DART, DART, b, 0.14f, n == hits - 1 ? FxSheet.X_HIT : FxSheet.X_CUT ) );
				at++;
			} else new SheetFX( FxSheet.X_CUT ).at( b ).turn( Random.Int( 360 ) ).delay( when ).show();
			new SheetFX( FxSheet.X_LAND ).at( b.x, foe.sprite.center().y + 5 ).delay( when ).show();
		}
	}

	//일검개천: 하늘로 뻗은 거대한 빛의 검이 내리그어지고, 갈라진 줄을 따라 빛기둥이 차례로 솟음
	public static void heaven( final Hero hero, List<Integer> lane ){
		if (hero.sprite == null || !hero.sprite.visible) return;
		final PointF a = hero.sprite.center(), b = MageFX.middle( lane.get( lane.size() - 1 ) );
		final float dir = SheetFX.angle( a, b ), side = SwordStyleFX.side( dir ), reach = (PointF.distance( a, b ) + 14) / 118f;
		new SheetFX( FxSheet.X_CIRCLE ).at( MageFX.floor( hero.pos ) ).lay();
		final SheetFX great = new SheetFX( FxSheet.X_GREAT ).at( a ).loop();
		great.origin.set( FxSheet.X_GREAT.ox, FxSheet.X_GREAT.oy );
		great.alpha( 0 );
		Group g = new Group(){
			private float t = 0;
			@Override
			public void update(){
				super.update();
				t += Game.elapsed;
				float grow = Math.min( 1f, t / 0.3f ), q = Math.max( 0, Math.min( 1f, (t - HEAVEN + 0.13f) / 0.13f ) );
				grow = 1f - (1f - grow) * (1f - grow);
				great.angle = dir - side * 112f * (1f - q * q * (3f - 2f * q));
				float thin = t < HEAVEN ? 1f : Math.max( 0, 1f - (t - HEAVEN) / 0.26f );
				great.scale.set( (0.25f + 0.75f * grow) * reach, (0.5f + 0.5f * grow) * (t < HEAVEN ? 1f : 0.35f + 0.9f * thin) );
				great.alpha( Math.min( 1f, t / 0.12f ) * (t < HEAVEN ? 1f : thin) );
				if (t >= HEAVEN + 0.26f) killAndErase();
			}
			@Override
			public boolean isVisible(){ return visible; }
		};
		g.add( great );
		GameScene.effectGizmo( g );
		crack( hero, lane, PILLAR );
		int w = com.shatteredpixel.shatteredpixeldungeon.Dungeon.level.width();
		for (int i = 0; i < lane.size(); i++){
			float when = HEAVEN + PILLAR * (i + 1);
			PointF p = MageFX.floor( lane.get( i ) );
			new SheetFX( FxSheet.X_PILLAR ).at( p.x, p.y + 4 ).delay( when ).show();
			//양옆 칸에는 낮게 튀는 빛
			int prev = i > 0 ? lane.get( i - 1 ) : hero.pos, dx = lane.get( i ) % w - prev % w, dy = lane.get( i ) / w - prev / w;
			for (int s = -1; s <= 1; s += 2) new SheetFX( FxSheet.X_LAND ).at( p.x - dy * s * 15, p.y + dx * s * 15 ).delay( when + 0.03f ).show();
		}
	}
}
