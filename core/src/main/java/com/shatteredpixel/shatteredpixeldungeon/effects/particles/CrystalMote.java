/*
 * Shattered Pixel Dungeon 모드: 어나더 마스터 장비의 결정 조각
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects.particles;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Random;

//반투명하고 맑은 결정 조각이 장비 둘레에서 천천히 떠올랐다 스러짐
// - 자수정(보라): 엔드리스 카지노·고대 기술 공방 장비
// - 붉은 결정: 적뢰의 성 장비
// 가끔 흰 반짝임이 섞임. 덧셈 섞기가 아니라 그대로 반투명하게 그려 '맑은' 느낌
public class CrystalMote extends Image {

	public static final int AMETHYST = 0;
	public static final int RED = 1;

	public static final Emitter.Factory AMETHYST_FACTORY = factory( AMETHYST );
	public static final Emitter.Factory RED_FACTORY = factory( RED );

	private static Emitter.Factory factory( final int kind ){
		return new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				((CrystalMote) emitter.recycle( CrystalMote.class )).reset( x, y, kind );
			}
		};
	}

	private float lifespan, left;
	private float vx, vy;
	private boolean sparkle;

	public CrystalMote() {
		super( Assets.Effects.CRYSTAL_MOTES );
	}

	public void reset( float x, float y, int kind ){
		revive();
		sparkle = Random.Int( 4 ) == 0;
		if (sparkle) frame( 8, 0, 3, 3 );
		else frame( kind == RED ? 4 : 0, 0, 3, 5 );
		origin.set( width / 2f, height / 2f );
		this.x = x - width / 2f;
		this.y = y - height / 2f;
		vx = Random.Float( -1.5f, 1.5f );
		vy = Random.Float( -5f, -2f );
		lifespan = left = Random.Float( 0.9f, 1.6f );
		angle = sparkle ? 0 : Random.Float( -20, 20 );
		scale.set( sparkle ? 1f : Random.Float( 0.6f, 1f ) );
		am = 0;
	}

	@Override
	public void update() {
		super.update();
		if ((left -= Game.elapsed) <= 0){
			kill();
			return;
		}
		x += vx * Game.elapsed;
		y += vy * Game.elapsed;
		float p = left / lifespan;      //1 → 0
		//떠오르며 천천히 나타났다가 스러짐 (최대 70% 불투명)
		am = (p > 0.75f ? (1 - p) * 4f : p / 0.75f) * (sparkle ? 0.9f : 0.7f);
	}
}
