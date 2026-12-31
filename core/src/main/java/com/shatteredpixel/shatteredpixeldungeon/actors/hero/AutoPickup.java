/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 자동 줍기 (01-01, 설정에서 켬): 이슬과 씨앗을 밟으면 멈추지 않고도 주움
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.SPDSettings;
import com.shatteredpixel.shatteredpixeldungeon.items.Dewdrop;
import com.shatteredpixel.shatteredpixeldungeon.items.Heap;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.Waterskin;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.plants.Plant;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;

//직접 주울 때와 똑같이 한 턴을 씀. 그래서 적이 보이는 동안에는 줍지 않음(모르는 사이 턴을 잃지 않게).
// Hero.act가 행동을 고르기 전에 부름 — 가던 길(curAction)은 건드리지 않으므로 줍고 나서 이어서 감
public class AutoPickup {

	//true면 주우며 이번 차례를 썼음
	static boolean act( Hero hero ){
		//방금 이 칸에 들어섰거나 풀을 밟았을 때만 (일부러 내려놓은 것을 도로 줍지 않게)
		if (!hero.steppedOn) return false;
		if (!SPDSettings.autoPickup() || hero.visibleEnemies() > 0){
			if (!SPDSettings.autoPickup()) hero.steppedOn = false;
			return false;
		}
		//이 칸의 것을 직접 주우려던 참이면 원래대로
		if (hero.curAction instanceof HeroAction.PickUp && hero.curAction.dst == hero.pos) return false;

		Heap heap = Dungeon.level.heaps.get( hero.pos );
		Item item = heap == null || heap.type != Heap.Type.HEAP || heap.isEmpty() ? null : heap.peek();
		if (item == null || !wants( hero, item ) || !item.doPickUp( hero, hero.pos )){
			hero.steppedOn = false;
			return false;
		}
		heap.pickUp();
		if (item instanceof Plant.Seed) GLog.i( Messages.capitalize( Messages.get( Hero.class, "you_now_have", item.name() ) ) );
		return true;
	}

	private static boolean wants( Hero hero, Item item ){
		if (item instanceof Plant.Seed) return true;
		if (!(item instanceof Dewdrop)) return false;
		//물주머니에 담거나, 담을 데가 없으면 회복이 모두 쓸모 있을 때만 마심
		Waterskin flask = hero.belongings.getItem( Waterskin.class );
		return flask != null && !flask.isFull() || hero.HT - hero.HP >= Math.round( hero.HT * 0.05f );
	}
}
