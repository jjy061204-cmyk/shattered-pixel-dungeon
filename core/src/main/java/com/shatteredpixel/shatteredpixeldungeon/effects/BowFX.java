/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 사냥꾼의 전직 활 셋의 이펙트 (12-28): 활마다 화살이 나는 길과 맞는 모습이 다름
 *  저격의 활 — 한 줄로 곧게 뻗는 탄도와 그 위에서 벌어지는 공기의 고리, 몸을 꿰뚫고 나가는 은빛 창과 조여드는 조준 눈금 (치명타는 금빛 별빛)
 *  생명의 활 — 화살을 따라 두 가닥 덩굴이 꼬이며 자라 잎과 꽃을 피우고, 맞은 몸으로 감겨 들어 상처에서 꽃이 핌
 *  표적의 활 — 붉은 댕기를 끌며 휘어 날아가는 화살과 점선, 그동안 조여드는 과녁, 맞으면 과녁이 맞물리고 화살이 꽂혀 떪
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

	//휘어 나는 길의 가운데가 곧은 길에서 벗어나는 만큼. 표적의 활만 (늘 화면 위쪽으로, 곧게 위아래로 쏘면 오른쪽으로)
	public static PointF bend( SpiritBow.Form form, float dx, float dy ){
		float d = (float) Math.sqrt( dx * dx + dy * dy );
		if (form != SpiritBow.Form.THROWER || d < 1f) return null;
		float h = Math.min( 11f, d * 0.15f ), nx = -dy / d, ny = dx / d;
		if (ny > 0.05f || (Math.abs( ny ) <= 0.05f && nx < 0)) h = -h;
		return new PointF( nx * h, ny * h );
	}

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
	public static void loose( SpiritBow.Form form, PointF from, PointF to ){
		float dx = to.x - from.x, dy = to.y - from.y, d = (float) Math.sqrt( dx * dx + dy * dy );
		if (d < 1f) return;
		PointF b = bend( form, dx, dy );
		float sx = dx + (b == null ? 0 : b.x * 4), sy = dy + (b == null ? 0 : b.y * 4);      //떠나는 쪽
		new ArcaneBowFX( Assets.Effects.BOW_SHOT, (form.ordinal() - SpiritBow.Form.SNIPER.ordinal()) * ArcaneBowFX.ROWS + ArcaneBowFX.rowOf( sx, sy ),
				32, 5, 0.04f, new PointF( from.x + dx / d * NOCK, from.y + dy / d * NOCK ), sx, sy ).plain();
		if (d > NOCK + 4) GameScene.effect( new BowFX( form, new PointF( from.x, from.y ), new PointF( to.x, to.y ), d ) );
		if (form == SpiritBow.Form.THROWER) new ArcaneBowFX( Assets.Effects.BOW_THROWER_AIM, 0, 56, 7, Math.max( 0.1f, d / speed( form ) ) / 7f, to, 1, 1 ).plain();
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
				PointF b = bend( form, dx, dy );
				if (b != null){
					dx -= b.x * 4;
					dy -= b.y * 4;
				}
				new ArcaneBowFX( Assets.Effects.BOW_THROWER, 56, 11, 0.046f, at, dx, dy ).plain();
				break;
		}
	}

	// ── 화살이 지나간 길: 한 칸짜리 도트를 하나씩 찍음 (돌리거나 늘이지 않으므로 어느 쪽으로 쏘아도 굵기가 같음)

	private final SpiritBow.Form form;
	private final PointF from, to, bend;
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

	private static final float WAVE = 26f, AMP = 3.4f;           //덩굴이 한 번 꼬이는 길이와 폭
	private static final float VINE_STAY = 0.16f, VINE_PULL = 0.3f;

	private BowFX( SpiritBow.Form form, PointF from, PointF to, float len ){
		super( TextureCache.createSolid( 0xFFFFFFFF ) );
		this.form = form;
		this.from = from;
		this.to = to;
		this.len = len;
		ux = (to.x - from.x) / len;
		uy = (to.y - from.y) / len;
		speed = speed( form );
		bend = bend( form, to.x - from.x, to.y - from.y );

		int cap = (int) (len * 3) + 8;
		if (form == SpiritBow.Form.WARDEN){
			paths = new Path[]{ new Path( cap ), new Path( cap ) };
			for (int v = 0; v < 2; v++){
				for (float s = NOCK; s <= len - 5; s += 0.4f){
					float o = sway( s, v );
					paths[v].add( from.x + ux * s - uy * o, from.y + uy * s + ux * o, s );
				}
			}
			sprout();
			end = len / speed + VINE_STAY + VINE_PULL + 0.2f;
		} else {
			paths = new Path[]{ new Path( cap ) };
			//곧은 줄은 긴 쪽 축을 한 칸씩 밟아 계단이 고름
			int steps = form == SpiritBow.Form.SNIPER ? Math.max( 1, Math.round( Math.max( Math.abs( to.x - from.x ), Math.abs( to.y - from.y ) ) ) ) : Math.round( len * 2.4f );
			for (int i = 0; i <= steps; i++){
				float p = i / (float) steps;
				if (p * len < NOCK) continue;
				float k = bend == null ? 0 : 4 * p * (1 - p);
				paths[0].add( from.x + (to.x - from.x) * p + (bend == null ? 0 : bend.x * k), from.y + (to.y - from.y) * p + (bend == null ? 0 : bend.y * k), p * len );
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

	//덩굴이 곧은 길에서 벗어난 만큼 (두 가닥이 서로 반대로, 활 앞과 적 앞에서는 가늘게 모임)
	private float sway( float s, int v ){
		float amp = AMP * Math.min( 1, Math.min( (s - NOCK) / 10f + 0.15f, (len - s) / 10f ) );
		return (float) Math.sin( (s - NOCK) * 2 * Math.PI / WAVE ) * amp * (v == 0 ? 1 : -1);
	}

	//덩굴의 마루마다 잎, 두 가닥이 엇갈리는 자리에 띄엄띄엄 꽃
	private void sprout(){
		int i = 0;
		for (float s = NOCK + WAVE / 4; s < len - 9; s += WAVE / 2, i++){
			for (int v = 0; v < 2; v++){
				if (len > 70 && (i + v) % 2 == 0) continue;                    //먼 길에서는 한쪽씩 번갈아
				float o = sway( s, v ), side = o > 0 ? 1 : -1;
				float dx = -uy * side + ux * 0.4f, dy = ux * side + uy * 0.4f;
				int k = (dx < 0 ? 1 : 0) + (dy > 0 ? 2 : 0);
				GameScene.effect( new Bit( k * 3, 0, 3, 0, from.x + ux * s - uy * o - ((k & 1) != 0 ? 4 : 3), from.y + uy * s + ux * o - ((k & 2) != 0 ? 3 : 4),
						s / speed + 0.03f, pullTime( s ), 0.05f ) );
			}
			float c = s + WAVE / 4;
			if (i % 2 == 0 && c < len - 12){
				GameScene.effect( new Bit( 0, 1 + (i / 2) % 3, 3, 1, from.x + ux * c - 4, from.y + uy * c - 4, c / speed + 0.06f, pullTime( c ) + 0.05f, 0.06f ) );
			}
		}
	}

	//덩굴이 스러지는 때: 활 쪽부터 차례로, 맞은 몸으로 빨려 들듯이
	private float pullTime( float s ){
		return len / speed + VINE_STAY + s / len * VINE_PULL;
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

	//생명: 앞으로 나온 마디는 밝게, 뒤로 돌아간 마디는 어둡게 (뒤쪽부터 그림)
	private void drawVines( float head ){
		for (int layer = 0; layer < 2; layer++){
			for (int v = 0; v < 2; v++){
				Path p = paths[v];
				for (int i = 0; i < p.n && p.s[i] < head - 2; i++){
					float turn = (float) Math.cos( (p.s[i] - NOCK) * 2 * Math.PI / WAVE ) * (v == 0 ? 1 : -1);
					if ((turn > 0) != (layer == 1)) continue;
					float gone = (time - pullTime( p.s[i] )) / 0.16f;
					if (gone >= 1 || (gone > 0 && grain( i / 2 + v * 97 ) < gone)) continue;
					int c = head - p.s[i] < 7 ? 0xC8F49C : gone > 0 ? 0x7C9C44 : turn > 0.55f ? 0x88D460 : turn > 0 ? 0x5CB04C : turn > -0.6f ? 0x3C8C3C : 0x2A6A34;
					dot( p.x[i], p.y[i], c, 0.92f );
				}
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
			float t = (time - dies) / 0.2f;
			if (t >= 1){
				killAndErase();
				return;
			}
			set( wither > 0 ? grow : Math.max( 0, grow - 1 - (int) (t * grow) ) );
			y += Game.elapsed * 14f;
			alpha( 1 - t * t );
		}
	}
}
