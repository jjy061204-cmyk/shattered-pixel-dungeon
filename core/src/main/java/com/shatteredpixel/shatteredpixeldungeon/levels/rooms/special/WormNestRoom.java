/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 거대한 도서관: 악마 소환진 방 자리의 '좀먹은 서고' (가운데에 책벌레가 들끓는 서가)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels.rooms.special;

import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.LibraryMobs;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.levels.painters.Painter;
import com.shatteredpixel.shatteredpixeldungeon.levels.rooms.Room;
import com.watabou.utils.Point;
import com.watabou.utils.Random;

public class WormNestRoom extends SpecialRoom {

	@Override
	public void paint( Level level ) {
		Painter.fill( level, this, Terrain.WALL );
		Painter.fill( level, this, 1, Terrain.EMPTY );

		Point c = center();
		Door door = entrance();

		//위쪽 벽을 따라 책장, 바닥에는 갉아 먹힌 종잇조각
		for (int x = left + 1; x < right; x++) for (int y = top + 1; y < bottom; y++){
			Point p = new Point( x, y );
			boolean nearDoor = Math.abs( door.x - x ) <= 1 && Math.abs( door.y - y ) <= 1;
			if (y == top + 1 && !nearDoor && c.y - y >= 2 && Random.Int( 4 ) != 0) Painter.set( level, p, Terrain.BOOKSHELF );
			else if (Random.Int( 3 ) == 0) Painter.set( level, p, Terrain.GRASS );
		}

		door.set( Door.Type.UNLOCKED );

		LibraryMobs.WormNest nest = new LibraryMobs.WormNest();
		nest.pos = level.pointToCell( c );
		Painter.set( level, c, Terrain.EMPTY );
		Statistics.spawnersAlive++;
		nest.spawnRecorded = true;
		level.mobs.add( nest );
	}

	@Override
	public boolean connect( Room room ) {
		return !room.isExit() && super.connect( room );
	}

	@Override
	public boolean canPlaceTrap( Point p ) { return false; }

	@Override
	public boolean canPlaceWater( Point p ) { return false; }

	@Override
	public boolean canPlaceGrass( Point p ) { return false; }
}
