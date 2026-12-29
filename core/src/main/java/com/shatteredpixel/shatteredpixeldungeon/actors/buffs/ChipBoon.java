/*
 * Shattered Pixel Dungeon 모드: 마스터의 전직 '칩 슈터'가 자신에게 쓴 칩의 버프 (12-25)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.items.ChipCase;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.watabou.utils.Bundle;

//빨강 = 무기 피해 +30% · 파랑 = 받는 피해 -25% · 초록 = 매 턴 최대 체력 2% 회복 · 검정 = 명중·회피 +50%
//(흰 칩은 원작 보호막, 금 칩은 넷을 한꺼번에). 배율은 ArcanaBuff의 계산 함수에서 함께 셈
public abstract class ChipBoon extends Buff {

	//buffs.png·large_buffs.png 111번 칸부터 빨강·파랑·초록·검정 (tools/art-src/another/master_subs.py)
	public static final int ICON_BASE = 111;

	{
		type = buffType.POSITIVE;   //이름은 칩을 쓸 때 한 번만 띄움 (ChipCase.useOnSelf)
	}

	protected float left = 0, total = 1;

	public abstract ChipCase.Chip chip();

	//남은 턴보다 길 때만 새로 채움 (겹쳐 쌓이지 않음)
	public void refill( float turns ){
		if (turns >= left) left = total = turns;
	}

	public float left(){ return left; }

	@Override
	public boolean act() {
		tick();
		left -= TICK;
		spend( TICK );
		if (left <= 0) detach();
		return true;
	}

	protected void tick(){}

	@Override
	public int icon() {
		return ICON_BASE + chip().ordinal() - ChipCase.Chip.RED.ordinal();
	}

	@Override
	public float iconFadePercent() {
		return Math.max( 0, (total - left) / total );
	}

	@Override
	public String iconTextDisplay() {
		return Integer.toString( (int) left );
	}

	@Override
	public String name() {
		return chip().title();
	}

	@Override
	public String desc() {
		return Messages.get( ChipBoon.class, "desc", Messages.get( ChipBoon.class, chip().name().toLowerCase( java.util.Locale.ENGLISH ) ), dispTurns( left ) );
	}

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( "left", left );
		bundle.put( "total", total );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		left = bundle.getFloat( "left" );
		total = Math.max( 1, bundle.getFloat( "total" ) );
	}

	public static class Red extends ChipBoon {
		public ChipCase.Chip chip(){ return ChipCase.Chip.RED; }
	}
	public static class Blue extends ChipBoon {
		public ChipCase.Chip chip(){ return ChipCase.Chip.BLUE; }
	}
	public static class Green extends ChipBoon {
		private float acc = 0;
		public ChipCase.Chip chip(){ return ChipCase.Chip.GREEN; }
		@Override
		protected void tick(){
			if (target.HP >= target.HT) return;
			acc += target.HT * 0.02f;
			int h = (int) acc;
			acc -= h;
			if (h > 0) target.HP = Math.min( target.HT, target.HP + h );
		}
	}
	public static class Black extends ChipBoon {
		public ChipCase.Chip chip(){ return ChipCase.Chip.BLACK; }
	}
}
