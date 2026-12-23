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
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.PointF;

//모드: 메마른 장미가 +10이 되면 슬픈 유령이 되찾는 모험가 시절의 모습 (tools/art-src/rose_spirit/spirit.py)
//  원작 사냥꾼 도트(1배)에 포니테일. 색은 달빛으로 바랜 원래 빛깔이고, 빛 섞기·사라지는 빛은 GhostSprite 그대로라 바닥이 비침
public class RoseSpiritSprite extends GhostSprite {

	//칸 28x17 안에서 몸은 가운데 12x14 (양옆은 묶은 머리가 날리는 자리)
	private static final int BODY_W = 12, BODY_H = 14, BODY_TOP = 2;

	public RoseSpiritSprite() {
		super();

		texture( Assets.Sprites.ROSE_SPIRIT );

		TextureFilm frames = new TextureFilm( texture, 28, 17 );

		//머리카락 끝이 살랑이다가, 원작 사냥꾼처럼 가끔 뒤를 돌아봄
		idle = new Animation( 4, true );
		idle.frames( frames,
				0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3,
				4, 5, 4, 5, 4, 5 );

		run = new Animation( 15, true );
		run.frames( frames, 6, 7, 8, 9, 10, 11 );

		attack = new Animation( 15, false );
		attack.frames( frames, 12, 13, 14, 0 );

		zap = attack.clone();

		die = new Animation( 8, false );
		die.frames( frames, 0, 15, 16, 17, 18, 19 );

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
}
