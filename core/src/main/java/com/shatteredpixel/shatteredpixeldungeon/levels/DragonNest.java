/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 고룡의 둥지 층(21~24층)과 25층 고룡 보스 방이 함께 쓰는 용암·타락 칸
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

public interface DragonNest {
	boolean[] lavaMap();
	boolean[] corruptMap();
}
