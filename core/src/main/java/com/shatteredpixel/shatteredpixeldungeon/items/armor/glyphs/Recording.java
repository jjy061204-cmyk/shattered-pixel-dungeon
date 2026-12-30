/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기록의 상형문자 (12-31, 사용자 요청): 책갈피로만 깃드는 전용 상형문자. 적응과 같되 조금 더 강함 (무기 쪽은 enchantments.Recording)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor.glyphs;

import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.watabou.noosa.Image;

public class Recording extends Adaptation {

	private static final ItemSprite.Glowing SILK = new ItemSprite.Glowing( 0x40C8B0 );

	//다섯 번 맞았을 때의 피해 감소 (괄호는 적응)
	// lvl 0 - 23% (14%)
	// lvl 3 - 38% (29%)
	// lvl 10 - 57% (50%)
	@Override
	protected float full( int level ){ return (level + 3f) / (level + 13f); }

	@Override
	protected Class<? extends Habit> habit(){ return Note.class; }

	@Override
	public ItemSprite.Glowing glowing() { return SILK; }

	public static class Note extends Habit {
		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 0.35f, 0.9f, 0.8f ); }
	}
}
