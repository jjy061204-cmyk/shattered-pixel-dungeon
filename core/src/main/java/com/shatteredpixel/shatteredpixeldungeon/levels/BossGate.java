/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 보스방의 문턱 (12-29, 사용자 요청): 영웅이 보스방에 들어서기 전에는 보스를 때릴 수 없음
 *  문밖에서 활이나 마법으로 보스를 깎아 두지 못하게, 싸움이 시작되기 전까지 보스는 피해도 해로운 효과도 받지 않고 끌려 나오지도 않음
 *  (들어서야 비로소 나타나는 보스 — 텐구·DM-300·드워프 왕·요그제바·분체 — 는 해당 없음)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.levels;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;

public final class BossGate {

	private BossGate(){}

	//보스가 처음부터 제자리에 있는 층
	public interface Hall {
		//싸움이 시작되지 않았고 영웅도 아직 보스방 밖인지
		boolean waiting( Char boss );
	}

	public static boolean shut( Char boss ){
		return Dungeon.level instanceof Hall && Dungeon.hero != null && ((Hall) Dungeon.level).waiting( boss );
	}

	private static float told = -100;

	//왜 통하지 않는지 알려 줌 (거듭 때려도 몇 턴에 한 번만)
	public static void hint( Char boss ){
		if (!shut( boss )) return;
		float now = Statistics.duration + Actor.now();
		if (Math.abs( now - told ) < 5) return;
		told = now;
		GLog.w( Messages.get( BossGate.class, "shut" ) );
	}
}
