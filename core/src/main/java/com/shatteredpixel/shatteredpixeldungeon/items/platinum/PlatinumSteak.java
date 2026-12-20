/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AdrenalineSurge;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;

//플래티넘 스테이크: 한 끼만큼 배부르고 400턴 동안 힘 +1 (아드레날린 분출과 같은 효과)
public class PlatinumSteak extends Food {

	{
		image = ItemSpriteSheet.PLAT_STEAK;
		energy = Hunger.HUNGRY;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		Buff.append( hero, AdrenalineSurge.class ).reset( 1, 400f );
		hero.sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "str" ) );
		GLog.p( Messages.get( this, "eaten" ) );
	}

	@Override
	public int value() { return 30 * quantity; }
}
