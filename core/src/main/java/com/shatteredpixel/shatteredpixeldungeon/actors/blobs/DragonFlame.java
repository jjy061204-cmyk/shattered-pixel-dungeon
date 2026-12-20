/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 용의 불: 붉은 고룡이 남긴 불길. 태우는 규칙은 원작 불과 같고(연소를 붙이고 탈 것을 태움),
 *  모양만 전용 — 갈래진 불길 혀가 칸마다 겹겹이 치솟고 큰 불티·불똥이 튐
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.blobs;

import com.shatteredpixel.shatteredpixeldungeon.effects.BlobEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.DragonFlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Random;

public class DragonFlame extends Fire {

	//원작 불 칸처럼 칸 전체에서 네모 불꽃이 촘촘히 피어오름 (12-20 밤: 손그림 불길 혀를 빼고 원작식으로)
	//  + 가끔 튀는 불똥과 검붉은 연기 한 줄기
	@Override
	public void use( BlobEmitter emitter ) {
		this.emitter = emitter;
		emitter.pour( FACTORY, 0.03f );
	}

	public static final Emitter.Factory FACTORY = new Emitter.Factory() {
		@Override
		public void emit( Emitter emitter, int index, float x, float y ) {
			((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetTile( x, y );
			int r = Random.Int( 12 );
			if (r < 2){
				((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetSpark( x, y - 3 );
			} else if (r == 2){
				((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetSmoke( x, y - 6 );
			}
		}
		@Override
		public boolean lightMode() {
			return false;
		}
	};

	@Override
	public String tileDesc() {
		return Messages.get( this, "desc" );
	}
}
