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
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;

//비상 탈출 칩: 이 층의 올라가는 계단 곁으로 곧바로 순간이동 (보스 방처럼 잠긴 곳에서는 못 씀)
public class EscapeChip extends PlatinumSupply {

	{
		image = ItemSpriteSheet.ESCAPE_CHIP;
	}

	@Override
	protected boolean use( Hero hero ) {
		if (Dungeon.level.locked){
			GLog.w( Messages.get( this, "locked" ) );
			return false;
		}
		int target = Dungeon.level.entrance();
		if (target < 0){
			GLog.w( Messages.get( this, "locked" ) );
			return false;
		}
		int dest = -1;
		if (Actor.findChar( target ) == null && Dungeon.level.passable[target]) dest = target;
		else for (int o : PathFinder.NEIGHBOURS8){
			int c = target + o;
			if (c >= 0 && c < Dungeon.level.length() && Dungeon.level.passable[c] && Actor.findChar( c ) == null){
				dest = c; break;
			}
		}
		if (dest == -1 || dest == hero.pos){
			GLog.w( Messages.get( this, "no_room" ) );
			return false;
		}
		if (!ScrollOfTeleportation.teleportToLocation( hero, dest )) return false;
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		GLog.i( Messages.get( this, "used" ) );
		hero.spendAndNext( 1f );
		return true;
	}
}
