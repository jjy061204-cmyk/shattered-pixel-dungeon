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
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bless;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.items.Gold;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//행운의 주사위: 굴려서 나온 눈에 따라 좋은 일 하나 (나쁜 눈은 없음)
// 1 금화 조금 · 2 체력 25% · 3 축복 30턴 · 4 가속 10턴 · 5 보호막 25% · 6 금화 많이 + 플래티넘 칩 2
public class LuckyDie extends PlatinumSupply {

	{
		image = ItemSpriteSheet.LUCKY_DIE;
	}

	@Override
	protected boolean use( Hero hero ) {
		int roll = Random.IntRange( 1, 6 );
		hero.sprite.operate( hero.pos );
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.6f, 1.8f );
		hero.sprite.showStatus( CharSprite.NEUTRAL, Integer.toString( roll ) );
		switch (roll){
			case 1:
				Dungeon.level.drop( new Gold( 10 + 5 * Dungeon.depth ), hero.pos ).sprite.drop();
				break;
			case 2:
				int heal = Math.min( hero.HT - hero.HP, Math.round( hero.HT * 0.25f ) );
				if (heal > 0){
					hero.HP += heal;
					hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
				}
				break;
			case 3: Buff.prolong( hero, Bless.class, 30f ); break;
			case 4: Buff.prolong( hero, Haste.class, 10f ); break;
			case 5: Buff.affect( hero, Barrier.class ).setShield( Math.round( hero.HT * 0.25f ) ); break;
			default:
				Dungeon.level.drop( new Gold( 40 + 15 * Dungeon.depth ), hero.pos ).sprite.drop();
				Dungeon.platinum += 2;
				Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.4f );
				break;
		}
		GLog.p( Messages.get( this, "roll_" + roll ) );
		hero.spendAndNext( 1f );
		return true;
	}
}
