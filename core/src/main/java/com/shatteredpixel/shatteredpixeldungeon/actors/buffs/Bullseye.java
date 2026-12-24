/*
 * Shattered Pixel Dungeon 모드: 투척수의 '표적의 활'에 맞은 적의 표적지 표식 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;

//회피가 30% 줄어듦 (Char.hit). 맞을 때마다 10턴으로 다시 채움
public class Bullseye extends FlavourBuff {

	public static final float DURATION = 10f;
	public static final float EVASION = 0.7f;
	public static final int ICON = 115;      //buffs.png·large_buffs.png (tools/art-src/thrower/bows.py)

	{
		type = buffType.NEGATIVE;
		announced = true;
	}

	@Override
	public int icon() {
		return ICON;
	}

	@Override
	public float iconFadePercent() {
		return Math.max( 0, (DURATION - visualcooldown()) / DURATION );
	}

	@Override
	public String desc() {
		return Messages.get( this, "desc", Math.round( 100 * (1f - EVASION) ), dispTurns() );
	}
}
