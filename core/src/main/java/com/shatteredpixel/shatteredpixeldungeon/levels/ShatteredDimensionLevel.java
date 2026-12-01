/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 26~29층 깨어진 이차원: 아뮬렛의 빛이 비춘 요그제바의 힘의 가지가 지나온 지역들을 찢어 이어 붙인 곳
 * 지금은 뼈대: 원작 지옥 층(HallsLevel)과 같은 생성·몹 자리 비율(21~24층과 같음).
 * 조각 방·균열 복도·균열 문·시간 왜곡 방·보스의 잔상을 차례로 채울 예정 (타일은 GPT 그림이 오면)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;

public class ShatteredDimensionLevel extends HallsLevel {

	{
		//원작 지옥은 깊어질수록 시야가 줄어 26층부터 0 이하가 되므로 따로 정함
		viewDistance = Dungeon.isChallenged( com.shatteredpixel.shatteredpixeldungeon.Challenges.DARKNESS ) ? 2 : 4;

		color1 = 0x5A2A9A;
		color2 = 0xB08CFF;
	}

	@Override
	public String entryText() {
		return Messages.get( this, "entry" );
	}

	//층 번호 (26~29) - 앞으로 층마다 다른 조각을 붙일 때 씀
	public int chapterFloor(){
		return Dungeon.depth - DimensionChapter.FIRST_DEPTH + 1;
	}
}
