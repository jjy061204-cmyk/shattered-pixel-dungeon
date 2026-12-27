/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 사냥꾼의 전직 활 셋의 이펙트 (12-28): 활마다 화살이 나는 길과 맞는 모습이 다름
 *  저격의 활 — 한 줄로 곧게 뻗는 탄도와 그 위에서 벌어지는 공기의 고리, 몸을 꿰뚫고 나가는 은빛 창과 조여드는 조준 눈금 (치명타는 금빛 별빛)
 *  생명의 활 — 화살이 짧은 덩굴 꼬리를 끌고, 지나간 자리에 저마다 다른 새순이 띄엄띄엄 돋았다가 잎을 떨구며 시듦. 맞은 상처에서는 꽃이 핌
 *  표적의 활 — 붉은 댕기를 끌며 쏠 때마다 다르게 휘어 날아가는 화살과 점선, 그동안 조여드는 과녁, 맞으면 과녁이 맞물리고 화살이 꽂혀 떪
 *  그림은 원작 도트와 같은 굵기 1배이고 방향마다 따로 찍혀 있음 (effects/bow, tools/art-src/thrower/bow_fx.py)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.gltextures.TextureCache;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class BowFX extends Image {

	private static final float NOCK = 8f;        //활 앞, 길이 시작하는 자리

	public static boolean has( SpiritBow.Form form ){
		return form == SpiritBow.Form.SNIPER || form == SpiritBow.Form.WARDEN || form == SpiritBow.Form.THROWER;
	}

	//화살 빠르기 (한 칸은 16): 저격은 아주 빠르고, 나머지는 원래 활과 비슷함
	public static float speed( SpiritBow.Form form ){
		switch (form){
			case SNIPER:  return 620f;
			case THROWER: return 330f;
			default:      return 350f;
		}
	}

	//표적의 활: 쏠 때마다 다르게 휘는 길 (12-28, 사용자 요청). 활처럼 한쪽으로 휘거나 한 번 더 꺾이는 S자, 곧은 길에서 한 칸(16) 안으로만 벗어남
	public static class Curve {
		private final float a, b, nx, ny;
		private Curve( float dx, float dy, float d ){
			nx = -dy / d;
			ny = dx / d;
			float room = Math.min( 14f, d * 0.24f ), side = Random.Int( 2 ) == 0 ? 1 : -1, twist = Random.Float( -0.55f, 0.55f );
			a = side * room * (1 - Math.abs( twist )) * Random.Float( 0.55f, 1f );
			b = room * twist;
		}
		//p(0~1)에서 곧은 길과 벌어진 자리
		private float off( float p ){
			return a * (float) Math.sin( Math.PI * p ) + b * (float) Math.sin( 2 * Math.PI * p );
		}
		public float x( float p ){ return nx * off( p ); }
		public float y( float p ){ return ny * off( p ); }
		//p에서 나아가는 쪽 (곧은 길 dx, dy에 더할 몫)
		private float lean( float p ){
			return (float) (Math.PI * (a * Math.cos( Math.PI * p ) + 2 * b * Math.cos( 2 * Math.PI * p )));
		}
		public float leanX( float p ){ return nx * lean( p ); }
		public float leanY( float p ){ return ny * lean( p ); }
	}

	private static Curve last = null;        //마지막으로 쏜 화살의 길 (화살과 명중이 함께 따름)

	//지금 활의 그림을 미리 읽음 (처음 쏠 때 멈칫하지 않게)
	public static void preload( final SpiritBow.Form form ){
		if (!has( form )) return;
		Thread t = new Thread( "활 그림 미리 읽기" ){
			@Override
			public void run(){
				try {
					TextureCache.preload( Assets.Effects.BOW_SHOT );
					switch (form){
						case SNIPER:
							TextureCache.preload( Assets.Effects.BOW_SNIPER );
							TextureCache.preload( Assets.Effects.BOW_SNIPER_CRIT );
							TextureCache.preload( Assets.Effects.BOW_SNIPER_RING );
							break;
						case WARDEN:
							TextureCache.preload( Assets.Effects.BOW_WARDEN );
							TextureCache.preload( Assets.Effects.BOW_BITS );
							break;
						default:
							TextureCache.preload( Assets.Effects.BOW_THROWER );
							TextureCache.preload( Assets.Effects.BOW_THROWER_AIM );
					}
				} catch (Throwable e){
					//미리 읽지 못하면 쓸 때 읽음
				}
			}
		};
		t.setDaemon( true );
		t.setPriority( Thread.MIN_PRIORITY );
		t.start();
	}

	//화살을 쏘는 순간: 활 앞의 섬광과 화살을 따라 그려지는 길 (from·to는 두 몸의 한가운데)
	// 돌려주는 것은 화살이 따라갈 휜 길 (곧게 나는 활은 null)
	public static Curve loose( SpiritBow.Form form, PointF from, PointF to ){
		float dx = to.x - from.x, dy = to.y - from.y, d = (float) Math.sqrt( dx * dx + dy * dy );
		last = form == SpiritBow.Form.THROWER && d >= 1f ? new Curve( dx, dy, d ) : null;
		if (d < 1f) return null;
		float sx = dx + (last == null ? 0 : last.leanX( 0 )), sy = dy + (last == null ? 0 : last.leanY( 0 ));      //떠나는 쪽
		new ArcaneBowFX( Assets.Effects.BOW_SHOT, (form.ordinal() - SpiritBow.Form.SNIPER.ordinal()) * ArcaneBowFX.ROWS + ArcaneBowFX.rowOf( sx, sy ),
				32, 5, 0.04f, new PointF( from.x + dx / d * NOCK, from.y + dy / d * NOCK ), sx, sy ).plain();
		if (d > NOCK + 4) GameScene.effect( new BowFX( form, new PointF( from.x, from.y ), new PointF( to.x, to.y ), d ) );
		if (form == SpiritBow.Form.THROWER) new ArcaneBowFX( Assets.Effects.BOW_THROWER_AIM, 0, 56, 7, Math.max( 0.1f, d / speed( form ) ) / 7f, to, 1, 1 ).plain();
		return last;
	}

	//맞는 순간
	public static void hit( SpiritBow.Form form, PointF from, CharSprite target, boolean crit ){
		PointF at = target.center();
		float dx = at.x - from.x, dy = at.y - from.y;
		switch (form){
			case SNIPER:
				if (crit) new ArcaneBowFX( Assets.Effects.BOW_SNIPER_CRIT, 72, 10, 0.045f, at, dx, dy ).plain();
				else      new ArcaneBowFX( Assets.Effects.BOW_SNIPER, 56, 9, 0.036f, at, dx, dy ).plain();
				break;
			case WARDEN:
				new ArcaneBowFX( Assets.Effects.BOW_WARDEN, 56, 13, 0.046f, at, dx, dy ).plain();
				break;
			case THROWER:
				//휘어 들어온 쪽으로 화살이 꽂힘
				if (last != null){
					dx += last.leanX( 1 );
					dy += last.leanY( 1 );
				}
				new ArcaneBowFX( Assets.Effects.BOW_THROWER, 56, 11, 0.046f, at, dx, dy ).plain();
				break;
		}
	}

	// ── 화살이 지나간 길: 한 칸짜리 도트를 하나씩 찍음 (돌리거나 늘이지 않으므로 어느 쪽으로 쏘아도 굵기가 같음)

	private final SpiritBow.Form form;
	private final PointF from, to;
	private final float len, ux, uy, speed, end;
	private float time = 0;
	private final Path[] paths;

	//길 위의 도트들 (같은 칸은 한 번만)
	private static class Path {
		int n = 0;
		int[] x, y;
		float[] s;               //떠난 자리에서 잰 거리
		Path( int cap ){
			x = new int[cap];
			y = new int[cap];
			s = new float[cap];
		}
		void add( float px, float py, float at ){
			int cx = (int) Math.floor( px ), cy = (int) Math.floor( py );
			if (n > 0 && x[n - 1] == cx && y[n - 1] == cy) return;
			if (n >= x.length) return;
			x[n] = cx;
			y[n] = cy;
			s[n++] = at;
		}
	}

	private static final float TAIL = 26f;           //생명의 활: 화살이 끄는 덩굴 꼬리의 길이
	private float sway1, sway2;
	private ArrayList<Sprig> sprigs;

	private BowFX( SpiritBow.Form form, PointF from, PointF to, float len ){
		super( TextureCache.createSolid( 0xFFFFFFFF ) );
		this.form = form;
		this.from = from;
		this.to = to;
		this.len = len;
		ux = (to.x - from.x) / len;
		uy = (to.y - from.y) / len;
		speed = speed( form );

		int cap = (int) (len * 3) + 8;
		if (form == SpiritBow.Form.WARDEN){
			sway1 = Random.Float( 6.28f );
			sway2 = Random.Float( 6.28f );
			paths = new Path[]{ new Path( cap ) };
			for (float s = NOCK; s <= len - 5; s += 0.4f){
				float o = wander( s );
				paths[0].add( from.x + ux * s - uy * o, from.y + uy * s + ux * o, s );
			}
			sprigs = sprout();
			end = Math.max( grow, (len + TAIL) / speed + 0.36f );
		} else {
			paths = new Path[]{ new Path( cap ) };
			//곧은 줄은 긴 쪽 축을 한 칸씩 밟아 계단이 고름
			int steps = form == SpiritBow.Form.SNIPER ? Math.max( 1, Math.round( Math.max( Math.abs( to.x - from.x ), Math.abs( to.y - from.y ) ) ) ) : Math.round( len * 2.4f );
			for (int i = 0; i <= steps; i++){
				float p = i / (float) steps;
				if (p * len < NOCK) continue;
				paths[0].add( from.x + (to.x - from.x) * p + (last == null ? 0 : last.x( p )), from.y + (to.y - from.y) * p + (last == null ? 0 : last.y( p )), p * len );
			}
			end = len / speed + 0.4f;
			//탄도 위에서 화살이 지나는 순간 벌어지는 공기의 고리
			if (form == SpiritBow.Form.SNIPER){
				for (float s = 22; s < len - 12; s += 30){
					new ArcaneBowFX( Assets.Effects.BOW_SNIPER_RING, 24, 5, 0.05f, new PointF( from.x + ux * s, from.y + uy * s ), ux, uy ).plain().delay( s / speed );
				}
			}
		}
	}

	//지나간 자리에 돋는 새순 하나: 비스듬히 자라 나와 끝이 말리는 짧은 줄기 (12-28 2판, 사용자 요청: 덩굴이 활에서 적까지 쭉 이어지지 않게)
	private static class Sprig {
		final int[] x = new int[36], y = new int[36];
		int n = 0;
		float born, dies;
	}

	private float grow = 0;             //마지막 새순이 다 스러지는 때

	//새순을 고르지 않은 간격으로, 길이·휘는 쪽·말리는 정도도 저마다 다르게
	private ArrayList<Sprig> sprout(){
		ArrayList<Sprig> out = new ArrayList<>();
		int side = Random.Int( 2 ) == 0 ? 1 : -1, flower = Random.Int( 3 );
		float s = NOCK + Random.Float( 3f, 12f );
		while (s < len - 8){
			Sprig g = new Sprig();
			float off = wander( s ), px = from.x + ux * s - uy * off, py = from.y + uy * s + ux * off;
			float a = (float) Math.atan2( uy, ux ) + side * Random.Float( 0.45f, 1.2f ), len = Random.Float( 6f, 11.5f );
			float curl = (Random.Int( 3 ) == 0 ? 1 : -1) * side * Random.Float( 0.1f, 0.27f );
			for (float t = 0; t < len && g.n < g.x.length; t += 0.5f){
				int cx = (int) Math.floor( px ), cy = (int) Math.floor( py );
				if (g.n == 0 || g.x[g.n - 1] != cx || g.y[g.n - 1] != cy){
					g.x[g.n] = cx;
					g.y[g.n++] = cy;
				}
				a += curl * 0.5f * (0.5f + t / len);           //끝으로 갈수록 더 말림
				px += Math.cos( a ) * 0.5f;
				py += Math.sin( a ) * 0.5f;
			}
			g.born = s / speed + Random.Float( 0.01f, 0.05f );
			g.dies = g.born + 0.26f + Random.Float( 0.2f );
			grow = Math.max( grow, g.dies + 0.3f );
			out.add( g );
			//끝에는 잎이나 꽃, 긴 줄기는 가운데에도 잎 하나
			int tip = g.n - 1, mid = g.n / 2;
			if (flower-- == 0){
				GameScene.effect( new Bit( 0, 1 + Random.Int( 3 ), 3, 1, g.x[tip] - 4, g.y[tip] - 4, g.born + 0.08f, g.dies + 0.1f, 0.06f ) );
				flower = Random.IntRange( 1, 3 );
			} else {
				leaf( g, tip, (float) Math.cos( a ), (float) Math.sin( a ), g.born + 0.08f );
			}
			if (g.n > 8) leaf( g, mid, -(float) Math.sin( a ) * side, (float) Math.cos( a ) * side, g.born + 0.05f );
			if (Random.Int( 4 ) != 0) side = -side;
			s += Random.Float( 11f, 24f );
		}
		return out;
	}

	private void leaf( Sprig g, int at, float dx, float dy, float born ){
		int k = (dx < 0 ? 1 : 0) + (dy > 0 ? 2 : 0);
		GameScene.effect( new Bit( k * 3, 0, Random.IntRange( 2, 3 ), 0, g.x[at] - ((k & 1) != 0 ? 4 : 3), g.y[at] - ((k & 2) != 0 ? 3 : 4), born, g.dies + Random.Float( 0.1f ), 0.05f ) );
	}

	//화살이 끄는 덩굴 꼬리가 곧은 길에서 벗어난 만큼 (폭이 고르지 않은 물결, 쏠 때마다 다름)
	private float wander( float s ){
		return (float) (Math.sin( s * 0.21f + sway1 ) * 1.5f + Math.sin( s * 0.115f + sway2 ) * 1.7f) * Math.min( 1, Math.min( (s - NOCK) / 8f + 0.2f, (len - s) / 8f ) );
	}

	@Override
	public void update(){
		super.update();
		time += Game.elapsed;
		if (time >= end) killAndErase();
	}

	//도트마다 자리를 옮겨 그리므로 화면 밖인지 따지지 않음
	@Override
	public boolean isVisible(){
		return visible;
	}

	private void dot( int px, int py, int color, float a ){
		x = px;
		y = py;
		hardlight( color );
		am = a;
		super.draw();
	}

	//칸마다 다르지만 늘 같은 값 (0~1): 줄이 부스러지며 사라질 때
	private static float grain( int i ){
		int h = i * 0x9E3779B1;
		h ^= h >>> 15;
		h *= 0x85EBCA6B;
		return ((h >>> 9) & 0x3FF) / 1023f;
	}

	@Override
	public void draw(){
		float head = time * speed;
		switch (form){
			case SNIPER:  drawLine( head );   break;
			case WARDEN:  drawVines( head );  break;
			case THROWER: drawRibbon( head ); break;
		}
	}

	//저격: 화살 바로 뒤는 굵고 희게, 멀어질수록 가늘고 푸르스름하게, 끝내 토막토막 끊어지며 사라지는 한 줄
	private void drawLine( float head ){
		Path p = paths[0];
		boolean flat = Math.abs( ux ) >= Math.abs( uy );
		for (int i = 0; i < p.n && p.s[i] < head; i++){
			float k = 1 - (time - p.s[i] / speed) / 0.3f;
			if (k <= 0 || (k < 0.55f && grain( i / 3 ) > k / 0.55f)) continue;
			dot( p.x[i], p.y[i], k > 0.72f ? 0xFFFFFF : k > 0.4f ? 0xD8EAFA : 0xA8C8E6, Math.min( 1f, 0.25f + k * 0.8f ) );
			if (k > 0.86f){
				float a = (k - 0.86f) * 4.5f;
				dot( p.x[i] + (flat ? 0 : 1), p.y[i] + (flat ? 1 : 0), 0xB6D2EA, a );
				dot( p.x[i] - (flat ? 0 : 1), p.y[i] - (flat ? 1 : 0), 0xB6D2EA, a );
			}
		}
	}

	//생명: 화살은 짧은 덩굴 꼬리만 끌고, 꼬리 끝은 부스러지며 꽃가루로 흩어짐. 지나간 자리에는 새순이 띄엄띄엄 돋아남
	private void drawVines( float head ){
		Path p = paths[0];
		for (int i = 0; i < p.n && p.s[i] < head - 2; i++){
			float back = head - p.s[i], g = grain( i );
			if (back < TAIL){
				if (g < (back - TAIL * 0.45f) / (TAIL * 0.55f)) continue;
				dot( p.x[i], p.y[i], back < 7 ? 0xC8F49C : back < 13 ? 0x70C858 : back < 20 ? 0x3C8C3C : 0x2A6A34, 0.92f );
			} else if (g > 0.86f){
				//꽃가루: 천천히 가라앉는 점 하나
				float t = (back - TAIL) / speed / 0.34f;
				if (t >= 1) continue;
				dot( p.x[i] + (int) (grain( i + 500 ) * 5) - 2, p.y[i] + (int) (grain( i + 900 ) * 5) - 2 + (int) (t * 4), g > 0.95f ? 0xFFE48C : 0xB8E890, 0.85f * (1 - t * t) );
			}
		}
		for (int k = 0; k < sprigs.size(); k++){
			Sprig g = sprigs.get( k );
			if (time < g.born) continue;
			int up = Math.min( g.n, 1 + (int) ((time - g.born) / 0.12f * g.n) );
			float gone = (time - g.dies) / 0.22f;
			if (gone >= 1) continue;
			for (int i = 0; i < up; i++){
				if (gone > 0 && grain( i + k * 61 ) < gone) continue;
				boolean young = up < g.n && up - i < 3;
				dot( g.x[i], g.y[i] + (gone > 0 ? (int) (gone * 3) : 0), young ? 0xC8F49C : gone > 0 ? 0x7C9C44 : i < g.n * 0.35f ? 0x2A6A34 : i < g.n * 0.7f ? 0x3C8C3C : 0x5CB04C, 0.92f );
			}
		}
	}

	//표적: 붉고 흰 토막이 번갈아 놓인 점선이 활처럼 휘고, 화살 끝에는 붉은 댕기가 펄럭임
	private void drawRibbon( float head ){
		Path p = paths[0];
		boolean flying = head < len;
		for (int i = 0; i < p.n && p.s[i] < head; i++){
			float s = p.s[i], back = head - s;
			if (flying && back < 17){
				if (back < 4) continue;
				float t = (back - 4) / 13f, o = (float) Math.sin( back * 0.62f - time * 46f ) * t * 2.4f, nx = -uy, ny = ux;
				int bx = (int) Math.floor( p.x[i] + 0.5f + nx * o ), by = (int) Math.floor( p.y[i] + 0.5f + ny * o );
				dot( bx, by, back > 14 ? 0xFFF4EC : o > 0 ? 0xEC5444 : 0xD03C34, 0.95f );
				if (t < 0.75f) dot( bx + (Math.abs( ny ) >= Math.abs( nx ) ? 0 : 1), by + (Math.abs( ny ) >= Math.abs( nx ) ? 1 : 0), 0xA82828, 0.9f );
				continue;
			}
			int cut = (int) (s / 3.5f);
			if (cut % 2 == 1) continue;
			float k = 1 - (time - s / speed) / 0.4f;
			if (k <= 0) continue;
			dot( p.x[i], p.y[i], cut % 4 == 0 ? 0xF04C40 : 0xFFF4EC, Math.min( 0.9f, k * 1.5f ) );
		}
	}

	// ── 덩굴에 돋는 잎과 꽃 (8x8)

	private static class Bit extends Image {

		private final int col, row, grow, wither;
		private final float born, dies, pace;
		private float time = 0;
		private int now = -1;

		Bit( int col, int row, int grow, int wither, float x, float y, float born, float dies, float pace ){
			super( Assets.Effects.BOW_BITS );
			this.col = col;
			this.row = row;
			this.grow = grow;
			this.wither = wither;
			this.born = born;
			this.dies = dies;
			this.pace = pace;
			this.x = (float) Math.floor( x + 0.5f );
			this.y = (float) Math.floor( y + 0.5f );
			visible = false;
			set( 0 );
		}

		private void set( int f ){
			if (f == now) return;
			now = f;
			frame( (col + f) * 8, row * 8, 8, 8 );
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			if (time < born) return;
			visible = true;
			if (time < dies){
				set( Math.min( grow - 1, (int) ((time - born) / pace) ) );
				return;
			}
			//꽃은 한 장 더 시들고, 잎은 도로 작아지며 떨어짐
			float t = (time - dies) / 0.32f;
			if (t >= 1){
				killAndErase();
				return;
			}
			set( wither > 0 ? grow : Math.max( 0, grow - 1 - (int) (t * grow) ) );
			y += Game.elapsed * 14f;
			x += Game.elapsed * 11f * (float) Math.sin( time * 13f + born * 40f );
			alpha( 1 - t * t );
		}
	}
}
