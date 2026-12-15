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
import com.shatteredpixel.shatteredpixeldungeon.effects.DragonFlameTongue;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.DragonFlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.particles.Emitter;
import com.watabou.utils.Random;

public class DragonFlame extends Fire {

	@Override
	public void use( BlobEmitter emitter ) {
		this.emitter = emitter;
		//불길 혀 밑동이 칸 아래쪽에 오게
		emitter.bound.set( 0.08f, 0.55f, 0.92f, 1.0f );
		emitter.pour( FACTORY, 0.07f );
	}

	public static final Emitter.Factory FACTORY = new Emitter.Factory() {
		@Override
		public void emit( Emitter emitter, int index, float x, float y ) {
			if (Random.Int( 5 ) < 3){
				((DragonFlameTongue) emitter.recycle( DragonFlameTongue.class )).reset( x, y + 1, 0, Random.Float( 0.8f, 1.15f ) );
			}
			((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).reset( x, y - 5 );
			if (Random.Int( 4 ) == 0){
				((DragonFlameParticle) emitter.recycle( DragonFlameParticle.class )).resetSpark( x, y - 8 );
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
