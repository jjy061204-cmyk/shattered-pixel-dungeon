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
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Hunger;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Recharging;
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

//포춘 쿠키 (로열 카지노 3성 음식): 조금 배부름. 속의 쪽지에 따라 축복·가속·보호막·충전 중 하나
public class FortuneCookie extends Food {

	{
		image = ItemSpriteSheet.FORTUNE_COOKIE;
		energy = Hunger.HUNGRY / 2f;
		bones = false;
	}

	@Override
	protected void satisfy( Hero hero ) {
		super.satisfy( hero );
		int pick = Random.Int( 4 );
		switch (pick){
			case 0: default:
				Buff.prolong( hero, Bless.class, 20f );
				break;
			case 1:
				Buff.prolong( hero, Haste.class, 5f );
				break;
			case 2:
				Buff.affect( hero, Barrier.class ).setShield( Math.max( 1, Math.round( hero.HT * 0.15f ) ) );
				break;
			case 3:
				Buff.prolong( hero, Recharging.class, 10f );
				break;
		}
		GLog.p( Messages.get( this, "fortune_" + pick ) );
	}

	@Override
	public int value() {
		return 10 * quantity;
	}
}
