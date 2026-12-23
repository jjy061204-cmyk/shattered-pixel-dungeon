/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShaftParticle;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.PointF;

//모드: 메마른 장미가 +10이 되면 슬픈 유령이 되찾는 모험가 시절의 모습 (tools/art-src/rose_spirit/spirit.py)
//  원작 사냥꾼 도트(1배)에 가는 포니테일, 무채색. GhostSprite의 빛 섞기는 흰빛을 더하기만 해서 사람 모습이 허옇게 뭉개지므로 쓰지 않음
public class RoseSpiritSprite extends MobSprite {

	//칸 28x17 안에서 몸은 가운데 12x14 (왼쪽은 묶은 머리 자리)
	private static final int BODY_W = 12, BODY_H = 14, BODY_TOP = 2;

	public RoseSpiritSprite() {
		super();

		texture( Assets.Sprites.ROSE_SPIRIT );

		TextureFilm frames = new TextureFilm( texture, 28, 17 );

		//칸 차례·대기 동작은 원작 영웅과 같음 (가끔 뒤를 돌아봄, 머리카락은 흔들리지 않음)
		idle = new Animation( 1, true );
		idle.frames( frames, 0, 0, 0, 1, 0, 0, 1, 1 );

		run = new Animation( 15, true );
		run.frames( frames, 2, 3, 4, 5, 6, 7 );

		attack = new Animation( 15, false );
		attack.frames( frames, 8, 9, 10, 0 );

		zap = attack.clone();

		die = new Animation( 8, false );
		die.frames( frames, 0, 11, 12, 13, 14, 15 );

		play( idle );
	}

	//보호막·체력바·머리 위 글자는 머리카락을 빼고 몸에 맞춤
	@Override
	public boolean looseFrame() {
		return true;
	}

	@Override
	public float bodyWidth() {
		return BODY_W * scale.x;
	}

	@Override
	public float bodyHeight() {
		return BODY_H * scale.y;
	}

	@Override
	public float bodyTop() {
		return y + BODY_TOP * scale.y;
	}

	@Override
	public PointF center() {
		return bodyCenter();
	}

	//사라질 때의 빛은 원작 유령과 같음
	@Override
	public void die() {
		super.die();
		emitter().start( ShaftParticle.FACTORY, 0.3f, 4 );
		emitter().start( Speck.factory( Speck.LIGHT ), 0.2f, 3 );
	}

	@Override
	public int blood() {
		return 0xFFFFFFFF;
	}
}
