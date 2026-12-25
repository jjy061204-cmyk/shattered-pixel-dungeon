/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장의 검격 (12-26, 사용자 요청): 장착한 무기를 직접 휘두르고, 검술마다 휘두르는 방식이 다름
 *  북부 제식 — 내려베기·올려베기·찌르기 세 박자 / 남부 쾌검 — 한 번에 두세 획을 겹쳐 그음
 *  동방 발도 — 칼집에서 뽑는 순간 한 줄로 가르고 다시 꽂음 / 왕실 근위 — 높이 들었다가 무겁게 내려침
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.items.ArcaneTome;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Crossbow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Flail;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Gauntlet;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Gloves;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greatshield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.IronFan;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.PistonGauntlet;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RoundShield;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Sai;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Whip;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.WindFireWheels;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.noosa.Game;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

public class SwordStyleFX {

	// ── 휘둘러지는 무기: 때마다의 각도·자리·짙기를 이어 그림
	private static class Blade extends ItemSprite {
		//{ 시각, 각도, 앞으로 나간 거리, 짙기 }
		private final float[][] keys;
		private final float cx, cy, dirX, dirY, base, lag, strength;
		private float time = 0;

		Blade( int image, PointF at, float dir, float[][] keys, float lag, float strength, int tint ){
			super( image, null );
			this.keys = keys;
			this.lag = lag;
			this.strength = strength;
			//무기 그림은 손잡이가 왼쪽 아래, 끝이 오른쪽 위
			origin.set( width * 0.16f, height * 0.84f );
			base = dir + 45f;
			double r = Math.toRadians( dir );
			dirX = (float) Math.cos( r );
			dirY = (float) Math.sin( r );
			cx = at.x;
			cy = at.y;
			scale.set( 1.15f );
			if (lag > 0) tint( (tint >> 16 & 0xFF) / 255f, (tint >> 8 & 0xFF) / 255f, (tint & 0xFF) / 255f, 0.6f );
			pose( 0 );
		}

		private void pose( float t ){
			int i = 0;
			while (i < keys.length - 1 && keys[i + 1][0] <= t) i++;
			float[] a = keys[i], b = keys[Math.min( keys.length - 1, i + 1 )];
			float p = b[0] > a[0] ? Math.min( 1f, (t - a[0]) / (b[0] - a[0]) ) : 1f;
			float q = p * p * (3f - 2f * p);
			angle = base + a[1] + (b[1] - a[1]) * q;
			float f = a[2] + (b[2] - a[2]) * q;
			x = cx + dirX * f - origin.x;
			y = cy + dirY * f - origin.y;
			alpha( strength * (a[3] + (b[3] - a[3]) * p) );
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			float t = time - lag;
			if (t < 0) alpha( 0 );
			else if (t >= keys[keys.length - 1][0]) killAndErase();
			else pose( t );
		}
	}

	private static void blade( int image, PointF at, float dir, int tint, float[]... keys ){
		if (image < 0) return;
		GameScene.effect( new Blade( image, at, dir, keys, 0.036f, 0.22f, tint ) );
		GameScene.effect( new Blade( image, at, dir, keys, 0.018f, 0.42f, tint ) );
		GameScene.effect( new Blade( image, at, dir, keys, 0, 1f, tint ) );
	}

	//휘두를 만한 모양의 무기만 (주먹·방패·쇠뇌 등은 칼바람만 그림)
	private static int image( Hero hero ){
		KindOfWeapon w = hero.belongings.attackingWeapon();
		if (!(w instanceof MeleeWeapon) || w instanceof Gloves || w instanceof Gauntlet || w instanceof PistonGauntlet || w instanceof Sai || w instanceof Whip || w instanceof Flail
				|| w instanceof Crossbow || w instanceof RoundShield || w instanceof Greatshield || w instanceof WindFireWheels || w instanceof IronFan || w instanceof ArcaneTome) return -1;
		return w.image();
	}

	private static boolean seen( CharSprite a, CharSprite b ){
		return a != null && b != null && a.parent != null && a.visible;
	}

	// ── 평타. step: 이어 때린 순서, power: 동방의 거합·남부의 연격, hit: 맞았는지(베인 자국)
	public static void attack( Hero hero, CharSprite foe, SwordStyle style, int step, int power, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		switch (style){
			case NORTH: north( hero, foe, step % 3, 1f, hit ); break;
			case SOUTH: south( hero, foe, step, power >= 3 ? 3 : 2, hit ); break;
			case EAST:  east( hero, foe, step, power >= 3 ? 1.2f : 1f, hit ); break;
			case ROYAL: royal( hero, foe, step, 1f, hit, step % 3 == 2 ); break;
		}
	}

	private static float side( float dir ){
		return Math.cos( Math.toRadians( dir ) ) >= -0.01 ? 1f : -1f;
	}

