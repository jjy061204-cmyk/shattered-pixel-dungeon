/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 붉은 고룡의 불티: 흰빛 → 금 → 주황 → 진홍 → 검붉게 식어 가는 큰 불똥 (원작 불꽃 입자보다 크고 뜨거움)
 *  스스로 빛 섞기로 그려서, 보통 섞기 이미터(불길 혀와 함께 쓰는)에 넣어도 빛남
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.effects.particles;

import com.watabou.glwrap.Blending;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.ColorMath;
import com.watabou.utils.Random;

public class DragonFlameParticle extends PixelParticle.Shrinking {

	private static final int[] RAMP = { 0xFFF6D0, 0xFFD45C, 0xFF9C30, 0xF0581C, 0xB4240E, 0x4A1008 };

	//솟는 불티 (칸 위에서 피어오름)
	public static final Emitter.Factory FACTORY = new Emitter.Factory() {
		@Override
		public void emit( Emitter emitter, int index, float x, float y ) {
			((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).reset( x, y );
		}
		@Override
		public boolean lightMode() {
			return true;
		}
	};

	//튀는 불똥 (작고 빠름)
	public static final Emitter.Factory SPARK = new Emitter.Factory() {
		@Override
		public void emit( Emitter emitter, int index, float x, float y ) {
			((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetSpark( x, y );
		}
		@Override
		public boolean lightMode() {
			return true;
		}
	};

	private float heat0 = 0f;

	public DragonFlameParticle() {
		super();
		lifespan = 0.6f;
	}

	public void reset( float x, float y ) {
		revive();
		this.x = x;
		this.y = y;
		left = lifespan = Random.Float( 0.45f, 0.75f );
		size = Random.Float( 4f, 6.5f );
		speed.set( Random.Float( -8, 8 ), Random.Float( -20, -34 ) );
		acc.set( 0, -70 );
		heat0 = Random.Float( 0f, 0.15f );
		color( RAMP[0] );
	}

	public void resetSpark( float x, float y ) {
		revive();
		this.x = x;
		this.y = y;
		left = lifespan = Random.Float( 0.35f, 0.6f );
		size = Random.Float( 1.5f, 2.5f );
		speed.polar( Random.Float( -2.6f, -0.55f ), Random.Float( 30, 70 ) );
		acc.set( 0, 40 );
		heat0 = 0.1f;
		color( RAMP[1] );
	}

	//입에서 뿜어져 날아가는 불길 (브레스·불꽃 혀)
	public void resetJet( float x, float y, float vx, float vy, float life ) {
		revive();
		this.x = x;
		this.y = y;
		left = lifespan = life;
		size = Random.Float( 5.5f, 8f );
		speed.set( vx, vy );
		acc.set( -vx * 0.6f, -vy * 0.6f - 30 );
		heat0 = 0f;
		color( RAMP[0] );
	}

	@Override
	public void update() {
		super.update();
		float p = 1f - left / lifespan;
		color( ColorMath.interpolate( Math.min( 1f, heat0 + p * 1.05f ), RAMP ) );
		am = p < 0.12f ? p / 0.12f : (p > 0.75f ? (1f - p) / 0.25f : 1f);
	}

	@Override
	public void draw() {
		Blending.setLightMode();
		super.draw();
		Blending.setNormalMode();
	}
}
