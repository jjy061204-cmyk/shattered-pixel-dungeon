/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 4성 이상 소환수의 전용 이펙트 (effects/summon_*.png, tools/art-src/summoner/summon_fx.py)
 *  hit 평타 32x32 7장 · ult 고유기 64x64 10장 · bolt 투사체와 혀·촉수 24x16 4장 — 줄은 SummonSignature 차례
 *  앞 여덟 줄(기존 4성)은 effects/summon4/<이름>.png의 정밀판(Fine, 0.5배 — summon_fx4.py): 고유기 192x192 16장 · 네 번째 전용타 128x128 12장 · 평타 96x96 9장 · 투사체 48x32 4장
 *  skill 고유 기술 공용 48x48 8장 8줄 (흰 그림을 기술 빛깔로 물들임)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

public class SummonFx extends Image {

	public static final int HIT = 0, ULT = 1, SKILL = 2, BIG = 3;

	//정밀판이 있는 줄 (SummonSignature 차례)
	private static final String[] FINE = { "monolith_golem", "minotaur", "harpy", "siren", "mermaid", "griffin", "unicorn", "dullahan" };
	public static boolean fine( int row ){ return row >= 0 && row < FINE.length; }
	private static String fineTex( int row ){ return "effects/summon4/" + FINE[row] + ".png"; }
	private static final float FINE_SCALE = 0.5f;

	//도트 한 칸이 화면에서 정수 픽셀이 되게 맞춤
	private static float snap( float scale ){
		float z = com.watabou.noosa.Camera.main == null ? 1f : com.watabou.noosa.Camera.main.zoom;
		return Math.max( 1, Math.round( scale * z ) ) / z;
	}

	//고유 기술 공용 이펙트 줄
	public static final int PULSE = 0, WARD = 1, HEAL = 2, DASH = 3, STRIKE = 4, CHAIN = 5, ROAR = 6, SPLASH = 7;

	private static final String[] TEX = { "effects/summon_hit.png", "effects/summon_ult.png", "effects/summon_skill.png" };
	private static final int[] SIZE = { 32, 64, 48 }, FRAMES = { 7, 10, 8 };
	private static final float[] TIME = { 0.045f, 0.07f, 0.055f };

	private final TextureFilm film;
	private final int type, row;
	private float delay, time = 0;

	private SummonFx( int type, int row, float delay ){
		super( TEX[type] );
		film = new TextureFilm( texture, SIZE[type], SIZE[type] );
		this.type = type;
		this.row = row;
		this.delay = delay;
		frame( film.get( row * FRAMES[type] ) );
		origin.set( SIZE[type] / 2f );
		visible = delay <= 0;
	}

	//정밀판: 종류마다 칸 크기·장수·시트 윗줄·한 줄에 놓인 장수·한 장 시간·바닥 줄(가운데에서 아래로 몇 칸)
	private static class Fine extends Image {
		private final int size, frames, top, cols;
		private final float dur;
		private float delay, time = 0;

		private Fine( int type, int row, float delay ){
			super( fineTex( row ) );
			boolean u = type == ULT, b = type == BIG;
			size = u ? 192 : b ? 128 : 96;
			frames = u ? 16 : b ? 12 : 9;
			top = u ? 0 : b ? 384 : 512;
			cols = u ? 8 : 16;
			dur = u ? 0.065f : b ? 0.05f : 0.036f;
			this.delay = delay;
			set( 0 );
			origin.set( size / 2f );
			visible = delay <= 0;
		}

		private void set( int f ){
			frame( f % cols * size, top + f / cols * size, size, size );
		}

		@Override
		public void update(){
			super.update();
			if (delay > 0){
				delay -= Game.elapsed;
				if (delay > 0) return;
				visible = true;
			}
			time += Game.elapsed;
			int f = (int) (time / dur);
			if (f >= frames) killAndErase();
			else set( f );
		}
	}