	// ── 북부 제식: 각 잡힌 세 박자
	public static void north( Hero hero, CharSprite foe, int step, float size, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step == 1 ? -1f : 1f);
		int im = image( hero );
		if (step == 2){
			blade( im, a, dir, 0x9CC0E0, k( 0, 0, -7, 1 ), k( 0.10f, 0, 13 * size, 1 ), k( 0.17f, 0, 13 * size, 1 ), k( 0.28f, 0, 9, 0 ) );
			new SheetFX( FxSheet.N_THRUST ).at( a ).turn( dir ).delay( 0.035f ).show();
			if (hit) new SheetFX( FxSheet.N_CUT ).at( b ).turn( dir ).delay( 0.07f ).show();
			return;
		}
		blade( im, a, dir, 0x9CC0E0, k( 0, -105 * s, 0, 1 ), k( 0.10f, 35 * s, 0, 1 ), k( 0.16f, 35 * s, 0, 1 ), k( 0.28f, 38 * s, 0, 0 ) );
		new SheetFX( size > 1.2f ? FxSheet.N_ARCB : FxSheet.N_ARC ).at( a ).turn( dir, s < 0 ).show();
		if (hit) new SheetFX( FxSheet.N_CUT ).at( b ).turn( dir + 55 * s ).delay( 0.055f ).show();
	}

	public static void bash( Hero hero, CharSprite foe ){
		if (seen( hero.sprite, foe )) new SheetFX( FxSheet.N_BASH ).at( foe.center() ).turn( SheetFX.angle( hero.sprite.center(), foe.center() ) ).show();
	}

	// ── 남부 쾌검: 가는 획을 번개처럼 겹쳐 그음
	public static void south( Hero hero, CharSprite foe, int step, int cuts, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 2 == 0 ? 1f : -1f);
		if (cuts >= 3) blade( image( hero ), a, dir, 0xFFC060, k( 0, -75 * s, 0, 1 ), k( 0.05f, 62 * s, 0, 1 ), k( 0.105f, -64 * s, 0, 1 ), k( 0.13f, 0, -4, 1 ), k( 0.175f, 0, 12, 1 ), k( 0.29f, 0, 9, 0 ) );
		else blade( image( hero ), a, dir, 0xFFC060, k( 0, -75 * s, 0, 1 ), k( 0.055f, 62 * s, 0, 1 ), k( 0.065f, 62 * s, 0, 1 ), k( 0.12f, -66 * s, 0, 1 ), k( 0.15f, -66 * s, 0, 1 ), k( 0.25f, -70 * s, 0, 0 ) );
		new SheetFX( FxSheet.S_ARC ).at( a ).turn( dir, s < 0 ).show();
		new SheetFX( FxSheet.S_ARC ).at( a ).turn( dir, s > 0 ).delay( 0.06f ).show();
		if (cuts >= 3) new SheetFX( FxSheet.S_THRUST ).at( a ).turn( dir ).delay( 0.12f ).show();
		if (!hit) return;
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir + 48 * s ).delay( 0.03f ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir - 52 * s ).delay( 0.09f ).show();
	}

	//한 획만: 삼연참·난무의 한 번
	public static void flick( Hero hero, CharSprite foe, int step, boolean wild ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = step % 2 == 0 ? 1f : -1f, tilt = wild ? Random.Float( -35, 35 ) : 0;
		blade( image( hero ), a, dir + tilt, 0xFFC060, k( 0, -80 * s, 0, 1 ), k( 0.06f, 66 * s, 0, 1 ), k( 0.08f, 66 * s, 0, 1 ), k( 0.17f, 72 * s, 0, 0 ) );
		new SheetFX( FxSheet.S_ARC ).at( a ).turn( dir + tilt, s < 0 ).show();
		new SheetFX( FxSheet.S_CUT ).at( b.x + Random.Float( -2, 2 ), b.y + Random.Float( -3, 3 ) ).turn( dir + tilt + 50 * s ).delay( 0.025f ).show();
	}

	//파고들며 찌르기: 질풍 보법
	public static void lunge( Hero hero, CharSprite foe ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b );
		blade( image( hero ), a, dir, 0xFFC060, k( 0, 0, -8, 1 ), k( 0.07f, 0, 14, 1 ), k( 0.13f, 0, 14, 1 ), k( 0.24f, 0, 10, 0 ) );
		new SheetFX( FxSheet.S_THRUST ).at( a ).turn( dir ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir - 40 ).delay( 0.05f ).show();
		new SheetFX( FxSheet.S_CUT ).at( b ).turn( dir + 40 ).delay( 0.09f ).show();
	}

	// ── 동방 발도: 칼집에 넣은 채 → 뽑는 순간은 보이지 않고 한 줄만 → 베인 자리가 늦게 벌어짐 → 납도
	public static void east( Hero hero, CharSprite foe, int step, float size, boolean hit ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 2 == 0 ? 1f : -1f);
		draw( hero, a, dir, s );
		new SheetFX( size > 1.1f ? FxSheet.E_ARCB : FxSheet.E_ARC ).at( a ).turn( dir, s < 0 ).delay( 0.045f ).show();
		if (hit) new SheetFX( size > 1.1f ? FxSheet.E_LINE : FxSheet.E_LINES ).at( b ).turn( dir + 74 * s ).delay( 0.055f ).show();
	}

	private static void draw( Hero hero, PointF a, float dir, float s ){
		float sheath = -158 * s;
		blade( image( hero ), a, dir, 0xB49CF8, k( 0, sheath, -3, 1 ), k( 0.045f, sheath, -4, 1 ), k( 0.046f, 66 * s, 2, 0 ), k( 0.075f, 70 * s, 2, 1 ), k( 0.21f, 72 * s, 2, 1 ), k( 0.31f, sheath, -3, 1 ), k( 0.35f, sheath, -5, 0 ) );
		double r = Math.toRadians( dir + 180 );
		float hx = a.x + (float) Math.cos( r ) * 4, hy = a.y + (float) Math.sin( r ) * 4 + 1;
		new SheetFX( FxSheet.E_DRAW ).at( hx, hy ).show();
		new SheetFX( FxSheet.E_DRAW ).at( hx, hy ).delay( 0.31f ).show();
	}

	//일섬: 지나온 길에 남는 한 줄. 적마다의 자국은 칼을 꽂은 뒤에 벌어짐
	public static void dash( Hero hero, PointF from, PointF to ){
		float d = PointF.distance( from, to );
		if (d < 1f || hero.sprite == null || !hero.sprite.visible) return;
		float dir = SheetFX.angle( from, to );
		new SheetFX( FxSheet.E_LINE ).at( (from.x + to.x) / 2, (from.y + to.y) / 2 ).turn( dir ).show();
		draw( hero, to, dir, side( dir ) );
	}

	public static void opened( CharSprite foe, float turn, float delay ){
		if (foe != null && foe.parent != null) new SheetFX( FxSheet.E_LINES ).at( foe.center() ).turn( turn ).delay( delay ).show();
	}

	//허공 가르기: 허공째 갈라져 어둠이 벌어짐
	public static void voidCut( Hero hero, CharSprite foe ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir );
		draw( hero, a, dir, s );
		new SheetFX( FxSheet.E_ARCB ).at( a ).turn( dir, s < 0 ).delay( 0.045f ).show();
		new SheetFX( FxSheet.E_VOID ).at( b ).turn( dir + 62 * s ).delay( 0.08f ).show();
	}

	// ── 왕실 근위: 검을 높이 들어 예를 갖춘 뒤 무겁게 내려침
	public static void royal( Hero hero, CharSprite foe, int step, float size, boolean hit, boolean crest ){
		if (!seen( hero.sprite, foe )) return;
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b ), s = side( dir ) * (step % 3 == 1 ? -1f : 1f);
		blade( image( hero ), a, dir, 0xFFD860, k( 0, -30 * s, 0, 1 ), k( 0.07f, -116 * s, -2, 1 ), k( 0.10f, -118 * s, -2, 1 ), k( 0.18f, 44 * s, 2, 1 ), k( 0.28f, 46 * s, 2, 1 ), k( 0.42f, 48 * s, 2, 0 ) );
		new SheetFX( size > 1.1f ? FxSheet.R_ARCB : FxSheet.R_ARC ).at( a ).turn( dir, s < 0 ).delay( 0.10f ).show();
		if (!hit) return;
		new SheetFX( FxSheet.R_CUT ).at( b ).turn( dir + 58 * s ).delay( 0.145f ).show();
		if (crest) new SheetFX( FxSheet.R_HIT ).at( b ).delay( 0.17f ).show();
	}

	//튕겨 낸 뒤의 되받아치기
	public static void riposte( Hero hero, CharSprite foe, SwordStyle style ){
		if (!seen( hero.sprite, foe )) return;
		if (style != SwordStyle.ROYAL){
			flick( hero, foe, Random.Int( 2 ), false );
			return;
		}
		PointF a = hero.sprite.center(), b = foe.center();
		float dir = SheetFX.angle( a, b );
		blade( image( hero ), a, dir, 0xFFD860, k( 0, 0, -6, 1 ), k( 0.08f, 0, 12, 1 ), k( 0.16f, 0, 12, 1 ), k( 0.27f, 0, 8, 0 ) );
		new SheetFX( FxSheet.R_HIT ).at( b ).delay( 0.05f ).show();
	}

	//몸을 감싸는 문장 (수호의 맹세·철벽)
	public static void oath( CharSprite s ){
		if (s != null && s.parent != null) new SheetFX( FxSheet.R_OATH ).on( s, 0, 0 ).show();
	}

	public static void wall( CharSprite s ){
		if (s != null && s.parent != null) new SheetFX( FxSheet.R_WALL ).on( s, 0, 0 ).show();
	}

	private static float[] k( float time, float turn, float forward, float alpha ){ return new float[]{ time, turn, forward, alpha }; }
}
