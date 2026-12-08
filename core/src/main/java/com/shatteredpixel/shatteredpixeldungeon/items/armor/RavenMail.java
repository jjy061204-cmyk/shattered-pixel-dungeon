/*
 * Shattered Pixel Dungeon 모드: 운명의 딜러 뽑기 전용 장비 (폭풍의 성 4성)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.items.gacha.ParallelGear;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

//까마귀 깃 갑옷 (4티어 갑옷, 4성 뽑기 전용 · 폭풍의 성)
//검은 깃을 겹겹이 단 사슬 갑옷. 체력이 절반 이하면 회피 +30%
public class RavenMail extends Armor {

	public static final float EVADE_BONUS = 1.30f;

	{
		image = ItemSpriteSheet.RAVEN_MAIL;
		bones = false;
	}

	public RavenMail() {
		super( 4 );
	}

	@Override
	public float evasionFactor( Char owner, float evasion ) {
		evasion = super.evasionFactor( owner, evasion );
		if (masterForged) return ParallelGear.evasion( this, owner, evasion );
		if (owner != null && owner.HP * 2 <= owner.HT) evasion *= EVADE_BONUS;
		return evasion;
	}
}
