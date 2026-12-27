/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 안개의 몸: 뱀파이어가 안개 걸음 뒤에 얻는 투명화
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;

/*
 * 모드: 안개의 몸 특성으로 안개 걸음 뒤에 얻는 투명화 (12-28, 사용자 요청)
 *  적의 눈을 피하는 것은 투명화와 같지만 기습은 되지 않음: 반드시 명중하지도, 기습 피해가 붙지도 않음.
 *  안개가 걷힌 바로 다음 순간에 치는 것도 기습이 아니며(Fading), 잠든 적은 원래대로 기습할 수 있음.
 *  투명화의 물약 등 다른 투명화가 함께 걸려 있으면 그쪽의 기습은 그대로
 */
public class MistShroud extends Invisibility {

	//안개 때문에 놓쳤을 뿐이라 기습으로 치지 않는 때인지
	public static boolean clouds( Char ch ){
		if (ch == null) return false;
		if (ch.buff( MistShroud.class ) != null) return ch.invisible <= 1;
		return ch.invisible <= 0 && ch.buff( Fading.class ) != null;
	}

	@Override
	public void detach() {
		Char ch = target;
		super.detach();
		if (ch != null && ch.isAlive()) Buff.prolong( ch, Fading.class, 1f );
	}

	//막 걷힌 안개: 적이 다시 알아보기까지의 한 턴
	public static class Fading extends FlavourBuff {
	}
}
