/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 대마법사의 이펙트 (12-29, 사용자 요청: 녹픽던스러우면서도 화려하게): 몸 둘레를 도는 원소 구슬, 시전할 때 감아 오르는 빛, 만상 붕괴.
 * 그림은 tools/art-src/another/magic/grand.py (g_*)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageSpell;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.Game;
import com.watabou.noosa.Group;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

import java.util.ArrayList;
import java.util.List;

public class GrandFX {

	//학파의 구슬 (그림의 줄 하나가 학파 하나)
	private static SheetFX orb( School s ){ return new SheetFX( FxSheet.G_ORB ).turn( 9 * s.ordinal() ).loop(); }

	//시전할 때마다 몸을 감아 오르는 빛. 상급 마법은 발밑에 대마법사의 마법진도
	public static void cast( CharSprite sprite, MageSpell s ){
		if (sprite == null || sprite.parent == null || !sprite.visible) return;
		new SheetFX( FxSheet.G_FLARE ).on( sprite, 0, -4 ).show();
		if (s.advanced()) MageFX.circle( sprite, School.GRAND, 0.8f );
	}

	//원소 마법에 맞은 적에게 덧붙는 고리
	public static void hit( CharSprite sprite, School s ){
		if (sprite == null || sprite.parent == null || !sprite.visible) return;
		new SheetFX( FxSheet.G_HIT ).at( sprite.center() ).tone( s.color ).show();
	}

	public static void ready( CharSprite sprite ){
		if (sprite != null && sprite.parent != null && sprite.visible) new SheetFX( FxSheet.G_READY ).on( sprite, 0, 0 ).show();
	}

	// ───── 몸 둘레를 도는 구슬: 뒤쪽 반 바퀴는 몸에 가려짐 ─────

	public static class Ring extends Group {

		private static class Orb {
			final School school;
			final SheetFX far, near;
			float shown = 0, spot;
			boolean on = true;
			Orb( School s, float spot ){
				school = s;
				this.spot = spot;
				far = orb( s );
				near = orb( s );
			}
		}

		private static class Front extends Group {
			@Override
			public boolean isVisible(){ return visible; }
		}

		private final CharSprite sprite;
		private final ArrayList<Orb> orbs = new ArrayList<>();
		private final Front front = new Front();
		private float time = 0;
		private boolean over = false;

		private Ring( CharSprite sprite ){ this.sprite = sprite; }

		public static Ring around( CharSprite sprite ){
			Ring r = new Ring( sprite );
			GameScene.floorGizmo( r );
			GameScene.effectGizmo( r.front );
			return r;
		}

		//지금 모인 원소에 맞춤
		public synchronized void show( List<School> list ){
			for (Orb o : orbs) o.on = list.contains( o.school );
			for (School s : list){
				boolean had = false;
				for (Orb o : orbs) if (o.school == s) had = true;
				if (had) continue;
				Orb o = new Orb( s, orbs.size() );
				o.far.alpha( 0 );
				o.near.alpha( 0 );
				orbs.add( o );
				add( o.far );
				front.add( o.near );
			}
		}

		public void end(){ over = true; }

		public void vanish(){
			front.killAndErase();
			killAndErase();
		}

		@Override
		public synchronized void update(){
			super.update();
			if (sprite.parent == null || !sprite.exists || front.parent == null){
				vanish();
				return;
			}
			float dt = Math.min( 0.1f, Game.elapsed );
			time += dt;
			boolean any = false;
			int live = 0;
			for (int i = orbs.size() - 1; i >= 0; i--){
				Orb o = orbs.get( i );
				o.shown = Math.max( 0, Math.min( 1f, o.shown + (o.on && !over ? 4f : -4f) * dt ) );
				if (o.shown > 0) any = true;
				else if (!o.on){
					o.far.killAndErase();
					o.near.killAndErase();
					orbs.remove( i );
				}
			}
			for (Orb o : orbs) if (o.on) live++;
			if (over && !any){
				vanish();
				return;
			}
			PointF c = sprite.center();
			int n = 0;
			for (Orb o : orbs){
				//빈자리가 생기거나 채워지면 스르르 간격을 맞춤
				float goal = o.on ? n++ / (float) Math.max( 1, live ) : o.spot;
				o.spot += (goal - o.spot) * Math.min( 1f, dt * 6f );
				double a = time * 2.1f + o.spot * 2 * Math.PI;
				float x = c.x + (float) Math.cos( a ) * 13.5f, y = c.y - 1 + (float) Math.sin( a ) * 5.5f + 0.8f * (float) Math.sin( time * 3 + n );
				boolean back = Math.sin( a ) < 0;
				o.far.at( x, y );
				o.near.at( x, y );
				o.far.alpha( 0.8f * o.shown );
				o.near.alpha( o.shown );
				o.far.visible = back && sprite.visible;
				o.near.visible = !back && sprite.visible;
			}
		}

		@Override
		public boolean isVisible(){ return visible; }
	}

	// ───── 만상 붕괴: 구슬 다섯이 하늘로 날아가 소용돌이치며 한 점에 모이고, 터짐 ─────

	private static final float GATHER = 0.44f, BURST = 0.86f;

	public static void collapse( Hero hero, int cell, List<School> five, final Callback then ){
		final PointF from = hero.sprite.center(), floor = MageFX.floor( cell ), sky = new PointF( floor.x, floor.y - 6 );
		new SheetFX( FxSheet.G_CIRCLE ).at( floor ).lay();
		MageFX.circle( hero.sprite, School.GRAND, 0.8f );
		for (int i = 0; i < five.size(); i++){
			final SheetFX o = orb( five.get( i ) );
			final double spot = i * 2 * Math.PI / five.size();
			final int color = five.get( i ).color;
			Group g = new Group(){
				private float t = 0, dust = 0;
				@Override
				public void update(){
					super.update();
					t += Game.elapsed;
					float p = Math.min( 1f, t / GATHER ), q = p * p * (3f - 2f * p), left = Math.max( 0, 1f - Math.max( 0, t - GATHER ) / (BURST - GATHER - 0.12f) );
					double a = spot + t * (5f + 9f * p);
					float r = p < 1f ? 13 + 21 * q : 34 * left;
					float x = from.x + (sky.x - from.x) * q + (float) Math.cos( a ) * r, y = from.y + (sky.y - from.y) * q - 26 * 4 * q * (1 - q) + (float) Math.sin( a ) * r * 0.62f;
					o.at( x, y );
					if ((dust += Game.elapsed) > 0.03f){
						dust = 0;
						new SheetFX( FxSheet.G_HIT ).at( x, y ).tone( color ).fade( 0.35f ).pace( 1.6f ).show();
					}
					if (left <= 0) killAndErase();
				}
				@Override
				public boolean isVisible(){ return visible; }
			};
			g.add( o );
			GameScene.effectGizmo( g );
		}
		new SheetFX( FxSheet.G_CORE ).at( sky ).delay( BURST - FxSheet.G_CORE.count * FxSheet.G_CORE.dur + 0.02f ).show();
		new SheetFX( FxSheet.G_COLLAPSE ).at( floor ).delay( BURST ).show();
		MageFX.after( hero.sprite, BURST + 0.04f, then );
	}
}
