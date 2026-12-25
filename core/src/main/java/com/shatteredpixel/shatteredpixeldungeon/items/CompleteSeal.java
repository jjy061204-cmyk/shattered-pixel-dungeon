/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어나더 전사 '기사단장'의 '완전한 인장' (12-25): 전사의 부러진 인장처럼 갑옷에 붙임. 효과는 KnightGuard
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.KnightGuard;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.KnightTalents;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;

public class CompleteSeal extends BrokenSeal {

	{
		image = ItemSpriteSheet.COMPLETE_SEAL;
	}

	//방어막 최대치: 갑옷이 아니라 레벨에 비례 (1레벨 3, 10레벨 8, 20레벨 13, 30레벨 18)
	public static int capacity( Hero hero ){
		return 3 + hero.lvl / 2 + KnightTalents.sealBonus( hero );
	}

	@Override
	public int maxShield( int armTier, int armLvl ){
		return Dungeon.hero == null ? 0 : capacity( Dungeon.hero );
	}

	@Override
	public String desc(){
		String d = super.desc();
		Hero h = Dungeon.hero;
		KnightGuard g = h == null ? null : h.buff( KnightGuard.class );
		if (g != null) d += "\n\n" + Messages.get( this, "now", capacity( h ) ) + "\n" + Messages.get( this, g.standReady() ? "ready" : "spent" );
		return d;
	}
}
