/*
 * Shattered Pixel Dungeon 모드: 도박사 전용 상점 물건 (12-20 저녁 추가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.platinum;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Adrenaline;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;

//잭팟 칵테일: 아주 조금 배부르고, 마시는 데 1턴, 15턴 동안 아드레날린(공격·이동이 빨라짐)
public class JackpotCocktail extends Food {

	{
		image = ItemSpriteSheet.PLAT_COCKTAIL;
		energy = 50f;
		bones = false;
	}

	@Override
	protected float eatingTime() { return 1f; }

	@Override
	protected void eatSFX() { Sample.INSTANCE.play( Assets.Sounds.DRINK ); }

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		Buff.prolong( hero, Adrenaline.class, 15f );
	}

	@Override
	public int value() { return 20 * quantity; }
}