	private static void showFine( int type, int row, int cell, float scale, boolean flip, float delay ){
		Fine fx = new Fine( type, row, delay );
		float s = snap( FINE_SCALE * (type == ULT ? Math.max( 1f, scale * 0.72f ) : 1f) );
		fx.scale.set( s );
		fx.flipHorizontal = flip;
		//바닥에 그린 마법진·금이 대상의 발밑에 오게
		float ground = type == ULT ? 46 : type == BIG ? 33 : 0;
		float cx = (cell % Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE;
		float cy = (cell / Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE + (ground > 0 ? 5 - ground * s : -3);
		fx.x = cx - fx.size / 2f;
		fx.y = cy - fx.size / 2f;
		GameScene.effect( fx );
	}

	//cell 가운데(조금 위)에 띄움
	public static SummonFx show( int type, int row, int cell, float scale, boolean flip, float delay ){
		if (row < 0 || Dungeon.level == null || cell < 0 || cell >= Dungeon.level.length() || !Dungeon.level.heroFOV[cell]) return null;
		if (fine( row ) && type != SKILL){
			showFine( type, row, cell, scale, flip, delay );
			return null;
		}
		if (type == BIG) type = HIT;
		SummonFx fx = new SummonFx( type, row, delay );
		fx.scale.set( snap( scale ) );
		fx.flipHorizontal = flip;
		float cx = (cell % Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE;
		float cy = (cell / Dungeon.level.width() + 0.5f) * DungeonTilemap.SIZE - (type == ULT ? 6 : 3);
		//scale은 origin 기준이라 원래 크기의 가운데가 칸 가운데에 오게 둠
		fx.x = cx - SIZE[type] / 2f;
		fx.y = cy - SIZE[type] / 2f;
		GameScene.effect( fx );
		return fx;
	}

	public static void skill( int row, int cell, int color, float scale, boolean flip ){
		SummonFx fx = show( SKILL, row, cell, scale, flip, 0 );
		if (fx != null) fx.hardlight( color );
	}

	@Override
	public void update(){
		super.update();
		if (delay > 0){
			delay -= Game.elapsed;
			if (delay > 0) return;
			visible = true;
		}
		time += Game.elapsed;
		int f = (int) (time / TIME[type]);
		if (f >= FRAMES[type]){
			killAndErase();
			return;
		}
		frame( film.get( row * FRAMES[type] + f ) );
	}

	private static PointF target( int cell ){
		Char c = Actor.findChar( cell );
		return c != null && c.sprite != null ? c.sprite.destinationCenter() : DungeonTilemap.raisedTileCenterToWorld( cell );
	}

	//투사체: 쏜 쪽에서 cell까지 날아가고, 닿으면 callback
	public static void bolt( int row, CharSprite from, int cell, Callback callback ){
		if (from == null || from.parent == null){
			if (callback != null) callback.call();
			return;
		}
		from.parent.add( new Bolt( row, from.center(), target( cell ), callback, false ) );
	}

	//혀·촉수: 뻗었다가 돌아옴. 다 뻗으면 callback
	public static void lash( int row, CharSprite from, int cell, Callback callback ){
		if (from == null || from.parent == null){
			if (callback != null) callback.call();
			return;
		}
		from.parent.add( new Bolt( row, from.center(), target( cell ), callback, true ) );
	}

	public static class Bolt extends Image {

		private static final float SPEED = 230f, LASH = 0.14f;

		private final TextureFilm film;
		private final int row;
		private final boolean lash;
		private final PointF a, b;
		private final float dist;
		private float time = 0, trail = 0;
		private Callback callback;

		private Bolt( int row, PointF a, PointF b, Callback callback, boolean lash ){
			super( fine( row ) ? fineTex( row ) : "effects/summon_bolt.png" );
			film = fine( row ) ? null : new TextureFilm( texture, 24, 16 );
			this.row = row; this.a = a; this.b = b; this.callback = callback; this.lash = lash;
			dist = Math.max( 1f, PointF.distance( a, b ) );
			set( 0 );
			angle = (float) Math.toDegrees( Math.atan2( b.y - a.y, b.x - a.x ) );
			if (film == null){
				origin.set( 30, 16 );
				scale.set( snap( FINE_SCALE ) );
			} else if (lash) origin.set( 0, 8 ); else origin.set( 15, 8 );
			place( 0 );
		}

		private void set( int f ){
			if (film == null) frame( 864 + f % 2 * 48, 512 + f / 2 * 32, 48, 32 );
			else frame( film.get( row * 4 + f ) );
		}

		private void place( float t ){
			if (lash){
				x = a.x - origin.x;
				y = a.y - origin.y;
				scale.set( Math.max( 0.05f, dist * t / 24f ), 1f );
			} else {
				x = a.x + (b.x - a.x) * t - origin.x;
				y = a.y + (b.y - a.y) * t - origin.y;
			}
		}

		//닿은 순간 한 번만 부름
		private void arrive(){
			Callback c = callback;
			callback = null;
			if (c != null) c.call();
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			set( (int) (time / 0.06f) % 4 );
			if (lash){
				if (time < LASH) place( time / LASH );
				else {
					place( Math.max( 0, 1f - (time - LASH) / LASH ) );
					arrive();
					if (time >= 2 * LASH) killAndErase();
				}
				return;
			}
			float t = time * SPEED / dist;
			if (t >= 1f){
				killAndErase();
				arrive();
				return;
			}
			place( t );
			//지나간 자리에 옅은 잔상
			trail += Game.elapsed;
			if (trail >= 0.035f && parent != null){
				trail = 0;
				Ghost g = new Ghost( this );
				parent.add( g );
			}
		}
	}

	private static class Ghost extends Image {
		private float left = 0.16f;
		Ghost( Image src ){
			super( src );
			x = src.x; y = src.y; angle = src.angle;
			origin.set( src.origin );
			scale.set( src.scale.x * 0.75f );
			am = 0.5f;
		}
		@Override
		public void update(){
			super.update();
			left -= Game.elapsed;
			if (left <= 0) killAndErase();
			else am = 0.5f * left / 0.16f;
		}
	}
}
