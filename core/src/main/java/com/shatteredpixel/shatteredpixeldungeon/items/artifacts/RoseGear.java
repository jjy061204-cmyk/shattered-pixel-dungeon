/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

//모드: 메마른 장미의 유령만 쓸 수 있는 전용 장비 (모험의 기록·여정의 발걸음).
//  슬픈 유령 퀘스트에서 받은 장비를 장미의 유령에게 들려주면 DriedRose.remember()가 이것으로 바꿈
public interface RoseGear {

	//유령이 가장 약할 때(+0 장미)의 힘. 장미가 어느 단계든 유령이 쓸 수 있음
	int STR = 13;

	//장미를 따라 오르는 강화 수치의 끝 (사용자 결정 12-24: 한 판에 무기·갑옷 가운데 하나만 얻으니 +7까지)
	int MAX_FOLLOW = 7;

	//강화 수치는 장미를 따라 +7까지 (바뀌기 전 수치가 더 높았으면 그 수치)
	void followRose( int roseLevel );

	//바뀌기 전 장비의 강화 수치
	void setBase( int level );
}
