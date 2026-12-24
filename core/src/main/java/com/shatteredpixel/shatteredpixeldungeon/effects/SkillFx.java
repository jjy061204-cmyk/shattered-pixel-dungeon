/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 4성 이상 소환수의 단순한 평타와, 배운 기술이 터질 때의 기술별 이펙트 (effects/skill/*.png, tools/art-src/summoner/skill_fx.py)
 *  basic: 평타 (모양 하나) · bolt: 평타 투사체 — 줄은 SummonSignature 차례
 *  skill: 기술별 그림 (아래 상수 차례). 흰 줄은 기술 빛깔로 물들임
 *  fine = 0.5배로 그리는 촘촘한 도트(기존 4성 여덟·5성), coarse = 굵은 도트(진화형 열여섯)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Burning;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Chill;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hex;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Poison;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vulnerable;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.Camera;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

public class SkillFx extends Image {

	//skill 시트의 줄 (skill_fx.py KEYS)
	public static final int BLEED = 0, POISON = 1, BURN = 2, CHILL = 3, ROOTS = 4, PARA = 5, TERROR = 6, HEXED = 7, CHARM = 8, BLIND = 9,
			VERTIGO = 10, CRIPPLE = 11, VULN = 12, WEAK = 13, OOZE = 14, STRIKE = 15, SWEEP = 16, CHAIN = 17, EXECUTE = 18, PULSE = 19,
			QUAKE = 20, WARD = 21, GUARD = 22, HEAL = 23, DASH = 24, ROAR = 25, KNOCK = 26, SPIT = 27, THORN = 28, DRAIN = 29,
			COIN = 30, RAGE = 31, MARK = 32, VANISH = 33, COUNTER = 34, SPARK = 35;

	//진화형 4성은 굵은 도트 (12-24: 촘촘한 도트로 다시 그린 대지의 상급 정령·고대 트렌트·요정 여왕은 빼고)
	public static boolean coarse( int row ){
		return row >= 8 && row < 24
				&& row != com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.EARTH_LORD.ordinal()
				&& row != com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.FAIRY_QUEEN.ordinal()
				&& row != com.shatteredpixel.shatteredpixeldungeon.actors.mobs.summons.SummonSignature.ELDER_TREANT.ordinal();
	}

	//나쁜 효과에 맞는 그림 (없으면 -1)
	public static int ofBuff( Class<?> b ){
		if (b == Bleeding.class) return BLEED;
		if (b == Poison.class) return POISON;
		if (b == Burning.class) return BURN;
		if (b == Chill.class) return CHILL;
		if (b == Roots.class) return ROOTS;
		if (b == Paralysis.class) return PARA;
		if (b == Terror.class) return TERROR;
		if (b == Hex.class) return HEXED;
		if (b == Charm.class) return CHARM;
		if (b == Blindness.class) return BLIND;
		if (b == Vertigo.class) return VERTIGO;
		if (b == Cripple.class) return CRIPPLE;
		if (b == Vulnerable.class) return VULN;
		if (b == Weakness.class) return WEAK;
		if (b == Ooze.class) return OOZE;
		return -1;
	}

	private static float snap( float scale ){
		float z = Camera.main == null ? 1f : Camera.main.zoom;
		return Math.max( 1, Math.round( scale * z ) ) / z;
	}

	private static String tex( String name, boolean coarse ){
		return "effects/skill/" + name + (coarse ? "_coarse.png" : "_fine.png");
	}

	private final int first, count, cols, size;
	private final float dur;
	private float delay, time = 0;

	private SkillFx( String tex, int first, int count, int cols, int size, float dur, float delay ){
		super( tex );
		this.first = first;
		this.count = count;
		this.cols = cols;
		this.size = size;
		this.dur = dur;
		this.delay = delay;
		visible = delay <= 0;
		set( 0 );
		origin.set( size / 2f );
	}

	private void set( int f ){
		int i = first + f;
		frame( i % cols * size, i / cols * size, size, size );
	}

	private void put( int cell, float scale, float dy ){
		int w = Dungeon.level.width();
		this.scale.set( snap( scale ) );
		x = (cell % w + 0.5f) * DungeonTilemap.SIZE - size / 2f;
		y = (cell / w + 0.5f) * DungeonTilemap.SIZE - size / 2f - dy;
		GameScene.effect( this );
	}

	private static boolean seen( int cell ){
		return Dungeon.level != null && cell >= 0 && cell < Dungeon.level.length() && Dungeon.level.heroFOV != null && Dungeon.level.heroFOV[cell];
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
		if (f >= count) killAndErase();
		else set( f );
	}

	//평타: 모양 하나
	public static void basic( int row, int cell, boolean flip ){
		if (row < 0 || !seen( cell )) return;
		boolean c = coarse( row );
		SkillFx fx = new SkillFx( tex( "basic", c ), row * 6, 6, 6, c ? 24 : 48, 0.04f, 0 );
		fx.flipHorizontal = flip;
		fx.set( 0 );
		fx.put( cell, c ? 1f : 0.5f, 2 );
	}

	//배운 기술: row는 쓰는 소환수(도트 굵기), key는 위의 줄, tint는 흰 줄을 물들일 빛깔
	public static void show( int row, int key, int cell, int tint, float scale, boolean flip, float delay ){
		if (key < 0 || !seen( cell )) return;
		boolean c = coarse( row );
		SkillFx fx = new SkillFx( tex( "skill", c ), key * 8, 8, 16, c ? 32 : 64, 0.055f, delay );
		if (key >= STRIKE && key != QUAKE && key != COIN && key != VANISH) fx.hardlight( tint );
		fx.flipHorizontal = flip;
		fx.set( 0 );
		fx.put( cell, (c ? 1f : 0.5f) * scale, 2 );
	}

	//평타 투사체
	public static void bolt( int row, CharSprite from, int cell, Callback callback ){
		if (from == null || from.parent == null){
			if (callback != null) callback.call();
			return;
		}
		Char c = Actor.findChar( cell );
		PointF to = c != null && c.sprite != null ? c.sprite.destinationCenter() : DungeonTilemap.raisedTileCenterToWorld( cell );
		from.parent.add( new Bolt( row, from.center(), to, callback ) );
	}

	private static class Bolt extends Image {

		private static final float SPEED = 260f;
		private final int row, w, h;
		private final PointF a, b;
		private final float len;
		private float time = 0;
		private Callback callback;

		private Bolt( int row, PointF a, PointF b, Callback callback ){
			super( tex( "bolt", coarse( row ) ) );
			boolean c = coarse( row );
			this.row = row;
			w = c ? 16 : 32;
			h = c ? 8 : 16;
			this.a = a;
			this.b = b;
			this.callback = callback;
			len = Math.max( 1f, PointF.distance( a, b ) );
			//머리는 칸 가운데에서 오른쪽
			origin.set( c ? 11 : 22, h / 2f );
			scale.set( snap( c ? 1f : 0.5f ) );
			angle = (float) Math.toDegrees( Math.atan2( b.y - a.y, b.x - a.x ) );
			set( 0 );
			place( 0 );
		}

		private void set( int f ){
			frame( f * w, row * h, w, h );
		}

		private void place( float t ){
			x = a.x + (b.x - a.x) * t - origin.x;
			y = a.y + (b.y - a.y) * t - origin.y;
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			set( (int) (time / 0.06f) % 4 );
			float t = time * SPEED / len;
			if (t < 1f){
				place( t );
				return;
			}
			killAndErase();
			Callback c = callback;
			callback = null;
			if (c != null) c.call();
		}
	}
}
