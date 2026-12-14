/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 고룡의 둥지: 악마 소환진 방 대신 알 둥지 방. 따뜻한 불씨 바닥 가운데에 알 둥지
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special;

import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DragonNestMobs;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.Painter;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.Room;
import com.watabou.utils.Point;
import com.watabou.utils.Random;

public class DragonEggRoom extends SpecialRoom {

	@Override
	public void paint( Level level ) {

		Painter.fill( level, this, Terrain.WALL );
		Painter.fill( level, this, 1, Terrain.EMPTY );

		//따뜻한 부화실: 가운데 둘레는 불씨 바닥, 가장자리 곳곳에 잿더미
		Point c = center();
		for (int y = top + 1; y < bottom; y++){
			for (int x = left + 1; x < right; x++){
				int d = Math.max( Math.abs( x - c.x ), Math.abs( y - c.y ) );
				int cell = x + y * level.width();
				if (d <= 1) level.map[cell] = Terrain.EMBERS;
				else if (Random.Int( 6 ) == 0) level.map[cell] = Terrain.EMBERS;
			}
		}

		Door door = entrance();
		door.set( Door.Type.UNLOCKED );

		DragonNestMobs.EggNest nest = new DragonNestMobs.EggNest();
		nest.pos = c.x + c.y * level.width();
		Statistics.spawnersAlive++;
		nest.spawnRecorded = true;
		level.mobs.add( nest );
	}

	@Override
	public boolean connect( Room room ) {
		if (room.isExit()) return false;
		else               return super.connect( room );
	}

	@Override
	public boolean canPlaceTrap( Point p ) {
		return false;
	}

	@Override
	public boolean canPlaceWater( Point p ) {
		return false;
	}

	@Override
	public boolean canPlaceGrass( Point p ) {
		return false;
	}
}
