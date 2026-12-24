/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * '영혼의 마법궁'의 이펙트 (12-25): 쏘는 순간의 마법진·화살 꼬리·꿰뚫는 빛줄기·명중(치명타는 더 크고 밝게) — 모두 맑고 비치는 푸른빛
 *  effects/arcane_bow.png — 원작 도트와 같은 굵기 1배 (tools/art-src/thrower/arcane_fx.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.glwrap.Blending;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class ArcaneBowFX extends Image {

	private static final int CELL = 48;

	private final int row, w, h, count;
	private final float dur;
	private float time = 0;

	private ArcaneBowFX( int row, int w, int h, int count, float dur ){
		super( Assets.Effects.ARCANE_BOW );
		this.row = row;
		this.w = w;
		this.h = h;
		this.count = count;
		this.dur = dur;
		set( 0 );
	}

	private void set( int f ){
		frame( f * w, row, w, h );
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

	private static float angle( PointF a, PointF b ){
		return (float) Math.toDegrees( Math.atan2( b.y - a.y, b.x - a.x ) );
	}

	//쏘는 순간: 활 앞에 서는 마법진
	public static void cast( PointF from, int cell ){
		PointF to = DungeonTilemap.raisedTileCenterToWorld( cell );
		float d = PointF.distance( from, to );
		if (d < 1f) return;
		ArcaneBowFX fx = new ArcaneBowFX( 0, CELL, CELL, 8, 0.045f );
		fx.origin.set( CELL / 2f );
		fx.angle = angle( from, to );
		fx.x = from.x + (to.x - from.x) / d * 9 - CELL / 2f;
		fx.y = from.y + (to.y - from.y) / d * 9 - CELL / 2f;
		GameScene.effect( fx );
	}

	//명중: 수정처럼 터지는 빛 (치명타는 크고 밝게)
	public static void burst( PointF at, boolean crit ){
		ArcaneBowFX fx = new ArcaneBowFX( crit ? CELL * 2 : CELL, CELL, CELL, 10, crit ? 0.045f : 0.036f );
		fx.x = at.x - CELL / 2f;
		fx.y = at.y - CELL / 2f;
		GameScene.effect( fx );
	}

	//꿰뚫고 지나간 자리: 쏜 이부터 마지막 적의 조금 뒤까지 남는 빛줄기
	public static void streak( PointF from, int cell ){
		PointF to = DungeonTilemap.raisedTileCenterToWorld( cell );
		float d = PointF.distance( from, to );
		if (d < 1f) return;
		ArcaneBowFX fx = new ArcaneBowFX( CELL * 3, 64, 16, 6, 0.05f );
		fx.origin.set( 0, 8 );
		fx.angle = angle( from, to );
		fx.scale.set( (d + 18) / 64f, 1f );
		fx.x = from.x;
		fx.y = from.y - 8;
		GameScene.effect( fx );
	}

	//화살이 뿌리는 빛가루
	public static Emitter trail(){
		Emitter e = new Emitter();
		e.pos( 10, 10 );
		e.fillTarget = false;
		e.pour( Mote.TRAIL, 0.008f );
		return e;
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
				((Mote) emitter.recycle( Mote.class )).reset( x + Random.Float( -2, 2 ), y + Random.Float( -2, 2 ), Random.Float( 0.25f, 0.45f ), Random.Float( 14 ), 0 );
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
			this.x = x;
			this.y = y;
			color( Random.element( new Integer[]{ COLORS[0], COLORS[1], COLORS[2], COLORS[3] } ) );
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
			size( p > 0.55f ? 2 : 1 );
		}
	}
}
