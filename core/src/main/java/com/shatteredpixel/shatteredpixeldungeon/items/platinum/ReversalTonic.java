/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점의 영약
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;

//역전: 잃은 체력의 절반을 곧바로 회복하고 10턴 동안 받는 피해 25% 감소
public class ReversalTonic extends PlatinumTonic {

	{
		image = ItemSpriteSheet.TONIC_REVERSAL;
	}

	@Override
	protected void drink( Hero hero ) {
		int heal = Math.round( (hero.HT - hero.HP) * 0.5f );
		if (heal > 0){
			hero.HP += heal;
			hero.sprite.showStatusWithIcon( com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite.POSITIVE, Integer.toString( heal ), com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText.HEALING );
		}
		give( hero, Guard.class, 10f );
	}

	public static class Guard extends TonicBuff {
		@Override protected Class<? extends PlatinumTonic> tonic() { return ReversalTonic.class; }
		@Override protected int iconIndex() { return BuffIndicator.ARMOR; }
		@Override protected int tint() { return 0xFFB060; }
	}
}
