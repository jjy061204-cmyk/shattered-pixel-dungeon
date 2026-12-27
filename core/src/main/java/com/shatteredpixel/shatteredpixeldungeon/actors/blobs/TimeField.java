/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층 요그제바 분체가 바닥에 그리는 시간의 원
 *  - 느린 원(보라): 안에서는 모든 행동이 1.5배 걸림
 *  - 빠른 원(하늘): 안에서는 모든 행동이 0.67배 걸림
 *  영웅과 몹 모두에게 똑같이 적용. 한 칸의 값은 남은 턴 수
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.blobs;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.BlobEmitter;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.noosa.particles.Emitter;
import com.watabou.noosa.particles.PixelParticle;
import com.watabou.utils.Random;

public abstract class TimeField extends Blob {

	public static final float SLOW = 1.5f;
	public static final float FAST = 0.67f;

	protected abstract int[] colors();

	@Override
	protected void evolve() {
		int cell;
		Level l = Dungeon.level;
		for (int i = area.left; i < area.right; i++){
			for (int j = area.top; j < area.bottom; j++){
				cell = i + j * l.width();
				off[cell] = cur[cell] > 0 ? cur[cell] - 1 : 0;
				volume += off[cell];
			}
		}
	}

	@Override
	public void use( BlobEmitter emitter ) {
		super.use( emitter );
		final int[] cs = colors();
		emitter.pour( new Emitter.Factory() {
			@Override
			public void emit( Emitter emitter, int index, float x, float y ) {
				PixelParticle.Shrinking p = (PixelParticle.Shrinking) emitter.recycle( PixelParticle.Shrinking.class );
				p.reset( x, y, cs[Random.Int( cs.length )], Random.Float( 1.5f, 2.5f ), Random.Float( 0.5f, 1f ) );
				p.speed.polar( Random.Float( 6.283f ), Random.Float( 2, 6 ) );
			}
		}, 0.3f );   //테두리는 바닥의 시계판(TimeCircle)이 보여 줌
	}

	//이 캐릭터의 행동에 걸리는 시간 배율
	public static float factor( Char ch ){
		if (ch == null || Dungeon.level == null || Dungeon.level.blobs == null) return 1f;
		int pos = ch.pos;
		if (pos < 0 || pos >= Dungeon.level.length()) return 1f;
		try {
			boolean slow = volumeAt( pos, Slow.class ) > 0;
			boolean fast = volumeAt( pos, Fast.class ) > 0;
			if (slow && !fast) return SLOW;
			if (fast && !slow) return FAST;
		} catch (Exception e){
			//블롭이 아직 준비되지 않았을 때
		}
		return 1f;
	}

	public static class Slow extends TimeField {
		@Override
		protected int[] colors() {
			return new int[]{ 0x9A4DFF, 0x5A2A9A, 0xD8B8FF };
		}

		@Override
		public String tileDesc() {
			return Messages.get( this, "desc" );
		}
	}

	public static class Fast extends TimeField {
		@Override
		protected int[] colors() {
			return new int[]{ 0x66E0FF, 0x2A8ACC, 0xD8F6FF };
		}

		@Override
		public String tileDesc() {
			return Messages.get( this, "desc" );
		}
	}
}
