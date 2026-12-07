/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 (카지노 3성 음식)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.food;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//금박 초콜릿 코인 (로열 카지노 3성 음식): 아주 조금 배부름. 금박을 벗기면 진짜 금화가 조금 나옴
public class ChocoCoin extends Food {

	{
		image = ItemSpriteSheet.CHOCO_COIN;
		energy = Hunger.HUNGRY / 3f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		int gold = 10 + 3 * Dungeon.depth;
		Dungeon.gold += gold;
		Statistics.goldCollected += gold;
		hero.sprite.showStatusWithIcon( CharSprite.NEUTRAL, Integer.toString( gold ), FloatingText.GOLD );
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.2f );
	}

	@Override
	public int value() {
		return 10 * quantity;
	}
}
