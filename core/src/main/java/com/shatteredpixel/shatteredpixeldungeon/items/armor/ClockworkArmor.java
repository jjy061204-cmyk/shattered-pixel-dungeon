/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (스팀펑크 5성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.items.gacha.Gacha;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Haste;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//태엽 갑옷 (5티어 갑옷, 5성 뽑기 전용 · 스팀펑크)
//가슴의 태엽 장치가 맞을 때 감김. 20% 확률로 '오버클럭': 3턴 동안 빨라짐
public class ClockworkArmor extends Armor {

	public static final float WIND_CHANCE = 0.20f;
	public static final float HASTE_TURNS = 3f;

	{
		image = ItemSpriteSheet.CLOCKWORK_ARMOR;
		bones = false;
	}

	public ClockworkArmor() {
		super( 5 );
	}

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		//어나더 마스터: 평행세계 효과
		if (masterForged) return ParallelGear.onDefend( this, attacker, defender, super.proc( attacker, defender, damage ) );
		damage = super.proc( attacker, defender, damage );
		if (defender.isAlive() && Random.Float() < Gacha.luck( this, WIND_CHANCE )){
			Buff.prolong( defender, Haste.class, HASTE_TURNS );
			if (defender.sprite != null && defender.sprite.visible){
				defender.sprite.showStatus( 0xF0B870, Messages.get( this, "overclock" ) );
			}
			Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.6f, 1.5f );
		}
		return damage;
	}

	private static final ItemSprite.Glowing GOLDEN = new ItemSprite.Glowing( 0xFFD45A, 2f );

	@Override
	public ItemSprite.Glowing glowing() {
		ItemSprite.Glowing g = super.glowing();
		return g != null ? g : Gacha.glow( this, GOLDEN );
	}
}
