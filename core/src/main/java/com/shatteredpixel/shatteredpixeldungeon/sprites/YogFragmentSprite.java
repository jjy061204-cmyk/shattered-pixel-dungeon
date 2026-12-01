/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 요그제바 분체 그림: 요그제바 그림을 이차원의 보랏빛으로 물들인 것 (전용 그림이 오기 전 임시)
 * 메아리를 내보내 무적일 때(분열)는 허공으로 숨어 흐릿하게 보임
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.YogFragment;

public class YogFragmentSprite extends YogSprite {

	public YogFragmentSprite() {
		super();
		resetColor();
	}

	@Override
	public void resetColor() {
		super.resetColor();
		tint( 0x7A3CFF, 0.45f );
	}

	@Override
	public void update() {
		super.update();
		if (ch instanceof YogFragment && ((YogFragment) ch).splitting() && visible){
			alpha( 0.3f );
		}
	}

	@Override
	public int blood() {
		return 0xFF9A4DFF;
	}
}
